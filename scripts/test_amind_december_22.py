"""Replay the five discovery channels, editorial boundaries and current evidence index."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys
import unittest

import amind_channels as channels
import curate_amind_december_22 as plan
from refresh_amind_sources import rows, normalize, sha

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT/'release/amind-v1-increment-2026-12-22'
BASE = ROOT/'release/amind-v1-increment-2026-12-21'
DATA = ROOT/'skills/amind/data'
CHECKS = ROOT/'reviews/2026-12-22-update/validation'
sys.path.insert(0,str(DATA.parent/'scripts'))
import lifecycle
import query


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class December22(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = read(DATA/'manifest.json')
        cls.db = sqlite3.connect((DATA/'amind-full-index.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)
        cls.db.row_factory = sqlite3.Row
        cls.rules = lifecycle.load_records(DATA,cls.manifest)
        cls.units = {u['analysis_unit_id']:u for u in rows(BATCH/'delta/analysis-units.jsonl.gz')}
        cls.claims = rows(BATCH/'delta/atomic-claims.jsonl.gz')
        cls.audit = read(BATCH/'audits/channels.json')

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def state(self,suffix,when):
        found = self.db.execute(query.INDEX_SELECT+' WHERE c.claim_id LIKE ?',('%'+suffix,)).fetchall()
        self.assertEqual(len(found),1)
        return lifecycle.assess(query.enriched_row(found[0],{}),self.rules,when,plan.DATE)['eligible']

    def test_population_and_unchanged_history(self):
        m=read(BATCH/'manifest.json')
        self.assertEqual((m['source_observation_cutoff'],m['release_id'],m['base_release_id']),
                         (plan.DATE,BATCH.name,BASE.name))
        self.assertEqual(read(CHECKS/'final.json')['versions']['amind'],'1.9.0')
        counts=m['counts']
        self.assertEqual((counts['analysis_units'],counts['atomic_claims'],counts['passages']),(2190,190685,26962))
        self.assertEqual(counts,read(CHECKS/'final.json')['counts'])
        self.assertEqual((len(self.units),len(self.claims),len(rows(BATCH/'delta/passages.jsonl.gz'))),(216,8900,1818))
        self.assertEqual(len(rows(BATCH/'data/current-status.jsonl')),376)
        self.assertEqual(self.rules[:376],rows(BATCH/'data/current-status.jsonl'))
        self.assertEqual(self.rules[:278],rows(BASE/'data/current-status.jsonl'))
        self.assertEqual(len(rows(DATA/'evidence-kernel.jsonl')),54)

    def test_catalog_and_release_replay(self):
        self.assertEqual(channels.channel_report(BATCH),self.audit)
        self.assertEqual({k:v['collected'] for k,v in self.audit.items()},dict(zip(channels.SOURCES,[14,21,97,66,11])))
        self.assertEqual(sum(len(v['metadata_only']) for v in self.audit.values()),10)
        self.assertEqual(sum(v.get('material_bullets',0) for v in self.audit.values()),103)
        self.assertEqual(sum(v.get('bullets',0) for v in self.audit.values()),13057)

    def test_fragments_are_only_native_release_ids(self):
        for base,anchor in [(channels.CODE,'2-1-353'),(channels.PLATFORM,'december-18-2026')]:
            self.assertEqual(normalize(base+'#'+anchor),base+'#'+anchor)
        self.assertEqual(normalize(channels.LEIKE+'p/test#footnote'),channels.LEIKE+'p/test')

    def test_nonmaterial_siblings_excluded(self):
        selected=channels.material(channels.CODE,['Added a hand pointer over buttons',
            'Added earlier_results to claude -p --output-format json','Fixed tooltip padding'])
        self.assertEqual(len(selected),1)
        self.assertEqual(selected[0][1],'result-format')
        self.assertTrue(channels.importance(channels.CODE,'Breaking change: JSON output now returns nested objects'))
        self.assertFalse(channels.importance(channels.PLATFORM,'Added a footer link to the documentation.'))
        uid,=[k for k,u in self.units.items() if u['canonical']==channels.CODE+'#2-1-353']
        body=(ROOT/self.units[uid]['text_path']).read_text()
        self.assertIn('earlier_results',body)
        self.assertIn('structured_output',body)
        self.assertNotIn('Added a hand pointer',body)

    def test_future_and_invalid_release(self):
        from amind_source_recovery import cached
        raw = cached(BATCH,channels.CODE)
        entries,audit=channels.release_entries(channels.CODE,raw,'2026-12-17')
        self.assertNotIn(channels.CODE+'#2-1-353',[x['url'] for x in entries])
        self.assertEqual(next(r for r in audit if r['version']=='2.1.353')['selected'],[])
        with self.assertRaises(ValueError):
            channels.article(raw,{**entries[0],'section_sha256':'0'*64})

    def test_no_unsupported_credits(self):
        for c in self.claims:
            u=self.units[c['evidence'][0]['analysis_unit_id']]
            if u['canonical'].startswith(channels.LEIKE):
                self.assertEqual((c['voice']['name'],c['voice']['organization']),('Jan Leike',''))
            if u['canonical'].startswith(channels.COOK) and u['authors']!=['Anthropic']:
                self.assertEqual(c['voice']['organization'],'')
                self.assertEqual(c['voice']['name'],', '.join(u['authors']))

    def test_release_and_undated_states(self):
        self.assertTrue(self.state('91d93bb62d','2026-12-15'))
        self.assertFalse(self.state('91d93bb62d','2026-12-18'))
        self.assertTrue(self.state('063f7cb433',plan.DATE))
        self.assertFalse(self.state('c256365c72','2026-12-20'))
        self.assertTrue(self.state('c256365c72',plan.DATE))

    def test_editorial_review_reproduction(self):
        audit=read(BATCH/'curation/curation-audit.json')
        path=BATCH/'audits/curation-inputs'/(audit['delta_sha256']+'.jsonl.gz')
        self.assertEqual(sha(path.read_bytes()),audit['delta_sha256'])
        reviews=rows(BATCH/'curation/claim-reviews.jsonl')
        scopes=rows(BATCH/'curation/source-scope-notes.jsonl')
        self.assertEqual((len(reviews),len(scopes),audit['human_gold_promotions']),(40,216,0))
        self.assertEqual(plan.apply_claim_reviews(rows(path),reviews,scopes),self.claims)
        self.assertEqual({r['claim_id'][-10:] for r in reviews},set(plan.REVIEWS))

    def test_theme_scope_and_support(self):
        prior={t['theme_id']:t for t in rows(BASE/'data/theme-catalog.jsonl')}
        for t in rows(BATCH/'data/theme-catalog.jsonl'):
            key=t['theme_id']
            then=set(prior[key]['supplement_claim_ids'])
            now=set(t['supplement_claim_ids'])
            self.assertLessEqual(then,now)
            if key in plan.SUPPLEMENT_UPDATES:
                note,ids=plan.SUPPLEMENT_UPDATES[key]
                self.assertEqual((t['supplement_as_of'],t['current_supplement_zh']),(plan.DATE,note))
                self.assertEqual({s[-10:] for s in now-then},set(ids))
            else:
                self.assertEqual(then,now)

    def test_checkpoints_and_scope(self):
        after=read(BATCH/'audits/source-checkpoints.json')
        before=read(BASE/'audits/source-checkpoints.json')
        self.assertEqual(set(after)-set(before),set(channels.SOURCES))
        self.assertEqual(Counter(r['status'] for r in after.values()),dict(ingestion_verified=94,failed_discovery=8))
        for source in self.manifest['source_coverage']['failed_entry_points']:
            self.assertEqual(after[source]['last_success_at'],before[source]['last_success_at'])
        self.assertEqual(read(BATCH/'audits/collection-summary.json')['failed'],[])
        self.assertEqual(Counter(r['disposition'] for r in rows(BATCH/'delta/source-decisions.jsonl')),
                         dict(baseline_redirect_alias=6,new_work=216,unchanged_body=1))

    def test_published_dataset_receipt(self):
        from amind_source_recovery import cached
        m=json.loads(cached(BATCH,channels.ECON+'/resolve/main/v1.0/manifest.json'))
        r=read(CHECKS/'economic-index.json')
        self.assertEqual(r['rows'],16795492)
        self.assertEqual(r['data_through'],m['data_through'])
        for name,detail in r['files'].items():
            self.assertEqual(detail['sha256'],m['files'][name]['sha256'])
            self.assertEqual(sum(detail['monthly_rows'].values()),m['files'][name]['rows'])
            self.assertEqual(max(detail['monthly_rows']),m['release'])


if __name__=='__main__':
    unittest.main()
