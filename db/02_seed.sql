-- BookingHub
-- Volumes: 10.000 voos, 5.000 clientes, 30.000 reservas de voo,
--          20.000 reservas de hotel, ~40.000 pagamentos.

BEGIN;

-- ─────────────────────────────────────────────────────────────────────────────
-- AEROPORTOS (31 reais: 25 brasileiros + 6 internacionais)


INSERT INTO airports (iata, name, city, country) VALUES
('GRU','Aeroporto Internacional de Guarulhos',          'São Paulo',        'Brasil'),
('CGH','Aeroporto de Congonhas',                        'São Paulo',        'Brasil'),
('VCP','Aeroporto Internacional de Viracopos',          'São Paulo',        'Brasil'),
('SDU','Aeroporto Santos Dumont',                       'Rio de Janeiro',   'Brasil'),
('GIG','Aeroporto Internacional do Galeão',             'Rio de Janeiro',   'Brasil'),
('BSB','Aeroporto Internacional de Brasília',           'Brasília',         'Brasil'),
('CNF','Aeroporto Internacional de Confins',            'Belo Horizonte',   'Brasil'),
('PLU','Aeroporto Carlos Drummond de Andrade',          'Belo Horizonte',   'Brasil'),
('SSA','Aeroporto Internacional de Salvador',           'Salvador',         'Brasil'),
('REC','Aeroporto Internacional de Recife',             'Recife',           'Brasil'),
('FOR','Aeroporto Internacional de Fortaleza',          'Fortaleza',        'Brasil'),
('POA','Aeroporto Internacional Salgado Filho',         'Porto Alegre',     'Brasil'),
('CWB','Aeroporto Internacional Afonso Pena',           'Curitiba',         'Brasil'),
('MAO','Aeroporto Internacional Eduardo Gomes',         'Manaus',           'Brasil'),
('BEL','Aeroporto Internacional de Val-de-Cans',        'Belém',            'Brasil'),
('FLN','Aeroporto Internacional Hercílio Luz',          'Florianópolis',    'Brasil'),
('NAT','Aeroporto Gov. Aluízio Alves',                  'Natal',            'Brasil'),
('MCZ','Aeroporto Zumbi dos Palmares',                  'Maceió',           'Brasil'),
('JPA','Aeroporto Internacional Castro Pinto',          'João Pessoa',      'Brasil'),
('AJU','Aeroporto Internacional Santa Maria',           'Aracaju',          'Brasil'),
('GYN','Aeroporto Santa Genoveva',                      'Goiânia',          'Brasil'),
('CGB','Aeroporto Internacional Marechal Rondon',       'Cuiabá',           'Brasil'),
('IGU','Aeroporto Internacional de Foz do Iguaçu',      'Foz do Iguaçu',    'Brasil'),
('PMW','Aeroporto de Palmas',                           'Palmas',           'Brasil'),
('THE','Aeroporto Internacional de Teresina',           'Teresina',         'Brasil'),
('MIA','Miami International Airport',                   'Miami',            'EUA'),
('JFK','John F. Kennedy International Airport',         'Nova York',        'EUA'),
('LHR','Heathrow Airport',                              'Londres',          'Reino Unido'),
('CDG','Paris Charles de Gaulle Airport',               'Paris',            'França'),
('EZE','Aeropuerto Internacional Ezeiza',               'Buenos Aires',     'Argentina'),
('SCL','Aeropuerto Arturo Merino Benítez',              'Santiago',         'Chile');

-- ─────────────────────────────────────────────────────────────────────────────
-- HOTÉIS (100)


