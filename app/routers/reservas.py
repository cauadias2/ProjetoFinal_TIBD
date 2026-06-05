"""POST /reservas/voo, POST /reservas/hotel, DELETE /reservas/{id}."""

from fastapi import APIRouter, HTTPException

from ..db import get_conn, get_cursor
from ..retry import run_with_retry
from ..schemas import FlightReservationIn, HotelReservationIn, PackageReservationIn

router = APIRouter(prefix="/reservas", tags=["reservas"])


# ---------------------------------------------------------------
# Reserva de voo


@router.post("/voo", status_code=201)
def criar_reserva_voo(payload: FlightReservationIn):
    """Cria reserva de voo, decrementando `available_seats` atomicamente."""

    def _tx():
        with get_conn() as conn:
            try:
                with get_cursor(conn) as cur:
                    # 1) tranca a linha do voo
                    cur.execute(
                        """
                        SELECT id, available_seats
                        FROM flights
                        WHERE id = %s
                        FOR UPDATE
                        """,
                        (payload.flight_id,),
                    )
                    row = cur.fetchone()
                    if row is None:
                        raise HTTPException(404, "Voo não encontrado")

                    if row["available_seats"] < payload.seats:
                        raise HTTPException(
                            409,
                            f"Sem assentos suficientes "
                            f"(disponíveis: {row['available_seats']}, "
                            f"solicitados: {payload.seats})",
                        )

                    # 2) decrementa assentos
                    cur.execute(
                        """
                        UPDATE flights
                        SET available_seats = available_seats - %s
                        WHERE id = %s
                        """,
                        (payload.seats, payload.flight_id),
                    )

                    # 3) cria a reserva
                    cur.execute(
                        """
                        INSERT INTO flight_reservations
                            (customer_id, flight_id, seats, status)
                        VALUES (%s, %s, %s, 'confirmed')
                        RETURNING id
                        """,
                        (payload.customer_id, payload.flight_id, payload.seats),
                    )
                    new_id = cur.fetchone()["id"]

                conn.commit()
                return {"id": new_id}
            except Exception:
                conn.rollback()
                raise

    return run_with_retry(_tx)


# ---------------------------------------------------------------
# Reserva de hotel


@router.post("/hotel", status_code=201)
def criar_reserva_hotel(payload: HotelReservationIn):
    """Cria reserva de hotel barrando conflito de datas no mesmo quarto."""

    if payload.check_out <= payload.check_in:
        raise HTTPException(400, "check_out deve ser maior que check_in")

    def _tx():
        with get_conn() as conn:
            try:
                with get_cursor(conn) as cur:
                    # 1) tranca a linha do quarto e lê o preço
                    cur.execute(
                        "SELECT id, price_per_night FROM rooms WHERE id = %s FOR UPDATE",
                        (payload.room_id,),
                    )
                    room = cur.fetchone()
                    if room is None:
                        raise HTTPException(404, "Quarto não encontrado")

                    nights = (payload.check_out - payload.check_in).days
                    total_price = room["price_per_night"] * nights

                    # 2) verifica sobreposição com reservas ativas
                    cur.execute(
                        """
                        SELECT 1
                        FROM hotel_reservations
                        WHERE room_id = %s
                          AND status <> 'cancelled'
                          AND check_in  < %s
                          AND check_out > %s
                        LIMIT 1
                        """,
                        (
                            payload.room_id,
                            payload.check_out,
                            payload.check_in,
                        ),
                    )
                    if cur.fetchone() is not None:
                        raise HTTPException(
                            409,
                            "Quarto indisponível no intervalo solicitado",
                        )

                    # 3) cria a reserva com total_price calculado
                    cur.execute(
                        """
                        INSERT INTO hotel_reservations
                            (customer_id, room_id, check_in, check_out, status, total_price)
                        VALUES (%s, %s, %s, %s, 'confirmed', %s)
                        RETURNING id
                        """,
                        (
                            payload.customer_id,
                            payload.room_id,
                            payload.check_in,
                            payload.check_out,
                            total_price,
                        ),
                    )
                    new_id = cur.fetchone()["id"]

                conn.commit()
                return {"id": new_id}
            except Exception:
                conn.rollback()
                raise

    return run_with_retry(_tx)


# ---------------------------------------------------------------
# Cancelamento

