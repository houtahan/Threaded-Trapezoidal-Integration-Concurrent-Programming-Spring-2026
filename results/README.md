# Experimental data

`assignment_measurements.csv` contains the measurements transcribed from the
provided Assignment 3 Excel workbook.

- The recorded approximation, absolute-error, execution-time, and speedup
  values are retained.
- Efficiency is recomputed as `speedup / number_of_threads`. The supplied
  workbook incorrectly divided the 8-thread speedup values by 4; those four
  efficiency values are corrected here.
- The supplied workbook contains one recorded timing per configuration and
  does not specify the hardware/operating-system environment. These values
  should therefore be treated as the original assignment measurements, not as
  a statistically robust benchmark.

For new measurements on your own machine, run:

```bash
python scripts/run_benchmarks.py --repeats 5
python scripts/plot_results.py --input results/benchmark_results.csv
```

The benchmark script records the environment and uses the median of repeated
runs after one warm-up run.