INSERT INTO hotels (name, city, country, stars, address)
SELECT name, city, 'Brasil', stars, address FROM (VALUES
-- São Paulo (20)
('Grand Hyatt São Paulo',            'São Paulo', 5, 'Av. das Nações Unidas, 13301'),
('Unique Hotel São Paulo',           'São Paulo', 5, 'Av. Brigadeiro Luís Antônio, 4700'),
('Pullman Ibirapuera',               'São Paulo', 5, 'Av. Ibirapuera, 2534'),
('Maksoud Plaza',                    'São Paulo', 4, 'Al. Campinas, 150'),
('Mercure São Paulo Paulista',        'São Paulo', 4, 'Av. Paulista, 2355'),
('Ibis Budget Centro',               'São Paulo', 2, 'Rua da Consolação, 2303'),
('Hotel Emiliano SP',                'São Paulo', 5, 'Rua Oscar Freire, 384'),
('Renaissance São Paulo',            'São Paulo', 5, 'Al. Santos, 2233'),
('Novotel São Paulo Center Norte',   'São Paulo', 4, 'Av. Zaki Narchi, 500'),
('Comfort Inn Ibirapuera',           'São Paulo', 3, 'Rua Domingos de Morais, 2187'),
('Intercity Higienópolis',           'São Paulo', 3, 'Rua Maranhão, 371'),
('Quality Inn Faria Lima',           'São Paulo', 3, 'Av. Brigadeiro Faria Lima, 1234'),
('Ibis São Paulo Congonhas',         'São Paulo', 2, 'Av. Washington Luís, 3476'),
('Hotel Dan Inn SP',                 'São Paulo', 3, 'Rua Vergueiro, 1421'),
('Best Western Premier',             'São Paulo', 4, 'Al. Lorena, 1748'),
('Transamerica Prime Higienópolis',  'São Paulo', 4, 'Al. Barão de Limeira, 540'),
('Four Points Sheraton Paulista',    'São Paulo', 4, 'Rua Pamplona, 1154'),
('Blue Tree Premium Morumbi',        'São Paulo', 4, 'Av. Roque Petroni Jr., 1000'),
('Hotel Formule 1 Centro',           'São Paulo', 1, 'Rua Vergueiro, 1571'),
('Slaviero Conceptual SP',           'São Paulo', 4, 'Rua da Consolação, 2096'),
-- Rio de Janeiro (20)
('Copacabana Palace',                'Rio de Janeiro', 5, 'Av. Atlântica, 1702'),
('Windsor Othon Palace',             'Rio de Janeiro', 5, 'Av. Atlântica, 3264'),
('Belmond Copacabana',               'Rio de Janeiro', 5, 'Av. Atlântica, 4240'),
('Grand Hyatt Rio de Janeiro',       'Rio de Janeiro', 5, 'Av. Lúcio Costa, 9600'),
('Marriott Rio de Janeiro',          'Rio de Janeiro', 5, 'Av. Atlântica, 2600'),
('JW Marriott Rio de Janeiro',       'Rio de Janeiro', 5, 'Av. Atlântica, 2600'),
('Sheraton Grand Rio',               'Rio de Janeiro', 5, 'Av. Niemeyer, 121'),
('Novotel Rio de Janeiro Leme',      'Rio de Janeiro', 4, 'Av. Atlântica, 1020'),
('Sofitel Rio de Janeiro',           'Rio de Janeiro', 5, 'Av. Atlântica, 4240'),
('Prodigy Santos Dumont',            'Rio de Janeiro', 4, 'Av. Marechal Câmara, 280'),
('Ibis Botafogo',                    'Rio de Janeiro', 2, 'Rua Voluntários da Pátria, 80'),
('Ibis Centro',                      'Rio de Janeiro', 2, 'Av. Mem de Sá, 85'),
('Windsor Barra',                    'Rio de Janeiro', 4, 'Av. Sernambetiba, 2630'),
('Royalty Barra Hotel',              'Rio de Janeiro', 4, 'Av. Lúcio Costa, 1800'),
('Hotel Arpoador',                   'Rio de Janeiro', 3, 'Rua Francisco Otaviano, 177'),
('Rio Othon Palace',                 'Rio de Janeiro', 4, 'Av. Atlântica, 3264'),
('Hotel Golden Tulip Ipanema',       'Rio de Janeiro', 4, 'Rua Farme de Amoedo, 62'),
('Hotel Vermont',                    'Rio de Janeiro', 3, 'Rua Visconde de Pirajá, 254'),
('Mercure Rio de Janeiro Botafogo',  'Rio de Janeiro', 4, 'Rua Marquês de Abrantes, 2'),
('Ibis Flamengo',                    'Rio de Janeiro', 2, 'Rua da Passagem, 170'),
-- Outras cidades (60)
('Gran Mercure Belo Horizonte',      'Belo Horizonte', 5, 'Av. Olegário Maciel, 1000'),
('Ouro Minas Palace Hotel',          'Belo Horizonte', 5, 'Av. Cristiano Machado, 4001'),
('Mercure BH Lourdes',               'Belo Horizonte', 4, 'Av. Álvares Cabral, 1450'),
('Ibis Savassi',                     'Belo Horizonte', 2, 'Rua Paraíba, 1465'),
('Quality Afonso Pena',              'Belo Horizonte', 3, 'Rua Espírito Santo, 901'),
('Royal Tulip Brasília',             'Brasília',       5, 'SCES Trecho 2, Bloco B'),
('Nacional Brasília',                'Brasília',       4, 'SHS Quadra 1, Bloco A'),
('Hotel Diplomat',                   'Brasília',       4, 'SHN Quadra 2, Bloco A'),
('Nobile Suítes Executive',          'Brasília',       3, 'SHN Quadra 2, Bloco D'),
('Ibis Brasília Centro',             'Brasília',       2, 'SCS Quadra 7, Bloco A'),
('Pestana Convento do Carmo',        'Salvador',       5, 'Rua do Carmo, 1'),
('Iberostar Bahia',                  'Salvador',       5, 'Av. Oceânica, 2275'),
('Zank by Toque',                    'Salvador',       5, 'Av. Oceânica, 409'),
('Porto Bay Rio Internacional',      'Salvador',       4, 'Rua Fonte do Boi, 216'),
('Ibis Salvador',                    'Salvador',       2, 'Av. Sete de Setembro, 3577'),
('Grand Aram Maris',                 'Recife',         5, 'Rua de Setúbal, 1108'),
('Atlante Plaza Hotel',              'Recife',         4, 'Av. Boa Viagem, 5426'),
('Radisson Recife',                  'Recife',         4, 'Rua Mathias de Albuquerque, 80'),
('Intercity Premium Boa Viagem',     'Recife',         3, 'Av. Boa Viagem, 3000'),
('Ibis Recife Boa Viagem',           'Recife',         2, 'Av. Conselheiro Aguiar, 771'),
('Gran Marquise Fortaleza',          'Fortaleza',      5, 'Av. Beira Mar, 3980'),
('Marina Park Hotel',                'Fortaleza',      4, 'Av. Presidente Castelo Branco, 400'),
('Seara Praia Hotel',                'Fortaleza',      4, 'Av. Beira Mar, 3080'),
('Luzeiros Hotel',                   'Fortaleza',      4, 'Av. Beira Mar, 2600'),
('Ibis Fortaleza Centro',            'Fortaleza',      2, 'Rua Desembargador Lauro Nogueira, 1255'),
('Marriott Porto Alegre',            'Porto Alegre',   5, 'Av. Unidade Gaúcha, 125'),
('Sheraton Porto Alegre',            'Porto Alegre',   4, 'Rua Olavo Barreto Viana, 18'),
('Blue Tree Premium Porto Alegre',   'Porto Alegre',   4, 'Av. Borges de Medeiros, 3100'),
('Ibis POA Assis Brasil',            'Porto Alegre',   2, 'Av. Assis Brasil, 2327'),
('Hotel Estelar Porto Alegre',       'Porto Alegre',   4, 'Rua Jerônimo Coelho, 354'),
('Slaviero Curitiba',                'Curitiba',       4, 'Rua XV de Novembro, 770'),
('Radisson Curitiba',                'Curitiba',       4, 'Av. Cândido de Abreu, 127'),
('Golden Tulip Curitiba',            'Curitiba',       4, 'Al. Dr. Carlos de Carvalho, 131'),
('Ibis Curitiba Batel',              'Curitiba',       2, 'Rua Desembargador Motta, 4350'),
('Mabu Thermas & Resort',            'Foz do Iguaçu',  5, 'Rua Mário de Andrade, 1112'),
('Hotel das Cataratas',              'Foz do Iguaçu',  5, 'Rodovia das Cataratas, km 2,5'),
('Bourbon Cataratas',                'Foz do Iguaçu',  5, 'Av. das Cataratas, 2345'),
('Ibis Foz do Iguaçu',               'Foz do Iguaçu',  2, 'Av. JK, 215'),
('Tropical Hotel Manaus',            'Manaus',          5, 'Av. Coronel Teixeira, 1320'),
('Holiday Inn Manaus',               'Manaus',          4, 'Av. Constantino Nery, 3420'),
('Ibis Manaus',                      'Manaus',          2, 'Av. Djalma Batista, 1661'),
('Radisson Hotel Belém',             'Belém',           4, 'Av. Visconde de Souza Franco, 776'),
('Ibis Belém',                       'Belém',           2, 'Av. Presidente Vargas, 882'),
('Blue Tree Florianópolis',          'Florianópolis',   4, 'Rod. Admar Gonzaga, 600'),
('Costão do Santinho Resort',        'Florianópolis',   5, 'Rod. Vereador Onildo Lemos, 2505'),
('Ibis Florianópolis',               'Florianópolis',   2, 'Rod. Gov. Ivo Silveira, 2355'),
('Rifoles Praia Hotel',              'Natal',           4, 'Av. Engenheiro Roberto Freire, 9055'),
('Manary Praia Hotel',               'Natal',           4, 'Rua Francisco Gurgel, 9067'),
('Ibis Natal',                       'Natal',           2, 'Av. Senador Salgado Filho, 2166'),
('Hotel Ritz Lagoa da Anta',         'Maceió',          5, 'Rua Lagoa da Anta, 220'),
('Ibis Maceió',                      'Maceió',          2, 'Av. Juca Sampaio, 230'),
('Bittar Slim Goiânia',              'Goiânia',         3, 'Rua 09, 1121'),
('Mercure Cuiabá',                   'Cuiabá',          4, 'Av. Filinto Müller, 218'),
('Comfort Suítes João Pessoa',       'João Pessoa',     3, 'Av. Olinda, 114'),
('Bristol Aracaju',                  'Aracaju',         3, 'Rua Laranjeiras, 1148'),
('Ibis Teresina',                    'Teresina',        2, 'Av. Raul Lopes, 780'),
('Quality Palmas',                   'Palmas',          3, 'Av. NS-1, Qd. AFO-SE 10')
) AS t(name, city, stars, address);

