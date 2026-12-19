"""Bind December 20 revisions and role descriptions to their observed editions."""
from __future__ import annotations

import gzip
import json
from pathlib import Path

from refresh_amind_sources import changelog_entries, normalize
from curate_amind_october_30 import (apply_claim_reviews, digest, json_bytes, local_day,
                                    make_status, read_rows, text_for, validate_bound_claim)

DATE = '2026-12-20'
BOARD = 'https://boards-api.greenhouse.io/v1/boards/anthropic/jobs'
ACADEMY = 'https://anthropic.com/news/claude-frontier-academy'
ARCHIVE = 'https://anthropic.com/responsible-scaling-policy/updates'
NOTICE = 'https://anthropic.com/news/expanding-safeguards-ai-research'
ROLES = {
    '5099753008': 'New York FDE manager posting. Conditions apply to this job and team.',
    '5302966008': 'US FDE posting for New York, San Francisco and Seattle. This is a description of the role.',
}
CHANGELOG = 'https://claude.com/changelog'
NOTES = {
    'claude-data-generally-available', 'claude-for-manufacturing',
    'claude-saves-files-to-sharepoint-and-onedrive-faster', 'desktop-two-new-inference-providers',
    'enterprise-frontier-safeguards-is-now-available-in-beta', 'ip-allowlist-self-serve', 'share-plugins',
}
# Newer releases are already in the frozen baseline. Retire only the
# conflicting claims in the backfill, preserving every other part of the notes.
TRANSITIONS = [
    ('59e52962fa', 'nuwa1-claim-b62292d967001019bdee949c', 'claude-data-certified-queries-live-sharing-ga',
     'Certified queries and live sharing became generally available. Enterprise defaults have their own schedule.'),
    ('c06e3d0379', 'nuwa1-claim-a964eb7f5ab8a90a577a41f4', 'enterprise-frontier-safeguards-for-platforms-beta',
     'A separate beta for eligible customer-facing products supersedes the blanket internal-use-only description.'),
]
GOV = 'capability-triggered-governance'
ENG = 'disciplined-agent-engineering'
DEFENSE = 'security-and-defense-in-depth'
MEASURE = 'measurement-and-adaptive-evaluation'
SUPPLEMENT_UPDATES = {
    ENG: ('企业交付要核实数据、权限与验收责任。学院的 Frontier Deployed Engineer 培训项目与'
          '招聘信息中的 Forward Deployed Engineer 岗位各有适用范围。', ('d5bc07f68f',)),
    MEASURE: ('工程评测要注明分母、观察期和后续修复。学院课程同时安排模拟项目与后续考核，'
              '课程通过率不能直接衡量客户系统上线效果。', ('827b578f02','5408be91de')),
    GOV: ('12 月的两项风险判断各有依据。独立评估提案目标于 12 月 15 日完成，18 日从路线图移除。'
          '发布政策原则与通过立法是两件事。', ('7698806830', '748e9df573')),
    DEFENSE: ('核对工作负载授权、企业访问控制时，保留权限、试用范围和审批条件。'
              '12 月 18 日研究防护公告涉及下一款 Opus，不能由此推断当时所有部署均已采用该措施。',
              ('5b7484f79f',)),
}
# Suffixes must be unique in this delta. Full claim, passage and quote hashes
# are recorded in each review. Do not turn a job posting into a general policy.
REVIEWS = {
    'ba863a34c9': (ENG, 'This choice concerns a configured third-party inference provider in Claude Desktop.'),
    'dd21c1df40': (ENG, 'Check the minimum Desktop version and the organization configuration together.'),
    '9d444106b7': (ENG, 'The announcement identifies eligible Team and Enterprise plans.'),
    '0f322d7c4a': (ENG, 'The manufacturing workflow calls for human review before external use.'),
    '306d527717': (ENG, 'The product was renamed Claude Data. Check the release date of each individual feature.'),
    '59e52962fa': (ENG, 'This earlier beta description is superseded by the December 17 feature announcement.'),
    '1bba76007f': (ENG, 'Faster file transfer still uses the connector write tools.'),
    'c06e3d0379': (DEFENSE, 'Recheck the separate December 17 platform beta for eligible customer-facing offerings.'),
    '7b3e532099': (DEFENSE, 'Console administration and the later Admin API are distinct surfaces.'),
    'f15c933f82': (ENG, 'Sharing within an organization depends on the applicable skill sharing setting.'),

    '14a3f4db12': (ENG, 'Steve Corfield describes conditions for effective teams in the Academy announcement.'),
    'd5bc07f68f': (ENG, 'Frontier Deployed Engineer Residency is the name of a program. Hiring pages use Forward.'),
    '15bb8d8ad3': (ENG, 'The end-of-2027 participation figure is a target.'),
    '827b578f02': (MEASURE, 'The training scenario is a simulation. It is not evidence of a customer production outcome.'),
    '5408be91de': (MEASURE, 'This assessment concerns the program after twelve weeks.'),
    '94a28736a1': (ENG, 'Ram Ramalingam describes multidisciplinary teams at Accenture.'),
    'f51e5927b5': (MEASURE, 'Ramalingam offers a partner perspective on practicing judgment through simulation.'),
    '129729444f': (ENG, 'Michael Blake speaks for Bain in this partner account.'),
    '22ae32d470': (ENG, 'Geoffroy Pajot describes requests he hears from clients.'),
    'bbe83e3a74': (ENG, 'Rodrigo Castillo discusses Commonwealth Bank of Australia.'),
    '42ca8506b6': (ENG, 'Faruk Muratovic describes the purpose of training from the perspective of Deloitte Consulting LLP.'),
    '9a34159ec5': (ENG, 'Dan Tinkoff describes the McKinsey collaboration.'),
    '9048b14940': (ENG, 'This statement describes Capgemini team participation.'),
    'a0fb3a2165': (ENG, 'Loic Giraud comments on participation by Novo Nordisk.'),
    '13083ed23d': (ENG, 'The manager allocates staff across engagements in this posting.'),
    '093e38add2': (ENG, 'Presales qualification and scoping involve account and engagement management partners.'),
    '5cf442b237': (ENG, 'Architecture and code review are listed responsibilities. A job description cannot establish outcomes.'),
    'dbf378b3d9': (ENG, 'The posting distinguishes delivery logistics from responsibility for engineering quality.'),
    'a1b13a92c1': (ENG, 'Repeatable materials describe a responsibility, without establishing a universal delivery process.'),
    'fb629e822c': (ENG, 'The examples describe production artifacts for customers. They are not mandatory components of every pilot.'),
    'e9654b5f4d': (ENG, 'The posting connects recurring implementation patterns with product and engineering feedback.'),
    'edf4027e7b': (DEFENSE, 'This conditional concerns ease of discovery. The revised wording drops a reference to every account holder.'),
    '5b7484f79f': (DEFENSE, 'This announcement concerns the next Opus model. Preserve the prospective language.'),
    '7e1943e721': (DEFENSE, 'A future-model statement within the same announcement. Do not assume deployment.'),
    'd3b1fc0dbe': (DEFENSE, 'The author distinguishes the planned initial scope from possible subsequent changes.'),
    '7698806830': (GOV, 'Goal completed December 15 and removed from the Roadmap December 18. These are separate events.'),
    '898350cb9a': (GOV, 'December 18 labels the update on the earlier proposal, independently of the archive capture.'),
    '748e9df573': (GOV, 'Anthropic counted publication of its principles as fulfilling the proposal goal. No legislative outcome is implied.'),
    'e5a8dc49cc': (GOV, 'Original October commitment preserved in a completed-goals archive. Read the December disposition.'),
    '7671f6d6b2': (GOV, 'Historical list of two deadlines. Completion of the December proposal alone cannot resolve the January framework.'),
    '7ece5ef938': (MEASURE, 'This section describes independent evaluator access as envisaged in the original goal.'),
}
FORCE = {'edf4027e7b': 'qualified', '7e1943e721': 'forecast', '15bb8d8ad3': 'forecast'}


