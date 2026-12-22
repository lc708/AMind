"""Replay reviewed selections, catalog-only decisions and eligibility boundaries offline."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import amind_channels as channels
import amind_methods as methods
import curate_amind_methods as plan
from amind_source_recovery import cached
from refresh_amind_snapshot import Snapshot
from refresh_amind_sources import ROOT, put, putrows, rows, sha

BASE = ROOT/'release'/methods.BASE
BATCH = ROOT/'release'/methods.RELEASE
DATA = ROOT/'skills/amind/data'
sys.path.insert(0,str(DATA.parent/'scripts'))
import lifecycle
import query


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class ReviewedMethods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect((DATA/'amind-full-index.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)
        cls.db.row_factory=sqlite3.Row
        cls.manifest=read(DATA/'manifest.json')
        cls.rules=lifecycle.load_records(DATA,cls.manifest)
        cls.methods,cls.catalog=methods.policy()
        cls.claims=rows(BATCH/'delta/atomic-claims.jsonl.gz')

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def state(self,suffix,day):
        row,=self.db.execute(query.INDEX_SELECT+' WHERE c.claim_id LIKE ?',('%'+suffix,)).fetchall()
        return lifecycle.assess(query.enriched_row(row,{}),self.rules,day,plan.DATE)['eligible']

    def test_same_day_supplement_identity(self):
        for name in ('amind-v1',BASE.name,BATCH.name):
            self.assertTrue(lifecycle.valid_release_id(name))
        for invalid in (BASE.name+'-draft', BATCH.name+'/../', 'amind-v1-increment-2026-12-23-methods',None):
            self.assertFalse(lifecycle.valid_release_id(invalid))

    def test_counts_and_history(self):
        m=self.manifest
        self.assertEqual((m['release_id'],m['previous_release_id'],m['skill_version'],m['source_observation_cutoff']),
                         (BATCH.name,BASE.name,'1.9.1',plan.DATE))
        self.assertEqual(self.db.execute('select count(*) from sources').fetchone()[0],2196)
        self.assertEqual(self.db.execute('select count(*) from claims').fetchone()[0],190707)
        self.assertEqual(len(rows(DATA/'passages.jsonl.gz')),26968)
        self.assertEqual(len(rows(DATA/'evidence-kernel.jsonl')),54)
        self.assertEqual(len(self.rules),380)
        self.assertEqual(self.rules[:376],rows(BASE/'data/current-status.jsonl'))
        self.assertEqual(self.rules[376:],rows(BATCH/'curation/current-status.jsonl'))

    def test_exactly_six_selections(self):
        methods.verify_supplement(BATCH,BASE)
        self.assertEqual((len(self.methods),len(self.catalog)),(6,4))
        self.assertEqual(read(BATCH/'audits/collection-summary.json')['failed'],[])
        self.assertEqual(len(list((BATCH/'sources/texts').glob('*.md'))),6)
        self.assertEqual(read(BATCH/'audits/discovery-summary.json')['inherited_from'],BASE.name)
        self.assertEqual(self.manifest['source_coverage']['inherited_catalog'],BASE.name)

    def test_complete_mapping(self):
        coverage=read(BATCH/'audits/method-coverage.json')
        self.assertEqual(set(coverage['catalog_only']),self.catalog)
        self.assertEqual({r['url'] for r in coverage['methods']},set(self.methods))
        units={u['analysis_unit_id']:u for u in rows(BATCH/'delta/analysis-units.jsonl.gz')}
        index={c['claim_id']:c['evidence'][0] for c in self.claims}
        self.assertEqual((len(units),len(index),len(rows(BATCH/'delta/passages.jsonl.gz'))),(6,22,6))
        for r in coverage['methods']:
            spec=self.methods[r['url']]
            self.assertEqual(units[r['unit']]['canonical'],r['url'])
            self.assertEqual(spec['topic'],r['topic'])
            evidence=[index.pop(key) for key in r['claims']]
            self.assertEqual({e['analysis_unit_id'] for e in evidence},{r['unit']})
            self.assertCountEqual([e['exact_quote'] for e in evidence],spec['excerpts'])
            for key in r['claims']:
                self.assertTrue(self.state(key,plan.DATE),key)
        self.assertFalse(index)
        self.assertEqual(read(BATCH/'curation/curation-audit.json')['human_gold_promotions'],0)

    def test_theme_support(self):
        base={t['theme_id']:t for t in rows(BASE/'data/theme-catalog.jsonl')}
        current={t['theme_id']:t for t in rows(DATA/'theme-catalog.jsonl')}
        for key,(text,suffixes) in plan.SUPPLEMENT_UPDATES.items():
            then=set(base[key]['supplement_claim_ids'])
            now=set(current[key]['supplement_claim_ids'])
            self.assertLessEqual(then,now)
            self.assertEqual(current[key]['current_supplement_zh'],text)
            self.assertEqual({cid[-10:] for cid in now-then},set(suffixes))

    def test_revision_month_and_archive(self):
        self.assertTrue(self.state(plan.ORIGINAL,'2026-04-30'))
        self.assertFalse(self.state(plan.ORIGINAL,'2026-07-01'))
        self.assertFalse(self.state(plan.ORIGINAL,plan.DATE))
        for key in ('09f762f483','298c6ad8ca','95c16fc400'):
            self.assertFalse(self.state(key,'2026-07-30'))
            self.assertTrue(self.state(key,'2026-07-31'))

    def test_unknown_date_uses_observation(self):
        self.assertFalse(self.state('708f736ba3','2026-12-21'))
        self.assertTrue(self.state('708f736ba3',plan.DATE))

    def test_selection_tampering(self):
        for url,spec in self.methods.items():
            raw=cached(BATCH,url)
            self.assertEqual(methods.extract(raw,url)['text'],'\n\n'.join(spec['excerpts']))
            for key,substitute in [('text','other'),('paragraph_sha256','f'*64),('start',-1),('extra',True)]:
                record=json.loads(raw)
                record['entries'][0][key]=substitute
                with self.assertRaises(ValueError):
                    methods.extract(json.dumps(record),url)
            with self.assertRaises(ValueError):
                channels.article(raw,dict(channel=spec['channel'],url=url))

    def test_context_and_version_drift(self):
        url=channels.HF+'example'
        spec=dict(title='Example',channel='dataset',authors=[],published_at='',topic='benchmark_revision',
                  excerpts=['Reviewed.'],paragraph_sha256=[sha(b'Reviewed.')])
        with patch.object(methods,'policy',return_value=({url:spec},set())):
            raw=b'<h1>Example</h1><p>v11 (2026-07)</p><p>Reviewed.</p><pre><p>Ignored.</p></pre>'
            self.assertNotIn(b'Ignored',methods.project(raw,url))
            for changed in [raw.replace(b'v11',b'v12'),raw+b'<p>Reviewed.</p>',
                            raw.replace(b'Reviewed.',b'Reviewed. Changed.'),raw.replace(b'Example',b'Other')]:
                with self.assertRaises(ValueError):
                    methods.project(changed,url)

    def test_legacy_and_current_rules(self):
        for url,spec in self.methods.items():
            self.assertEqual(methods.route(spec['channel'],url,legacy=True),'catalog_only')
            self.assertEqual(methods.route(spec['channel'],url+'?utm_source=a'),'methods_only')
        for url in self.catalog:
            self.assertEqual(methods.route('dataset',url+'#anchor'),'catalog_only')
        self.assertEqual(methods.route('recipe',channels.COOK+'test-evaluation'),'prose')
        self.assertEqual(methods.route('dataset',channels.HF+'NewCard',signals='bioinformatics'),'review_required')
        self.assertEqual(methods.route('recipe',channels.COOK+'sre-example'),'review_required')

    def test_future_review_cannot_be_skipped_by_seed(self):
        key,=[k for k,v in channels.SOURCES.items() if v==channels.COOK]
        raw=b'<a href="/cookbook/example" aria-label="Incident review">Example</a>'
        entries,_=channels.channel_entries(key,raw,plan.DATE,None,review_metadata=True)
        self.assertEqual(entries[0]['review_signals'],'Incident review')
        with tempfile.TemporaryDirectory() as root:
            client=object.__new__(Snapshot)
            client.base=Path(root)/'base'
            client.release=Path(root)/'future'
            seeds=Path(root)/'seeds.json'
            client.a=SimpleNamespace(seeds=seeds,since=plan.DATE,max_candidates=0)
            client.known=set()
            entries+=rows(BATCH/'audits/method-candidates.jsonl')
            put(seeds,[dict(url=r['url']) for r in entries])
            putrows(client.release/'audits/discovery.jsonl',entries)
            queue=client.select()
            self.assertEqual({r['url'] for r in queue},set(self.methods))
            self.assertTrue(all(r['capture_mode']=='methods_only' for r in queue))
            decisions=rows(client.release/'audits/discovery-decisions.jsonl')
            self.assertEqual(decisions[0]['disposition'],'pending_method_review')
            self.assertEqual({r['url'] for r in decisions if r['disposition']=='catalog_metadata_only'},self.catalog)


if __name__=='__main__':
    unittest.main()
