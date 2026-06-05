"""BookingHub API -- ponto de entrada do FastAPI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .db import close_pool, init_pool
from .routers import clientes, hoteis, pagamentos, relatorios, reservas, voos
from .testes import TesteFalhaTransacao

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_pool()
    yield
    close_pool()


app = FastAPI(
    title="BookingHub API",
    version="1.0.0",
    description="Trabalho final - Técnicas de Implementação de Banco de Dados",
    lifespan=lifespan,
)


@app.get("/health", tags=["infra"])
def health():
    return {"status": "ok"}


app.include_router(voos.router)
app.include_router(hoteis.router)
app.include_router(clientes.router)
app.include_router(relatorios.router)
app.include_router(reservas.router)
app.include_router(pagamentos.router)
app.include_router(TesteFalhaTransacao.router)


