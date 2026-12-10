#!/usr/bin/env python3
"""Estimate monthly capacity and cash separately, without assuming time saved equals cash."""
import argparse
import json
import math
from pathlib import Path

REQUIRED = {'eligible_cases', 'adoption', 'before_minutes', 'after_minutes',
            'variable_per_use', 'fixed_monthly', 'setup_cost', 'currency'}
OPTIONAL = {'cash_per_hour'}


def estimate(case):
    if not isinstance(case, dict) or not REQUIRED <= case.keys() or case.keys() - REQUIRED - OPTIONAL:
        raise ValueError('Supply exactly ' + ', '.join(sorted(REQUIRED)) + ' and optionally cash_per_hour')
    if not isinstance(case['currency'], str) or not case['currency'].strip():
        raise ValueError('currency required')
    for k, x in case.items():
        if k == 'currency' or (k == 'cash_per_hour' and x is None):
            continue
        if type(x) not in (int, float) or not math.isfinite(x) or x < 0:
            raise ValueError('expected a non-negative finite number for ' + k)
    if case['adoption'] > 1 or type(case['eligible_cases']) is not int:
        raise ValueError('use adoption in [0,1] and an integer eligible_cases')
    uses = case['eligible_cases'] * case['adoption']
    hours = uses * (case['before_minutes'] - case['after_minutes']) / 60
    run = uses * case['variable_per_use'] + case['fixed_monthly']
    rate, setup = case.get('cash_per_hour'), case['setup_cost']
    net = None if rate is None else hours * rate - run
    year_cost = setup + 12 * run
    result = dict(currency=case['currency'], monthly_uses=uses, hours_released_monthly=hours,
                  operating_cost_monthly=run, net_cash_monthly=net,
                  payback_months=setup / net if net is not None and net > 0 else None,
                  first_year_cash_roi=(12 * net - setup) / year_cost
                  if net is not None and year_cost > 0 else None)
    if any(not math.isfinite(x) for x in result.values() if isinstance(x, float)):
        raise ValueError('values outside numerical range')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario', type=Path, help='JSON scenario, see assets/pilot.json')
    try:
        print(json.dumps(estimate(json.loads(parser.parse_args().scenario.read_text(encoding='utf-8'))),
                         ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))
