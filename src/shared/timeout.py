from __future__ import annotations

import time
from typing import Callable, TypeVar

T = TypeVar("T")


class SoftTimeoutError(RuntimeError):
    pass


def with_soft_timeout(seconds: float, fn: Callable[[], T]) -> T:
    """
    Cross-platform “soft timeout”.

    We avoid `signal.SIGALRM` because it is not supported the same way on Windows.
    This helper is mainly useful to ensure we fail fast before the Lambda hard timeout.
    """
    start = time.monotonic()
    result = fn()
    elapsed = time.monotonic() - start
    if elapsed > seconds:
        raise SoftTimeoutError(f"Soft timeout exceeded ({elapsed:.2f}s > {seconds:.2f}s)")
    return result

