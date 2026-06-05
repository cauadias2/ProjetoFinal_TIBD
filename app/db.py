"Conexão e utilitários de banco para a API BookingHub."

import os
import contextlib
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor


DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://bookinghub:bookinghub@db:5432/bookinghub",
)

_pool: pool.ThreadedConnectionPool | None = None


def init_pool(minconn: int = 2, maxconn: int = 40) -> None:
    global _pool
    if _pool is None:
        _pool = pool.ThreadedConnectionPool(
            minconn=minconn,
            maxconn=maxconn,
            dsn=DATABASE_URL,
        )


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.closeall()
        _pool = None


@contextlib.contextmanager
def get_conn():
    """Pega uma conexão do pool e a devolve ao final.

    Uso típico:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(...)
            conn.commit()
    """
    if _pool is None:
        init_pool()
    assert _pool is not None
    conn = _pool.getconn()
    try:
        yield conn
    finally:
        _pool.putconn(conn)


@contextlib.contextmanager
def get_cursor(conn, dict_rows: bool = True):
    cur = conn.cursor(cursor_factory=RealDictCursor if dict_rows else None)
    try:
        yield cur
    finally:
        cur.close()