-- ─────────────────────────────────────────────────────────────────────────────
-- QUARTOS (20 por hotel = 2.000)


INSERT INTO rooms (hotel_id, room_number, type, capacity, price_per_night)
SELECT
    h.id,
    LPAD(r::text, 3, '0'),
    CASE (r % 3) WHEN 0 THEN 'single' WHEN 1 THEN 'double' ELSE 'suite' END,
    CASE (r % 3) WHEN 0 THEN 1 WHEN 1 THEN 2 ELSE 4 END,
    -- Preço varia por tipo e por categoria do hotel (id do hotel como proxy)
    CASE (r % 3)
        WHEN 0 THEN 120 + (h.id % 180)           -- single: R$ 120–300
        WHEN 1 THEN 180 + (h.id % 320)           -- double: R$ 180–500
        ELSE        350 + (h.id % 650)            -- suite:  R$ 350–1000
    END
FROM hotels h
CROSS JOIN generate_series(1, 20) r;

-- ─────────────────────────────────────────────────────────────────────────────
-- CLIENTES (5.000 — nomes realistas + CPF + telefone)


WITH nomes AS (
    SELECT unnest(ARRAY[
        'Ana','Bruno','Carlos','Daniela','Eduardo','Fernanda','Gabriel','Helena',
        'Igor','Juliana','Kevin','Larissa','Marcos','Natalia','Otavio','Patricia',
        'Rafael','Sabrina','Thiago','Vanessa','Alexandre','Beatriz','Caio','Diana',
        'Enzo','Flavia','Gustavo','Isadora','Jorge','Kauã','Leonardo','Mariana',
        'Nicolas','Olivia','Pedro','Renata','Sergio','Tatiane','Ubiratan','Viviane',
        'William','Yasmin','Zelia','Anderson','Bianca','Cintia','Davi','Elaine'
    ]) AS nome,
    generate_series(1, 48) AS pos
),
sobrenomes AS (
    SELECT unnest(ARRAY[
        'Silva','Santos','Oliveira','Souza','Rodrigues','Ferreira','Alves','Pereira',
        'Lima','Gomes','Costa','Ribeiro','Martins','Carvalho','Almeida','Lopes',
        'Sousa','Fernandes','Vieira','Barbosa','Rocha','Dias','Nascimento','Andrade',
        'Moreira','Nunes','Marques','Machado','Mendes','Freitas','Cardoso','Ramos',
        'Moraes','Araujo','Castro','Cavalcanti','Monteiro','Teixeira','Correia','Pinto'
    ]) AS sobrenome,
    generate_series(1, 40) AS pos
)
INSERT INTO customers (name, email, cpf, phone, created_at)
SELECT
    n.nome || ' ' || s.sobrenome,
    lower(n.nome) || '.' || lower(s.sobrenome) || g || '@email.com',
    -- CPF gerado como sequência de 11 dígitos (didático, não validado)
    LPAD((g * 97 % 100000000)::text, 8, '0') || LPAD((g % 999)::text, 3, '0'),
    '+55 ' || LPAD(((11 + g % 78))::text, 2, '0') || ' 9' || LPAD((g * 13 % 99999999)::text, 8, '0'),
    now() - ((g % 730) || ' days')::interval    -- clientes com até 2 anos de cadastro