def read_board(release):
    record = json.loads((release/'sources/requests'/(digest(BOARD.encode())+'.json')).read_text())
    if record['requested_url'] != BOARD or not record['ok']:
        raise ValueError('missing public hiring directory')
    raw = gzip.decompress((release/record['raw_path']).read_bytes())
    if digest(raw) != record['raw_sha256']:
        raise ValueError('hiring directory hash mismatch')
    jobs = {str(job['id']): job for job in json.loads(raw)['jobs']}
    return record, jobs


def curate_release(release: Path, baseline: Path, apply=False):
    delta = release/'delta'
    units = {u['analysis_unit_id']: u for u in read_rows(delta/'analysis-units.jsonl.gz')}
    passages = {p['passage_id']: p for p in read_rows(delta/'passages.jsonl.gz')}
    claims = read_rows(delta/'atomic-claims.jsonl.gz')
    by_suffix = {c['claim_id'][-10:]: c for c in claims}
    if len(by_suffix) != len(claims) or not REVIEWS.keys() <= by_suffix.keys():
        raise ValueError('missing or ambiguous December 20 context review')
    reviews, scopes, statuses, availability = [], [], [], []
    for key, (theme, note) in REVIEWS.items():
        c = by_suffix[key]
        validate_bound_claim(c, units, passages)
        e = c['evidence'][0]
        reviews.append(dict(claim_id=c['claim_id'], passage_id=e['passage_id'],
            exact_quote_sha256=e['exact_quote_sha256'], analysis_unit_id=e['analysis_unit_id'],
            source_canonical=units[e['analysis_unit_id']]['canonical'], reviewer_type='AI assistant',
            human_reviewed=False, human_gold_promotion=False, review_state='machine_checked',
            reviewed_theme_ids=[theme], scope_notes=[note], epistemic_force=FORCE.get(key)))

    board, jobs = read_board(release)
    transitions = {r['new_analysis_unit_id']: r for r in read_rows(delta/'version-relations.jsonl')}
    origins = {u['analysis_unit_id']: u for u in read_rows(baseline/'data/analysis-units.jsonl.gz')}
    record = json.loads((release/'sources/requests'/(digest(CHANGELOG.encode())+'.json')).read_text())
    raw = gzip.decompress((release/record['raw_path']).read_bytes())
    if record['requested_url'] != CHANGELOG or digest(raw) != record['raw_sha256']:
        raise ValueError('changelog capture mismatch')
    dates = changelog_entries(raw)
    if {u['canonical'] for u in units.values()} != {ARCHIVE, NOTICE, ACADEMY} | {
            CHANGELOG+'/'+slug for slug in NOTES} | {
            'https://job-boards.greenhouse.io/anthropic/jobs/'+key for key in ROLES}:
        raise ValueError('source set has changed since review')
    for uid, u in units.items():
        url, observed = u['canonical'], u['observed_at']
        if local_day(observed) != DATE:
            raise ValueError('capture outside the reviewed Singapore observation day')
        key = url.rsplit('/', 1)[-1]
        if key in NOTES:
            if u['published_at'] != dates[key] or uid in transitions:
                raise ValueError('changelog publication date mismatch')
            scopes.append(dict(analysis_unit_id=uid, source_canonical=url,
                scope_notes=['Dated release note. Preserve the feature, product, plan and access restrictions at announcement.'],
                review_scope='AI source-context review, no human Gold promotion'))
            continue
        if key in ROLES:
            job = jobs[key]
            if (job['first_published'][:10] != u['published_at'] or job['absolute_url'].split('?')[0] != url
                    or job['title'] != u['title'] or uid in transitions):
                raise ValueError('unbound job publication metadata')
            availability.append(dict(analysis_unit_id=uid, source_canonical=url, directory=BOARD,
                directory_sha256=board['raw_sha256'], job_id=key, location=job['location']['name'],
                first_published=job['first_published'], updated_at=job['updated_at'], observed_at=observed))
            note = ROLES[key]+' The posting was updated after first publication. Use the captured wording only from December 20.'
        else:
            previous = transitions[uid]['prior_analysis_unit_id']
            if origins[previous]['work_id'] != u['work_id'] or normalize(origins[previous]['canonical']) != normalize(url):
                raise ValueError('mismatched prior edition')
            note = ('Archive of historical goals. Distinguish commitments, completion and removal from the Roadmap.'
                    if url == ARCHIVE else 'By Sam McCandlish. December 18 publication. Revised wording observed December 20.')
            statuses.append(make_status('superseded', [], url,
                'Use the newly observed edition from the capture day. Older claims retain their earlier time windows.',
                observed, unit_ids=[previous], valid_until=DATE, extra={'replacement_analysis_unit_ids':[uid]}))
        scope = dict(analysis_unit_id=uid, source_canonical=url, scope_notes=[note],
                     review_scope='AI source-context review, no human Gold promotion')
        if url == ACADEMY:
            text = text_for(u, passages)
            start = text.index('“A small team of high-agency')
            end = text.index('” – Steve Corfield, Global Head of Business Development and Partnerships at Anthropic')+1
            scope['scope_notes'] = ['October announcement recaptured to restore missing speaker credits. Partner statements have separate attribution.']
            scope['voice_sections'] = [dict(source_char_start=start, source_char_end=end,
                voice_override=dict(name='Steve Corfield', organization='Anthropic', voice_type='named_speaker',
                    role_at_time='Global Head of Business Development and Partnerships',
                    attribution_basis='Inline speaker credit after the quotation in the Academy announcement.'))]
            speakers = {c['voice']['name'] for c in claims if c['voice']['voice_type']=='third_party_quote'
                        and c['evidence'][0]['analysis_unit_id']==uid}
            if speakers != {'Ram Ramalingam', 'Michael Blake', 'Geoffroy Pajot', 'Rodrigo Castillo',
                            'Faruk Muratovic', 'Dan Tinkoff', 'Loic Giraud'}:
                raise ValueError('incomplete partner attribution')
        scopes.append(scope)
        if not u['published_at']:
            proof = dict(kind='captured_source_body', analysis_unit_id=uid, source_canonical=url,
                         raw_sha256=u['raw_sha256'], source_record_id=u['source_seed_record_ids'][0], observed_at=observed)
            availability.append(proof)
            statuses.append(make_status('publication_window', [], url, 'Undated archive edition confirmed by capture.',
                observed, unit_ids=[uid], extra=dict(available_by=DATE, availability_evidence=proof)))
        else:
            statuses.append(make_status('effective_window', [], url,
                'The original publication date does not establish the wording of the later captured edition.',
                observed, unit_ids=[uid], valid_from=DATE))
        if url == ARCHIVE:
            statuses.append(make_status('historical_only', [by_suffix['e5a8dc49cc']['claim_id']], url,
                'The archive repeats a commitment closed by the December 18 update. Keep it in history.',
                observed, valid_until='2026-12-18', replacements=[by_suffix['7698806830']['claim_id']]))
    prior = {c['claim_id']: c for c in read_rows(baseline/'delta/atomic-claims.jsonl.gz')}
    for key, replacement, slug, reason in TRANSITIONS:
        evidence = prior[replacement]['evidence'][0]
        newer = origins[evidence['analysis_unit_id']]
        older = units[by_suffix[key]['evidence'][0]['analysis_unit_id']]
        if (newer['canonical'] != CHANGELOG+'/'+slug or newer['published_at'] != '2026-12-17'
                or older['published_at'] >= newer['published_at']):
            raise ValueError('incorrect release-note chronology')
        statuses.append(make_status('superseded', [by_suffix[key]['claim_id']], newer['canonical'],
            reason, older['observed_at'], valid_until=newer['published_at'], replacements=[replacement]))
    for rule in statuses:
        rule['status_id'] = rule['status_id'].replace('oct30', 'dec20')
    audit = dict(date=DATE, reviewed_claims=len(reviews), scoped_sources=len(scopes), new_statuses=len(statuses),
                 human_gold_promotions=0, delta_sha256=digest((delta/'atomic-claims.jsonl.gz').read_bytes()))
    result = {'audit': audit, 'claim-reviews': reviews, 'source-scope-notes': scopes,
              'source-availability': availability, 'current-status': statuses}
    if apply:
        dest = release/'curation'
        dest.mkdir(exist_ok=True)
        for key, value in result.items():
            name = 'curation-audit.json' if key == 'audit' else key+'.jsonl'
            (dest/name).write_bytes(json_bytes(value) if key == 'audit' else b''.join(map(json_bytes, value)))
    return result
