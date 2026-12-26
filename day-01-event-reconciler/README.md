# Event Reconciler

Compare upstream and downstream event snapshots to identify dropped, unexpected, and changed events. Useful for auditing CDC and ingestion jobs. The comparison is order-independent; duplicate IDs are rejected instead of silently overwriting records.

Run: `python main.py example.json`; test: `python -m unittest -v`. Python 3.10+, standard library only. Input: two arrays of JSON objects with unique string `id` values. Output: sorted lists of differences and a match count. Complexity: linear indexing plus sorting differences. Holds both snapshots in memory; not a streaming large-scale reconciliation service.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