FROM generate_series(1, 5000) g
JOIN nomes     n ON n.pos = 1 + (g % 48)
JOIN sobrenomes s ON s.pos = 1 + ((g * 3) % 40);

-- ─────────────────────────────────────────────────────────────────────────────
-- VOOS (10.000)


WITH rotas AS (
    SELECT unnest(ARRAY['GRU','CGH','VCP','SDU','GIG','BSB','CNF','SSA','REC',
                        'FOR','POA','CWB','MAO','BEL','FLN','NAT','MCZ','GYN',
                        'CGB','IGU','MIA','JFK','LHR','CDG','EZE','SCL']) AS iata,
           generate_series(1, 26) AS idx
),

-- Bloco 1: 2.000 voos SP→RJ e RJ→SP, saindo nos próximos 30 dias (C1)
sp_rj AS (
    SELECT
        g,
        CASE WHEN g % 4 = 0 THEN 'GRU'
             WHEN g % 4 = 1 THEN 'CGH'
             WHEN g % 4 = 2 THEN 'SDU'
             ELSE 'GIG' END AS orig,
        CASE WHEN g % 4 = 0 THEN 'SDU'
             WHEN g % 4 = 1 THEN 'GIG'
             WHEN g % 4 = 2 THEN 'GRU'
             ELSE 'CGH' END AS dest,
        now() + ((1 + g % 30) || ' days')::interval
              + ((g % 18)     || ' hours')::interval  AS dep,
        1 + (g % 2)   AS dur_h,
        180           AS tot,
        1 + (g % 60)  AS avail,   -- 1..60 assentos disponíveis (> 0 para C1)
        290 + (g % 500) AS preco
    FROM generate_series(1, 2000) g
),

