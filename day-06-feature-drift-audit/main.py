"""Measure categorical drift using smoothed population stability index."""
import json
import math
import sys
from collections import Counter


def drift(reference, current, alpha=0.5, threshold=0.2):
    if not reference or not current or not math.isfinite(alpha) or alpha <= 0 or threshold < 0:
        raise ValueError('invalid samples or parameters')
    a,b = Counter(reference),Counter(current)
    categories = sorted(a.keys() | b.keys())
    pa = len(reference)+alpha*len(categories)
    pb = len(current)+alpha*len(categories)
    parts = {}
    for category in categories:
        p,q = (a[category]+alpha)/pa,(b[category]+alpha)/pb
        parts[category] = (q-p)*math.log(q/p)
    psi = sum(parts.values())
    return {'psi':psi, 'flagged':psi >= threshold, 'contributions':parts,
            'novel_categories':sorted(b.keys()-a.keys())}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(drift(**json.load(f)), indent=2))
