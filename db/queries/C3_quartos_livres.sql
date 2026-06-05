-- C3 - Quartos livres em um hotel num intervalo de datas (anti-join).
-- Troque :hotel_id, :check_in e :check_out pelos valores reais ao rodar.

EXPLAIN (ANALYZE, BUFFERS)
SELECT r.id, r.room_number, r.type, r.capacity, r.price_per_night
FROM rooms r
WHERE r.hotel_id = 1
  AND NOT EXISTS (
        SELECT 1
        FROM hotel_reservations hr
        WHERE hr.room_id = r.id
          AND hr.status <> 'cancelled'
          AND hr.check_in  < DATE '2026-07-10'
          AND hr.check_out > DATE '2026-07-05'
  )
ORDER BY r.room_number;
