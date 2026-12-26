"""Evaluate endpoint service-level objectives from request observations."""
import json
import math
import sys
from collections import defaultdict


def audit(requests, latency_limit_ms=300, availability_target=0.99):
    if latency_limit_ms < 0 or not 0 <= availability_target <= 1:
        raise ValueError('invalid SLO')
    groups = defaultdict(list)
    for item in requests:
        if item['latency_ms'] < 0 or not math.isfinite(item['latency_ms']):
            raise ValueError('invalid latency')
        groups[item['endpoint']].append(item)
    result = {}
    for endpoint, rows in sorted(groups.items()):
        latencies = sorted(r['latency_ms'] for r in rows)
        n = len(rows)
        p95 = latencies[math.ceil(.95*n)-1]
        errors = sum(not 200 <= r['status'] < 500 for r in rows)
        availability = (n-errors)/n
        result[endpoint] = {'requests':n, 'p95_ms':p95, 'availability':availability,
                            'error_budget_remaining_requests':math.floor(n*(1-availability_target)+1e-9)-errors,
                            'slo_pass':p95 <= latency_limit_ms and availability >= availability_target}
    return result


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(audit(**json.load(f)), indent=2))
