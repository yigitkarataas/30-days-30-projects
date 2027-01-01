"""Flag unusual values in a timestamped CSV using a rolling median baseline."""

import argparse
import csv
import json
from pathlib import Path


def load(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or not {"timestamp", "value"}.issubset(rows[0]):
        raise ValueError("CSV must contain timestamp,value")
    result = []
    for row in rows:
        try:
            value = float(row["value"])
        except (TypeError, ValueError) as exc:
            raise ValueError("value must be numeric") from exc
        result.append((row["timestamp"], value))
    return result


def median(values):
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def detect(rows, window=3, threshold=3.0):
    if window < 2 or threshold <= 0:
        raise ValueError("window must be at least 2 and threshold must be positive")
    values = [value for _, value in rows]
    findings = []
    for index, (timestamp, value) in enumerate(rows):
        start = max(0, index - window)
        history = values[start:index]
        if len(history) < 2:
            continue
        baseline = median(history)
        deviations = sorted(abs(item - baseline) for item in history)
        scale = median(deviations)
        score = 0.0 if scale == 0 and value == baseline else (float("inf") if scale == 0 else abs(value - baseline) / scale)
        if score >= threshold:
            findings.append({"index": index, "timestamp": timestamp, "value": value,
                             "baseline": baseline, "score": round(score, 4)})
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--window", type=int, default=3)
    parser.add_argument("--threshold", type=float, default=3.0)
    args = parser.parse_args()
    try:
        result = detect(load(args.csv_path), args.window, args.threshold)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps({"anomalies": result, "count": len(result)}, indent=2))
    return 1 if result else 0


if __name__ == "__main__":
    raise SystemExit(main())

