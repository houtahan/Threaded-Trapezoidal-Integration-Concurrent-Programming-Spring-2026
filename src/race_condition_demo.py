"""Intentionally incorrect shared-accumulator implementation.

A Barrier is used only to make the lost-update race reproducible: every worker
reads the same old accumulator value before any worker writes its update.
The Barrier does not protect the read-modify-write operation.
"""

from __future__ import annotations

import argparse
import math
import threading

from src.trapezoidal import exact_integral, partition_indices


def trapezoidal_parallel_buggy(
    a: float, b: float, n: int, num_threads: int
) -> float:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer")
    if not math.isfinite(a) or not math.isfinite(b) or b <= a:
        raise ValueError("a and b must be finite values with b > a")
    if (
        isinstance(num_threads, bool)
        or not isinstance(num_threads, int)
        or num_threads < 1
    ):
        raise ValueError("num_threads must be a positive integer")

    h = (b - a) / n
    shared_total = 0.5 * (math.sin(a) + math.sin(b))
    chunks = partition_indices(n, num_threads)

    if not chunks:
        return shared_total * h

    barrier = threading.Barrier(len(chunks))

    def worker(start: int, end: int) -> None:
        nonlocal shared_total

        local_sum = 0.0
        for i in range(start, end):
            local_sum += math.sin(a + i * h)

        # The unsafe read-modify-write sequence:
        observed_value = shared_total
        barrier.wait()
        shared_total = observed_value + local_sum

    threads = [
        threading.Thread(target=worker, args=bounds)
        for bounds in chunks
    ]

    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    return shared_total * h


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intervals", type=int, default=100_000)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()

    a, b = 0.0, math.pi
    result = trapezoidal_parallel_buggy(
        a, b, args.intervals, args.threads
    )
    exact = exact_integral(a, b)

    print("INTENTIONALLY BUGGY race-condition demonstration")
    print("------------------------------------------------")
    print(f"Intervals      : {args.intervals:,}")
    print(f"Worker threads : {args.threads}")
    print(f"Approximation  : {result:.15f}")
    print(f"Exact value    : {exact:.15f}")
    print(f"Absolute error : {abs(result - exact):.6e}")
    print("This program is intentionally incorrect; use src.parallel for the safe version.")


if __name__ == "__main__":
    main()
