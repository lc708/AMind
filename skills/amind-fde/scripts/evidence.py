#!/usr/bin/env python3
"""Offline lookup over the FDE collection. Plain text and JSON share the same rows."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'references' / 'evidence.json'
ALIASES = {
    '基础设施': ('infrastructure', 'infra', '交付准备', 'readiness'),
    '容量': ('capacity', '压测', '限流'), '追踪': ('observability', '可观测性', 'trace'),
    '复跑': ('consistency', '重复运行', '稳定性'), '团队管理': ('manager', '主管', '经理'),
    '影子': ('shadow', '并行处理', '影子模式', '影子运行'),
    '交接': ('handoff', 'handover', '接管', '移交'),
    '试点': ('pilot', 'poc', '概念验证'), '评测': ('eval', 'evals', '评价', '评估'),
    '验收': ('acceptance', '验收标准'), '上线': ('go live', 'go/no-go', '投产', '签署'),
    '调研': ('discovery', '访谈', '发现需求'), '招聘': ('hiring', '岗位', '招人'),
    '复用': ('产品化', 'blueprint', '产品反馈'), '采用': ('adoption', '推广'),
    '培训': ('residency', 'academy', '驻训'), '选场景': ('优先级', '选型', '场景选择'),
    '播客': ('podcast', '访谈录', '访谈节目'), '回退': ('rollback', '回滚', '撤回'),
    '言论': ('观点', '发言', '公开表态'), '选客': ('客户筛选', '筛选客户'), '案例': ('case study', '客户案例'),
    '常驻': ('always-on', '常开'), '子智能体': ('多代理', 'subagents', '子代理'),
    '代码现代化': ('modernization', '现代化迁移'), '前线部署': ('前置部署', '前沿部署', 'fde', '驻场工程师'),
}


def norm(s):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', s).casefold())


def expand(term):
    key = norm(term)
    variants = {key}
    if key:
        for word, names in ALIASES.items():
            group = {norm(v) for v in (word, *names)}
            if key in group:
                variants.update(group)
    return variants - {''}


def find(data, query='', kind=None, ident=None):
    groups = [expand(term) for term in query.split()]
    rows = []
    for s in data['sources']:
        if kind and s['kind'] != kind:
            continue
        meta = norm(' '.join([s['id'], s['title'], s['author'], s['kind'], *s['topics']]))
        if s['kind'] == 'field':
            meta += 'forwarddeployedengineeringfde'
        if s['kind'] == 'interview':
            meta += '访谈节目'
        hits = []
        for c in s['claims']:
            if ident and ident not in (s['id'], c['id']):
                continue
            content = norm(c['locator'] + ' ' + c['summary'])
            if c.get('speaker'):
                content += norm(c['speaker']) + '言论'
            scores = [max([3 if t in content else 1 if t in meta else 0 for t in g] or [0])
                      for g in groups]
            if all(scores):
                hits.append((sum(scores), c))
        if hits:
            best = max(score for score, _ in hits)
            priority = {'field': 2, 'interview': 1, 'collection': -1}.get(s['kind'], 0) if groups else 0
            if any('访谈' in group or '播客' in group for group in groups) and s['kind'] == 'interview':
                priority += 5
            rows.append((best + priority, dict(s, claims=[c for score, c in hits if score == best])))
    return [row for _, row in sorted(rows, key=lambda r: -r[0])]


def main():
    data = json.loads(DATA.read_text(encoding='utf-8'))
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('terms', nargs='*', help='space-separated keywords, all required')
    p.add_argument('--id', help='exact source or claim ID')
    p.add_argument('--kind', choices=sorted({s['kind'] for s in data['sources']}))
    p.add_argument('--list', action='store_true', help='show titles and IDs only')
    p.add_argument('--json', action='store_true')
    a = p.parse_args()
    rows = find(data, ' '.join(a.terms), a.kind, a.id)
    if a.list:
        rows = [{k: s[k] for k in ('id', 'kind', 'date', 'title')} for s in rows]
    if a.json:
        print(json.dumps({'observed': data['observed'], 'results': rows}, ensure_ascii=False, indent=2))
    else:
        print(f"观察于 {data['observed']} · {len(rows)} 个来源")
        for s in rows:
            print(f"\n[{s['id']} · {s['kind']} · {s['date'] or '日期未标'}] {s['title']}")
            if not a.list:
                print(s['author'], s['url'])
                if s.get('archive_url'):
                    print('  历史存档', s['archived_at'], s['archive_url'])
                for c in s['claims']:
                    speaker = f" [{c['speaker']}]" if c.get('speaker') else ''
                    print(f"  {c['id']} 〔{c['locator']}〕{speaker} {c['summary']}")
                    if c.get('amind_claim_id'):
                        print('  主库', c['amind_claim_id'])
                print('  边界  ' + s['limit'])
    return 0 if rows else 1


if __name__ == '__main__':
    raise SystemExit(main())
