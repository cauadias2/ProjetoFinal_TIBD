"""GET /hoteis/disponiveis"""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Query

from ..db import get_conn, get_cursor

router = APIRouter(prefix="/hoteis", tags=["hoteis"])


@router.get("/disponiveis")
def listar_hoteis_disponiveis(
    cidade:    Optional[str] = None,
    check_in:  date          = Query(...),
    check_out: date          = Query(...),
    limit:     int           = Query(50, ge=1, le=200),
):
    """Lista quartos livres no intervalo solicitado (consulta C3).

    Implementação com anti-join (NOT EXISTS) -- evita carregar reservas
    cujas datas se sobrepõem ao intervalo informado.
    """
    sql = """
        SELECT
            r.id            AS room_id,
            r.room_number,
            r.type,
            r.capacity,
            r.price_per_night,
            h.id            AS hotel_id,
            h.name          AS hotel_name,
            h.city,
            h.stars
        FROM rooms r
        JOIN hotels h ON h.id = r.hotel_id
        WHERE (%(cidade)s IS NULL OR h.city = %(cidade)s)
          AND NOT EXISTS (
                SELECT 1
                FROM hotel_reservations hr
                WHERE hr.room_id = r.id
                  AND hr.status <> 'cancelled'
                  AND hr.check_in  < %(check_out)s
                  AND hr.check_out > %(check_in)s
          )
        ORDER BY h.stars DESC, r.price_per_night
        LIMIT %(limit)s
    """
    params = {
        "cidade":    cidade,
        "check_in":  check_in,
        "check_out": check_out,
        "limit":     limit,
    }
    with get_conn() as conn, get_cursor(conn) as cur:
        cur.execute(sql, params)
        return cur.fetchall()
