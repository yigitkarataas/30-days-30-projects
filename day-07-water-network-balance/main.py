"""Compute daily water balance and screen measurement uncertainty."""
import json
import math
import sys


def balance(zones, tolerance_m3=0):
    if not math.isfinite(tolerance_m3) or tolerance_m3 < 0:
        raise ValueError('invalid tolerance')
    output = {}
    for row in zones:
        key = row['zone']
        if key in output:
            raise ValueError('duplicate zone')
        inflow, billed, authorized, storage = (row[x] for x in ('inflow_m3','billed_m3','authorized_unbilled_m3','storage_change_m3'))
        if not all(math.isfinite(x) for x in (inflow,billed,authorized,storage)) or min(inflow,billed,authorized)<0:
            raise ValueError('invalid volumes')
        residual = inflow-billed-authorized-storage
        output[key] = {'unaccounted_m3':residual, 'fraction_of_inflow':residual/inflow if inflow else None,
                       'flag': 'negative_balance' if residual < -tolerance_m3 else 'investigate_loss' if residual > tolerance_m3 else 'within_tolerance'}
    return output


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(balance(**json.load(f)), indent=2))
