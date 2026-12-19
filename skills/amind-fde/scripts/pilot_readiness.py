#!/usr/bin/env python3
"""Summarize supplied pilot evidence and outstanding requests without granting access."""
import argparse
import json
from pathlib import Path

# These defaults are AMind planning prompts. They are not universal launch gates.
REQUESTS = {
    'data': '确认样本来源、用途和读取范围',
    'capacity': '核对后端容量、连接数和压测记录',
    'cases': '请专家标注输入、期望输出和例外',
    'gateway': '确认工具身份、路由和写入边界',
    'runtime': '核对运行环境、状态隔离和取消',
    'traces': '确认追踪字段、可见范围和保留期限',
    'evaluation': '提交可复跑的版本、评分器和结果',
    'compliance': '确认适用的隐私、审计和合规要求',
    'authority': '核对本阶段授权人、授权范围和期限',
    'isolation': '证明输出不会写回、通知或触发下游',
    'rollback': '核对停用、人工接管和恢复演练',
}
BASE = tuple(REQUESTS)[:8]
STAGES = {
    'mock': ('data', 'cases'),
    'sandbox': BASE,
    'shadow': BASE + ('authority', 'isolation', 'rollback'),
    'limited': BASE + ('authority', 'rollback'),
}


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def review(card):
    if not isinstance(card, dict) or set(card) != {'stage', 'scope', 'checks'}:
        raise ValueError('expected stage, scope and checks')
    stage, scope, checks = card['stage'], card['scope'], card['checks']
    if not filled(stage) or stage not in STAGES or not filled(scope) or not isinstance(checks, dict):
        raise ValueError('invalid stage, scope or checks')
    if set(checks) - set(REQUESTS):
        raise ValueError('unknown check')
    rows = []
    # Extra checks supplied by the customer still matter in a narrow prototype.
    for name in dict.fromkeys((*STAGES[stage], *checks)):
        item = checks.get(name, {})
        if not isinstance(item, dict) or set(item) - {'owner', 'state', 'evidence', 'reason'}:
            raise ValueError('invalid fields for '+name)
        state = item.get('state', 'unknown')
        if state not in ('unknown', 'documented', 'blocked', 'not_applicable'):
            raise ValueError('invalid state for '+name)
        for key in ('owner', 'evidence', 'reason'):
            if key in item and not filled(item[key]):
                raise ValueError('invalid '+key+' for '+name)
        if state == 'documented' and not (item.get('owner') and item.get('evidence')):
            state = 'unknown'
        if state == 'not_applicable':
            if name in ('authority', 'isolation', 'rollback') and name in STAGES[stage]:
                raise ValueError('cannot waive a live scope boundary: '+name)
            if not item.get('owner') or not item.get('reason'):
                raise ValueError('record owner and reason for an exclusion')
        rows.append(dict(item, check=name, state=state, request=REQUESTS[name]))
    open_items = [r for r in rows if r['state'] in ('unknown', 'blocked')]
    return {'scope': scope, 'stage': stage, 'checks': rows,
            'outstanding': [r['check'] for r in open_items],
            'status': 'blocked' if any(r['state']=='blocked' for r in rows) else
                      'needs_evidence' if open_items else 'ready_for_review',
            'limit': '按输入整理，未独立验证凭据。结果不构成授权、验收或上线。'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(review(json.loads(args.file.read_text(encoding='utf-8'))), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
