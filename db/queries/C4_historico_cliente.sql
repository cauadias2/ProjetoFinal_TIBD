-- C4 - Histórico unificado (voos + hotéis) de um cliente, com UNION ALL.
-- Inclui LEFT JOIN com payments conforme exigido pelo enunciado.

EXPLAIN (ANALYZE, BUFFERS)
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
WHERE fr.customer_id = 1234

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
WHERE hr.customer_id = 1234

ORDER BY created_at DESC;
