BEGIN;

DROP TABLE IF EXISTS payments              CASCADE;
DROP TABLE IF EXISTS hotel_reservations    CASCADE;
DROP TABLE IF EXISTS flight_reservations   CASCADE;
DROP TABLE IF EXISTS rooms                 CASCADE;
DROP TABLE IF EXISTS flights               CASCADE;
DROP TABLE IF EXISTS hotels                CASCADE;
DROP TABLE IF EXISTS airports              CASCADE;
DROP TABLE IF EXISTS customers             CASCADE;

-- ---------------------------------------------------------------
-- Tabelas-base


CREATE TABLE airports (
    iata        CHAR(3)      PRIMARY KEY,           -- ex.: GRU, CGH, SDU
    name        VARCHAR(120) NOT NULL,
    city        VARCHAR(80)  NOT NULL,
    country     VARCHAR(60)  NOT NULL
);

CREATE TABLE hotels (
    id          BIGSERIAL    PRIMARY KEY,
    name        VARCHAR(120) NOT NULL,
    city        VARCHAR(80)  NOT NULL,
    country     VARCHAR(60)  NOT NULL,
    stars       SMALLINT     NOT NULL CHECK (stars BETWEEN 1 AND 5),
    address     VARCHAR(200) NOT NULL
);

CREATE TABLE rooms (
    id              BIGSERIAL    PRIMARY KEY,
    hotel_id        BIGINT       NOT NULL REFERENCES hotels(id) ON DELETE CASCADE,
    room_number     VARCHAR(10)  NOT NULL,
    type            VARCHAR(10)  NOT NULL CHECK (type IN ('single','double','suite')),
    capacity        SMALLINT     NOT NULL CHECK (capacity BETWEEN 1 AND 6),
    price_per_night NUMERIC(10,2) NOT NULL CHECK (price_per_night >= 0),
    UNIQUE (hotel_id, room_number)
);

CREATE TABLE flights (
    id               BIGSERIAL    PRIMARY KEY,
    flight_number    VARCHAR(10)  NOT NULL,
    origin_iata      CHAR(3)      NOT NULL REFERENCES airports(iata),
    destination_iata CHAR(3)      NOT NULL REFERENCES airports(iata),
    departure_at     TIMESTAMPTZ  NOT NULL,
    arrival_at       TIMESTAMPTZ  NOT NULL,
    total_seats      INT          NOT NULL CHECK (total_seats > 0),
    available_seats  INT          NOT NULL,
    price            NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    CHECK (arrival_at > departure_at),
    CHECK (origin_iata <> destination_iata),
    CHECK (available_seats >= 0 AND available_seats <= total_seats)
);

CREATE TABLE customers (
    id          BIGSERIAL    PRIMARY KEY,
    cpf         VARCHAR(11),
    name        VARCHAR(120) NOT NULL,
    email       VARCHAR(160) NOT NULL UNIQUE,
    phone       VARCHAR(30),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------
-- Reservas


CREATE TABLE flight_reservations (
    id            BIGSERIAL    PRIMARY KEY,
    customer_id   BIGINT       NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    flight_id     BIGINT       NOT NULL REFERENCES flights(id),
    seats         SMALLINT     NOT NULL CHECK (seats BETWEEN 1 AND 9),
    status        VARCHAR(10)  NOT NULL CHECK (status IN ('pending','confirmed','cancelled')),
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE hotel_reservations (
    id            BIGSERIAL    PRIMARY KEY,
    customer_id   BIGINT        NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    room_id       BIGINT        NOT NULL REFERENCES rooms(id),
    check_in      DATE          NOT NULL,
    check_out     DATE          NOT NULL,
    status        VARCHAR(10)   NOT NULL CHECK (status IN ('pending','confirmed','cancelled')),
    created_at    TIMESTAMPTZ   NOT NULL DEFAULT now(),
    CHECK (check_out > check_in),
    total_price   NUMERIC(10,2) NOT NULL
);

-- ---------------------------------------------------------------
-- Pagamentos polimórficos:
--   um pagamento aponta para flight_reservation OU hotel_reservation, nunca os dois ao mesmo tempo (XOR via CHECK).


CREATE TABLE payments (
    id                       BIGSERIAL     PRIMARY KEY,
    amount                   NUMERIC(10,2) NOT NULL CHECK (amount >= 0),
    method                   VARCHAR(20)   NOT NULL CHECK (method IN ('credit_card','debit_card','pix','boleto')),
    status                   VARCHAR(20)   NOT NULL DEFAULT 'paid'
                                           CHECK (status IN ('pending','paid','refunded')),
    paid_at                  TIMESTAMPTZ   NOT NULL DEFAULT now(),
    flight_reservation_id    BIGINT REFERENCES flight_reservations(id) ON DELETE CASCADE,
    hotel_reservation_id     BIGINT REFERENCES hotel_reservations(id)  ON DELETE CASCADE,
    CHECK (
        (flight_reservation_id IS NOT NULL)::int
      + (hotel_reservation_id  IS NOT NULL)::int = 1
    )
);

COMMIT;
