"""GET /voos/disponiveis"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query

from ..db import get_conn, get_cursor

router = APIRouter(prefix="/voos", tags=["voos"])


@router.get("/disponiveis")
def listar_voos_disponiveis(
    origem:      Optional[str]      = Query(None, min_length=3, max_length=3),
    destino:     Optional[str]      = Query(None, min_length=3, max_length=3),
    data_inicio: Optional[datetime] = None,
    data_fim:    Optional[datetime] = None,
    limit:       int                = Query(50, ge=1, le=200),
):
    """Voos com `available_seats > 0`, filtrados por rota e janela.

    Consulta C1 do trabalho.
    """
    sql = """
        SELECT id, flight_number, origin_iata, destination_iata,
               departure_at, arrival_at,
               total_seats, available_seats, price
        FROM flights
        WHERE available_seats > 0
          AND (%(origem)s  IS NULL OR origin_iata      = %(origem)s)
          AND (%(destino)s IS NULL OR destination_iata = %(destino)s)
          AND (%(data_inicio)s IS NULL OR departure_at >= %(data_inicio)s)
          AND (%(data_fim)s    IS NULL OR departure_at <= %(data_fim)s)
        ORDER BY departure_at
        LIMIT %(limit)s
    """
    params = {
        "origem":      origem.upper() if origem else None,
        "destino":     destino.upper() if destino else None,
        "data_inicio": data_inicio,
        "data_fim":    data_fim,
        "limit":       limit,
    }
    with get_conn() as conn, get_cursor(conn) as cur:
        cur.execute(sql, params)
        return cur.fetchall()
