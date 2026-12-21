#!/usr/bin/env python3
"""Verify a local Economic Index v1 export and summarize comparable monthly cells."""
import argparse
import csv
import datetime
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

FILES = ('1p_api.csv', 'claude_ai.csv', 'claude_code.csv')
HEADER = ('date_start','date_end','geo_id','geo_level','category_name','hierarchy_level',
          'metric_id','value','node_name','node_external_id')
METRICS = ('collaboration_bucket_augmentation_pct', 'collaboration_bucket_automation_pct')


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as h:
        for buf in iter(lambda: h.read(1024*1024), b''):
            digest.update(buf)
    return digest.hexdigest()


def summarize(folder):
    m = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    through = datetime.date.fromisoformat(m['data_through'])
    end = through + datetime.timedelta(days=1)
    if (through.isoformat()[:7] != m['release'] or end.day != 1 or
            m['version'].split('.')[0]!='1' or set(m['schema'])!=set(HEADER)):
        raise ValueError('unexpected schema, release or coverage date')
    report = {k:m[k] for k in ('release','version','data_through')}
    report['files'] = {}
    for name in FILES:
        path = folder/name
        expected = m['files'][name]
        digest = file_hash(path)
        if digest != expected['sha256']:
            raise ValueError(name+' hash mismatch')
        cells = {}
        counts = Counter()
        periods = {}
        with path.open(encoding='utf-8', newline='') as f:
            rows = csv.reader(f, strict=True)
            if tuple(next(rows, [])) != HEADER:
                raise ValueError(name+' column mismatch')
            for start, stop, geo, level, category, depth, metric, value, _, _ in rows:
                if start not in periods:
                    day = datetime.date.fromisoformat(start)
                    following = (day + datetime.timedelta(days=32)).replace(day=1)
                    if day.day!=1 or following>end:
                        raise ValueError(name+' month out of range')
                    periods[start] = following.isoformat()
                if stop != periods[start]:
                    raise ValueError(name+' non-monthly interval')
                counts[start[:7]] += 1
                if (stop==end.isoformat() and geo=='GLOBAL' and level=='global' and category=='overall'
                        and depth=='0' and metric in METRICS):
                    number = float(value)
                    if metric in cells or not math.isfinite(number) or not 0<=number<=100:
                        raise ValueError(name+' invalid or repeated cell')
                    cells[metric] = number
        n = sum(counts.values())
        if not n or n!=expected['rows'] or max(counts)!=m['release']:
            raise ValueError(name+' count or coverage mismatch')
        report['files'][name] = dict(sha256=digest,bytes=path.stat().st_size,rows=n,
            monthly_rows=dict(sorted(counts.items())),latest_global_overall={k:cells.get(k) for k in METRICS})
    report['rows'] = sum(item['rows'] for item in report['files'].values())
    report['scope'] = ('Published aggregate cells, not distinct people or conversations. '
                       'Percentages use separate product samples. Missing cells are null.')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(summarize(args.folder), ensure_ascii=False, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, csv.Error, OSError) as err:
        parser.error(str(err))


if __name__=='__main__':
    main()
