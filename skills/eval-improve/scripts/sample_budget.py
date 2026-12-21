#!/usr/bin/env python3
"""Audit repeated attempts for a declared task set. Reads local records only."""
import argparse
import json
from math import comb
from pathlib import Path


def pass_at_k(n, correct, k):
    """Probability of at least one pass in a uniform k-subset of n completed samples."""
    if any(type(x) is not int for x in (n,correct,k)) or not (1 <= k <= n and 0 <= correct <= n):
        raise ValueError('expected 1 <= k <= n and 0 <= correct <= n')
    if n-correct < k:
        return 1.0
    return (comb(n,k)-comb(n-correct,k))/comb(n,k)


def audit(plan):
    if not isinstance(plan,dict):
        raise ValueError('expected a JSON object')
    tasks, budgets = plan.get('tasks'), plan.get('k')
    attempts, variants = plan.get('attempts_per_task'), plan.get('variants')
    if not isinstance(tasks,list) or not tasks or any(not isinstance(t,str) or not t.strip() for t in tasks) or len(set(tasks)) != len(tasks):
        raise ValueError('provide unique nonempty task IDs')
    if type(attempts) is not int or attempts < 1:
        raise ValueError('invalid attempts_per_task')
    if (not isinstance(budgets,list) or not budgets or
            any(type(k) is not int or not 1 <= k <= attempts for k in budgets) or len(set(budgets)) != len(budgets)):
        raise ValueError('provide unique k values within the declared budget')
    if not isinstance(variants,dict) or not variants:
        raise ValueError('missing variants')
    summary={}
    for name, observations in variants.items():
        if not isinstance(name,str) or not name.strip() or not isinstance(observations,dict) or set(observations)!=set(tasks):
            raise ValueError('each variant needs exactly the declared tasks')
        incomplete={}
        rows={}
        for task in tasks:
            outcomes=observations[task]
            if (not isinstance(outcomes,list) or len(outcomes)>attempts or
                    any(v not in ('pass','fail','error','unscored') for v in outcomes)):
                raise ValueError(f'invalid outcomes for {name}/{task}')
            issues={'missing':attempts-len(outcomes),'error':outcomes.count('error'),'unscored':outcomes.count('unscored')}
            if any(issues.values()):
                incomplete[task]=issues
                continue
            correct=outcomes.count('pass')
            rows[task]={'first_pass':int(outcomes[0]=='pass'),'passes':correct,
                        'pass_at_k':{str(k):pass_at_k(attempts,correct,k) for k in budgets}}
        aggregate=None
        if not incomplete:
            aggregate={'first_attempt_rate':sum(row['first_pass'] for row in rows.values())/len(tasks),
                       'pass_at_k':{str(k):sum(r['pass_at_k'][str(k)] for r in rows.values())/len(tasks)
                                    for k in budgets}}
        summary[name]={'complete_tasks':len(rows),'unresolved':incomplete,'tasks':rows,'aggregate':aggregate}
    return {'status':'incomplete' if any(v['unresolved'] for v in summary.values()) else 'complete',
            'task_count':len(tasks),'attempts_per_task':attempts,'k':budgets,'variants':summary,
            'scope':'Equal task weights. pass@k estimates any pass among k distinct samples. No model or grader calls.'}


def parse_unique(pairs):
    obj={}
    for key,value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key '+key)
        obj[key]=value
    return obj


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args=parser.parse_args()
    try:
        result=audit(json.loads(args.input.read_text(encoding='utf-8'),object_pairs_hook=parse_unique))
    except (OSError,ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result['status']=='complete' else 1


if __name__=='__main__':
    raise SystemExit(main())
