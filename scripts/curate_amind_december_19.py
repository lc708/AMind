"""Bound context checks, attribution and time windows for the December 19 increment."""
from __future__ import annotations

import datetime as dt
import gzip
import json
from pathlib import Path
import re

from curate_amind_october_30 import (apply_claim_reviews, digest, json_bytes, local_day,
                                    make_status, read_rows, text_for, validate_bound_claim)

# The keys identify claims, not document titles. Exact passages and offsets are
# checked again before these judgements are applied to the delta.
REVIEWS = {
    'f6f3a7729f': 'The authors report a contribution from pretraining data in the tested settings. This does not establish a single cause of misalignment.',
    '3b8c736cdd': 'Changes to training and detection followed observed concealment. The report explicitly describes residual cases.',
    '247aceba89': 'The December update revises the assessment of automated AI R&D risk. Preserve the separate misalignment rating.',
    '714c73618a': 'The misalignment assessment remains low with less confidence. The automated R&D assessment changed separately.',
    'a797a62341': 'Uncertain is a qualitative assessment, not a probability or a high rating.',
    '1b763a0cb5': 'December 15 removed the security subgoal only. The alignment work is still on the Roadmap.',
    '431d33bb52': 'The alignment subgoal is only partially achieved. Read with the completed security subgoal.',
    '39c28ecc90': 'The December 15 correction limits signing to text outputs on first-party production deployments, with exceptions.',
    '988ef5b1a4': 'Principles appeared December 15. The December 18 Roadmap records fulfillment of the proposal goal, not adoption of legislation.',
    '550aa36563': 'Edition 3.4 describes a risk-report cadence distinct from model-specific system cards.',
    'f31749397b': 'This December 18 announcement concerns the next Opus model. Do not apply it retroactively to deployed releases.',
    'd0c2750d5b': 'Read the supported plan and regional limitations before using this December 10 availability announcement.',
    'c27a7c781e': 'The rollout excludes the EEA, UK and Switzerland at announcement.',
    'c40b97a3ff': 'General availability refers to Claude Tag in Slack. Other integration and plan boundaries require their own evidence.',
    '44c3943965': 'The two betas have different access conditions, specific to each product.',
    '9fb4fb8a3d': 'Sticha presents a repeatable process for enterprise deployments. The customer must supply their own sign-off criteria.',
    '6b372c2803': 'A correctness certificate defines required outcomes. Change approval is a separate organizational decision.',
    'fbfcffb371': 'Bricken describes a recurring delivery bottleneck. Check the actual data, access and infrastructure dependencies in each pilot.',
    '7f570b25db': 'Hu describes an architecture for always-on agents. Preserve event, persistence and permission boundaries.',
    '8fa7713e83': 'Amandeep Khurana, answer beginning at 00:09:33 in The Product Podcast E310. The hosting platform is not the speaker.',
    'ce2610a228': 'Kevin Bai in an edited talk transcript. Generalization is a longer-term product choice, not an organizational mandate.',
    '7b45f0b04f': 'The trial distinguishes project starts from papers posted or submitted over the study period.',
    'a63dcb8c52': 'US industry-level productivity trends have plausible alternative explanations. The authors explicitly caution against causal attribution.',
    '6248a13474': 'Internal activity at Anthropic. Counts of agents and workers alone cannot estimate labor displacement or productivity.',
    '66f9a21e0c': 'A collective-action argument, not proof that one governance arrangement works in every environment.',
    'fbcd06d51b': 'A result about birth-year recall for a specific model and probe. Layer numbers are model-specific.',
    'd630660950': 'The December circuits update labels these early experiments as preliminary. Publication precision is one month.',
    '59647e516d': 'The measurement covers named repositories, June through October. A forward fix is not counted as a revert.',
    '5c71c776ef': 'This exclusion is specific to the revert metric in the study. Count fixes separately.',
    '420cbfa517': 'The account concerns two named teams and their domain experts. It does not establish a universal grading protocol.',
    '5362758ca4': 'The stated budget is an example of a harness constraint. Test its effect before removing a limit.',
    '430c55bfc3': 'Nolan Koblischke describes a candidate object, independently found in parallel. This is not a confirmed planetary designation.',
    '985b875975': 'The catalog contains candidates for follow-up. Validation requires independent evidence.',
}

