"""Exercise the December 19 evidence, dated transitions and source recovery."""
import datetime
import gzip
import hashlib
import json
import sqlite3
import sys
import unittest
from pathlib import Path

from refresh_amind_snapshot import extract_article
from refresh_amind_sources import normalize, rows

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'skills/amind/data'
BASE = ROOT/'release/amind-v1-increment-2026-12-07'
BATCH = ROOT/'release/amind-v1-increment-2026-12-19'
sys.path.insert(0, str(DATA.parent/'scripts'))
import lifecycle
import query


class December19Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((DATA/'manifest.json').read_text())
        cls.rules = lifecycle.load_records(DATA, cls.manifest)
        cls.db = sqlite3.connect((DATA/'amind-full-index.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)
        cls.db.row_factory = sqlite3.Row
        cls.decisions = rows(BATCH/'delta/source-decisions.jsonl')

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def row(self, suffix):
        found = self.db.execute(query.INDEX_SELECT+' WHERE c.claim_id LIKE ?', ('%'+suffix,)).fetchall()
        self.assertEqual(len(found),1,suffix)
        return query.enriched_row(found[0],{})

    def eligible(self, row, date):
        return lifecycle.assess(row,self.rules,date,self.manifest['source_observation_cutoff'])['eligible']

    def test_december_population(self):
        self.assertGreaterEqual(self.manifest['source_observation_cutoff'],'2026-12-19')
        for file, table, key, count in [('analysis-units','sources','analysis_unit_id',1936),
                                         ('atomic-claims','claims','claim_id',180994)]:
            with gzip.open(BATCH/'data'/(file+'.jsonl.gz'),'rt') as stream:
                frozen = {json.loads(line)[key] for line in stream}
            self.assertEqual(len(frozen),count)
            self.assertLessEqual(frozen, {r[0] for r in self.db.execute(f'SELECT {key} FROM {table}')})
        dates = [u['published_at'] for u in self.decisions if u.get('analysis_unit_id')]
        self.assertEqual(len(dates),238)
        self.assertEqual(sum('2026-12-08' <= x <= '2026-12-19' for x in dates),134)
        self.assertEqual(dates.count('2026-12-07'),9)
        self.assertEqual(max(dates),'2026-12-18')
        frozen_rules = rows(BATCH/'data/current-status.jsonl')
        self.assertEqual(len(frozen_rules),243)
        self.assertEqual(self.rules[:243],frozen_rules)

    def test_developer_blog_migrations_are_bound_and_not_reindexed(self):
        self.assertNotIn('not_fetched_candidate_limit',
                         {r['disposition'] for r in rows(BATCH/'audits/discovery-decisions.jsonl')})
        moved = [r for r in self.decisions if 'claude.dev/blog/' in r['url'] and r['disposition']=='baseline_redirect_alias']
        self.assertEqual(len(moved),6)
        for r in moved:
            self.assertEqual(r['alias_proof']['analysis_unit_id'],r['equivalent_analysis_unit_id'])
            self.assertEqual(r['alias_proof']['canonical'],r['canonical'])
            self.assertNotIn('analysis_unit_id',r)
            self.assertTrue(r['alias_proof']['body_sha256'])

    def test_attachment_matches_historical_pdf(self):
        fix, = [r for r in self.decisions if r['disposition']=='replaced_attachment']
        other, = [r for r in self.decisions if r['record_id']==fix['replacement_record_id']]
        self.assertNotIn('analysis_unit_id',fix)
        self.assertEqual(other['raw_sha256'],hashlib.sha256((BASE/'audits/historical-rsp-2.0.pdf').read_bytes()).hexdigest())
        self.assertEqual(other['raw_sha256'],fix['replacement_sha256'])
        self.assertTrue(other['title'].endswith('Version 2.0'))

    def test_full_field_collection_is_present(self):
        urls = {normalize(r['url']) for r in rows(BATCH/'audits/discovery.jsonl')
                if 'claude-notes-from-the-field' in r['sources']}
        self.assertEqual(len(urls),5)
        self.assertLessEqual(urls,{normalize(r[0]) for r in self.db.execute('SELECT canonical FROM sources')})
        self.assertEqual(sum('/changelog/' in r['canonical'] and bool(r.get('analysis_unit_id'))
                             for r in self.decisions),80)

    def test_transcript_timecode_and_forecast(self):
        answer = self.row('8fa7713e83')
        self.assertEqual(answer['voice']['name'],'Amandeep Khurana')
        self.assertEqual(answer['epistemic_force'],'quoted_position')
        self.assertIn('00:09:33',' '.join(answer['conditions']))
        notice = self.row('f31749397b')
        self.assertEqual(notice['voice']['name'],'Sam McCandlish')
        self.assertEqual(notice['epistemic_force'],'forecast')

    def test_roadmap_and_availability_changes(self):
        for previous, current, when in [('ca105e1369','39c28ecc90','2026-12-15'),
                                         ('8e9e6cacc0','39c28ecc90','2026-12-15'),
                                         ('96b78e1cee','988ef5b1a4','2026-12-18'),
                                         ('25e987052c','c40b97a3ff','2026-12-08'),
                                         ('ee64f7ae82','d0c2750d5b','2026-12-10')]:
            with self.subTest(previous=previous):
                before = (datetime.date.fromisoformat(when)-datetime.timedelta(days=1)).isoformat()
                old,new = self.row(previous),self.row(current)
                self.assertEqual([self.eligible(r,before) for r in (old,new)],[True,False])
                self.assertEqual([self.eligible(r,when) for r in (old,new)],[False,True])

    def test_edition_windows_and_legal_switches(self):
        rules = rows(BATCH/'curation/current-status.jsonl')
        editions = sorted([r for r in rules if r.get('edition')],key=lambda r:r['valid_from'])
        self.assertEqual([r['edition'] for r in editions],['1.0','2.0','2.1','2.2','3.0','3.1','3.2','3.3','3.4'])
        self.assertEqual([r['valid_until'] for r in editions],[r['valid_from'] for r in editions[1:]]+[''])
        self.assertEqual(editions[-1]['valid_from'],'2026-07-08')
        for suffix, day in [('/legal/aup','2026-12-08'),('/legal/privacy','2026-12-10')]:
            pair = [r for r in rules if r['source_canonical'].endswith(suffix)]
            self.assertEqual({(r['kind'],r['valid_from'] or r['valid_until']) for r in pair},
                             {('superseded',day),('effective_window',day)})

    def test_scheduled_changes_and_undated_material(self):
        for suffix in ('067c7c376b','f9f8bf33de','9b5e311dbd','76f198a3ea','177f79cb85','b0cbfd4ca2'):
            result = lifecycle.assess(self.row(suffix),self.rules,'2026-12-19','2026-12-19')
            self.assertEqual(result['reasons'],['not_yet_effective'])
        month = self.row('d630660950')
        self.assertFalse(self.eligible(month,'2026-12-18'))
        self.assertTrue(self.eligible(month,'2026-12-19'))

    def test_recommendations_and_false_author_labels(self):
        html = b'<main><ul><li>Authority to act</li></ul><p>'+b'Article text. '*20+b'</p><h2>Keep exploring</h2><p>Other title</p></main>'
        article = extract_article(html,'https://claude.com/resources/articles/example')
        self.assertEqual(article['authors'],[])
        self.assertIn('Article text',article['text'])
        self.assertNotIn('Other title',article['text'])


if __name__ == '__main__':
    unittest.main()
