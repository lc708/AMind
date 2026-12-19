#!/usr/bin/env python3
"""Inspect normalized integration captures locally. Never invoke a tool or provider."""
import argparse
import json
from pathlib import Path


def fields(value, names):
    if not isinstance(value, dict) or set(value) != set(names.split()):
        raise ValueError('expected exactly: '+names)


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('expected a nonempty reference')
    return value


def vector(value, length, integral=True):
    if not isinstance(value, list) or len(value) != length:
        raise ValueError('invalid vector length')
    for item in value:
        if type(item) not in ((int,) if integral else (int, float)) or not 0 <= item <= 2**53-1:
            raise ValueError('expected finite nonnegative coordinates')
    return value


def vision(capture):
    """Half-open image coordinates. Processed dimensions exclude all padding."""
    fields(capture, 'crop processed padding point observed_view current_view')
    x0, y0, width, height = vector(capture['crop'], 4)
    w, h = vector(capture['processed'], 2)
    left, top, right, bottom = vector(capture['padding'], 4)
    x, y = vector(capture['point'], 2, integral=False)
    if min(width, height, w, h) <= 0:
        raise ValueError('empty crop or processed image')
    if label(capture['observed_view']) != label(capture['current_view']):
        return {'status': 'recapture', 'reason': 'view_changed'}
    if x >= w+left+right or y >= h+top+bottom:
        return {'status': 'rejected', 'reason': 'outside_canvas'}
    if not (left <= x < left+w and top <= y < top+h):
        return {'status': 'rejected', 'reason': 'padding'}
    source = [x0 + (x-left)*width/w, y0 + (y-top)*height/h]
    if not (x0 <= source[0] < x0+width and y0 <= source[1] < y0+height):
        return {'status': 'rejected', 'reason': 'outside_crop'}
    return {'status': 'mapped', 'source_point': source,
            'scope': 'Continuous source pixels only. Recheck the view and target before acting.'}


def thread(capture):
    """Review a continuation failure against an application-owned operation ledger."""
    fields(capture, 'event expected_context actual_context history_complete replayed tool_ids effects')
    event = capture['event']
    if event not in ('thread_not_found', 'thread_unsupported_request', 'thread_already_continued',
                     'thread_continue_in_flight', 'timeout', 'stream_interrupted'):
        raise ValueError('unrecognized continuation event')
    if any(type(capture[name]) is not bool for name in ('history_complete', 'replayed')):
        raise ValueError('history_complete and replayed must be booleans')
    ids, ledger = capture['tool_ids'], capture['effects']
    if not isinstance(ids, list) or not isinstance(ledger, list):
        raise ValueError('tool_ids and effects must be lists')
    expected = {label(t) for t in ids}
    if len(ids) != len(expected):
        raise ValueError('duplicate tool ID')
    seen, reuse, pending = set(), [], []
    for record in ledger:
        fields(record, 'tool_id state result_ref')
        key = label(record['tool_id'])
        if key in seen or key not in expected:
            raise ValueError('duplicate or unexpected effect')
        seen.add(key)
        if record['state'] not in ('committed', 'failed', 'unknown', 'pending'):
            raise ValueError('unrecognized effect state')
        if record['state'] in ('unknown', 'pending') or record['result_ref'] is None:
            pending.append(key)
        else:
            label(record['result_ref'])
            reuse.append(key)
    unresolved = sorted(set(pending) | (expected-seen))
    if label(capture['expected_context']) != label(capture['actual_context']):
        return {'status': 'stop_context_mismatch', 'retry': False}
    if unresolved or event in ('timeout', 'stream_interrupted', 'thread_continue_in_flight', 'thread_already_continued'):
        status = 'reconcile'
    elif not capture['history_complete']:
        status = 'restore_history'
    elif capture['replayed'] or event == 'thread_unsupported_request':
        status = 'review_stateless_fallback'
    else:
        status = 'review_full_history_replay'
    return {'status': status, 'missing_or_unresolved': unresolved, 'preserve_recorded_results': sorted(reuse),
            'retry': False, 'scope': 'Review only. No request sent or previous tool effect repeated.'}


def outcomes(capture):
    """Keep forward fixes, reverts and incomplete observation windows distinct."""
    fields(capture, 'cohort window_days changes')
    cohort = label(capture['cohort'])
    window, changes = capture['window_days'], capture['changes']
    if type(window) is not int or window < 1 or not isinstance(changes, list) or not changes:
        raise ValueError('expected positive observation window and nonempty change population')
    seen, unknown, reverts, fixes = set(), [], set(), set()
    for change in changes:
        fields(change, 'id observed_days reverted forward_fix')
        key = label(change['id'])
        if key in seen:
            raise ValueError('duplicate change ID')
        seen.add(key)
        days = change['observed_days']
        if type(days) is not int or days < 0:
            raise ValueError('invalid observed days')
        flags = (change['reverted'], change['forward_fix'])
        if any(v is not None and type(v) is not bool for v in flags):
            raise ValueError('outcome flags must be boolean or null')
        if days < window or None in flags:
            unknown.append(key)
            continue
        if flags[0]:
            reverts.add(key)
        if flags[1]:
            fixes.add(key)
    n = len(seen)-len(unknown)
    return {'cohort': cohort, 'window_days': window, 'population': len(seen), 'observed': n,
            'incomplete_ids': sorted(unknown), 'reverts': len(reverts), 'forward_fixes': len(fixes),
            'both': len(reverts & fixes), 'either': len(reverts | fixes),
            'observed_revert_rate': len(reverts)/n if n else None,
            'observed_followup_rate': len(reverts | fixes)/n if n else None,
            'status': 'incomplete' if unknown else 'complete',
            'scope': 'Descriptive observations on fully followed changes. No release decision or causal comparison.'}


MODES = {'vision': vision, 'thread': thread, 'outcomes': outcomes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=MODES)
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    try:
        result = MODES[args.mode](json.loads(args.file.read_text(encoding='utf-8')))
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
