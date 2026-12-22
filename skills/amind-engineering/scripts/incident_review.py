#!/usr/bin/env python3
"""Check a redacted record of one proposed change. This reader takes no actions."""
import argparse
import json
from pathlib import Path

STAGES = ('investigation', 'proposal', 'approval', 'change', 'recheck', 'postmortem')


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('expected a non-empty identifier or statement')
    return value


def review(data):
    if not isinstance(data, dict) or not isinstance(data.get('events'), list):
        raise ValueError('provide an ordered events array')
    events = {}
    stages = {}
    findings = []
    for event in data['events']:
        if not isinstance(event, dict):
            raise ValueError('invalid event')
        eid = label(event.get('id'))
        stage = label(event.get('stage'))
        label(event.get('text'))
        if eid in events or stage in stages or stage not in STAGES:
            raise ValueError('use distinct event IDs and one event per stage per change')
        events[eid] = event
        stages[stage] = event
    for stage in STAGES:
        if stage not in stages:
            findings.append('missing_'+stage)
    if list(stages) != [s for s in STAGES if s in stages]:
        findings.append('stage_order')
    investigation = stages.get('investigation', {})
    runbook = investigation.get('runbook')
    if investigation.get('read_only') is not True or not isinstance(runbook, str) or not runbook.strip():
        findings.append('diagnosis_scope_unverified')
    proposal = stages.get('proposal', {}).get('revision')
    approval = stages.get('approval', {})
    if (approval.get('actor_type')!='human' or approval.get('approved') is not True
            or not isinstance(approval.get('actor'), str) or not approval['actor'].strip()):
        findings.append('human_approval_missing')
    if not isinstance(proposal, str) or not proposal.strip() or any(
            stages.get(k,{}).get('revision') != proposal for k in ('approval','change','recheck')):
        findings.append('revision_mismatch')
    if stages.get('recheck',{}).get('healthy') is not True:
        findings.append('recovery_unconfirmed')

    # Check each finding against its named event. A quote from another step cannot support it.
    citations = data.get('citations')
    if not isinstance(citations, list):
        raise ValueError('provide citations as a list')
    covered = set()
    for citation in citations:
        if not isinstance(citation,dict):
            raise ValueError('invalid citation')
        ref = label(citation.get('event_id'))
        quote = label(citation.get('quote'))
        if ref not in events or quote not in events[ref]['text']:
            findings.append('unbound_quote')
        else:
            covered.add(events[ref]['stage'])
    if covered != set(STAGES):
        findings.append('incomplete_evidence')
    verdict = data.get('verdict')
    if verdict not in ('recovered','unresolved'):
        raise ValueError('verdict must be recovered or unresolved')
    if verdict=='unresolved':
        findings.append('reported_unresolved')
    elif findings:
        findings.append('conflicting_verdict')
    return dict(status='review_required' if findings else 'record_consistent',
                reasons=list(dict.fromkeys(findings)), bound_stages=len(covered),
                scope='Retrospective consistency of supplied evidence only. No approval or production change issued.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record',type=Path)
    args=parser.parse_args()
    try:
        result=review(json.loads(args.record.read_text(encoding='utf-8')))
    except (OSError,ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result,indent=2))
    return int(bool(result['reasons']))


if __name__=='__main__':
    raise SystemExit(main())
