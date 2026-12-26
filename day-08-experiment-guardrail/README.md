# Experiment Guardrail

Evaluate a fixed-horizon two-arm conversion experiment using a Newcombe hybrid score interval derived from Wilson intervals. Compare the absolute conversion lift with preselected practical thresholds before considering rollout.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Input counts must be independent randomized units and unique conversions. Default z=1.96 gives an approximately 95% interval. This is not a sequential-testing adjustment; repeated peeking, multiple metrics, and interference invalidate the interpretation. A rollout still requires other guardrails.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
