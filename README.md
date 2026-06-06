# BookingHub

Trabalho final de **Técnicas de Implementação de Banco de Dados**
Curso: Sistemas de Informação  
Centro Universitário Católica de Quixadá (Unicatólica)

Plataforma de reservas de **hotéis e voos** com PostgreSQL 17, FastAPI e psycopg2 (sem ORM).

---

## Pré-requisitos

- **Docker Desktop** (ou Docker Engine + Compose v2) rodando
- **Python 3.11+** (para os scripts de teste)
- Portas livres: `5433` (Postgres exposto no host) e `8000` (API)

```bash
docker --version
docker compose version
python3 --version
```

---

## Passo a passo para rodar

### 1. Clonar e subir os containers

```bash
git clone <url-do-repositorio>
cd "Projeto Final"

docker compose up --build -d
```

Aguarde o health check e confirme:

```bash
docker compose ps
# bookinghub_db    running (healthy)
# bookinghub_api   running
```

Verifique a API:

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

Swagger UI disponível em: <http://localhost:8000/docs>

---

### 2. Instalar dependências Python (para os testes)

```bash
python3 -m venv .venv
source .venv/bin/activate        
pip install httpx psycopg2-binary
```

---

### 3. Testar os endpoints manualmente

**Reserva de voo:**
```bash
curl -s -X POST http://localhost:8000/reservas/voo \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "flight_id": 1, "seats": 2}'
```

**Reserva de hotel:**
```bash
curl -s -X POST http://localhost:8000/reservas/hotel \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "room_id": 1, "check_in": "2026-08-01", "check_out": "2026-08-05"}'
```

**Reserva de pacote (voo + hotel com SAVEPOINT):**
```bash
curl -s -X POST http://localhost:8000/reservas/pacote \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "flight_id": 1, "seats": 1, "room_id": 1, "check_in": "2026-08-01", "check_out": "2026-08-05"}'
```

**Pagamento:**
```bash
curl -s -X POST http://localhost:8000/pagamentos \
  -H "Content-Type: application/json" \
  -d '{"amount": 750.00, "method": "pix", "flight_reservation_id": 1}'
```

**Histórico do cliente (consulta C4):**
```bash
curl -s http://localhost:8000/clientes/1/reservas
```

**Cancelar reserva:**
```bash
curl -s -X DELETE "http://localhost:8000/reservas/1"
```

---

### 4. Testes de concorrência e isolamento

Com o venv ativado e containers rodando:

```bash
cd app

# Testa SELECT FOR UPDATE (overbooking com controle)
python testes/testeConcorrencia.py

# Demonstra overbooking SEM controle
python testes/testeOverbooking.py

# Demonstra os 3 níveis de isolamento (READ COMMITTED / REPEATABLE READ / SERIALIZABLE)
python testes/testeIsolamento.py

# Valida ROLLBACK automático em falha de transação
python testes/TesteFalhaTransacao.py
```

Resultado esperado do teste de concorrência: o número de reservas confirmadas *nunca ultrapassa* os assentos disponíveis iniciais.

---

### 5. Benchmark de queries — sem índices vs. com índices

Sequência correta para capturar o `EXPLAIN ANALYZE` antes e depois da criação dos índices.

#### 5.1 Rodar todas as queries sem índices

```bash
# C1 — voos disponíveis
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C1_voos_disponiveis.sql 

# C2 — ocupação de voos
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C2_ocupacao_voos.sql 

# C3 — quartos disponíveis
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C3_quartos_disponiveis.sql 

# C4 — histórico do cliente
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C4_historico_cliente.sql 
```

#### 5.2 Aplicar os índices

```bash
docker compose exec db psql -U bookinghub -d bookinghub -f /sql/03_indexes.sql
```

#### 5.3 Rodar todas as queries com índices

