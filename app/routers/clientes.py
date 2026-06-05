"""GET /clientes/{id}/reservas  -- histórico unificado (consulta C4)."""

from fastapi import APIRouter, HTTPException

from ..db import get_conn, get_cursor

router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.get("/{customer_id}/reservas")
def historico_reservas(customer_id: int):
    """Une as reservas de voo e de hotel do cliente com UNION ALL."""

    sql = """
        SELECT 'flight' AS tipo,
               fr.id      AS reserva_id,
               fr.status,
               fr.created_at,
               f.flight_number AS descricao,
               p.amount        AS valor_pago,
               p.status        AS status_pagamento
        FROM flight_reservations fr
        JOIN flights f ON f.id = fr.flight_id
        LEFT JOIN payments p ON p.flight_reservation_id = fr.id
        WHERE fr.customer_id = %(cid)s

        UNION ALL

        SELECT 'hotel' AS tipo,
               hr.id      AS reserva_id,
               hr.status,
               hr.created_at,
               h.name     AS descricao,
               p.amount   AS valor_pago,
               p.status   AS status_pagamento
        FROM hotel_reservations hr
        JOIN rooms  rm ON rm.id = hr.room_id
        JOIN hotels h  ON h.id  = rm.hotel_id
        LEFT JOIN payments p ON p.hotel_reservation_id = hr.id
        WHERE hr.customer_id = %(cid)s

        ORDER BY created_at DESC
    """
    with get_conn() as conn, get_cursor(conn) as cur:
        
        # confirma que o cliente existe (404 amigável)
        cur.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,))
        if cur.fetchone() is None:
            raise HTTPException(404, "Cliente não encontrado")
        cur.execute(sql, {"cid": customer_id})
        return cur.fetchall()