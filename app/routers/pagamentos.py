"""POST /pagamentos -- demonstra uso de SAVEPOINT."""

from fastapi import APIRouter, HTTPException

from ..db import get_conn, get_cursor
from ..retry import run_with_retry
from ..schemas import PaymentIn

router = APIRouter(prefix="/pagamentos", tags=["pagamentos"])


@router.post("", status_code=201)
def criar_pagamento(payload: PaymentIn):
    # XOR -- exatamente um dos dois deve estar presente
    presentes = sum(
        1 for x in (payload.flight_reservation_id, payload.hotel_reservation_id)
        if x is not None
    )
    if presentes != 1:
        raise HTTPException(
            400,
            "Informe exatamente UM entre flight_reservation_id e hotel_reservation_id",
        )

    def _tx():
        with get_conn() as conn:
            try:
                with get_cursor(conn) as cur:

                    # valida a reserva-alvo
                    if payload.flight_reservation_id is not None:
                        cur.execute(
                            "SELECT id, status FROM flight_reservations "
                            "WHERE id = %s FOR UPDATE",
                            (payload.flight_reservation_id,),
                        )
                    else:
                        cur.execute(
                            "SELECT id, status FROM hotel_reservations "
                            "WHERE id = %s FOR UPDATE",
                            (payload.hotel_reservation_id,),
                        )
                    r = cur.fetchone()
                    if r is None:
                        raise HTTPException(404, "Reserva não encontrada")
                    if r["status"] == "cancelled":
                        raise HTTPException(409, "Reserva cancelada -- não pagável")

                    # savepoint para a inserção do pagamento 
                    cur.execute("SAVEPOINT sp_pagamento")
                    try:
                        cur.execute(
                            """
                            INSERT INTO payments
                                (amount, method, status,
                                 flight_reservation_id, hotel_reservation_id)
                            VALUES (%s, %s, %s, %s, %s)
                            RETURNING id
                            """,
                            (
                                payload.amount,
                                payload.method,
                                payload.status,
                                payload.flight_reservation_id,
                                payload.hotel_reservation_id,
                            ),
                        )
                        new_id = cur.fetchone()["id"]
                        cur.execute("RELEASE SAVEPOINT sp_pagamento")
                    except Exception:
                        cur.execute("ROLLBACK TO SAVEPOINT sp_pagamento")
                        raise

                conn.commit()
                return {"id": new_id}
            except Exception:
                conn.rollback()
                raise

    return run_with_retry(_tx)