# Editorial assignments supplement the keyword matches without creating
# matching terms that were absent from the actual passages.
TOPICS = {
    'disciplined-agent-engineering': ('6b372c2803','9fb4fb8a3d','fbfcffb371','7f570b25db'),
    'measurement-and-adaptive-evaluation': ('59647e516d','5c71c776ef','420cbfa517'),
    'economic-transition-and-distribution': ('7b45f0b04f',),
    'human-agency-values-and-welfare': ('66f9a21e0c',),
    'mechanistic-legibility': ('fbcd06d51b',),
    'security-and-defense-in-depth': ('44c3943965',),
}

SCHEDULED = {
    '067c7c376b': ('2027-02-16','Auto mode check requirement.'),
    'f9f8bf33de': ('2027-02-16','Same announcement, subject to its version constraint.'),
    '9b5e311dbd': ('2027-01-19','Enterprise default in this rollout.'),
    '76f198a3ea': ('2027-01-15','Applies to the specified existing organizations and roles.'),
    '177f79cb85': ('2027-01-06','Default setting for most Enterprise organizations.'),
    'b0cbfd4ca2': ('2026-12-22','Marketplace removal only. The separate end of service is dated to January, without an exact day.'),
}

SCOPES = {
    '/customers/': 'Vendor-published customer case. Metrics and quoted judgments are scoped to the named organization.',
    '/resources/articles/': 'Preserve individual bylines, quoted customer accounts and product access limits at announcement.',
    '/changelog/': 'Dated release note. Preserve rollout platform, plan, beta, region and administrator settings.',
    'claude.dev/': 'Engineering experience on the specified versions and workloads. Evaluate on local tasks before generalizing.',
    'alignment.anthropic.com/': 'Research or incident disclosure. Separate examples, internal models, deployed behavior and mitigations.',
    'transformer-circuits.pub/': 'Preserve model, experimental setup and preliminary status.',
    'jack-clark.net/': 'Personal commentary and reported research. Fiction is outside the claims.',
    'buzzsprout.com/': 'Interview with multiple speakers. Identify the speaker at the transcript time code.',
    'ai.engineer/talks/': 'Edited conference account attributed to Kevin Bai. Do not treat as a verbatim transcript.',
    'fdepod.substack.com/': 'Personal writing by Kevin Bai, distinct from institutional policy.',
    'job-boards.greenhouse.io/': 'Role-specific posting observed on December 19. Hiring descriptions do not establish organization-wide practice.',
    '/podcast/': 'Keep guest and host speech separate. The episode date does not date the recording or every described event.',
    '/legal/': 'The native header dates the effective terms. Website capture does not establish original publication.',
    '/research/working-papers/': 'Working paper. A landing page and attached report are not independent evidence.',
    '/economic-index-december': 'Observed associations, selected usage surfaces and individual studies have distinct populations.',
    '/institute/scaling-agents': 'Internal usage and controlled experiments have distinct denominators and limited external validity.',
    '/responsible-scaling-policy': 'Use dated entries and the named policy edition. Roadmap goals and completed work differ.',
    '/transparency/': 'Preserve each reporting period separately, including archived content.',
    'expanding-safeguards-ai-research': 'Next-model announcement, not proof of activation on earlier models.',
    '/conjectures': 'Exploratory hypotheses and funding announcements do not demonstrate validated scientific outcomes.',
}

