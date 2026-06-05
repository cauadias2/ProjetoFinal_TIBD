-- BookingHub - Índices
-- Cada índice tem comentário explicando MOTIVAÇÃO e TIPO.


BEGIN;

-- ----------------------------------------------------------------
-- C1: Voos disponíveis entre SP e RJ em janela de datas
--   Índice composto B-tree cobrindo os filtros mais seletivos primeiro.


CREATE INDEX IF NOT EXISTS idx_flights_route_departure
    ON flights (origin_iata, destination_iata, departure_at);

-- Índice parcial: só voos com lugar disponível.
-- Em alta temporada a maioria dos voos enche; manter um índice menor
-- contendo apenas os "ainda vendáveis" reduz fortemente leitura.

CREATE INDEX IF NOT EXISTS idx_flights_available
    ON flights (departure_at)
    WHERE available_seats > 0;



-- ----------------------------------------------------------------
-- C2: Top 20 voos por taxa de ocupação nos últimos 30 dias
--   Filtra por departure_at >= now() - 30 days e ordena por uma expressão (1 - available_seats/total_seats).

CREATE INDEX IF NOT EXISTS idx_flights_departure_at
    ON flights (departure_at);



-- ----------------------------------------------------------------
-- C3: Quartos livres em um hotel num intervalo de datas (anti-join)
--   A consulta faz LEFT JOIN com hotel_reservations e filtra pelas datas.
--   Precisa de acesso rápido por hotel e por (room_id, datas).

CREATE INDEX IF NOT EXISTS idx_rooms_hotel
    ON rooms (hotel_id);

CREATE INDEX IF NOT EXISTS idx_hotel_res_room_dates
    ON hotel_reservations (room_id, check_in, check_out)
    WHERE status <> 'cancelled';




-- ----------------------------------------------------------------
-- C4: Histórico unificado (voos + hotéis) de um cliente (UNION ALL)
--   Cada lado do UNION filtra por customer_id.

CREATE INDEX IF NOT EXISTS idx_flight_res_customer
    ON flight_reservations (customer_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_hotel_res_customer
    ON hotel_reservations (customer_id, created_at DESC);



-- ----------------------------------------------------------------
-- Suporte aos pagamentos polimórficos (lookups por reserva)

CREATE INDEX IF NOT EXISTS idx_payments_flight_res
    ON payments (flight_reservation_id) WHERE flight_reservation_id IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_payments_hotel_res
    ON payments (hotel_reservation_id)  WHERE hotel_reservation_id  IS NOT NULL;

ANALYZE;

COMMIT;
