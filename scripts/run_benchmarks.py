"""Run repeatable serial/threaded benchmarks and write a CSV summary."""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.trapezoidal import exact_integral, trapezoidal_parallel, trapezoidal_serial


def median_runtime(function, repeats: int) -> tuple[float, float]:
    """Warm up once, then return (median elapsed seconds, last result)."""
    function()
    timings = []
    result = 0.0

    for _ in range(repeats):
        start = time.perf_counter()
        result = function()
        timings.append(time.perf_counter() - start)

    return statistics.median(timings), result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--intervals", nargs="+", type=int,
        default=[1_000, 10_000, 100_000, 1_000_000],
    )
    parser.add_argument(
        "--threads", nargs="+", type=int, default=[1, 2, 4, 8]
    )
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument(
        "--output", type=Path,
        default=PROJECT_ROOT / "results" / "benchmark_results.csv",
    )
    args = parser.parse_args()

    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    if any(n < 1 for n in args.intervals):
        parser.error("all interval counts must be positive")
    if any(p < 1 for p in args.threads):
        parser.error("all thread counts must be positive")

    rows = []
    for n in args.intervals:
        serial_time, serial_result = median_runtime(
            lambda: trapezoidal_serial(0.0, 3.141592653589793, n),
            args.repeats,
        )
        exact = exact_integral(0.0, 3.141592653589793)

        for p in args.threads:
            if p == 1:
                elapsed = serial_time
                approximation = serial_result
            else:
                elapsed, approximation = median_runtime(
                    lambda: trapezoidal_parallel(
                        0.0, 3.141592653589793, n, p
                    ),
                    args.repeats,
                )

            speedup = serial_time / elapsed
            efficiency = speedup / p
            rows.append({
                "intervals": n,
                "threads": p,
                "approximation": f"{approximation:.16g}",
                "exact_value": f"{exact:.16g}",
                "absolute_error": f"{abs(approximation - exact):.12g}",
                "execution_time_seconds": f"{elapsed:.9f}",
                "speedup": f"{speedup:.9f}",
                "efficiency": f"{efficiency:.9f}",
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    metadata = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "logical_cpu_count": os.cpu_count(),
        "intervals": args.intervals,
        "thread_counts": args.threads,
        "repetitions_per_configuration": args.repeats,
        "timing_statistic": "median",
        "notes": "One warm-up run is discarded for each configuration.",
    }
    metadata_path = args.output.with_name("benchmark_metadata.json")
    metadata_path.write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    print(f"Wrote {len(rows)} benchmark rows to {args.output}")
    print(f"Wrote environment metadata to {metadata_path}")


if __name__ == "__main__":
    main()