THEMES = [
    ('预训练数据研究和隐瞒行为披露分别讨论行为成因、观测与干预。内部评测和实际部署需要分开看。', ['pretraining-misalignment','active-concealment']),
    ('区分能力增长模型、内部代理使用和受控实验。代理数量本身无法衡量生产率。', ['acceleration-in-ai-capabilities','scaling-agents']),
    ('12 月的两项风险判断不同。核对路线图时分别检查安全子目标、对齐子目标和外部评估提案。', ['risk-report-updates','responsible-scaling-policy','policy-principles']),
    ('企业代理交付要验证数据和权限是否就绪，分别约定正确性、签批与交接条件。', ['how-anthropics-engineers','code-modernization','dont-let-infrastructure','unhobbling']),
    ('经济指数和社科随机试验使用不同样本与指标。项目启动、论文产出和行业生产率不能互相替代。', ['economic-index-december','social-science-rct','scaling-agents']),
    ('群体决策会受激励和共享资源影响。代理的授权、监督与例外处理仍需明确负责人。', ['multi-agent-governance','how-anthropics-engineers','workload-authorization']),
    ('评测要明确评分依据和统计口径。代码回退率遗漏向前修复，使用时应同时核对分母与时间窗。', ['how-teams-evaluate','our-prs-doubled','unhobbling']),
    ('出生年份回忆实验和自然语言自编码器进展具有不同的实验边界，后者是初步报告。', ['birthyears','december-update']),
    ('工作负载授权和企业访问控制要区分产品、权限范围、试用状态与审批责任。', ['workload-authorization','dont-let-infrastructure','enterprise-frontier-safeguards']),
]
VOICES = {
    'anthropic-institution': '新增风险评估、路线图、经济指数、工程和交付资料。保留个人署名、客户口述和研究条件。',
    'dario-amodei': '核对了个人站点和署名材料，本轮未新增可确认的独立立场。',
    'jack-clark': '补录 Import AI 484。个人评论、引述和虚构叙事分开处理，研究合作者按原署名保留。',
    'amanda-askell': '本轮未新增可确认的个人立场，保留已有资料。',
    'chris-olah': '团队研究按原作者归属，不将团队更新推定为个人观点。',
}

RSP_EDITION_STARTS = {
    '1.0': '2023-09-19', '2.0': '2024-10-15', '2.1': '2025-03-31',
    '2.2': '2025-05-14', '3.0': '2026-02-24', '3.1': '2026-04-02',
    '3.2': '2026-04-29', '3.3': '2026-05-26', '3.4': '2026-07-08',
}
# Explicitly dated updates are eligible on the date of the recorded change.
# The rest of a revised page is only known by observation.
DATED = {
    '2026-12-10': ('714c73618a', 'a797a62341'),
    '2026-12-15': ('1b763a0cb5','431d33bb52','39c28ecc90','8fe0316d81','92f08d5013',
                   '806ac4216f','c2ab4e8a98','bd11597be0','d2b7d09d3c'),
    '2026-12-18': ('988ef5b1a4',),
}
CHANGES = [
    ('corrected', ('ca105e1369','8e9e6cacc0'), '39c28ecc90', '2026-12-15',
     'Both October copies overstated signing coverage. The dated correction gives the narrower scope.'),
    ('superseded', ('96b78e1cee',), '988ef5b1a4','2026-12-18',
     'The Roadmap records fulfillment of the evaluator proposal goal. The distinct January goal remains separate.'),
    ('superseded', ('ee64f7ae82','84523a66b8','a018ded661','5e479eab62','ce54620b24'), 'd0c2750d5b','2026-12-10',
     'Duet left research preview and removed the waitlist. Keep the original launch event and regional limits.'),
    ('superseded', ('25e987052c','583234c7a5','557ab49ffd','b48e8e8f6f'), 'c40b97a3ff','2026-12-08',
     'Slack availability supersedes the earlier beta description. This does not extend access to other products.'),
]


