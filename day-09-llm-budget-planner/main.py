"""Estimate LLM workload costs under user-supplied token pricing."""
import json
import sys
from decimal import Decimal


def d(value):
    result=Decimal(str(value))
    if not result.is_finite() or result<0:
        raise ValueError('non-negative finite values required')
    return result


def estimate(workloads, rates, budget):
    total=Decimal(0)
    details=[]
    for w in workloads:
        r=rates[w['model']]
        calls=d(w['calls']); inp=d(w['input_tokens']); out=d(w['output_tokens'])
        cached=d(w.get('cached_input_tokens',0))
        if cached>inp:
            raise ValueError('cached tokens exceed input')
        cost=calls*((inp-cached)*d(r['input_per_million'])+cached*d(r.get('cached_per_million',r['input_per_million']))+out*d(r['output_per_million']))/1_000_000
        total+=cost
        details.append({'name':w['name'],'cost':str(cost)})
    limit=d(budget)
    return {'workloads':details,'total':str(total),'remaining':str(limit-total),'over_budget':total>limit}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(estimate(**json.load(f)), indent=2))
