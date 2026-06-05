"""Teste de concorrência para a Parte 2.

Dispara N requisições simultâneas de reserva no MESMO voo e mostra
o resultado de cada uma. Esperado: o número de reservas confirmadas
nunca excede `available_seats` -- evidência de que `FOR UPDATE`
está prevenindo overbooking.

Uso:
    pip install httpx
    python routers/teste_concorrencia.py --flight-id 1 --workers 50
"""

import argparse
import concurrent.futures as cf
import time

import httpx

BASE = "http://localhost:8000"


def reservar(flight_id: int, idx: int) -> dict:
    inicio = time.perf_counter()
    try:
        r = httpx.post(
            f"{BASE}/reservas/voo",
            json={"customer_id": (idx % 5000) + 1,
                  "flight_id":  flight_id,
                  "seats":      1},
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
    ap.add_argument("--flight-id", type=int, required=True)
    ap.add_argument("--workers",   type=int, default=50)
    args = ap.parse_args()

    # mostra estado inicial
    info = httpx.get(f"{BASE}/voos/disponiveis", params={"limit": 200}).json()
    voo = next((v for v in info if v["id"] == args.flight_id), None)
    print(f"Estado inicial do voo {args.flight_id}: {voo}")

    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        resultados = list(pool.map(
            lambda i: reservar(args.flight_id, i),
            range(args.workers),
        ))

    sucesso  = sum(1 for r in resultados if r["status"] == 201)
    conflito = sum(1 for r in resultados if r["status"] == 409)
    outros   = len(resultados) - sucesso - conflito
    print(f"\nResultados: {sucesso} confirmadas / {conflito} conflitos / {outros} outros")
    for r in resultados:
        print(r)


if __name__ == "__main__":
    main()
