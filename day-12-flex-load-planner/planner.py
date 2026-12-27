"""Plan flexible electric loads around on-site solar and time-of-use tariffs."""

import argparse
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
import json
from pathlib import Path


@dataclass(frozen=True)
class Slot:
    baseline_w: int
    solar_w: int
    price_cents_per_kwh: int


@dataclass(frozen=True)
class Job:
    id: str
    power_w: int
    duration_slots: int
    earliest_slot: int
    end_before_slot: int


def integer(obj, key, minimum, maximum):
    value = obj.get(key)
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{key} must be an integer from {minimum} to {maximum}")
    return value


def objects(obj, key, minimum, maximum):
    items = obj.get(key)
    if (not isinstance(items, list) or not minimum <= len(items) <= maximum
            or any(not isinstance(item, dict) for item in items)):
        raise ValueError(f"{key} must contain {minimum} to {maximum} objects")
    return items


def cost_units(numerator):
    # Watt-minutes times cents/kWh, converted into currency units.
    return f"{Decimal(numerator) / Decimal(6_000_000):.4f}"


def plan(data):
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    minutes = integer(data, "slot_minutes", 1, 60)
    cap = integer(data, "grid_cap_w", 0, 1_000_000_000)
    slots = [
        Slot(integer(s, "baseline_w", 0, 1_000_000_000),
             integer(s, "solar_w", 0, 1_000_000_000),
             integer(s, "price_cents_per_kwh", 0, 1_000_000))
        for s in objects(data, "slots", 1, 96)
    ]
    horizon = len(slots)
    jobs = []
    ids = set()
    for item in objects(data, "jobs", 1, 8):
        name = item.get("id")
        if not isinstance(name, str) or not name.strip() or name in ids:
            raise ValueError("job IDs must be nonempty and unique")
        duration = integer(item, "duration_slots", 1, horizon)
        earliest = integer(item, "earliest_slot", 0, horizon - 1)
        end = integer(item, "end_before_slot", 1, horizon)
        if earliest + duration > end:
            raise ValueError(f"{name}: duration exceeds available window")
        ids.add(name)
        jobs.append(Job(name, integer(item, "power_w", 1, 1_000_000_000),
                        duration, earliest, end))

    jobs.sort(key=lambda job: job.id)
    baseline_imports = [max(0, s.baseline_w - s.solar_w) for s in slots]
    if max(baseline_imports) > cap:
        return {"status": "infeasible", "reason": "baseline exceeds the grid cap"}

    baseline_cost = sum(w * s.price_cents_per_kwh * minutes
                        for w, s in zip(baseline_imports, slots))
    options = [[] for _ in slots]
    for index, job in enumerate(jobs):
        for start in range(job.earliest_slot, job.end_before_slot - job.duration_slots + 1):
            stop = start + job.duration_slots
            imports = [max(0, slots[i].baseline_w + job.power_w - slots[i].solar_w)
                       for i in range(start, stop)]
            if max(imports) > cap:
                continue
            cost = sum((import_w - baseline_imports[i]) * slots[i].price_cents_per_kwh * minutes
                       for i, import_w in enumerate(imports, start))
            options[start].append((index, stop, cost))

    @lru_cache(maxsize=None)
    def best(slot, remaining):
        if not remaining:
            return 0, ()
        if slot == horizon:
            return None
        choice = best(slot + 1, remaining)
        for index, stop, cost in options[slot]:
            bit = 1 << index
            if not remaining & bit:
                continue
            tail = best(stop, remaining ^ bit)
            if tail is not None:
                candidate = (cost + tail[0], ((slot, index),) + tail[1])
                if choice is None or candidate < choice:
                    choice = candidate
        return choice

    solution = best(0, (1 << len(jobs)) - 1)
    if solution is None:
        return {"status": "infeasible", "reason": "jobs cannot fit their windows and the grid cap"}

    extra, placements = solution
    imports = baseline_imports.copy()
    schedule = []
    for start, index in placements:
        job = jobs[index]
        stop = start + job.duration_slots
        schedule.append({"id": job.id, "start_slot": start, "stop_slot": stop})
        for i in range(start, stop):
            slot = slots[i]
            imports[i] = max(0, slot.baseline_w + job.power_w - slot.solar_w)
    return {
        "status": "ok",
        "schedule": schedule,
        "baseline_cost": cost_units(baseline_cost),
        "incremental_cost": cost_units(extra),
        "total_cost": cost_units(baseline_cost + extra),
        "incremental_grid_watt_minutes": (sum(imports) - sum(baseline_imports)) * minutes,
        "peak_grid_import_w": max(imports),
        "grid_import_w_by_slot": imports,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path, help="path to a JSON scenario")
    args = parser.parse_args()
    try:
        result = plan(json.loads(args.scenario.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        parser.exit(2, f"Error: {error}\n")
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
