"""Demonstração do problema de overbooking SEM controle de concorrência.

Este script vai DIRETAMENTE no banco (psycopg2), sem passar pela API,
e reproduz a race condition clássica de leitura-modificação-escrita:

    Thread A lê available_seats = 5   ← mesmo valor
    Thread B lê available_seats = 5   ← mesmo valor
    Thread A decrementa → 4, commita
    Thread B decrementa → 4, commita  ← devia ser 3!

Resultado: mais reservas confirmadas do que assentos disponíveis.

Uso:
    # instale as dependências se necessário
    pip install psycopg2-binary

    # rode apontando para o banco (ajuste a URL se necessário)
    python scripts/teste_overbooking_sem_controle.py

    # ou com parâmetros customizados
    python scripts/teste_overbooking_sem_controle.py \
        --flight-id 1 --vagas 5 --workers 20 \
        --dsn "postgresql://bookinghub:bookinghub@localhost:5432/bookinghub"

ATENÇÃO: este script altera dados reais do banco.
Execute em ambiente de desenvolvimento/testes, nunca em produção.
"""

import argparse
import threading
import time
import random
import psycopg2
import psycopg2.extras


# ────────────────────────────────────────────────────────────────────────────
# Configurações padrão
# ────────────────────────────────────────────────────────────────────────────

DSN_PADRAO = "postgresql://bookinghub:bookinghub@127.0.0.1:5433/bookinghub"
SEPARADOR  = "─" * 60


# ────────────────────────────────────────────────────────────────────────────
# Helpers de banco
# ────────────────────────────────────────────────────────────────────────────

def nova_conn(dsn: str) -> psycopg2.extensions.connection:
    conn = psycopg2.connect(dsn, cursor_factory=psycopg2.extras.RealDictCursor)
    conn.autocommit = False
    return conn


def resetar_voo(dsn: str, flight_id: int, vagas: int) -> None:
    """Reseta available_seats do voo para o valor inicial e limpa reservas de teste."""
    conn = nova_conn(dsn)
    cur  = conn.cursor()
    # Remove reservas de teste deixadas por rodadas anteriores deste script
    cur.execute(
        "DELETE FROM flight_reservations "
        "WHERE flight_id = %s AND status = 'confirmed'",
        (flight_id,),
    )
    cur.execute(
        "UPDATE flights SET available_seats = %s WHERE id = %s",
        (vagas, flight_id),
    )
    conn.commit()
    cur.close()
    conn.close()


def estado_atual(dsn: str, flight_id: int) -> dict:
    """Retorna available_seats e total de reservas confirmed no banco."""
    conn = nova_conn(dsn)
    cur  = conn.cursor()
    cur.execute(
        "SELECT available_seats, total_seats FROM flights WHERE id = %s",
        (flight_id,),
    )
    voo = dict(cur.fetchone())

    cur.execute(
        "SELECT COUNT(*) AS total FROM flight_reservations "
        "WHERE flight_id = %s AND status = 'confirmed'",
        (flight_id,),
    )
    voo["reservas_confirmadas"] = cur.fetchone()["total"]
    cur.close()
    conn.close()
    return voo


# ────────────────────────────────────────────────────────────────────────────
# Lógica de reserva SEM controle (causa overbooking)
# ────────────────────────────────────────────────────────────────────────────

def reservar_sem_controle(
    dsn:        str,
    flight_id:  int,
    customer_id: int,
    resultados: list,
    idx:        int,
    barreira:   threading.Barrier,
) -> None:
    """
    Reserva ingênua — sem SELECT FOR UPDATE.

    Padrão clássico de race condition:
      1. Lê available_seats           (sem lock)
      2. Verifica se há vaga          (sem garantia de atomicidade)
      3. Dorme um instante            (simula tempo de processamento)
      4. Decrementa e insere          (outra thread pode ter feito o mesmo)
      5. Commita
    """
    conn = nova_conn(dsn)
    cur  = conn.cursor()

    try:
        # Espera todas as threads estarem prontas para disparar juntas
        barreira.wait()

        # ── PASSO 1: lê vagas SEM travar a linha ──────────────────────
        cur.execute(
            "SELECT available_seats FROM flights WHERE id = %s",
            (flight_id,),
        )
        row = cur.fetchone()
        vagas_lidas = row["available_seats"]

        # ── PASSO 2: verifica disponibilidade (sem atomicidade) ────────
        if vagas_lidas <= 0:
            resultados[idx] = {
                "thread": idx,
                "status": "SEM_VAGA",
                "detalhe": f"leu available_seats={vagas_lidas}",
            }
            conn.rollback()
            return

        # ── PASSO 3: delay proposital ─────────────────────────────────
        # Aumenta a janela de tempo em que outra thread pode fazer
        # a mesma leitura e também "ver" vagas disponíveis.
        time.sleep(random.uniform(0.01, 0.05))

        # ── PASSO 4: decrementa e insere sem garantia de exclusividade ─
        cur.execute(
            "UPDATE flights SET available_seats = available_seats - 1 "
            "WHERE id = %s",
            (flight_id,),
        )
        cur.execute(
            "INSERT INTO flight_reservations "
            "    (customer_id, flight_id, seats, status) "
            "VALUES (%s, %s, 1, 'confirmed') "
            "RETURNING id",
            (customer_id, flight_id),
        )
        reserva_id = cur.fetchone()["id"]

        # ── PASSO 5: commit ───────────────────────────────────────────
        conn.commit()

        resultados[idx] = {
            "thread":     idx,
            "status":     "CONFIRMADO",
            "reserva_id": reserva_id,
            "vagas_lidas_no_momento": vagas_lidas,
        }

    except Exception as exc:
        conn.rollback()
        resultados[idx] = {
            "thread":  idx,
            "status":  "ERRO",
            "detalhe": str(exc),
        }
    finally:
        cur.close()
        conn.close()


