"""Serial and thread-pool implementations of the composite trapezoidal rule."""

from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor


def _validate_inputs(a: float, b: float, n: int) -> None:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer")
    if not math.isfinite(a) or not math.isfinite(b) or b <= a:
        raise ValueError("a and b must be finite values with b > a")


def _validate_workers(num_threads: int) -> None:
    if (
        isinstance(num_threads, bool)
        or not isinstance(num_threads, int)
        or num_threads < 1
    ):
        raise ValueError("num_threads must be a positive integer")


def exact_integral(a: float, b: float) -> float:
    """Return the exact integral of sin(x) over [a, b]."""
    if not math.isfinite(a) or not math.isfinite(b) or b <= a:
        raise ValueError("a and b must be finite values with b > a")
    return math.cos(a) - math.cos(b)


def partition_indices(n: int, num_threads: int) -> list[tuple[int, int]]:
    """Partition interior indices [1, n) into balanced, non-overlapping chunks.

    The first ``remainder`` chunks receive one extra index. Empty chunks are
    omitted, which also makes the function safe when num_threads > n - 1.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer")
    _validate_workers(num_threads)

    interior_count = n - 1
    base, remainder = divmod(interior_count, num_threads)
    ranges: list[tuple[int, int]] = []
    start = 1

    for worker_id in range(num_threads):
        chunk_length = base + (1 if worker_id < remainder else 0)
        end = start + chunk_length
        if chunk_length:
            ranges.append((start, end))
        start = end

    return ranges


def _sum_chunk(a: float, h: float, start: int, end: int) -> float:
    """Sum f(x_i) for i in [start, end), using a worker-local accumulator."""
    local_sum = 0.0
    for i in range(start, end):
        local_sum += math.sin(a + i * h)
    return local_sum


def trapezoidal_serial(a: float, b: float, n: int) -> float:
    """Approximate integral_a^b sin(x) dx using one thread."""
    _validate_inputs(a, b, n)
    h = (b - a) / n
    total = 0.5 * (math.sin(a) + math.sin(b))

    for i in range(1, n):
        total += math.sin(a + i * h)

    return total * h


def trapezoidal_parallel(
    a: float, b: float, n: int, num_threads: int
) -> float:
    """Approximate integral_a^b sin(x) dx using ThreadPoolExecutor.

    Each worker owns a local partial sum. The main thread combines returned
    partial sums after all tasks finish, so workers never update shared state.
    """
    _validate_inputs(a, b, n)
    _validate_workers(num_threads)

    h = (b - a) / n
    endpoint_sum = 0.5 * (math.sin(a) + math.sin(b))
    chunks = partition_indices(n, num_threads)

    if not chunks:
        return endpoint_sum * h

    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        partial_sums = list(
            executor.map(
                lambda bounds: _sum_chunk(a, h, bounds[0], bounds[1]),
                chunks,
            )
        )

    return (endpoint_sum + sum(partial_sums)) * h
