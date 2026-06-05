"""Teste de concorrência para conflito de datas em hotel

Dispara N requisições simultâneas de reserva no MESMO quarto para o
MESMO período e verifica que apenas uma é confirmada (as demais
retornam 409). Demonstra que o `FOR UPDATE` + verificação de datas
impede que dois clientes reservem o mesmo quarto para datas sobrepostas.

"""

import argparse
import concurrent.futures as cf
import time

import httpx

BASE = "http://localhost:8000"


def reservar_hotel(room_id: int, idx: int, check_in: str, check_out: str) -> dict:
    inicio = time.perf_counter()
    try:
        r = httpx.post(
            f"{BASE}/reservas/hotel",
            json={
                "customer_id": (idx % 5000) + 1,
                "room_id":     room_id,
                "check_in":    check_in,
                "check_out":   check_out,
            },
            timeout=30,
        )
        ms = (time.perf_counter() - inicio) * 1000
        try:
            body = r.json()
        except Exception:
            body = r.text[:300] or f"<vazio — HTTP {r.status_code}>"
        return {"idx": idx, "status": r.status_code, "ms": round(ms, 1), "body": body}
    except Exception as e:
        return {"idx": idx, "status": "ERR", "ms": -1, "body": str(e)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--room-id",   type=int, required=True,
                    help="ID do quarto a ser disputado")
    ap.add_argument("--workers",   type=int, default=30,
                    help="Número de requisições simultâneas")
    ap.add_argument("--check-in",  default="2027-01-10",
                    help="Data de check-in (YYYY-MM-DD)")
    ap.add_argument("--check-out", default="2027-01-15",
                    help="Data de check-out (YYYY-MM-DD)")
    args = ap.parse_args()

    print(f"\nDisparo de {args.workers} reservas simultâneas")
    print(f"Quarto: {args.room_id} | Período: {args.check_in} → {args.check_out}")
    print("Esperado: apenas 1 reserva confirmada (201), demais = 409\n")

    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        resultados = list(pool.map(
            lambda i: reservar_hotel(args.room_id, i, args.check_in, args.check_out),
            range(args.workers),
        ))

    sucesso  = sum(1 for r in resultados if r["status"] == 201)
    conflito = sum(1 for r in resultados if r["status"] == 409)
    outros   = len(resultados) - sucesso - conflito

    print(f"Resultados: {sucesso} confirmadas / {conflito} conflitos / {outros} outros")

    if sucesso > 1:
        print(f"\n❌ FALHA: {sucesso} reservas confirmadas para o mesmo quarto/período!")
    elif sucesso == 1:
        print("\n✅ OK: apenas 1 reserva confirmada — sem conflito de datas.")
    else:
        print("\n⚠️  Nenhuma reserva criada (quarto pode já estar reservado para esse período).")

    print("\nDetalhe por requisição:")
    for r in resultados:
        print(r)


if __name__ == "__main__":
    main()
