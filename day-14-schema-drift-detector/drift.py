"""Compare the inferred shape of two JSON Lines datasets."""

import argparse
import json
from pathlib import Path


def kind(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int) and not isinstance(value, bool):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "unknown"


def infer(path):
    schema = {}
    with Path(path).open(encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_no} is not valid JSON") from exc
            if not isinstance(row, dict):
                raise ValueError(f"line {line_no} must contain a JSON object")
            for key, value in row.items():
                schema.setdefault(key, set()).add(kind(value))
    return {key: sorted(types) for key, types in sorted(schema.items())}


def compare(before, after):
    changes = []
    for key in sorted(set(before) | set(after)):
        if key not in before:
            changes.append({"field": key, "change": "added", "breaking": False, "after": after[key]})
        elif key not in after:
            changes.append({"field": key, "change": "removed", "breaking": True, "before": before[key]})
        elif before[key] != after[key]:
            changes.append({"field": key, "change": "type_changed", "breaking": True,
                            "before": before[key], "after": after[key]})
    return {"breaking": any(item["breaking"] for item in changes), "changes": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        result = compare(infer(args.before), infer(args.after))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps(result, indent=2))
    return 1 if result["breaking"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

