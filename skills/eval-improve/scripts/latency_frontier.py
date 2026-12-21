#!/usr/bin/env python3
"""Pair trial IDs before comparing end-to-end waits under a predeclared quality floor."""
import argparse
import json
import math
from pathlib import Path


def number(x):
    if type(x) not in (int,float) or not math.isfinite(x) or x<0:
        raise ValueError('expected a finite nonnegative measurement')
    return x


def summary(records):
    if not isinstance(records,list) or not records:
        raise ValueError('a nonempty trial list is required')
    trials = {}
    for row in records:
        if not isinstance(row,dict):
            raise ValueError('invalid trial')
        key = row['trial_id']
        if not isinstance(key,str) or not key.strip() or key in trials:
            raise ValueError('missing or repeated trial ID')
        state = row['outcome']
        if state not in ('pass','fail','error','timeout'):
            raise ValueError('unknown outcome')
        cost = row.get('cost')
        trials[key] = (state,number(row['end_to_end_ms']), None if cost is None else number(cost))
    waits = sorted(v[1] for v in trials.values())
    n = len(trials)
    costs = [v[2] for v in trials.values()]
    return trials,dict(n=n,accuracy=sum(v[0]=='pass' for v in trials.values())/n,
        errors=sum(v[0] in ('error','timeout') for v in trials.values()),
        p95_end_to_end_ms=waits[math.ceil(n*0.95)-1],
        total_cost=None if None in costs else math.fsum(costs))


def compare(data):
    if not isinstance(data,dict):
        raise ValueError('expected an evaluation object')
    floor = number(data['accuracy_floor'])
    if floor>1:
        raise ValueError('accuracy_floor must be between zero and one')
    a,baseline = summary(data['baseline'])
    b,candidate = summary(data['candidate'])
    if a.keys()!=b.keys():
        raise ValueError('pair the same case and repeat IDs in both arms')
    blockers = []
    if candidate['accuracy'] < floor:
        blockers.append('below_quality_floor')
    if candidate['accuracy'] < baseline['accuracy']:
        blockers.append('accuracy_regression')
    if candidate['errors'] > baseline['errors']:
        blockers.append('additional_errors')
    if candidate['p95_end_to_end_ms'] >= baseline['p95_end_to_end_ms']:
        blockers.append('no_tail_improvement')
    if None in (baseline['total_cost'],candidate['total_cost']):
        blockers.append('incomplete_cost')
    elif candidate['total_cost'] > baseline['total_cost']:
        blockers.append('higher_cost')
    return dict(status='hold' if blockers else 'candidate_for_validation',
        baseline=baseline,candidate=candidate,accuracy_floor=floor,blockers=blockers,
        lost_passes=sorted(k for k in a if a[k][0]=='pass' and b[k][0]!='pass'),
        gained_passes=sorted(k for k in a if a[k][0]!='pass' and b[k][0]=='pass'),
        scope='Observed paired trials only. Nearest-rank p95 includes full failure waits. No significance test.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args = parser.parse_args()
    try:
        result = compare(json.loads(args.input.read_text(encoding='utf-8')))
    except (KeyError,OSError,OverflowError,ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2,allow_nan=False))
    return int(bool(result['blockers']))


if __name__=='__main__':
    raise SystemExit(main())
