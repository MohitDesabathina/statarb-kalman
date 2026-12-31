# Measurements

Run .venv/Scripts/python.exe scripts/measure.py with OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. See docs/raw.json for all sample durations, Python, NumPy and hardware metadata. Linear percentiles exclude startup and browser rendering.

30 simulations of seed 12 with 756 dates, 6 symbols, 120 screens and 504 evaluation days each. p50 510.57 ms, p95 1112.22 ms, p99 1158.59 ms.

The measurement script overwrites the [committed sample](docs/raw.json). Run it in a separate working copy to preserve the original measurements for comparison.
