# LLM Budget Planner

Estimate request costs for a workload portfolio using Decimal arithmetic, distinct input/output prices, and explicitly cached input tokens. Compare the estimated total to a user-supplied spending ceiling.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Prices are in any consistent currency per million tokens, provided by the caller. Output decimal strings preserve exact arithmetic. Example rates are fictional, not live prices; excludes other service fees, retries, and taxes.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
