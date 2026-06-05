""" Demonstra os 3 níveis de isolamento do PostgreSQL.
Cada função abre 2 conexões e executa operações em paralelo."""

import os
import psycopg2
import threading
import time

DB = os.environ.get(
    "DATABASE_URL",
    "postgresql://bookinghub:bookinghub@127.0.0.1:5433/bookinghub",
)

def nova_conn(isolation="READ COMMITTED"):
    conn = psycopg2.connect(DB)
    conn.autocommit = False
    cur = conn.cursor()
    cur.execute(f"SET TRANSACTION ISOLATION LEVEL {isolation}")
    return conn, cur

# ─────────────────────────────────────────────────────────────
# CENÁRIO 1: READ COMMITTED — Non-Repeatable Read

def cenario_read_committed():
    print("\n" + "="*60)
    print("CENÁRIO 1: READ COMMITTED — Non-Repeatable Read")
    print("="*60)
    print("""
    T1: UPDATE flights SET price = 9999 WHERE id = 1  (não commita ainda)
    T2: SELECT price FROM flights WHERE id = 1          --> vê valor original
    T1: COMMIT
    T2: SELECT price FROM flights WHERE id = 1          --> vê novo valor (9999)
    Conclusão: T2 leu valores DIFERENTES dentro da mesma transação.
    """)

    resultados_t2 = []
    barreira = threading.Barrier(2)

    def transacao_t1():
        conn, cur = nova_conn("READ COMMITTED")
        cur.execute("UPDATE flights SET price = 9999 WHERE id = 1")
        print("[T1] UPDATE feito, aguardando T2 fazer 1ª leitura...")
        barreira.wait()          # T2 faz 1ª leitura antes do commit
        time.sleep(0.2)
        conn.commit()
        print("[T1] COMMIT feito.")
        cur.close(); conn.close()

    def transacao_t2():
        conn, cur = nova_conn("READ COMMITTED")
        cur.execute("SELECT price FROM flights WHERE id = 1")
        leitura1 = cur.fetchone()[0]
        resultados_t2.append(("1ª leitura (antes commit T1)", leitura1))
        print(f"[T2] 1ª leitura: {leitura1}")
        barreira.wait()          # libera T1 para commitar
        time.sleep(0.5)          # espera T1 commitar
        cur.execute("SELECT price FROM flights WHERE id = 1")
        leitura2 = cur.fetchone()[0]
        resultados_t2.append(("2ª leitura (após commit T1)", leitura2))
        print(f"[T2] 2ª leitura: {leitura2}")
        conn.rollback()
        cur.close(); conn.close()

    t1 = threading.Thread(target=transacao_t1)
    t2 = threading.Thread(target=transacao_t2)
    t1.start(); t2.start()
    t1.join();  t2.join()

    l1, l2 = resultados_t2[0][1], resultados_t2[1][1]
    if l1 != l2:
        print(f"\n⚠️  Non-Repeatable Read confirmado: {l1} → {l2}")
    else:
        print(f"\n✅ Valores iguais: {l1}")

    # Restaura o preço original
    conn = psycopg2.connect(DB); conn.autocommit = True
    cur = conn.cursor()
    cur.execute("UPDATE flights SET price = 500 WHERE id = 1")
    cur.close(); conn.close()

# ─────────────────────────────────────────────────────────────
# CENÁRIO 2: REPEATABLE READ — Non-Repeatable Read eliminado

