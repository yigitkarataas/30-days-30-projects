"""Reconcile two streams of event records by ID, independent of arrival order."""
import json
import sys


def index(records):
    result = {}
    for row in records:
        key = row['id']
        if key in result:
            raise ValueError(f'duplicate event id: {key}')
        result[key] = row
    return result


def reconcile(source, target):
    a, b = index(source), index(target)
    common = a.keys() & b.keys()
    changed = [k for k in sorted(common) if a[k] != b[k]]
    return {'missing': sorted(a.keys() - b.keys()),
            'unexpected': sorted(b.keys() - a.keys()),
            'changed': changed, 'matched': len(common) - len(changed)}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        payload = json.load(f)
    print(json.dumps(reconcile(payload['source'], payload['target']), indent=2))
