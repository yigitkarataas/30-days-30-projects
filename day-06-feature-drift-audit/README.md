# Feature Drift Audit

Compare categorical distributions from reference and current feature samples using population stability index (PSI). Symmetric pseudocount smoothing avoids undefined logs on novel or disappearing categories. Per-category contributions highlight shifts to investigate.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Inputs are non-empty arrays of category strings, smoothing, and a threshold. Output is PSI, a flag, contributions, and novel categories. Thresholds are configurable heuristics, not statistical proof of model deterioration.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
