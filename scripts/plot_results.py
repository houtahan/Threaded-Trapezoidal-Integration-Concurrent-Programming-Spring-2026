"""Generate accuracy and performance plots from a benchmark CSV."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for key in (
            "intervals", "threads", "approximation", "exact_value",
            "absolute_error", "execution_time_seconds", "speedup", "efficiency",
        ):
            row[key] = float(row[key])
        row["intervals"] = int(row["intervals"])
        row["threads"] = int(row["threads"])
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path,
        default=PROJECT_ROOT / "results" / "assignment_measurements.csv",
    )
    parser.add_argument(
        "--output-dir", type=Path,
        default=PROJECT_ROOT / "results" / "figures",
    )
    args = parser.parse_args()

    rows = read_rows(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Accuracy: use one-thread (serial baseline) values, once per interval count.
    serial_rows = sorted(
        (r for r in rows if r["threads"] == 1),
        key=lambda r: r["intervals"],
    )
    fig, ax = plt.subplots()
    ax.loglog(
        [r["intervals"] for r in serial_rows],
        [r["absolute_error"] for r in serial_rows],
        marker="o",
    )
    ax.set_title("Trapezoidal Rule: Absolute Error vs. Intervals")
    ax.set_xlabel("Number of subintervals (n)")
    ax.set_ylabel("Absolute error")
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.output_dir / "accuracy_error_vs_intervals.png", dpi=180)
    plt.close(fig)

    # Performance plots use the largest interval count available.
    largest_n = max(r["intervals"] for r in rows)
    performance_rows = sorted(
        (r for r in rows if r["intervals"] == largest_n),
        key=lambda r: r["threads"],
    )
    threads = [r["threads"] for r in performance_rows]

    fig, ax = plt.subplots()
    ax.plot(
        threads,
        [r["execution_time_seconds"] for r in performance_rows],
        marker="o",
    )
    ax.set_title(f"Execution Time vs. Threads (n = {largest_n:,})")
    ax.set_xticks(threads)
    ax.set_xlabel("Number of threads")
    ax.set_ylabel("Median execution time (seconds)" if "benchmark_results" in args.input.name else "Recorded execution time (seconds)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.output_dir / "execution_time_vs_threads.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots()
    ax.plot(threads, [r["speedup"] for r in performance_rows], marker="o")
    ax.axhline(1.0, linestyle="--")
    ax.set_title(f"Speedup vs. Threads (n = {largest_n:,})")
    ax.set_xticks(threads)
    ax.set_xlabel("Number of threads")
    ax.set_ylabel("Speedup")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.output_dir / "speedup_vs_threads.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots()
    ax.plot(
        threads,
        [100.0 * r["efficiency"] for r in performance_rows],
        marker="o",
    )
    ax.set_title(f"Parallel Efficiency vs. Threads (n = {largest_n:,})")
    ax.set_xticks(threads)
    ax.set_xlabel("Number of threads")
    ax.set_ylabel("Efficiency (%)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(args.output_dir / "efficiency_vs_threads.png", dpi=180)
    plt.close(fig)

    print(f"Generated four figures in {args.output_dir}")


if __name__ == "__main__":
    main()