-- Bloco 2: 2.000 voos rotas nacionais, saídas nos últimos 30 dias (C2)
passados AS (
    SELECT
        g + 2000 AS g,
        (SELECT iata FROM rotas WHERE idx = 1 + ((g * 3) % 26))  AS orig,
        (SELECT iata FROM rotas WHERE idx = 1 + ((g * 7 + 5) % 26)) AS dest,
        now() - ((1 + (g % 29)) || ' days')::interval
              - ((g % 20)       || ' hours')::interval AS dep,
        1 + (g % 4)   AS dur_h,
        150 + (g % 50) AS tot,
        -- alta ocupação nos voos passados (mais realista para C2)
        GREATEST(0, (g % 30))   AS avail,
        350 + (g % 800) AS preco
    FROM generate_series(1, 2000) g
),

-- Bloco 3: 6.000 voos rotas variadas, próximos 90 dias
futuros AS (
    SELECT
        g + 4000 AS g,
        (SELECT iata FROM rotas WHERE idx = 1 + ((g * 5) % 26))  AS orig,
        (SELECT iata FROM rotas WHERE idx = 1 + ((g * 11 + 3) % 26)) AS dest,
        now() + ((1 + g % 90) || ' days')::interval
              + ((g % 22)     || ' hours')::interval AS dep,
        1 + (g % 12)  AS dur_h,
        100 + (g % 100) AS tot,
        (g % 80)      AS avail,
        250 + (g % 1200) AS preco
    FROM generate_series(1, 6000) g
),

todos AS (
    SELECT * FROM sp_rj
    UNION ALL SELECT * FROM passados
    UNION ALL SELECT * FROM futuros
)
INSERT INTO flights
    (flight_number, origin_iata, destination_iata,
     departure_at, arrival_at, total_seats, available_seats, price)
