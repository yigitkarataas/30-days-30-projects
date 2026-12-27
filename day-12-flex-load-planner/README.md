# Flex Load Planner

Portfolio project 12 · 2026-12-27

## Problem

A facility with rooftop solar and time-of-use electricity prices needs to decide when to run flexible devices such as a pump or water heater. Running at the lowest tariff alone can miss periods with sufficient solar production or breach a grid import limit. This command-line tool finds a minimum-cost schedule for every required job, using the expected baseline load, solar output, and tariff per interval.

## Setup and usage

Use Python 3.10 or later. No third-party dependencies or credentials are required. From this directory:

```sh
python3 planner.py example.json
python3 -m unittest -v
```

The bundled scenario is synthetic. The result schedules the pump in slot 1 and the heater in slots 2 and 3. It reports a projected baseline cost of 0.2340 currency units and a total cost of 0.4320, with a peak grid import of 1,100 W.

## Input and output

- Set `slot_minutes` to an integer from 1 to 60 and `grid_cap_w` to the maximum permitted import.
- Provide 1 to 96 consecutive slots with integer `baseline_w`, `solar_w`, and `price_cents_per_kwh`. Use one consistent currency.
- Provide 1 to 8 jobs with a unique `id`, integer `power_w` and `duration_slots`, and a zero-based window from `earliest_slot` through the slot preceding `end_before_slot`. Each job starts once and runs uninterrupted.
- Output stop indices are exclusive. Cost strings use currency units and four decimal places. The planner also reports peak import and an interval-by-interval import profile. Exit codes are 0 for success, 1 for a valid but infeasible scenario, and 2 for invalid input.

## Design and limits

Grid import per slot is baseline load plus scheduled load minus solar, floored at zero. The planner precomputes each feasible job placement and its incremental import cost, then searches by slot and remaining job set using dynamic programming. It compares integer costs before formatting the result. For equal costs, it prefers earlier starts and breaks simultaneous-start ties by job ID. For T slots and J jobs, worst-case search work is proportional to T × J × 2^J transitions.

The model assumes one flexible device at a time, constant power inside each slot, known forecasts, nonnegative import rates, and zero compensation for exports. The cap applies to the modeled interval load. Battery dispatch, export credits, demand charges, and uncertainty are outside the model.

## License and AI assistance

MIT. The implementation, synthetic scenario, documentation, and tests were prepared with ChatGPT assistance. Verification covers the included synthetic inputs and deterministic tests.