# ────────────────────────────────────────────────────────────────────────────
# Orquestrador principal
# ────────────────────────────────────────────────────────────────────────────

def rodar_sem_controle(dsn: str, flight_id: int, vagas: int, n_workers: int) -> None:

    print(f"\n{'═'*60}")
    print("  TESTE SEM CONTROLE DE CONCORRÊNCIA — deve causar overbooking")
    print(f"{'═'*60}")
    print(f"  Voo alvo   : {flight_id}")
    print(f"  Vagas reais: {vagas}")
    print(f"  Threads    : {n_workers}  (todas tentam reservar 1 assento)")
    print(f"{'═'*60}\n")

    # Reseta o voo para o estado limpo
    resetar_voo(dsn, flight_id, vagas)
    estado_antes = estado_atual(dsn, flight_id)
    print(f"Estado ANTES: {estado_antes}\n")

    # Prepara estruturas de controle
    resultados: list = [None] * n_workers
    # A barreira faz todas as threads esperarem para disparar ao mesmo tempo,
    # maximizando a chance de race condition.
    barreira = threading.Barrier(n_workers)

    threads = [
        threading.Thread(
            target=reservar_sem_controle,
            args=(
                dsn,
                flight_id,
                (i % 5000) + 1,   # customer_id rotativo entre os 5000 do seed
                resultados,
                i,
                barreira,
            ),
            daemon=True,
        )
        for i in range(n_workers)
    ]

    inicio = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    duracao_ms = (time.perf_counter() - inicio) * 1000

    # ── Resultados individuais ──────────────────────────────────────────────
    print(SEPARADOR)
    print("Resultado por thread:")
    print(SEPARADOR)
    for r in resultados:
        simbolo = {
            "CONFIRMADO": "✅",
            "SEM_VAGA":   "🚫",
            "ERRO":       "❌",
        }.get(r["status"] if r else "ERRO", "❓")
        print(f"  Thread {r['thread']:02d}  {simbolo}  {r}")

    # ── Resumo final ────────────────────────────────────────────────────────
    estado_depois = estado_atual(dsn, flight_id)
    confirmadas   = sum(1 for r in resultados if r and r["status"] == "CONFIRMADO")
    sem_vaga      = sum(1 for r in resultados if r and r["status"] == "SEM_VAGA")
    erros         = sum(1 for r in resultados if r and r["status"] == "ERRO")

    # available_seats pode ter ficado negativo — isso também é overbooking
    vagas_restantes      = estado_depois["available_seats"]
    reservas_confirmadas = estado_depois["reservas_confirmadas"]
    overbooking          = reservas_confirmadas > vagas

    print(f"\n{SEPARADOR}")
    print("RESUMO DO TESTE")
    print(SEPARADOR)
    print(f"  Threads totais          : {n_workers}")
    print(f"  Vagas disponíveis (real): {vagas}")
    print(f"  Confirmadas (app)       : {confirmadas}")
    print(f"  Sem vaga (app)          : {sem_vaga}")
    print(f"  Erros                   : {erros}")
    print(f"  Duração total           : {duracao_ms:.0f} ms")
    print(SEPARADOR)
    print(f"  Estado DEPOIS no banco  : {estado_depois}")
    print(f"  Reservas confirmed      : {reservas_confirmadas}")
    print(f"  available_seats final   : {vagas_restantes}")
    print(SEPARADOR)

    if overbooking:
        excesso = reservas_confirmadas - vagas
        print(
            f"\n  ⚠️  OVERBOOKING CONFIRMADO!\n"
            f"     {reservas_confirmadas} reservas foram criadas para "
            f"{vagas} vagas.\n"
            f"     Excesso: {excesso} reserva(s) a mais do que o permitido.\n"
            f"     available_seats = {vagas_restantes} "
            f"({'NEGATIVO ← corrompido' if vagas_restantes < 0 else 'zerado mas há excesso'})\n"
        )
        print("  CONCLUSÃO: sem FOR UPDATE a leitura e o decremento NÃO são")
        print("  atômicos. Múltiplas threads leram o mesmo valor de")
        print("  available_seats antes de qualquer uma delas commitar,")
        print("  resultando em mais confirmações do que vagas existentes.")
    else:
        print(
            "\n  ✅ Overbooking NÃO ocorreu nesta rodada.\n"
            "  Tente aumentar --workers ou --vagas 1 para forçar a race condition."
        )

    print(f"\n{'═'*60}\n")

    # Deixa o banco limpo para a próxima rodada (COM controle)
    resetar_voo(dsn, flight_id, vagas)
    print("  Banco resetado para o estado inicial.\n")


# ────────────────────────────────────────────────────────────────────────────
# Entrypoint
# ────────────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Demonstra overbooking SEM controle de concorrência."
    )
    ap.add_argument(
        "--dsn",
        default=DSN_PADRAO,
        help="DSN de conexão PostgreSQL",
    )
    ap.add_argument(
        "--flight-id",
        type=int,
        default=1,
        help="ID do voo alvo (deve existir no banco)",
    )
    ap.add_argument(
        "--vagas",
        type=int,
        default=5,
        help="Quantidade de vagas a colocar no voo antes do teste",
    )
    ap.add_argument(
        "--workers",
        type=int,
        default=20,
        help="Número de threads simultâneas (todas tentam reservar 1 assento)",
    )
    args = ap.parse_args()

    rodar_sem_controle(
        dsn=args.dsn,
        flight_id=args.flight_id,
        vagas=args.vagas,
        n_workers=args.workers,
    )


if __name__ == "__main__":
    main()