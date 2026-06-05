"""Retry com backoff exponencial + jitter para tratar SerializationFailure."""

import random
import time
from typing import Callable, TypeVar

import psycopg2.errors

T = TypeVar("T")

RETRYABLE_SQLSTATES = {"40001", "40P01"}


def run_with_retry(
    fn: Callable[[], T],
    *,
    max_attempts: int = 5,
    base_delay: float = 0.05,
    max_delay: float = 1.0,
) -> T:
    """Executa `fn` até `max_attempts` vezes em caso de erro retentável."""
    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return fn()
        except psycopg2.Error as exc:
            sqlstate = getattr(exc, "pgcode", None)
            if sqlstate not in RETRYABLE_SQLSTATES or attempt == max_attempts:
                raise
            last_exc = exc
            
            # backoff exponencial com jitter
            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            delay += random.uniform(0, base_delay)
            time.sleep(delay)

    # teoricamente inalcançável
    assert last_exc is not None
    raise last_exc
