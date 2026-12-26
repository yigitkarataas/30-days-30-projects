"""Monthly cohort retention using distinct active users by calendar month."""
import json
import sys
from collections import defaultdict
from datetime import date


def month_index(value):
    d = date.fromisoformat(value)
    return d.year*12+d.month-1


def retention(events, observation_end):
    end = month_index(observation_end)
    activity = defaultdict(set)
    for e in events:
        m = month_index(e['date'])
        if m > end or date.fromisoformat(e['date']) > date.fromisoformat(observation_end):
            raise ValueError('activity after observation end')
        activity[e['user']].add(m)
    cohorts = defaultdict(list)
    for months in activity.values():
        cohorts[min(months)].append(months)
    result = {}
    for start, users in sorted(cohorts.items()):
        result[f'{start//12:04d}-{start%12+1:02d}'] = {
            'size': len(users), 'retention':[sum(start+i in u for u in users)/len(users) for i in range(end-start+1)]}
    return result


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(retention(**json.load(f)), indent=2))
