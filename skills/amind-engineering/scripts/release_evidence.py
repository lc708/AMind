#!/usr/bin/env python3
"""Check normalized rollout or CLI result evidence locally. Never load plugin or model output."""
import argparse
import json
import re
from pathlib import Path


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('expected a nonempty version or evidence identifier')
    return value.strip()


def review(data):
    if not isinstance(data, dict):
        raise ValueError('expected an object')
    if data.get('kind') == 'plugin':
        latest = label(data.get('latest'))
        expected = label(data.get('target'))
        served = data.get('served')
        observed = data.get('member_observed')
        if served is not None:
            served = label(served)
        if observed is not None:
            observed = label(observed)
        if served is None or observed is None:
            decision = 'missing_evidence'
        elif served != expected:
            decision = 'target_not_served'
        elif observed != served:
            decision = 'member_version_mismatch'
        else:
            decision = 'member_verified'
        return dict(status=decision, latest_is_served=None if served is None else latest==served,
                    scope='One observed member and one target version.')
    if data.get('kind') != 'cli':
        raise ValueError('expected plugin or cli')
    version = label(data.get('version'))
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',version):
        raise ValueError('record the concrete client version')
    expected = label(data.get('expected_turn'))
    actual = data.get('result_turn')
    earlier = data.get('earlier_results', [])
    if not isinstance(earlier,list):
        raise ValueError('expected a list of earlier turn references')
    earlier = [label(v) for v in earlier]
    if actual is not None:
        actual = label(actual)
    valid = data.get('schema_valid')
    if valid is not None and type(valid) is not bool:
        raise ValueError('schema_valid must reflect an independent schema check')
    if version != '2.1.353':
        decision = 'verify_version_contract'
    elif actual is None:
        decision = 'missing_turn'
    elif actual != expected or actual in earlier:
        decision = 'turn_mismatch'
    elif data.get('structured_output') is None:
        decision = 'missing_structured_output'
    elif valid is not True:
        decision = 'schema_not_verified'
    else:
        decision = 'current_result_verified'
    return dict(status=decision, earlier_count=len(earlier),
                scope='Local turn binding and supplied schema verdict only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    args = parser.parse_args()
    try:
        result = review(json.loads(args.input.read_text(encoding='utf-8')))
    except (OSError,ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))
    return 0 if result['status'] in ('member_verified','current_result_verified') else 1


if __name__=='__main__':
    raise SystemExit(main())
