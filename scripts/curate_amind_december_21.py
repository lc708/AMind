"""Keep the recovered archive, coauthor records and dated MCP changes separate."""
from __future__ import annotations

import gzip
import json
from pathlib import Path

from amind_source_recovery import UK, ACL, JMLR, NOTES, LETTER, CHANGELOG, archive_bodies, require
from refresh_amind_sources import changelog_entries, normalize
from curate_amind_october_30 import (apply_claim_reviews, digest, json_bytes, local_day, make_status,
                                    read_rows, validate_bound_claim)

DATE = '2026-12-21'
BETA = CHANGELOG+'/mcp-servers-now-deliver-skills'
GA = CHANGELOG+'/skills-from-mcp-servers-are-generally-available'
WEEK = CHANGELOG+'/also-shipped-december-14-2026'
ORIGINAL = 'https://claude.com/resources/articles/skills-over-mcp-tasks-and-more'
SWITCH = '2027-01-21'
ENG = 'disciplined-agent-engineering'
MEASURE = 'measurement-and-adaptive-evaluation'
GOV = 'capability-triggered-governance'
DEFENSE = 'security-and-defense-in-depth'
SUPPLEMENT_UPDATES = {
    ENG: ('MCP 服务器可同时提供工具和技能。先核对登录方式、方案与组织设置，再验证目标会话实际能否加载技能。'
          '12 月 18 日的正式发布与次年 1 月 21 日面向符合条件成员的默认值变化分开记录。',
          ('c453a9c4f0','2cbbeb528d','8f25c344d3','4178ae3af9')),
    MEASURE: ('代码生成评测要区分一次作答与多次抽样后至少成功一次。比较时固定题目、判据和采样预算，'
              '同时记录人类基线及其适用范围。', ('b2e56e92b2','ce14b89e62','5ab6d04a5f')),
}
# Require a unique binding for each reviewed excerpt. Individual force overrides
# are confined to signed statements checked in context in the two PDF documents.
REVIEWS = {
    'c617ccdc90': (MEASURE, 'Supervised translation loss. Preserve the data and parameter regime.'),
    '709b0ffac9': (MEASURE, 'Empirical prediction of loss on the tested scales. Avoid extrapolating task success.'),
    '1cc7c3ca20': (MEASURE, 'The data-rich case is an explicit premise. See also the related journal article.'),
    '1c31778b09': (MEASURE, 'Effective transfer in the low-data regime uses a same-size comparison.'),
    '34a3967cc8': (MEASURE, 'The authors separate scaling regimes and possible mechanisms.'),
    '9c740de8b2': (MEASURE, 'The limitations concern the studied Python generation model.'),
    'b2e56e92b2': (MEASURE, 'Functional correctness on HumanEval is conditional on its tasks and tests.'),
    '19ee6fae84': (MEASURE, 'Repeated sampling changes the evaluation budget.'),
    'ce14b89e62': (MEASURE, 'Success within 100 samples per task cannot be read as first-attempt accuracy.'),
    '5ab6d04a5f': (MEASURE, 'Human raters supplied a baseline on this task population.'),
    '3080c3e17b': (MEASURE, 'Single-platform usage limits the interpretation of measured economic activity.'),
    'ae0d536300': (GOV, 'The signer discusses transparency mechanisms in the context of the proposed bill.'),
    '034c6020b6': (GOV, 'A possible audit ecosystem depends on implementation.'),
    '9aeffa0cb5': (GOV, 'A conditional forecast from 2024. Do not present it as a deadline.'),
    'f1969076bd': (ENG, 'Company sign-in through an LLM gateway is a separate capability from server skills.'),
    '090a239a42': (ENG, 'Historical launch status, superseded by the December release.'),
    'c453a9c4f0': (ENG, 'Tool access and server-supplied instructions require separate checks.'),
    '2cbbeb528d': (ENG, 'The December 18 announcement ends the beta.'),
    '8f25c344d3': (ENG, 'An organization can opt in before the announced switch.'),
    '4178ae3af9': (ENG, 'Announced in December for eligible members only. Verify settings when the change arrives.'),
    '7d58890441': (ENG, 'This statement refers to the named individual plans.'),
    '00a1b0c607': (ENG, 'Check both the connector policy and the managed direct-server setting.'),
    '314024108b': (MEASURE, 'A related journal treatment of the manifold hypothesis, not independent replication.'),
    'faf44e6b35': (MEASURE, 'Kaplan discusses generalization beyond fitted examples in the lecture notes.'),
    '1beb0e7ab2': (MEASURE, 'Kaplan cautions that benchmark competition can reward tuning to one dataset.'),
    '8d3fa3dee1': (GOV, 'Historic enterprise retention discussion. Consult the applicable agreement.'),
    '301f7ff060': (MEASURE, 'The release being discussed is Claude 2.'),
    'd88f1bac8b': (GOV, 'The response gives examples of information a model card can convey.'),
    '15c1edf5c3': (MEASURE, 'The description of manual review concerns the process at the time.'),
    '9c56fe494d': (GOV, 'The team names are from the archived response.'),
    'b7f8656426': (MEASURE, 'Participation in external testing alone does not establish a result.'),
    'bd69e0be76': (GOV, 'Uncertainty about prevailing practice was explicit.'),
    '04899401f6': (GOV, 'September 19 is a referenced policy event, distinct from the archive date.'),
    '92a35439de': (DEFENSE, 'This describes a motivation for disclosure in 2023.'),
}
FORCE = {'ae0d536300':'asserted','034c6020b6':'qualified','9aeffa0cb5':'forecast',
         'faf44e6b35':'asserted','1beb0e7ab2':'qualified','4178ae3af9':'forecast'}


