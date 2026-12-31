# Schema Drift Detector

Portfolio project 14 · 2026-12-31

## Problem

Data pipelines can keep running while an upstream JSON payload silently changes. This small command-line tool compares two JSON Lines snapshots, infers the observed type set for each top-level field, and reports added, removed, and type-changed fields. It exits non-zero only for breaking changes, making it useful as a lightweight data contract gate.

## Setup and usage

Python 3.10+ is required. There are no third-party dependencies or credentials.

```sh
python3 drift.py before.jsonl after.jsonl
python3 -m unittest -v
```

The bundled example adds a `region` field, so the command exits successfully and reports a non-breaking change.

## Design and limits

The detector samples every non-empty line and treats a field as breaking when it disappears or its observed type set changes. Added fields are non-breaking by default. `null` is retained as a distinct observed type, and mixed values are surfaced instead of silently coerced. The implementation handles top-level JSON objects only, does not claim a full formal schema, and cannot detect changes absent from the supplied snapshots.

## License and AI assistance

MIT. The implementation, synthetic JSONL snapshots, documentation, and tests were prepared with ChatGPT assistance and verified with the included test suite.