def effective_day(text):
    clean = re.sub(r'[\u200b\u202a-\u202e\ufeff]', '', text[:550])
    match = re.search(r'Effective\s*([A-Za-z]+ \d{1,2}, \d{4})', clean)
    if not match:
        raise ValueError('missing effective date in the captured header')
    for fmt in ('%b %d, %Y', '%B %d, %Y'):
        try:
            return dt.datetime.strptime(match[1],fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError('unrecognized effective date')


def curate_release(release: Path, baseline: Path, apply=False):
    delta = release/'delta'
    units = {u['analysis_unit_id']: u for u in read_rows(delta/'analysis-units.jsonl.gz')}
    passages = {p['passage_id']: p for p in read_rows(delta/'passages.jsonl.gz')}
    claims = read_rows(delta/'atomic-claims.jsonl.gz')
    by_suffix = {c['claim_id'][-10:]: c for c in claims}
    if len(by_suffix) != len(claims):
        raise ValueError('ambiguous claim suffix')
    statuses, scopes, reviews, availability = [], [], [], []
    ids = {}
    for c in claims:
        ids.setdefault(c['evidence'][0]['analysis_unit_id'], []).append(c['claim_id'])
    for key, note in REVIEWS.items():
        c = by_suffix[key]
        validate_bound_claim(c,units,passages)
        e = c['evidence'][0]
        reviews.append(dict(claim_id=c['claim_id'],passage_id=e['passage_id'],exact_quote_sha256=e['exact_quote_sha256'],
            analysis_unit_id=e['analysis_unit_id'],source_canonical=units[e['analysis_unit_id']]['canonical'],
            reviewer_type='AI assistant',human_reviewed=False,human_gold_promotion=False,review_state='machine_checked',
            reviewed_theme_ids=[name for name, keys in TOPICS.items() if key in keys],
            scope_notes=[note],epistemic_force='asserted' if key=='550aa36563' else None))

    transitions = {r['new_analysis_unit_id']:r for r in read_rows(delta/'version-relations.jsonl')}
    dated = {by_suffix[key]['claim_id']:day for day,keys in DATED.items() for key in keys}
    editions = {}
    overview = next(u for u in units.values() if u['canonical'].endswith('/responsible-scaling-policy'))
    directory = text_for(overview,passages)
    for uid, u in units.items():
        url, observed = u['canonical'], u['observed_at']
        day = local_day(observed)
        notes = [note for key,note in SCOPES.items() if key in url]
        scope = dict(analysis_unit_id=uid,source_canonical=url,scope_notes=notes,
                     review_scope='AI source-context checks, no human Gold promotion')
        if 'buzzsprout.com/' in url:
            text = text_for(u, passages)
            speakers = list(re.finditer(r'(?m)^(.{1,100}?) \| [^\n]*? (\d\d:\d\d:\d\d)$',text))
            scope['voice_sections'] = [
                dict(source_char_start=m.start(),
                     source_char_end=speakers[i+1].start() if i+1<len(speakers) else len(text),
                     voice_override=dict(name=m[1],organization='',attribution_basis='Speaker in the E310 transcript at '+m[2]),
                     scope_note='Interview answer or question starting at '+m[2])
                for i,m in enumerate(speakers)]
            if not any(m[1]=='Amandeep Khurana' and m[2]=='00:09:33' for m in speakers):
                raise ValueError('missing FDE interview time code')
        if u['title'].startswith('Anthropic’s Responsible Scaling Policy, Version '):
            version = u['title'].split()[-1]
            day = effective_day(text_for(u,passages))
            date_text = dt.date.fromisoformat(day).strftime('%B %d, %Y').replace(' 0',' ')
            if (version in editions or day != RSP_EDITION_STARTS[version]
                    or f'Version {version} (effective {date_text})' not in directory.replace(' and redline','')):
                raise ValueError('RSP edition or date not supported by the version directory: '+version)
            editions[version] = uid
            end = next((value for value in RSP_EDITION_STARTS.values() if value>day),'')
            notes.append('Version '+version+'. The end of the interval is inferred from the next official effective date.')
            statuses.append(make_status('effective_window',[],url,
                'PDF header and RSP version directory agree on the start. The next listed effective date bounds the prior edition.',
                observed,unit_ids=[uid],valid_from=day,valid_until=end,
                extra=dict(directory_analysis_unit_id=overview['analysis_unit_id'],edition=version)))
        elif '/legal/' in url:
            day = effective_day(text_for(u,passages))
            statuses.append(make_status('effective_window',[],url,
                'Effective date from the native terms header. Original publication remains unknown.',
                observed,unit_ids=[uid],valid_from=day))
        elif uid in transitions and any(cid in dated for cid in ids[uid]):
            groups = {}
            for cid in ids[uid]:
                groups.setdefault(dated.get(cid,day),[]).append(cid)
            for start, targets in sorted(groups.items()):
                reason = ('Explicitly dated RSP or Roadmap entry.' if start!=day else
                          'Other text of this edition is only confirmed by the capture date.')
                statuses.append(make_status('effective_window',targets,url,reason,observed,valid_from=start))
        elif not u['published_at']:
            month = next((dt.datetime.strptime(d['value'],'%B %Y').strftime('%Y-%m')
                          for d in u['extraction']['date_evidence'] if d['kind']=='visible_month_only; exact day unavailable'),'')
            evidence = dict(kind='captured_source_body',analysis_unit_id=uid,source_canonical=url,
                            raw_sha256=u['raw_sha256'],source_record_id=u['source_seed_record_ids'][0],observed_at=observed)
            availability.append(evidence)
            statuses.append(make_status('publication_window', [], url, 'Capture establishes availability by observation.', observed,
                unit_ids=[uid],valid_from=month+'-01' if month else '',
                extra=dict(publication_month=month,available_by=day,availability_evidence=evidence)))
        if notes:
            scopes.append(scope)
        if uid in transitions:
            statuses.append(make_status('superseded',[],url,
                'A new effective edition replaces the previous terms.' if '/legal/' in url else
                'Switch remaining wording at observation. Separately dated corrections are applied earlier.',
                observed,unit_ids=[transitions[uid]['prior_analysis_unit_id']],valid_until=day,
                extra={'replacement_analysis_unit_ids':[uid]}))
    if set(editions) != set(RSP_EDITION_STARTS):
        raise ValueError('missing RSP edition')

    wanted = {key for _,targets,*_ in CHANGES for key in targets}
    prior = {}
    with gzip.open(baseline/'data/atomic-claims.jsonl.gz','rt') as f:
        for line in f:
            cid = json.loads(line)['claim_id']
            if cid[-10:] in wanted:
                if cid[-10:] in prior:
                    raise ValueError('ambiguous historical target')
                prior[cid[-10:]] = cid
    for kind, targets, successor, start, note in CHANGES:
        new = by_suffix[successor]
        unit = units[new['evidence'][0]['analysis_unit_id']]
        statuses.append(make_status(kind,[prior[k] for k in targets],unit['canonical'],note,
            unit['observed_at'],valid_until=start,replacements=[new['claim_id']]))
    for key, (start, note) in SCHEDULED.items():
        c = by_suffix[key]
        validate_bound_claim(c,units,passages)
        unit = units[c['evidence'][0]['analysis_unit_id']]
        if '/changelog/' not in unit['canonical'] or not unit['published_at'] < start:
            raise ValueError('expected a dated advance announcement')
        statuses.append(make_status('effective_window',[c['claim_id']],unit['canonical'],
            'Announced schedule, subject to subsequent changes. '+note,unit['observed_at'],valid_from=start))
    for rule in statuses:
        rule['status_id'] = rule['status_id'].replace('oct30','dec19')
    audit = dict(date='2026-12-19',reviewed_claims=len(reviews),scoped_sources=len(scopes),
                 new_statuses=len(statuses),human_gold_promotions=0,delta_sha256=digest((delta/'atomic-claims.jsonl.gz').read_bytes()))
    result = {'audit':audit,'claim-reviews':reviews,'source-scope-notes':scopes,
              'source-availability':availability,'current-status':statuses}
    if apply:
        dest = release/'curation'
        dest.mkdir(exist_ok=True)
        for key,value in result.items():
            name = 'curation-audit.json' if key=='audit' else key+'.jsonl'
            (dest/name).write_bytes(json_bytes(value) if key=='audit' else b''.join(map(json_bytes,value)))
    return result
