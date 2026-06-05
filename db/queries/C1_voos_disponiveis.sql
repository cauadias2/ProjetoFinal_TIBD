-- C1 - Voos disponíveis entre São Paulo e Rio numa janela de datas.
-- Rode duas vezes:
--   (a) SEM os índices (após \i db/01_schema.sql + \i db/02_seed.sql),
--   (b) DEPOIS de \i db/03_indexes.sql.
-- Cole as duas saídas em docs/explain/C1.md.

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, flight_number, origin_iata, destination_iata,
       departure_at, available_seats, price
FROM flights
WHERE origin_iata     IN ('GRU','CGH')
  AND destination_iata IN ('SDU','GIG')
  AND departure_at BETWEEN now() AND now() + INTERVAL '30 days'
  AND available_seats > 0
ORDER BY departure_at
LIMIT 50;
