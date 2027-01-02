"""Redact common secrets and personal identifiers from text logs."""

import argparse
import json
import re
from pathlib import Path


PATTERNS = {
    "email": re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b"),
    "ipv4": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    "bearer_token": re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]+", re.IGNORECASE),
    "api_key": re.compile(r"\b(?:api[_-]?key|token|secret)\s*[:=]\s*[^\s,;]+", re.IGNORECASE),
}


def redact(text):
    counts = {name: 0 for name in PATTERNS}
    result = text
    for name, pattern in PATTERNS.items():
        result, count = pattern.subn(lambda match: f"<{name.upper()}>", result)
        counts[name] += count
    return result, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        text = args.input.read_text(encoding="utf-8")
        clean, counts = redact(text)
        if args.output:
            args.output.write_text(clean, encoding="utf-8")
        else:
            print(clean, end="")
    except OSError as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps({"redactions": counts, "total": sum(counts.values())}), file=__import__("sys").stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

