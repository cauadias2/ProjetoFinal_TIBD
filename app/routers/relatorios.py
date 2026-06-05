"""GET /relatorios/ocupacao  -- Top 20 voos por ocupação (consulta C2)."""

from fastapi import APIRouter, Query

from ..db import get_conn, get_cursor

router = APIRouter(prefix="/relatorios", tags=["relatorios"])


@router.get("/ocupacao")
def relatorio_ocupacao(
    dias:  int = Query(30, ge=1, le=365),
    limit: int = Query(20, ge=1, le=100),
):
    """Top N voos por taxa de ocupação nos últimos `dias` dias."""

    sql = """
        SELECT id,
               flight_number,
               origin_iata,
               destination_iata,
               departure_at,
               total_seats,
               available_seats,
               ROUND((1.0 - available_seats::numeric / total_seats) * 100, 2)
                   AS taxa_ocupacao_pct
        FROM flights
        WHERE departure_at >= now() - (%(dias)s || ' days')::interval
          AND departure_at <  now()
        ORDER BY taxa_ocupacao_pct DESC
        LIMIT %(limit)s
    """
    with get_conn() as conn, get_cursor(conn) as cur:
        cur.execute(sql, {"dias": dias, "limit": limit})
        return cur.fetchall()
