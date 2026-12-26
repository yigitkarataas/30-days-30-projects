"""Compatibility gate for a simple JSON record field contract."""
import json
import sys


def check(old, new):
    # New producers must still be readable by consumers of the old contract.
    issues=[]
    for field,spec in sorted(old.items()):
        if field not in new:
            if spec['required']:
                issues.append({'field':field,'reason':'removed required field'})
            continue
        next_spec=new[field]
        if spec['type']!=next_spec['type']:
            issues.append({'field':field,'reason':'changed type'})
        if spec['required'] and not next_spec['required']:
            issues.append({'field':field,'reason':'required field became optional'})
        if not spec.get('nullable',False) and next_spec.get('nullable',False):
            issues.append({'field':field,'reason':'field became nullable'})
    added=sorted(new.keys()-old.keys())
    return {'backward_reader_compatible':not issues,'breaking_changes':issues,'added_fields':added}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(check(**json.load(f)), indent=2))
