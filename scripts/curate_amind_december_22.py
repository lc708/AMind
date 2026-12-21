"""Review the December 22 source set and bind each synthesis to its quoted evidence."""
from __future__ import annotations

import json
from pathlib import Path

from amind_channels import CODE, PLATFORM, ECON, require
from curate_amind_october_30 import (apply_claim_reviews, digest, json_bytes, local_day, make_status,
                                    read_rows, validate_bound_claim)

DATE = '2026-12-22'
ENG = 'disciplined-agent-engineering'
MEASURE = 'measurement-and-adaptive-evaluation'
ALIGN = 'alignment-as-hidden-behavior'
ECONOMY = 'economic-transition-and-distribution'
GOV = 'capability-triggered-governance'
REVIEWS = {
    'd91f9cacae': (ALIGN, 'Leike expresses personal uncertainty despite optimism.'),
    'a9e6c83ce2': (ALIGN, 'State which threat model is being considered.'),
    'bde412fcc5': (MEASURE, 'Some crisp tasks can be evaluated reliably. This concerns the grading criterion.'),
    '62255e38aa': (MEASURE, 'Fuzzy outcomes can require explicit human criteria and calibration.'),
    'a1203602b0': (MEASURE, 'Four complementary methods described by the alignment team in December.'),
    '239ccd0c6e': (MEASURE, 'Related graders and monitors may share failure modes.'),
    '33577a27eb': (MEASURE, 'The evaluator itself can miss a class of behavior. Sample negative judgments too.'),
    'c675916dc5': (ALIGN, 'Training choices differ across generations.'),
    'e634554553': (ALIGN, 'The authors qualify the finding by training scale and the base rate of reward hacking.'),
    'e71e7c7521': (ALIGN, 'The change concerns a global training prompt. Local exceptions remain possible.'),
    '4d22470070': (ALIGN, 'Implementation on October 19 precedes the December 21 disclosure.'),
    'f236197c64': (ALIGN, 'The announcement describes a narrower application in the current process.'),
    'fd4475e539': (MEASURE, 'Evidence from a suite can leave blind spots.'),
    'b2ee548d5c': (ECONOMY, 'Release 2026-10, version 1.0. Coverage ends on October 31.'),
    '90cec65c3e': (ECONOMY, 'The publication month can lag the latest observed month.'),
    'c691607b22': (ECONOMY, 'Pin the version separately from the last observed month.'),
    '6a5b2d60a1': (ECONOMY, 'The product, geography and month define the denominator.'),
    '67f2019d04': (ECONOMY, 'The observation interval excludes the end date.'),
    'c256365c72': (ECONOMY, 'Absent cells cannot be filled with zero by default.'),
    'cbc38efc29': (ECONOMY, 'Avoid splicing earlier reports into this series.'),
    '971d02bcf1': (MEASURE, 'A harness can change the measured result.'),
    '9f693df550': (MEASURE, 'Use the grading rule for the specific answer format.'),
    'f065c4f2d5': (MEASURE, 'Set a minimum accuracy before comparing latency on representative tasks.'),
    '1a7bb60ecf': (MEASURE, 'Latency measure and percentile depend on the interaction.'),
    'e6911f4142': (ENG, 'Compare cost, quality and latency together.'),
    '91d93bb62d': (ENG, 'Historical MCP beta. See the December 18 general availability notice.'),
    'bff716bb7b': (ENG, 'CLI availability does not imply account enablement.'),
    '783f5da0fb': (ENG, 'Model retirement dates are provider-specific.'),
    '063f7cb433': (ENG, 'Earlier turn answers are separate from the current result in 2.1.353.'),
    'de1fa43d0b': (ENG, 'A version-specific fix for JSON-schema output on multi-turn runs.'),
    'db85d549cd': (ENG, 'Confirm the served plugin version before declaring a rollout.'),
    '50983fb411': (ENG, 'Members can still receive the previous plugin during review.'),
    '15418e33fe': (ENG, 'Header requirements follow the specific telemetry API.'),
    'f6fc6ad25f': (MEASURE, 'Recheck cost queries against model-request spans after compaction.'),
    'b21f47f6d8': (MEASURE, 'Usage and cost can be grouped by tag. Value requires independent evidence.'),
    'badc529a72': (GOV, 'This is a read-only organizational enrollment endpoint.'),
    '114659ccb9': (GOV, 'Verify completion and business outcomes separately.'),
    '37e505336d': (GOV, 'The scope applies to an Enterprise Admin API key.'),
    'b787ed3c74': (GOV, 'The published eligibility exception is specific to this endpoint.'),
    '68bd6f7e25': (MEASURE, 'Enrollment alone is insufficient evidence of completion.'),
}
SUPPLEMENT_UPDATES = {
    ALIGN: ('对齐训练方法随模型代际变化。12 月 21 日披露的全局提示调整在 10 月 19 日已经实施。'
            '团队报告的收益有限有具体训练条件，不能外推到所有环境。', ('c675916dc5','e634554553','e71e7c7521')),
    ENG: ('升级前核对成员实际拿到的插件版本。Claude Code 2.1.353 在后台任务引发后续回合时，'
          '将此前答案列在 earlier_results 中，验收要单独检查当前回合的结构化输出。', ('50983fb411','063f7cb433','de1fa43d0b')),
    ECONOMY: ('经济指数 v1.0 本次覆盖到 10 月底。比较前先固定产品、地区和月份。缺行表示该单元未发布，'
              '不能直接补零。比较修订前后的月份时保留版本号。', ('b2ee548d5c','6a5b2d60a1','c256365c72','c691607b22')),
    MEASURE: ('先明确任务判据，再用相同样本比较质量、成本和延迟。相近的评分器和监控器可能一起漏判，'
              '应抽查低风险或判为通过的样本。', ('239ccd0c6e','33577a27eb','f065c4f2d5')),
    GOV: ('Claude Academy 的只读接口可核对企业成员课程记录。使用前确认组织资格与 read:academy 权限，'
          '业务成效另用真实任务验证。', ('114659ccb9','37e505336d','b787ed3c74')),
}
FORCE = {k:'qualified' for k in ('d91f9cacae','239ccd0c6e','33577a27eb','fd4475e539','e634554553')}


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

    records = {r['record_id']:r for p in (release/'sources/records').glob('*.json')
               for r in [json.loads(p.read_text())]}
    require(len(units)==len({u['canonical'] for u in units.values()})==216, 'unreviewed source set')
    for uid,u in units.items():
        url, day, observed = u['canonical'], u['published_at'], u['observed_at']
        record = records[u['source_seed_record_ids'][0]]
        kind = record.get('channel')
        require(local_day(observed)==DATE and day<=DATE,'unreviewed capture date')
        scope = dict(analysis_unit_id=uid, source_canonical=url, review_scope='AI context review, no Gold promotion')
        history = ''
        if kind == 'essay':
            require(u['authors']==['Jan Leike'] and day, 'essay credits')
            voice = dict(name='Jan Leike',organization='',voice_type='named_author',attribution_basis='Signed personal essay.')
            note = 'Personal analysis by Jan Leike at publication. Do not infer any employer position.'
        elif kind == 'recipe':
            require(u['authors'] and day, 'recipe credits')
            author = ', '.join(u['authors'])
            institutional = u['authors']==['Anthropic']
            voice = dict(name=author, organization='Anthropic' if institutional else '',
                         voice_type='institutional' if institutional else 'named_author' if len(u['authors'])==1 else 'document_editorial',
                         attribution_basis='Cookbook page credits. Named contributors can include external authors.')
            note = 'Worked example in the cited environment. Recheck models, interfaces, costs and scores for your own task.'
        elif url.endswith('/training/removing-inoculation-prompting'):
            body = (release/record['extracted']['text_path']).read_text()
            require('Date implemented | October 19, 2026' in body and day=='2026-12-21', 'implementation date')
            voice = dict(name=', '.join(u['authors']),organization='Anthropic',voice_type='document_editorial',
                         attribution_basis='Four named authors on the training update.')
            note = 'Global training change implemented October 19 and disclosed December 21, 2026. Some local prompts can remain.'
        else:
            voice = dict(name='Anthropic',organization='Anthropic',voice_type='institutional',
                         attribution_basis='Official first-party documentation or report.')
            if kind == 'release':
                require(url.split('#')[0] in (CODE,PLATFORM) and day==record['native_publication_date'], 'release date')
                note = 'Selected dated change. Verify the provider, version, availability and organization settings.'
                if url.endswith(('#2-1-332','#2-1-347')):
                    history = '2026-12-18'
                elif day < '2026-12-01':
                    history = DATE
            elif kind == 'dataset':
                note = 'Dataset documentation. Check edition, sample, collection window, missingness and unit of analysis.'
                if url.startswith(ECON+'/blob/main/release_'):
                    history = DATE
            elif url.endswith('/3edfc1a7f947aa81841cf88305cb513f184c36ae.pdf'):
                note = 'April 2026 report with subsequent edits. Only the introduction and overview are indexed as claims.'
                history = DATE
            elif 'academy-enrollments' in url:
                note = 'Check Enterprise eligibility, scoped access and the HIPAA readiness exception. Completion is a training measure.'
            else:
                require(day=='2026-12-21' and ('alignment.anthropic.com/training/' in url or url.endswith('/research/aligning-claude')),
                        'missing source review '+url)
                note = 'December 2026 alignment report. Interpret findings within the named generation, setting and evaluation design.'
        scope.update(voice_override=voice,scope_notes=[note])
        scopes.append(scope)
        if not day:
            proof = dict(kind='captured_source_body', analysis_unit_id=uid, source_canonical=url, raw_sha256=u['raw_sha256'],
                         source_record_id=record['record_id'], observed_at=observed)
            availability.append(proof)
            statuses.append(make_status('publication_window', [], url, 'No exact publication day. First confirmed in this capture.',
                observed,unit_ids=[uid],extra=dict(available_by=local_day(observed), availability_evidence=proof)))
        if history:
            statuses.append(make_status('historical_only', [], url,
                'Earlier MCP beta superseded at GA.' if history!=DATE else
                'Older edition retained for historical queries. Retrieval cutoff does not imply expiry.',
                observed,unit_ids=[uid],valid_until=history))
    for rule in statuses:
        rule['status_id']=rule['status_id'].replace('oct30','dec22')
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
