"""POST /test/falha-transacao 

Demonstra que um ROLLBACK automático impede que dados incompletos
sejam persistidos quando uma exceção ocorre antes do COMMIT.

Fluxo do endpoint:
  1. Abre uma transação (autocommit=False é o padrão do psycopg2).
  2. Conta quantas flight_reservations existem (snapshot "antes").
  3. Insere uma nova reserva de voo (customer_id=1, flight_id=1).
  4. Lança uma exceção propositalmente ANTES do COMMIT.
  5. O bloco except faz conn.rollback() explícito.
  6. Conta novamente as reservas (snapshot "depois").
  7. Retorna os dois contadores + confirmação de que são iguais.

"""

from fastapi import APIRouter, HTTPException

from ..db import get_conn, get_cursor

router = APIRouter(prefix="/test", tags=["testes"])


@router.post("/falha-transacao", status_code=200)
def falha_transacao():
    """
    Simula falha em transação e demonstra rollback automático.

    Não precisa de body -- usa customer_id=1 e flight_id=1,
    que sempre existem após o seed.
    """
    with get_conn() as conn:
        # psycopg2 começa toda conexão com autocommit=False,
        # ou seja, já estamos dentro de uma transação implícita.
        conn.autocommit = False

        with get_cursor(conn) as cur:

            # ── passo 1: snapshot antes ──────────────────────────────
            cur.execute("SELECT COUNT(*) AS total FROM flight_reservations")
            contagem_antes = cur.fetchone()["total"]

            # ── passo 2: insere dentro da transação ──────────────────
            cur.execute(
                """
                INSERT INTO flight_reservations
                    (customer_id, flight_id, seats, status)
                VALUES (1, 1, 1, 'pending')
                RETURNING id
                """,
            )
            novo_id = cur.fetchone()["id"]

            # ── passo 3: confirma que a linha "existe" na transação ───
            # (apenas esta sessão consegue vê-la; ainda não foi commitada)
            cur.execute(
                "SELECT COUNT(*) AS total FROM flight_reservations"
            )
            contagem_durante = cur.fetchone()["total"]

            # ── passo 4: falha proposital ANTES do COMMIT ─────────────
            try:
                raise RuntimeError(
                    "Falha simulada antes do COMMIT -- "
                    "o INSERT acima deve ser desfeito."
                )
                # A linha abaixo NUNCA é alcançada:
                conn.commit()

            except RuntimeError as exc:
                # ── passo 5: rollback explícito ───────────────────────
                conn.rollback()

                # ── passo 6: snapshot depois ──────────────────────────
                # Abre cursor novo após o rollback para leitura limpa.
                with get_cursor(conn) as cur2:
                    cur2.execute(
                        "SELECT COUNT(*) AS total FROM flight_reservations"
                    )
                    contagem_depois = cur2.fetchone()["total"]

                # ── passo 7: monta resposta para o relatório ──────────
                rollback_ok = contagem_depois == contagem_antes

                return {
                    "resultado": "ROLLBACK executado com sucesso"
                    if rollback_ok
                    else "⚠️ PROBLEMA: registro foi persistido indevidamente",
                    "erro_simulado": str(exc),
                    "id_tentado": novo_id,
                    "contagem_antes": contagem_antes,
                    "contagem_durante_transacao": contagem_durante,
                    "contagem_depois_rollback": contagem_depois,
                    "diferenca": contagem_depois - contagem_antes,
                    "invariante_ok": rollback_ok,
                    "interpretacao": (
                        "O INSERT foi desfeito: contagem_antes == contagem_depois. "
                        "O WAL registrou a operação e o rollback, garantindo "
                        "consistência mesmo sem COMMIT."
                    )
                    if rollback_ok
                    else "FALHA: as contagens divergem.",
                }