```bash
# C1 — voos disponíveis
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C1_voos_disponiveis.sql 

# C2 — ocupação de voos
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C2_ocupacao_voos.sql 

# C3 — quartos disponíveis
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C3_quartos_disponiveis.sql 

# C4 — histórico do cliente
docker compose exec db psql -U bookinghub -d bookinghub -P pager=off -f /sql/queries/C4_historico_cliente.sql 
```

Os arquivos gerados em `docs/explain(resultados)/` contêm o plano de execução completo com tempos reais para comparação.

---

### 6. Backup lógico com pg_dump

```bash
bash backups/backup.sh
# Gera: backups/bookinghub_YYYYMMDD_HHMMSS.dump
```

Para restaurar:

```bash
bash backups/restore.sh backups/bookinghub_<stamp>.dump
```

---

### 7. Point-in-Time Recovery (PITR)

Os parâmetros WAL já estão configurados no `docker-compose.yml`:
- `wal_level=replica`
- `archive_mode=on`
- `archive_command` salvando em `backups/wal/`
- `archive_timeout=60`

Confirme as configurações ativas:

```bash
docker compose exec db psql -U bookinghub -d bookinghub -c \
  "SHOW wal_level; SHOW archive_mode; SHOW archive_command; SHOW archive_timeout;"
```

Procedimento completo de PITR (base backup → inserção → desastre simulado → recovery): veja [backups/pitr_passo_a_passo.md](backups/pitr_passo_a_passo.md).

---

## Estrutura do projeto

```
app/
  routers/              endpoints por recurso (voos, hoteis, reservas, pagamentos...)
  db.py                 pool de conexões (minconn=2, maxconn=40)
  retry.py              backoff exponencial com jitter
  schemas.py            modelos Pydantic
  Dockerfile
  main.py
  requirements.txt
  testes/
    testeConcorrencia.py
    testeConcorrenciaHotel.py
    TesteFalhaTransacao.py
    testeIsolamento.py
    testeOverbooking.py
db/
  01_schema.sql         tabelas, PKs, FKs, CHECKs
  02_seed.sql           dados iniciais (~100k linhas)
  03_indexes.sql        índices B-tree compostos e parciais
  queries/              C1..C4 com EXPLAIN ANALYZE
backups/
  backup.sh             pg_dump -Fc
  restore.sh            pg_restore
  pitr_passo_a_passo.md guia PITR detalhado
  wal/                  arquivos WAL arquivados pelo archive_command
docs/
  explain(resultados)   resultados dos testes feitos
  relatorio.pdf         PDF do relatório técnico
.gitignore
docker-compose.yml
```

---

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET    | `/voos/disponiveis`       | C1 — voos com vagas disponíveis |
| GET    | `/relatorios/ocupacao`    | C2 — top-20 voos por taxa de ocupação |
| GET    | `/hoteis/disponiveis`     | C3 — quartos disponíveis no período |
| GET    | `/clientes/{id}/reservas` | C4 — histórico de reservas do cliente |
| POST   | `/reservas/voo`           | Reserva de voo com `SELECT FOR UPDATE` |
| POST   | `/reservas/hotel`         | Reserva de quarto com checagem de datas |
| POST   | `/reservas/pacote`        | Voo + hotel atomicamente com `SAVEPOINT` |
| POST   | `/pagamentos`             | Registra pagamento com `SAVEPOINT` |
| DELETE | `/reservas/{id}`          | Cancela reserva e devolve assento |

---

## Onde está cada parte do enunciado

| Tópico | Arquivos |
|--------|----------|
| Modelagem | [db/01_schema.sql](db/01_schema.sql) |
| API REST | [app/routers/](app/routers/) |
| Consultas / Índices | [db/03_indexes.sql](db/03_indexes.sql), [db/queries/](db/queries/) |
| Concorrência | [app/routers/reservas.py](app/routers/reservas.py), [app/retry.py](app/retry.py) |
| Recuperação | `docker-compose.yml`, [backups/](backups/) |
| Relatório | [docs/relatorio.pdf](docs/relatorio.pdf) |