def capture(release, url):
    row = json.loads((release/'sources/requests'/(digest(url.encode())+'.json')).read_text())
    require(row['requested_url'] == url and row.get('ok'), 'missing capture')
    raw = gzip.decompress((release/row['raw_path']).read_bytes())
    require(row['raw_sha256'] == digest(raw), 'changed capture')
    return raw


def curate_release(release: Path, baseline: Path, apply=False):
    delta = release/'delta'
    units = {u['analysis_unit_id']:u for u in read_rows(delta/'analysis-units.jsonl.gz')}
    passages = {p['passage_id']:p for p in read_rows(delta/'passages.jsonl.gz')}
    claims = read_rows(delta/'atomic-claims.jsonl.gz')
    by_suffix = {c['claim_id'][-10:]:c for c in claims}
    require(len(by_suffix) == len(claims) and REVIEWS.keys() <= by_suffix.keys(),
            'missing or ambiguous reviewed claim '+str(REVIEWS.keys()-by_suffix.keys()))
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

    archives = archive_bodies(release)
    dates = changelog_entries(capture(release, CHANGELOG))
    records = {r['record_id']:r for p in (release/'sources/records').glob('*.json')
               for r in [json.loads(p.read_text())]}
    required = {normalize(k) for k in archives if k != UK} | {BETA, GA, WEEK, LETTER, NOTES}
    required.update(normalize(r['url']) for r in records.values() if r.get('academic_pdf'))
    lookup = {u['canonical']:u for u in units.values()}
    require(len(units) == len(lookup) == 26 and lookup.keys() == required, 'unreviewed source set')
    for uid, u in units.items():
        url, observed = u['canonical'], u['observed_at']
        r = records[u['source_seed_record_ids'][0]]
        scope = dict(analysis_unit_id=uid, source_canonical=url, review_scope='AI context review, no Gold promotion')
        if r['url'] in archives:
            raw, meta = archives[r['url']]
            require(digest(raw) == u['raw_sha256'] and observed == meta['archived_at'] and not u['published_at'],
                    'unbound historical date or wording')
            note = 'Archived 2023 UK policy response. A letter date, crawl date and public release date are distinct. Verify current terms separately.'
            scope['voice_override'] = dict(voice_type='institutional',name='Anthropic',organization='Anthropic',
                                            attribution_basis='Official subdocument linked from the retained 2023 UK response.')
            statuses.append(make_status('historical_only', [], url,
                'Archived response routed to history on ingestion. This date is a retrieval boundary and makes no claim about legal expiry.',
                observed, unit_ids=[uid], valid_until=DATE))
        else:
            require(local_day(observed) == DATE, 'unexpected observation date')
            if url in (BETA, GA, WEEK):
                require(u['published_at'] == dates[url.rsplit('/',1)[1]], 'changelog publication mismatch')
                note = 'Dated release note. Check the interface, plan, sign-in path and organization policy.'
            elif url == NOTES:
                note = 'Individual JHU lecture notes, public mirror. Unknown publication day. Only introductory prose is used for claims.'
            elif url == LETTER:
                note = 'Signed August 2024 letter on a bill under consideration. Do not infer enacted requirements.'
                scope['voice_override'] = dict(name='Dario Amodei',organization='Anthropic',voice_type='named_author',
                    role_at_time='Chief Executive Officer',attribution_basis='Signature on page six, writing for Anthropic.')
            else:
                require(r['academic_pdf'] and digest(capture(release,r['academic_pdf'])) == r['pdf_sha256']
                        and any('Kaplan' in a for a in u['authors']), 'paper evidence mismatch')
                lead = u['authors'][0].split(',')[0]
                credit = lead+' et al.' if len(u['authors']) > 2 else 'Utkarsh Sharma and Jared Kaplan'
                if 'Kaplan' not in credit:
                    credit += ' (including Jared Kaplan)'
                scope['voice_override'] = dict(name=credit, organization='', voice_type='document_editorial',
                    attribution_basis='Joint author abstract and edition-matched manuscript. See the full author list in the source record.')
                note = 'Coauthored research abstract. Results apply to the tested setting. Preserve the edition and experimental budget.'
                if url.endswith('2004.10802') or url == normalize(JMLR):
                    note += ' The Sharma and Kaplan preprint and related JMLR article are one research line.'
                if r.get('arxiv_version'):
                    note += f" Date follows the captured arXiv v{r['arxiv_version']} submission."
        scope['scope_notes'] = [note]
        scopes.append(scope)
        if not u['published_at']:
            proof = dict(kind='captured_source_body', analysis_unit_id=uid, source_canonical=url,
                         raw_sha256=u['raw_sha256'], source_record_id=r['record_id'], observed_at=observed)
            availability.append(proof)
            month = {normalize(ACL):'2021-11',normalize(JMLR):'2022-02'}.get(url)
            extra = dict(available_by=local_day(observed), availability_evidence=proof)
            if month:
                extra['publication_month'] = month
            statuses.append(make_status('publication_window', [], url, 'No exact publication day. Use the confirmed capture or publication month.',
                observed, valid_from=month+'-01' if month else '',unit_ids=[uid],extra=extra))

    newer = lookup[GA]
    require(newer['published_at']=='2026-12-18' and lookup[BETA]['published_at']=='2026-11-24',
            'unexpected MCP transition')
    old_ids = {u['analysis_unit_id'] for u in read_rows(baseline/'data/analysis-units.jsonl.gz') if u['canonical']==ORIGINAL}
    with gzip.open(baseline/'data/atomic-claims.jsonl.gz') as stream:
        old = [c['claim_id'] for c in map(json.loads,stream)
               if c['evidence'][0]['analysis_unit_id'] in old_ids and c['claim_id'][-10:] in ('d2e4e1652a','755fd25027')
               and 'public beta' in c['evidence'][0]['exact_quote']]
    require(len(old)==2, 'missing earlier beta statements')
    statuses.append(make_status('superseded',old,GA,
        'The first announcement also covers other features. Retire only the two beta descriptions.',
        newer['observed_at'],valid_until=newer['published_at'],replacements=[by_suffix['2cbbeb528d']['claim_id']]))
    statuses.append(make_status('historical_only',[],GA,'The November beta matrix is retained for historical comparisons.',
        newer['observed_at'],valid_until=newer['published_at'],unit_ids=[lookup[BETA]['analysis_unit_id']]))
    change = by_suffix['4178ae3af9']
    require('January 21, 2027' in change['evidence'][0]['exact_quote'] and
            all(by_suffix[k]['evidence'][0]['analysis_unit_id']==newer['analysis_unit_id']
                for k in ('4178ae3af9','8f25c344d3','00a1b0c607')), 'MCP default change drift')
    statuses.append(make_status('effective_window',[by_suffix[k]['claim_id'] for k in ('8f25c344d3','00a1b0c607')],
        GA,'Pre-switch default for eligible plans. Verify actual settings and exceptions separately.',
        newer['observed_at'],valid_until=SWITCH))
    for rule in statuses:
        rule['status_id']=rule['status_id'].replace('oct30','dec21')
    audit = dict(date=DATE, reviewed_claims=len(reviews), scoped_sources=len(scopes), new_statuses=len(statuses),
                 human_gold_promotions=0, delta_sha256=digest((delta/'atomic-claims.jsonl.gz').read_bytes()))
    result = {'audit': audit, 'claim-reviews': reviews, 'source-scope-notes': scopes,
              'source-availability': availability, 'current-status': statuses}
    if apply:
        dest=release/'curation'
        dest.mkdir(exist_ok=True)
        for key, value in result.items():
            name='curation-audit.json' if key=='audit' else key+'.jsonl'
            (dest/name).write_bytes(json_bytes(value) if key=='audit' else b''.join(map(json_bytes,value)))
    return result
