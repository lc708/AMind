"""Context review and dated eligibility for the six public method excerpts."""
from __future__ import annotations

from pathlib import Path

from amind_methods import policy, require, verify_supplement
from curate_amind_october_30 import (apply_claim_reviews, digest, json_bytes, local_day,
                                    make_status, read_rows, validate_bound_claim)

DATE = '2026-12-22'
ORIGINAL = 'nuwa1-claim-5d326c75306c571d05fbc5c7'
ENG = 'disciplined-agent-engineering'
MEASURE = 'measurement-and-adaptive-evaluation'
REVIEW = 'security-and-defense-in-depth'

NOTES = {
    'benchmark_revision': (MEASURE, 'BioMysteryBench v11, July 2026. Distinguish the revised 90-item release from the original 99-item study. Public description only.'),
    'benchmark_preview': (MEASURE, 'Five-item BioMysteryBench preview of v11. It overlaps the full benchmark. Count each evaluation once.'),
    'prospective_evaluation': (MEASURE, 'ShellFold retains incorrect predictions and identifies a prospective subset. Locking a forecast establishes timing only.'),
    'investigation_and_remediation': (ENG, 'Simulated incident. Separate read-only investigation from authorized remediation, verify recovery and record the incident.'),
    'approval_and_trace': (ENG, 'Managed Agents example with simulated integrations. Confirm approval and check the resulting state independently.'),
    'session_review': (REVIEW, 'Retrospective review depends on recorded events. Verify cited evidence and route uncertain cases to a person.'),
}
SUPPLEMENT_UPDATES = {
    ENG: ('调查与处置分开授权。先查操作手册，保留诊断与拟议变更，合并前取得人工批准。'
          '变更后复测健康指标，并留存会话与复盘记录。',
          ('adfd9a1439', 'b58f7d5a9a', '7ec203f376', '300901eed1', 'f1a3962c5a', 'af76d022dd')),
    MEASURE: ('BioMysteryBench 原研究为 99 题。v11 答案审核后删去 9 题、修订 24 题，'
              '完整集为 90 题，5 题预览集不可叠加。前瞻评测要在结果公开前锁定预测，保留预测错误。'
              'ShellFold 报告了 160 条事前锁定的预测。',
              ('09f762f483','95c16fc400','298c6ad8ca','cd41cb938d','708f736ba3')),
    REVIEW: ('事后审计无法阻止已发生的动作。逐条回到被引事件核对原话。'
             '发现结论自相矛盾时复审，需关注的会话交给人处理。',
             ('3d167f6e76','90d296f024','d27d27bbeb','610393c286')),
}


def curate_release(release: Path, baseline: Path, apply=False):
    verify_supplement(release,baseline)
    delta=release/'delta'
    units={u['analysis_unit_id']:u for u in read_rows(delta/'analysis-units.jsonl.gz')}
    passages={p['passage_id']:p for p in read_rows(delta/'passages.jsonl.gz')}
    claims=read_rows(delta/'atomic-claims.jsonl.gz')
    by_suffix={c['claim_id'][-10:]:c for c in claims}
    methods,_=policy()
    require(len(units)==6 and {u['canonical'] for u in units.values()}==methods.keys(), 'source selection changed')
    require(len(claims)==len(by_suffix)==22, 'ambiguous or missing method claim')
    reviews,scopes,statuses,availability=[],[],[],[]
    for uid,u in units.items():
        url,observed=u['canonical'],u['observed_at']
        spec=methods[url]
        theme,note=NOTES[spec['topic']]
        require(local_day(observed)==DATE and u['published_at']==spec['published_at']
                and u['authors']==spec['authors'], 'method metadata drift')
        if spec['channel']=='dataset':
            voice=dict(name='Anthropic',organization='Anthropic',voice_type='institutional',
                       attribution_basis='Official public dataset card. Only method and edition statements retained.')
            proof=dict(kind='captured_source_body',analysis_unit_id=uid,source_canonical=url,
                       raw_sha256=u['raw_sha256'],source_record_id=u['source_seed_record_ids'][0],observed_at=observed)
            availability.append(proof)
            window=dict(available_by=local_day(observed),availability_evidence=proof)
            if spec['topic'].startswith('benchmark_'):
                window['publication_month']='2026-07'
            statuses.append(make_status('publication_window',[],url,
                'Use the v11 release month where documented. A capture alone establishes availability by observation.',
                observed,unit_ids=[uid],valid_from='2026-07-01' if 'publication_month' in window else '',extra=window))
            if spec['topic']=='benchmark_revision':
                statuses.append(make_status('superseded',[ORIGINAL],url,
                    'The April paper describes the original 99 problems. Withhold that count from current answers '
                    'from the start of the v11 revision month. The exact switch day is unconfirmed.',
                    observed,valid_until='2026-07-01',replacements=[by_suffix[k]['claim_id'] for k in ('09f762f483','95c16fc400')]))
        else:
            authors=spec['authors']
            voice=dict(name=', '.join(authors),organization='',
                       voice_type='named_author' if len(authors)==1 else 'document_editorial',
                       attribution_basis='Cookbook credits. A worked example by the cited contributors.')
        scopes.append(dict(analysis_unit_id=uid,source_canonical=url,review_scope='AI review of approved excerpts',
                           scope_notes=[note],voice_override=voice))
        remaining=list(spec['excerpts'])
        for c in claims:
            e=c['evidence'][0]
            if e['analysis_unit_id']!=uid:
                continue
            validate_bound_claim(c,units,passages)
            remaining.remove(e['exact_quote'])
            reviews.append(dict(claim_id=c['claim_id'],passage_id=e['passage_id'],
                exact_quote_sha256=e['exact_quote_sha256'],analysis_unit_id=uid,source_canonical=url,
                reviewer_type='AI assistant',human_reviewed=False,human_gold_promotion=False,
                review_state='machine_checked',reviewed_theme_ids=[theme],scope_notes=[note],epistemic_force=None))
        require(not remaining, 'unindexed excerpt '+url)
    for rule in statuses:
        rule['status_id']=rule['status_id'].replace('oct30','dec22-methods')
    audit=dict(date=DATE,reviewed_claims=len(reviews),scoped_sources=len(scopes),new_statuses=len(statuses),
               human_gold_promotions=0,delta_sha256=digest((delta/'atomic-claims.jsonl.gz').read_bytes()))
    result={'audit':audit,'claim-reviews':reviews,'source-scope-notes':scopes,
            'source-availability':availability,'current-status':statuses}
    if apply:
        dest=release/'curation'
        dest.mkdir(exist_ok=True)
        for key,value in result.items():
            name='curation-audit.json' if key=='audit' else key+'.jsonl'
            (dest/name).write_bytes(json_bytes(value) if key=='audit' else b''.join(map(json_bytes,value)))
    return result
