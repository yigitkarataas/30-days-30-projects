# Carbon Budget Checker

Portfolio project 13 · 2026-12-30

## Problem

Energy teams often have interval electricity readings and an emissions factor for each interval, but need a quick, reproducible check against a daily or campaign carbon budget. This command-line tool converts each interval to kilograms of CO2e, reports the total and remaining budget, and returns a non-zero exit code when the budget is exceeded.

## Setup and usage

Python 3.10+ is required. The project uses only the standard library and includes synthetic data.

```sh
python3 budget.py example.csv --budget-kg 2.5
python3 -m unittest -v
```

The example produces `2.46` kg CO2e and stays within the `2.5` kg budget. Use the exit code in a CI job or scheduled data check.

## Input and output

The CSV must contain `interval`, `kwh`, and `emission_factor_g_per_kwh`. Consumption and factors must be non-negative. Factors can vary by interval to represent a changing grid mix or a verified supplier factor. Output is JSON with total emissions, remaining budget, a boolean status, and per-interval values.

## Design and limits

Emissions are calculated as `kwh × grams_per_kwh ÷ 1000`. The tool is deterministic and keeps the raw interval labels, but it does not fetch factors, infer missing data, model uncertainty, or claim that a factor is a lifecycle assessment. It assumes the input has already been quality-checked and that all rows use the same CO2e scope and units.

## License and AI assistance

MIT. The implementation, synthetic example, documentation, and tests were prepared with ChatGPT assistance and reviewed by running the included test suite.

