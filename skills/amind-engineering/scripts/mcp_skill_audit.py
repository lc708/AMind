#!/usr/bin/env python3
"""Review captured MCP skill policy and session evidence offline. No server calls."""
import argparse
import json
import re
from datetime import date
from pathlib import Path

GA = date(2026, 12, 18)
CHECKED = date(2026, 12, 21)
CHANGE = date(2027, 1, 21)
SOURCES = ['https://claude.com/changelog/skills-from-mcp-servers-are-generally-available',
           'https://code.claude.com/docs/en/mcp#mcp-skills-default-change']


def review(card):
    """Check an interactive local Claude Code /login observation, including both admin paths."""
    if not isinstance(card, dict):
        raise ValueError('expected a JSON object')
    def choice(key, options):
        value = card.get(key)
        if not isinstance(value, str) or value not in options:
            raise ValueError(f'invalid {key}, expected one of {options}')
        return value

    plan = choice('plan', ('pro','max','ultra','team','enterprise'))
    entry = choice('server', ('connector','direct','plugin'))
    seen = choice('observed_skill', ('loaded','blocked','untested'))
    goal = choice('goal', ('use','keep_off'))
    when = card.get('as_of')
    if not isinstance(when, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', when):
        raise ValueError('expected as_of in YYYY-MM-DD')
    when = date.fromisoformat(when)
    value = card.get('client_version')
    if not isinstance(value, str) or not re.fullmatch(r'\d+\.\d+\.\d+', value):
        raise ValueError('expected a three-part Claude Code client_version')
    version = tuple(map(int,value.split('.')))
    group = plan in ('team','enterprise')
    override = card.get('disableDirectMcpSkills')
    if override is not None and type(override) is not bool:
        raise ValueError('disableDirectMcpSkills must be boolean or null')
    setting = choice('connector_policy', ('enabled','keep_disabled','unset','unknown'))
    eligibility = choice('eligibility', ('confirmed','excluded','unknown'))
    path = 'connector_policy' if entry=='connector' else 'disableDirectMcpSkills'
    reasons = []
    if card.get('session')!='local_interactive' or card.get('sign_in')!='/login':
        reasons.append('check_session_and_authentication_separately')
    if when < GA:
        reasons.append('outside_reviewed_ga_period')
    if eligibility!='confirmed':
        reasons.append('eligibility_'+eligibility)
    if version < (2,1,347 if entry=='connector' else 331):
        reasons.append('below_documented_client_minimum')
    if seen=='untested':
        reasons.append('no_skill_observation')
    if when > CHECKED:
        reasons.append('refresh_source_before_relying_on_projection')
    default = 'unconfirmed'
    if when >= GA and eligibility=='confirmed' and card.get('sign_in')=='/login' and card.get('session')=='local_interactive':
        if group and when >= CHANGE:
            default = 'announced_on' if version >= (2,1,347) else 'unconfirmed'
        elif version >= (2,1,347 if entry=='connector' else 331):
            default = 'off' if group else 'on'
    held = {'connector':setting=='keep_disabled', 'other_servers':override is True}
    if goal == 'keep_off' and group:
        if not held['connector']:
            reasons.append('verify_connector_keep_disabled')
        if not held['other_servers']:
            reasons.append('verify_managed_disableDirectMcpSkills')
    if goal=='use' and ((entry=='connector' and group and setting=='keep_disabled') or
                        (entry!='connector' and override is True)):
        reasons.append('stated_policy_blocks_requested_use')
    if goal=='use' and group and when < CHANGE:
        if not (setting=='enabled' if entry=='connector' else override is False):
            reasons.append('verify_organization_opt_in')
    if seen!='untested' and (seen=='loaded')!=(goal=='use'):
        reasons.append('observed_outcome_conflicts_with_goal')
    return {'reviewed_on':CHECKED.isoformat(), 'as_of':when.isoformat(), 'server':entry,
            'plan_default':default, 'relevant_control':path, 'organization_hold':held if group else None,
            'observed_skill':seen, 'goal':goal, 'checks':reasons, 'status':'review' if reasons else 'evidence_consistent',
            'sources':SOURCES, 'scope':'Offline comparison of supplied settings and one observation. No change or authorization.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('card',type=Path)
    args = parser.parse_args()
    try:
        result=review(json.loads(args.card.read_text(encoding='utf-8')))
    except (OSError,ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))
    return 0 if not result['checks'] else 1


if __name__=='__main__':
    raise SystemExit(main())
