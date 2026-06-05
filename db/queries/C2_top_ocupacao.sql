-- C2 - Top 20 voos por taxa de ocupação nos últimos 30 dias.

EXPLAIN (ANALYZE, BUFFERS)
SELECT id,
       flight_number,
       origin_iata,
       destination_iata,
       departure_at,
       total_seats,
       available_seats,
       ROUND( (1.0 - available_seats::numeric / total_seats) * 100, 2 ) AS taxa_ocupacao_pct
FROM flights
WHERE departure_at >= now() - INTERVAL '30 days'
  AND departure_at <  now()
ORDER BY taxa_ocupacao_pct DESC
LIMIT 20;