SELECT
    CASE (g % 4)
        WHEN 0 THEN 'G3'
        WHEN 1 THEN 'LA'
        WHEN 2 THEN 'AD'
        ELSE        'O6'
    END || LPAD(g::text, 4, '0'),
    orig,
    -- garante destino ≠ origem
    CASE WHEN dest = orig
         THEN (SELECT iata FROM rotas
               WHERE idx = 1 + ((g * 13 + 7) % 26)
                 AND iata <> orig
               LIMIT 1)
         ELSE dest
    END,
    dep,
    dep + (dur_h || ' hours')::interval,
    tot,
    LEAST(avail, tot),   -- available_seats <= total_seats
    preco
FROM todos;

-- ─────────────────────────────────────────────────────────────────────────────
-- RESERVAS DE VOO (30.000)


INSERT INTO flight_reservations (customer_id, flight_id, seats, status, created_at)
SELECT
    1 + ((g * 13) % (SELECT count(*)::int FROM customers)),
    1 + ((g * 17) % (SELECT count(*)::int FROM flights)),
    1 + (g % 3),
    CASE (g % 10)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'cancelled'
        ELSE        'confirmed'
    END,
    now() - ((g % 90) || ' days')::interval
FROM generate_series(1, 30000) g;

-- Garante que o cliente 1234 (usado em C4) tem reservas de voo
INSERT INTO flight_reservations (customer_id, flight_id, seats, status, created_at)
SELECT 1234, 1 + (g % 10), 1, 'confirmed', now() - (g || ' days')::interval
FROM generate_series(1, 5) g;

-- ─────────────────────────────────────────────────────────────────────────────
-- RESERVAS DE HOTEL (20.000)


INSERT INTO hotel_reservations
    (customer_id, room_id, check_in, check_out, status, total_price, created_at)
SELECT
    1 + ((g * 11) % (SELECT count(*)::int FROM customers)),
    1 + ((g * 23) % (SELECT count(*)::int FROM rooms)),
    check_in,
    check_in + ((1 + g % 7) || ' days')::interval,
    reserva_status,
    -- total_price = diárias × preço do quarto (referência de diária ≈ 200+variação)
    (1 + g % 7) * (180 + (g % 520)),
    now() - ((g % 90) || ' days')::interval
FROM (
    SELECT
        g,
        (CURRENT_DATE + ((g % 200) || ' days')::interval - '30 days'::interval)::date AS check_in,
        CASE (g % 10)
            WHEN 0 THEN 'pending'
            WHEN 1 THEN 'cancelled'
            ELSE        'confirmed'
        END AS reserva_status
    FROM generate_series(1, 20000) g
) sub;

-- Garante que o cliente 1234 tem reservas de hotel (C4)
INSERT INTO hotel_reservations
    (customer_id, room_id, check_in, check_out, status, total_price, created_at)
SELECT
    1234,
    1 + (g % 20),
    CURRENT_DATE + (g * 15 || ' days')::interval,
    CURRENT_DATE + (g * 15 + 3 || ' days')::interval,
    'confirmed',
    3 * 250,
    now() - (g || ' days')::interval
FROM generate_series(1, 3) g;

-- ─────────────────────────────────────────────────────────────────────────────
-- PAGAMENTOS (~40.000 — somente reservas confirmadas)


INSERT INTO payments (amount, method, status, flight_reservation_id, paid_at)
SELECT
    fr.seats * (280 + (fr.id % 700)),
    CASE (fr.id % 4)
        WHEN 0 THEN 'credit_card'
        WHEN 1 THEN 'debit_card'
        WHEN 2 THEN 'pix'
        ELSE        'boleto'
    END,
    'paid',
    fr.id,
    fr.created_at + ((fr.id % 3) || ' hours')::interval
FROM flight_reservations fr
WHERE fr.status = 'confirmed';

INSERT INTO payments (amount, method, status, hotel_reservation_id, paid_at)
SELECT
    hr.total_price,
    CASE (hr.id % 4)
        WHEN 0 THEN 'credit_card'
        WHEN 1 THEN 'debit_card'
        WHEN 2 THEN 'pix'
        ELSE        'boleto'
    END,
    'paid',
    hr.id,
    hr.created_at + ((hr.id % 6) || ' hours')::interval
FROM hotel_reservations hr
WHERE hr.status = 'confirmed';

-- ─────────────────────────────────────────────────────────────────────────────
-- Atualiza estatísticas (importante antes do EXPLAIN ANALYZE)


ANALYZE;

COMMIT;
