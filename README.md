# Thread-Based Parallel Numerical Integration

A Python implementation of the **composite Trapezoidal Rule** using a serial
baseline and `ThreadPoolExecutor`, with a deliberate race-condition example,
benchmarking utilities, tests, and a LaTeX report.

The project approximates

$$
I = \int_0^\pi \sin(x)\,dx = 2.
$$

It was developed for a concurrent programming exercise focused on thread
creation, static work partitioning, shared-state hazards, synchronization,
the Python Global Interpreter Lock (GIL), and performance analysis.

## What is included

- **Serial implementation**: one thread evaluates all interior points.
- **Safe threaded implementation**: worker threads calculate independent
  partial sums; the main thread combines them after completion.
- **Race-condition demonstration**: an intentionally incorrect shared
  accumulator shows how unsynchronized read-modify-write operations can lose
  updates.
- **Benchmark runner**: repeats measurements, discards one warm-up run, and
  reports median execution times, speedup, and efficiency.
- **Tests**: verify numerical accuracy, chunk coverage, input validation, and
  the race-condition example.
- **LaTeX report**: documents the method, equations, results, figures, and
  limitations.

## Mathematical method

For `n` equal subintervals,

$$
h = \frac{b-a}{n}, \qquad x_i = a + ih.
$$

The composite Trapezoidal Rule is

$$
I_n = h\left[
\frac{f(x_0)}{2}
+ \sum_{i=1}^{n-1} f(x_i)
+ \frac{f(x_n)}{2}
\right].
$$

For this project, `f(x) = sin(x)`, `a = 0`, and `b = pi`. The exact value is
2, so the absolute error is

$$
E_{\mathrm{abs}} = |I_n - 2|.
$$

## Repository structure

```text
threaded-trapezoidal-integration/
├── README.md
├── .gitignore
├── requirements.txt
├── src/
│   ├── trapezoidal.py
│   ├── serial.py
│   ├── parallel.py
│   └── race_condition_demo.py
├── scripts/
│   ├── run_benchmarks.py
│   └── plot_results.py
├── tests/
│   └── test_trapezoidal.py
├── results/
│   ├── assignment_measurements.csv
│   ├── README.md
│   └── figures/
└── docs/
    ├── report.tex
    └── report.pdf
```

## Requirements

- Python 3.10 or newer
- Matplotlib (only needed to regenerate figures)

The numerical implementations and unit tests use only the Python standard
library.

## Setup

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the programs

Run the serial version with one million subintervals:

```bash
python -m src.serial 1000000
```

Run the safe threaded version with four workers:

```bash
python -m src.parallel 1000000 --threads 4
```

Run the intentionally incorrect race-condition demonstration:

```bash
python -m src.race_condition_demo --intervals 100000 --threads 4
```

The race-condition program is intentionally incorrect. Use `src.parallel`
for the correct implementation.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Reproduce the performance experiments

The default experiment uses 1,000, 10,000, 100,000, and 1,000,000
subintervals with 1, 2, 4, and 8 threads. It performs one warm-up run and
then takes the median of five measured runs for each configuration.

```bash
python scripts/run_benchmarks.py --repeats 5
```

The command writes:

- `results/benchmark_results.csv`
- `results/benchmark_metadata.json`

Regenerate the plots from those results:

```bash
python scripts/plot_results.py --input results/benchmark_results.csv
```

To regenerate the plots from the original assignment measurements instead:

```bash
python scripts/plot_results.py --input results/assignment_measurements.csv
```

## Results from the supplied assignment workbook

The original workbook records one execution-time measurement per
configuration. The following table summarizes the one-million-interval case.
Efficiency is calculated as `speedup / thread_count`.

| Threads | Recorded time (s) | Speedup | Efficiency |
|---:|---:|---:|---:|
| 1 | 0.207138 | 1.0000 | 100.00% |
| 2 | 0.198052 | 1.0459 | 52.29% |
| 4 | 0.199664 | 1.0374 | 25.94% |
| 8 | 0.211132 | 0.9811 | 12.26% |

**Data note:** the execution times and speedups are retained from the supplied
Excel workbook. The workbook's 8-thread efficiency values were incorrectly
divided by 4; they are corrected in `assignment_measurements.csv` using
`efficiency = speedup / threads`. The original files do not specify the
hardware environment and contain one timing per configuration. Treat these
as the original assignment measurements, not as repeated-run benchmark
statistics. Use the benchmark script to collect fresh measurements on your
own machine.

## Performance interpretation

The measurements show only small changes relative to the serial baseline.
The two- and four-thread cases are slightly faster in the supplied
one-million-interval run, while the eight-thread case is slower. These
measurements do not demonstrate scalable CPU-bound parallelism. Python's GIL
and thread-management overhead help explain why increasing the thread count
does not guarantee lower execution time.

## Report

- [LaTeX source](docs/report.tex)
- [PDF report](docs/report.pdf)

To rebuild the PDF after editing the report, use a LaTeX installation with
`pdflatex`:

```bash
cd docs
pdflatex -interaction=nonstopmode report.tex
pdflatex -interaction=nonstopmode report.tex
```

The checked-in PDF and figures document the original workbook measurements.
If you collect new benchmark results, regenerate the figures, update the
numerical tables and discussion in `docs/report.tex`, and then rebuild the PDF
before committing the refreshed report.

## Portfolio description

**Thread-Based Numerical Integration | Python, ThreadPoolExecutor,
Concurrency, Race Conditions, Synchronization, Benchmarking**

Implemented serial and multithreaded numerical integration using the
composite Trapezoidal Rule; analyzed race conditions, safe aggregation,
Python's GIL, numerical error, speedup, and parallel efficiency.