@router.delete("/{reserva_id}", status_code=200)
def cancelar_reserva(reserva_id: int, tipo: str):
    """Cancela uma reserva (voo ou hotel) e devolve os assentos quando voo.
    `tipo` deve ser 'voo' ou 'hotel'.
    """
    if tipo not in ("voo", "hotel"):
        raise HTTPException(400, "tipo deve ser 'voo' ou 'hotel'")

    def _tx():
        with get_conn() as conn:
            try:
                with get_cursor(conn) as cur:
                    if tipo == "voo":
                        cur.execute(
                            """
                            SELECT id, flight_id, seats, status
                            FROM flight_reservations
                            WHERE id = %s
                            FOR UPDATE
                            """,
                            (reserva_id,),
                        )
                        r = cur.fetchone()
                        if r is None:
                            raise HTTPException(404, "Reserva não encontrada")
                        if r["status"] == "cancelled":
                            raise HTTPException(409, "Reserva já cancelada")

                        cur.execute(
                            "UPDATE flights SET available_seats = available_seats + %s "
                            "WHERE id = %s",
                            (r["seats"], r["flight_id"]),
                        )
                        cur.execute(
                            "UPDATE flight_reservations SET status = 'cancelled' "
                            "WHERE id = %s",
                            (reserva_id,),
                        )
                    else:  # hotel
                        cur.execute(
                            "SELECT id, status FROM hotel_reservations "
                            "WHERE id = %s FOR UPDATE",
                            (reserva_id,),
                        )
                        r = cur.fetchone()
                        if r is None:
                            raise HTTPException(404, "Reserva não encontrada")
                        if r["status"] == "cancelled":
                            raise HTTPException(409, "Reserva já cancelada")

                        cur.execute(
                            "UPDATE hotel_reservations SET status = 'cancelled' "
                            "WHERE id = %s",
                            (reserva_id,),
                        )

                conn.commit()
                return {"detail": "Reserva cancelada"}
            except Exception:
                conn.rollback()
                raise

    return run_with_retry(_tx)


# ---------------------------------------------------------------
# Reserva de pacote (voo + hotel na mesma transação com SAVEPOINT)


@router.post("/pacote", status_code=201)
def criar_reserva_pacote(payload: PackageReservationIn):
    """Cria reserva de voo + hotel em uma única transação.

    Usa SAVEPOINT sp_voo após o insert do voo, de forma que:
    - Se o hotel falhar, o ROLLBACK TO SAVEPOINT sp_voo desfaz apenas
      a tentativa do hotel; o código então aborta a transação inteira
      de forma explícita e controlada, sem exceção não tratada.
    - Se ambos tiverem sucesso, um único COMMIT persiste tudo.
    Demonstra a Seção 5.5 do enunciado.
    """
    if payload.check_out <= payload.check_in:
        raise HTTPException(400, "check_out deve ser maior que check_in")

    def _tx():
        with get_conn() as conn:
            conn.autocommit = False
            try:
                with get_cursor(conn) as cur:

                    # ── 1) Reserva de voo ────────────────────────────
                    cur.execute(
                        "SELECT id, available_seats FROM flights WHERE id = %s FOR UPDATE",
                        (payload.flight_id,),
                    )
                    voo = cur.fetchone()
                    if voo is None:
                        raise HTTPException(404, "Voo não encontrado")
                    if voo["available_seats"] < payload.seats:
                        raise HTTPException(
                            409,
                            f"Sem assentos suficientes "
                            f"(disponíveis: {voo['available_seats']}, "
                            f"solicitados: {payload.seats})",
                        )

                    cur.execute(
                        "UPDATE flights SET available_seats = available_seats - %s WHERE id = %s",
                        (payload.seats, payload.flight_id),
                    )
                    cur.execute(
                        """
                        INSERT INTO flight_reservations
                            (customer_id, flight_id, seats, status)
                        VALUES (%s, %s, %s, 'confirmed')
                        RETURNING id
                        """,
                        (payload.customer_id, payload.flight_id, payload.seats),
                    )
                    flight_res_id = cur.fetchone()["id"]

                    # ── SAVEPOINT após inserir o voo ─────────────────
                    cur.execute("SAVEPOINT sp_voo")

                    # ── 2) Reserva de hotel ──────────────────────────
                    try:
                        cur.execute(
                            "SELECT id, price_per_night FROM rooms WHERE id = %s FOR UPDATE",
                            (payload.room_id,),
                        )
                        quarto = cur.fetchone()
                        if quarto is None:
                            raise HTTPException(404, "Quarto não encontrado")

                        nights = (payload.check_out - payload.check_in).days
                        total_price = quarto["price_per_night"] * nights

                        cur.execute(
                            """
                            SELECT 1 FROM hotel_reservations
                            WHERE room_id = %s
                              AND status <> 'cancelled'
                              AND check_in  < %s
                              AND check_out > %s
                            LIMIT 1
                            """,
                            (payload.room_id, payload.check_out, payload.check_in),
                        )
                        if cur.fetchone() is not None:
                            raise HTTPException(409, "Quarto indisponível no intervalo solicitado")

                        cur.execute(
                            """
                            INSERT INTO hotel_reservations
                                (customer_id, room_id, check_in, check_out, status, total_price)
                            VALUES (%s, %s, %s, %s, 'confirmed', %s)
                            RETURNING id
                            """,
                            (
                                payload.customer_id,
                                payload.room_id,
                                payload.check_in,
                                payload.check_out,
                                total_price,
                            ),
                        )
                        hotel_res_id = cur.fetchone()["id"]
                        cur.execute("RELEASE SAVEPOINT sp_voo")

                    except Exception as hotel_exc:
                        # Desfaz apenas a tentativa do hotel; o voo ainda está
                        # na transação mas optamos por abortar tudo (pacote).
                        cur.execute("ROLLBACK TO SAVEPOINT sp_voo")
                        conn.rollback()
                        raise hotel_exc

                conn.commit()
                return {
                    "flight_reservation_id": flight_res_id,
                    "hotel_reservation_id":  hotel_res_id,
                }

            except Exception:
                conn.rollback()
                raise

    return run_with_retry(_tx)