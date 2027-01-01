# Rolling Anomaly Monitor

Portfolio project 15 · 2027-01-01

## Problem

Operational metrics often need a small, explainable first-pass alert before a heavier forecasting system is justified. This command-line tool reads a timestamped CSV, compares each value with a rolling median of recent values, and flags large deviations using a median absolute deviation style score.

## Setup and usage

Python 3.10+ is required. The project uses only the standard library.

```sh
python3 monitor.py example.csv
python3 -m unittest -v
```

The synthetic example flags the 60-unit spike at 13:00 and exits with status 1, which is suitable for a simple monitoring job.

## Design and limits

For each point, the previous `window` observations form the baseline. The baseline is their median; the scale is the median absolute deviation from that baseline. A constant history gets a zero scale, so only a different value is flagged. This is intentionally transparent and robust to a few extreme observations, but it assumes ordered, regularly interpreted rows and does not model seasonality, missing intervals, trends, or correlated metrics.

## License and AI assistance

MIT. The implementation, synthetic data, documentation, and tests were prepared with ChatGPT assistance and verified with the included test suite.

