# SLA Latency Auditor

Summarize endpoint-level request telemetry, nearest-rank p95 latency, availability, and the remaining error budget in request counts. The default availability definition treats 5xx and non-HTTP-success-class status values outside 200–499 as failures; customize the explicit policy for your service. A negative budget means the target is exceeded.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Input JSON specifies requests and optional SLO thresholds. Output is grouped by endpoint. Request-weighted observations only; no time-weighting or histogram correction.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
