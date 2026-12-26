# Water Network Balance

Screen water distribution zones for unaccounted water, including a signed storage change and authorized unbilled use. Flags residuals above a supplied tolerance and negative balances separately for investigation.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Volumes are cubic meters over a consistent interval; positive storage change means water added to storage. A residual combines real losses, apparent losses, and measurement errors; it does not identify leakage by itself.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
