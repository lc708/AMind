#!/usr/bin/env python3
"""Validate matched evaluation editions and an optional prospective result ledger."""
import argparse
from datetime import datetime
import json
from pathlib import Path

FIELDS=('benchmark','edition','split','answer_key','grader','budget')


def label(value):
    if not isinstance(value,str) or not value.strip() or value!=value.strip():
        raise ValueError('expected an explicit, trimmed identifier')
    return value


def timestamp(s):
    value=datetime.fromisoformat(label(s).replace('Z','+00:00'))
    if value.tzinfo is None:
        raise ValueError('explicit UTC offset required')
    return value


def cases(arm):
    if not isinstance(arm,dict) or not isinstance(arm.get('case_ids'),list) or not arm['case_ids']:
        raise ValueError('each arm needs a nonempty case_ids list')
    for key in FIELDS:
        label(arm.get(key))
    ids={label(k) for k in arm['case_ids']}
    if len(ids)!=len(arm['case_ids']):
        raise ValueError('repeated case ID in one arm')
    return ids


def review(data):
    if not isinstance(data,dict):
        raise ValueError('expected a comparison record')
    a,b=data.get('baseline'),data.get('candidate')
    left,right=cases(a),cases(b)
    issues=[k+'_mismatch' for k in FIELDS if a[k]!=b[k]]
    if left!=right:
        issues.append('case_population_mismatch')
    if 'preview' in (a['split'].casefold(),b['split'].casefold()):
        issues.append('preview_only')
    preview=data.get('preview_ids',[])
    if not isinstance(preview,list):
        raise ValueError('preview_ids must be a list')
    exposed={label(i) for i in preview}
    if len(exposed)!=len(preview):
        raise ValueError('duplicate preview ID')
    overlap=len(exposed & (left | right))
    if overlap:
        issues.append('preview_overlap')
    result=dict(baseline_n=len(left),candidate_n=len(right),paired_n=len(left & right),
                preview_overlap=overlap,prospective=None)
    if 'prospective' in data:
        ledger=data['prospective']
        if not isinstance(ledger,dict):
            raise ValueError('expected a prospective ledger')
        plan=ledger.get('registered_ids')
        rows=ledger.get('results')
        if not isinstance(plan,list) or not plan or not isinstance(rows,list):
            raise ValueError('provide registered IDs and the full result ledger')
        registered={label(k) for k in plan}
        if len(registered)!=len(plan):
            raise ValueError('duplicate registered ID')
        seen=set()
        counts=dict(correct=0,incorrect=0,abstained=0)
        for row in rows:
            if not isinstance(row,dict):
                raise ValueError('invalid ledger row')
            key=label(row.get('id'))
            if key in seen or key not in registered:
                raise ValueError('duplicate or unregistered prediction')
            seen.add(key)
            outcome=label(row.get('outcome'))
            if outcome not in counts:
                raise ValueError('unknown outcome')
            counts[outcome]+=1
            label(row.get('receipt'))
            if timestamp(row.get('locked_at'))>=timestamp(row.get('revealed_at')):
                issues.append('late_lock')
        missing=len(registered-seen)
        if missing:
            issues.append('incomplete_ledger')
        result['prospective']=dict(registered=len(registered),missing=missing,**counts)
    return dict(result,status='hold' if issues else 'inputs_consistent',issues=list(dict.fromkeys(issues)),
                scope='Declared input compatibility only. Verify independent receipts and held-out status separately.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args=parser.parse_args()
    try:
        result=review(json.loads(args.input.read_text(encoding='utf-8')))
    except (ValueError,OSError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))
    return int(bool(result['issues']))


if __name__=='__main__':
    raise SystemExit(main())
