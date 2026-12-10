"""December 7 passage review and dated transitions. Keep October evidence immutable."""
from __future__ import annotations

import datetime as dt
import gzip
import json
import re
from pathlib import Path

from curate_amind_october_30 import (apply_claim_reviews, digest, json_bytes, local_day,
                                    make_status, read_rows, text_for, validate_bound_claim)

# Each suffix must resolve uniquely in the exact incoming claim population.
REVIEWS = {
    '7217e53ff1': 'Cross-session context in this article excludes learning by weight updates.',
    '8d79b5e35e': 'This is evaluation design guidance. Subject expertise and measurement expertise address different failure modes.',
    'cb37808f4f': 'Kaplan compares loss with downstream capabilities. This is evidence against using loss as a sufficient proxy.',
    '94bc2a6cd2': 'Kaplan is describing Jakub Pachocki’s proposal in this paragraph. Attribute it to Pachocki.',
    '5862a43bd1': 'Personal essay. Read the distinction between pacing the frontier and a general pause in the surrounding argument.',
    '176c709919': 'Survey of Claude users without a non-user control. The reported relationships cannot identify an AI effect.',
    '6ed68b62ce': 'The interview sample contains 58 enterprise customers and 66 interviews. It cannot establish population prevalence.',
    '871b5b100c': 'The team describes a concern about future monitorability and a research priority.',
    '0b82e0d413': 'Differential tests assume intended behavior is stable. Check intended differences separately.',
    '2b34111a4a': 'This is a reproduction experiment with an early model and formal verifier. It gives no default production team size.',
    '5f6e431421': 'Beta availability at announcement. Retain local history and check endpoint compatibility.',
    '0da3e1f22e': 'Interventions varied by environment and coordination failure. These tasks do not establish one optimal topology.',
    '9e41bbb2eb': 'The completed offering includes the exercised option. Use this dated closing release for the final total.',
    'a367b3b70d': 'Pricing is an earlier event than trading or closing.',
    '0a5eff5589': 'The November 18 release confirms registration effectiveness.',
    'f055f45242': 'The November 20 release retrospectively confirms the November 19 trading date.',
}
SCOPES = {
    'jack-clark.net': 'Personal newsletter. Keep reported research, author forecasts and fiction separate.',
    'darioamodei.com': 'Personal essay with month precision. Do not infer an adopted institutional limit.',
    'alignment.anthropic.com': 'Research by the named authors in the studied settings. Preserve simulation, collaboration and evaluation limits.',
    'transformer-circuits.pub': 'Team research priorities. A direction of investigation does not establish a solved monitoring problem.',
    'claude.dev/blog/': 'Developer practice on the named workload and versions. Validate transfer with paired local cases.',
    '/resources/articles/': 'Product or customer material at announcement. Preserve plan, region, preview, attribution and deployment limits.',
    'measuring-capabilities-pacing': 'Jared Kaplan’s analysis distinguishes loss trends, capability benchmarks and proposals by other authors.',
    'wellbeing-ai-use': 'Associations in a selected user sample do not identify causal effects.',
    'working-with-ai': 'Customer interview evidence does not measure economy-wide outcomes.',
    'how-researchers-use-claude': 'Observed usage and hypothetical acceleration scenarios have different evidence status.',
    'provable-inference': 'Research prototype. Its proof applies to the specified computation under the stated assumptions.',
    'claude-fable-and-mythos-5-2': 'Distinguish release models, prerelease evaluations, deployment safeguards and access conditions.',
    '27d60918d218125e7504bc7354c4b4626ec56b11.pdf': 'System card. Separate tested configurations, simulated examples and shipped models.',
    'c04f003491bd1cfa2ce9cb045252dd.pdf': 'Internal adversarial review written in August. Only excerpts were published on December 2.',
    '/constitution': 'Normative guidance for desired behavior. Newly captured wording has no inferred retroactive publication date.',
    '/responsible-scaling-policy': 'Overview and update log. Distinguish dated updates from the effective dates of linked policy documents.',
}
THEMES = [
    ('对齐研究补充多代理协调失败、模拟机器人和自动化测试。结果受任务、环境和验证方式限制。', ['worse-together','hhh-robots','automated-em-search']),
    ('前沿节奏讨论区分预训练损失、下游能力与治理提案。保留作者归属与测量局限。', ['measuring-capabilities-pacing','pace-the-frontier-part-2']),
    ('新增风险报告内部复核摘录和治理讨论。公开日、复核时间与政策生效日分别处理。', ['responsible-scaling-policy','measuring-capabilities-pacing','pace-the-frontier']),
    ('补充跨会话记忆、验证器、多代理协调与持续运行的边界。架构选择要结合失败案例。', ['components-of-agent-memory','how-the-claude-code-team','worse-together','always-on-agents']),
    ('企业访谈支持研究工作流程变化，样本不足以直接估计全行业的生产率或就业影响。', ['working-with-ai','how-researchers-use-claude']),
    ('用户福祉调查需保留抽样限制，区分相关关系和因果效应。', ['wellbeing-ai-use','welfare-regard']),
    ('安全评测与代码验证都需要检查测量本身的失效方式，并分别核对领域和方法假设。', ['building-strong-safety','how-the-claude-code-team','measuring-capabilities-pacing']),
    ('团队研究侧重监测与行为归因，同时继续探索单神经元解释方法的边界。', ['priorities-update','neuron-basis']),
    ('新增推理验证原型与企业代理权限管理材料。实验保证、部署假设及实际覆盖分别判断。', ['provable-inference','enterprise-guide-to-securing','enterprise-security-updates']),
]
VOICES = {
    'anthropic-institution':'本轮纳入模型发布、安全评测、风险复核和发行进展。机构公告与具名作者分析分开。',
    'dario-amodei':'新增 11 月个人文章 We Must Pace the Frontier, Part 2。保留月份精度，区分个人建议与正式政策。',
    'jack-clark':'新增 Import AI 479–483。保留个人评论、研究转述及虚构文本之间的边界。',
    'amanda-askell':'本轮未新增可独立确认的个人立场，沿用既有证据。',
    'chris-olah':'团队优先事项与个人署名分开，致谢不推定为个人立场。',
}


