"""Compute a location-based electricity emissions inventory from supplied factors."""
import json
import math
import sys
from collections import defaultdict


def inventory(records, factors, budget_kg):
    if not math.isfinite(budget_kg) or budget_kg < 0:
        raise ValueError('invalid budget')
    totals = defaultdict(float)
    for row in records:
        kwh = row['kwh']
        factor = factors[row['region']]
        if not all(math.isfinite(x) and x >= 0 for x in (kwh, factor)):
            raise ValueError('invalid electricity or factor')
        totals[row['site']] += kwh*factor
    total = sum(totals.values())
    return {'site_kgco2e':dict(sorted(totals.items())), 'total_kgco2e':total,
            'budget_kgco2e':budget_kg, 'remaining_kgco2e':budget_kg-total,
            'over_budget':total > budget_kg}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(inventory(**json.load(f)), indent=2))
