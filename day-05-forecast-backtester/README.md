# Forecast Backtester

Benchmark naive and moving-average forecasts for sequential demand observations with rolling-origin, one-step predictions. Each forecast uses only observations already available at that step. Compare MAE and WAPE; if actual absolute total is zero WAPE is undefined.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Input: ordered numeric observations and lookback. Output: actuals, predictions, metrics and best baseline. Not a trained model, does not handle irregular intervals or seasonality.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