def cenario_repeatable_read():
    print("\n" + "="*60)
    print("CENÁRIO 2: REPEATABLE READ — leituras estáveis")
    print("="*60)
    print("""
    T1: UPDATE flights SET price = 7777 WHERE id = 1; COMMIT
    T2 (REPEATABLE READ): lê price antes e depois do commit de T1
    Esperado: T2 vê o MESMO valor nas duas leituras (snapshot no início)
    """)

    resultados_t2 = []
    barreira = threading.Barrier(2)

    def transacao_t1():
        conn = psycopg2.connect(DB); conn.autocommit = True
        cur = conn.cursor()
        barreira.wait()          # espera T2 fazer 1ª leitura
        time.sleep(0.1)
        cur.execute("UPDATE flights SET price = 7777 WHERE id = 1")
        print("[T1] UPDATE + auto-commit feito.")
        cur.close(); conn.close()

    def transacao_t2():
        conn, cur = nova_conn("REPEATABLE READ")
        cur.execute("SELECT price FROM flights WHERE id = 1")
        l1 = cur.fetchone()[0]
        resultados_t2.append(l1)
        print(f"[T2] 1ª leitura: {l1}")
        barreira.wait()          # libera T1
        time.sleep(0.3)
        cur.execute("SELECT price FROM flights WHERE id = 1")
        l2 = cur.fetchone()[0]
        resultados_t2.append(l2)
        print(f"[T2] 2ª leitura: {l2}")
        conn.rollback()
        cur.close(); conn.close()

    t1 = threading.Thread(target=transacao_t1)
    t2 = threading.Thread(target=transacao_t2)
    t1.start(); t2.start()
    t1.join();  t2.join()

    if resultados_t2[0] == resultados_t2[1]:
        print(f"\n✅ REPEATABLE READ ok: ambas as leituras = {resultados_t2[0]}")
    else:
        print(f"\n⚠️  Valores diferentes: {resultados_t2[0]} → {resultados_t2[1]}")

    # Restaura
    conn = psycopg2.connect(DB); conn.autocommit = True
    cur = conn.cursor()
    cur.execute("UPDATE flights SET price = 500 WHERE id = 1")
    cur.close(); conn.close()

# ─────────────────────────────────────────────────────────────
# CENÁRIO 3: SERIALIZABLE — Phantom Read eliminado

def cenario_serializable():
    print("\n" + "="*60)
    print("CENÁRIO 3: SERIALIZABLE — Phantom Read")
    print("="*60)
    print("""
    T1 e T2 usam SERIALIZABLE.
    T1: lê voos com available_seats > 0 e insere uma reserva
    T2: faz o mesmo simultaneamente
    Esperado: uma delas recebe SerializationFailure (40001)
    """)

    # garante 1 vaga disponível para forçar o conflito entre T1 e T2
    setup = psycopg2.connect(DB)
    setup.autocommit = True
    sc = setup.cursor()
    sc.execute("UPDATE flights SET available_seats = 1 WHERE id = 1")
    sc.close(); setup.close()

    resultados = []

    def transacao(nome, flight_id, customer_id):
        conn, cur = nova_conn("SERIALIZABLE")
        try:
            cur.execute("SELECT id, available_seats FROM flights WHERE id=%s", (flight_id,))
            voo = cur.fetchone()
            time.sleep(0.1)     # aumenta chance de conflito
            if voo and voo[1] > 0:
                cur.execute("UPDATE flights SET available_seats=available_seats-1 WHERE id=%s",
                            (flight_id,))
                cur.execute("INSERT INTO flight_reservations(customer_id,flight_id,seats,status) "
                            "VALUES(%s,%s,1,'confirmed')", (customer_id, flight_id))
                conn.commit()
                resultados.append((nome, "COMMIT OK"))
                print(f"[{nome}] COMMIT")
            else:
                conn.rollback()
                resultados.append((nome, "SEM VAGA"))
        except psycopg2.errors.SerializationFailure:
            conn.rollback()
            resultados.append((nome, "SERIALIZATION FAILURE (40001) — rollback"))
            print(f"[{nome}] ⚠️  SerializationFailure — rollback automático")
        except Exception as e:
            conn.rollback()
            resultados.append((nome, f"ERRO: {e}"))
        finally:
            cur.close(); conn.close()

    t1 = threading.Thread(target=transacao, args=("T1", 1, 1))
    t2 = threading.Thread(target=transacao, args=("T2", 1, 2))
    t1.start(); t2.start()
    t1.join();  t2.join()

    print("\n=== RESULTADOS ===")
    for nome, res in resultados:
        print(f"  {nome}: {res}")

if __name__ == "__main__":
    cenario_read_committed()
    cenario_repeatable_read()
    cenario_serializable()