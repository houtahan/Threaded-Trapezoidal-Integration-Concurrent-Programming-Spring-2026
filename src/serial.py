"""Command-line entry point for the serial trapezoidal implementation."""

import argparse
import time
import math

from src.trapezoidal import exact_integral, trapezoidal_serial


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intervals", type=int, nargs="?", default=1_000_000)
    parser.add_argument("--a", type=float, default=0.0)
    parser.add_argument("--b", type=float, default=math.pi)
    args = parser.parse_args()

    start = time.perf_counter()
    approximation = trapezoidal_serial(args.a, args.b, args.intervals)
    elapsed = time.perf_counter() - start
    exact = exact_integral(args.a, args.b)

    print("Serial Trapezoidal Integration")
    print("--------------------------------")
    print(f"Intervals      : {args.intervals:,}")
    print(f"Approximation  : {approximation:.15f}")
    print(f"Exact value    : {exact:.15f}")
    print(f"Absolute error : {abs(approximation - exact):.6e}")
    print(f"Elapsed time   : {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
