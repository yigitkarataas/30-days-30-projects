"""Check whether interval electricity use stays within a carbon budget."""

import argparse
import csv
import json
from pathlib import Path


def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    required = {"interval", "kwh", "emission_factor_g_per_kwh"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError("CSV must contain interval,kwh,emission_factor_g_per_kwh")
    parsed = []
    for row in rows:
        try:
            kwh = float(row["kwh"])
            factor = float(row["emission_factor_g_per_kwh"])
        except (TypeError, ValueError) as exc:
            raise ValueError("kwh and emission_factor_g_per_kwh must be numbers") from exc
        if kwh < 0 or factor < 0:
            raise ValueError("kwh and emission_factor_g_per_kwh must be non-negative")
        parsed.append({"interval": row["interval"], "kwh": kwh, "factor": factor})
    return parsed


def assess(rows, budget_kg):
    if budget_kg < 0:
        raise ValueError("budget_kg must be non-negative")
    details = []
    total = 0.0
    for row in rows:
        kg = row["kwh"] * row["factor"] / 1000
        total += kg
        details.append({"interval": row["interval"], "emissions_kg": round(kg, 6)})
    return {
        "budget_kg": round(budget_kg, 6),
        "emissions_kg": round(total, 6),
        "remaining_kg": round(budget_kg - total, 6),
        "within_budget": total <= budget_kg,
        "intervals": details,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--budget-kg", type=float, required=True)
    args = parser.parse_args()
    try:
        result = assess(load_rows(args.csv_path), args.budget_kg)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps(result, indent=2))
    return 0 if result["within_budget"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