def curate_release(release: Path, baseline: Path, apply=False):
    delta = release/'delta'
    units = {u['analysis_unit_id']:u for u in read_rows(delta/'analysis-units.jsonl.gz')}
    passages = {p['passage_id']:p for p in read_rows(delta/'passages.jsonl.gz')}
    claims = read_rows(delta/'atomic-claims.jsonl.gz')
    statuses, scopes, reviews, availability = [], [], [], []
    for uid, u in units.items():
        url, observed = u['canonical'], u['observed_at']
        notes = [note for key,note in SCOPES.items() if key in url]
        if notes:
            scopes.append(dict(analysis_unit_id=uid,source_canonical=url,scope_notes=notes,
                               review_scope='Source context only, no blanket human review'))
        if not u['published_at']:
            month = next((dt.datetime.strptime(d['value'],'%B %Y').strftime('%Y-%m')
                          for d in u['extraction']['date_evidence'] if d['kind']=='visible_month_only; exact day unavailable'),'')
            evidence = dict(kind='captured_source_body', analysis_unit_id=uid, source_canonical=url,
                            raw_sha256=u['raw_sha256'], source_record_id=u['source_seed_record_ids'][0], observed_at=observed)
            availability.append(evidence)
            statuses.append(make_status('publication_window', [], url, 'Capture establishes availability only.', observed,
                unit_ids=[uid], valid_from=month+'-01' if month else '',
                extra=dict(publication_month=month,available_by=local_day(observed),availability_evidence=evidence)))
        if '/legal/' in url:
            header = text_for(u, passages)[:450]
            match = re.search(r'Effective\s*(Nov \d+, 2026)',header)
            if not match: raise ValueError('Check effective date for '+url)
            statuses.append(make_status('effective_window',[],url,'Native effective date in the legal header.',observed,
                unit_ids=[uid],valid_from=dt.datetime.strptime(match[1],'%b %d, %Y').date().isoformat()))
    for relation in read_rows(delta/'version-relations.jsonl'):
        uid = relation['new_analysis_unit_id']
        u = units[uid]
        statuses.append(make_status('superseded',[],u['canonical'],
            'Current page captured with changed content. Preserve earlier wording for earlier queries. This observation does not date a policy change.',
            u['observed_at'],unit_ids=[relation['prior_analysis_unit_id']],valid_until=local_day(u['observed_at']),
            extra={'replacement_analysis_unit_ids':[uid]}))
    by_suffix = {}
    for c in claims:
        key = c['claim_id'][-10:]
        if key in by_suffix: raise ValueError('ambiguous claim suffix')
        by_suffix[key] = c
    for suffix,note in REVIEWS.items():
        c = by_suffix[suffix]
        validate_bound_claim(c,units,passages)
        e = c['evidence'][0]
        reviews.append(dict(claim_id=c['claim_id'],passage_id=e['passage_id'],exact_quote_sha256=e['exact_quote_sha256'],
            analysis_unit_id=e['analysis_unit_id'],source_canonical=units[e['analysis_unit_id']]['canonical'],
            reviewer_type='AI assistant',human_reviewed=False,human_gold_promotion=False,review_state='machine_checked',
            scope_notes=[note],epistemic_force='quoted_position' if suffix=='94bc2a6cd2' else None))
    with gzip.open(baseline/'data/atomic-claims.jsonl.gz','rt') as stream:
        prior = [json.loads(line)['claim_id'] for line in stream if 'nuwa1804-unit-8d8d236ab04e75d34d1a' in line]
    def transition(keys, old_keys, replacement, day, reason):
        targets = [by_suffix[k]['claim_id'] for k in keys]
        for suffix in old_keys:
            match, = [key for key in prior if key.endswith(suffix)]
            targets.append(match)
        successor = by_suffix[replacement]
        unit = units[successor['evidence'][0]['analysis_unit_id']]
        statuses.append(make_status('superseded',targets,unit['canonical'],reason,unit['observed_at'],
                          valid_until=day,replacements=[successor['claim_id']]))
    transition(['2604ff21f4'],['9f1c07cd'],'0a5eff5589','2026-11-18','Registration declared effective.')
    transition(['84d6624f6f','995ea926ca','8d598fc428','08897ae908'],[],'a367b3b70d','2026-11-18','Priced terms replace preliminary estimates.')
    transition(['d7f428faae','6a49a423f9','ef4292a7bb'],['cd75bb7f'],'9e41bbb2eb','2026-11-20','Closing announcement confirms trading and total including the option.')
    for rule in statuses:
        rule['status_id'] = rule['status_id'].replace('oct30','dec07')
    audit = dict(date='2026-12-07',reviewed_claims=len(reviews),scoped_sources=len(scopes),
                 new_statuses=len(statuses),human_gold_promotions=0,delta_sha256=digest((delta/'atomic-claims.jsonl.gz').read_bytes()))
    result = {'audit':audit,'claim-reviews':reviews,'source-scope-notes':scopes,
              'source-availability':availability,'current-status':statuses}
    if apply:
        dest = release/'curation'
        dest.mkdir(exist_ok=True)
        for key, value in result.items():
            name = 'curation-audit.json' if key=='audit' else key+'.jsonl'
            (dest/name).write_bytes(json_bytes(value) if key=='audit' else b''.join(map(json_bytes,value)))
    return result
