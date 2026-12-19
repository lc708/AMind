"""Regression checks against the actual December package and dated retrieval."""
import gzip
import json
from pathlib import Path
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'skills/amind/data'
sys.path.insert(0, str(DATA.parent/'scripts'))
import lifecycle
import query


class DecemberPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((DATA/'manifest.json').read_text())
        cls.rules = lifecycle.load_records(DATA, cls.manifest)
        cls.db = sqlite3.connect((DATA/'amind-full-index.sqlite3').as_uri()+'?mode=ro&immutable=1', uri=True)
        cls.db.row_factory = sqlite3.Row

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def row(self, suffix):
        rows = self.db.execute(query.INDEX_SELECT + ' WHERE c.claim_id LIKE ?', ('%'+suffix,)).fetchall()
        self.assertEqual(len(rows), 1)
        return query.enriched_row(rows[0], {})

    def eligible(self, row, day):
        return lifecycle.assess(row, self.rules, day, self.manifest['source_observation_cutoff'])['eligible']

    def test_release_population(self):
        self.assertGreaterEqual(self.manifest['source_observation_cutoff'], '2026-12-07')
        frozen = ROOT / 'release/amind-v1-increment-2026-12-07/data'
        for file,table,key,expected in [('atomic-claims','claims','claim_id',157496),
                                        ('analysis-units','sources','analysis_unit_id',1698)]:
            with gzip.open(frozen/(file+'.jsonl.gz'),'rt') as stream:
                original = {json.loads(row)[key] for row in stream}
            self.assertEqual(len(original),expected)
            self.assertTrue(original <= {r[0] for r in self.db.execute(f'SELECT {key} FROM {table}')})
        rules = [json.loads(r) for r in (frozen/'current-status.jsonl').read_text().splitlines()]
        self.assertEqual(len(rules),163)
        self.assertEqual(self.rules[:len(rules)],rules)

    def test_pricing_replaces_proposal_without_erasing_filing(self):
        for suffix in ('9f1c07cd','8d598fc428','2604ff21f4'):
            row = self.row(suffix)
            self.assertTrue(self.eligible(row, '2026-11-17'))
            self.assertFalse(self.eligible(row, '2026-11-18'))
        self.assertTrue(self.eligible(self.row('8ba89f52'), '2026-12-07'))

    def test_closing_evidence_does_not_leak_back_to_trading_day(self):
        for suffix in ('f055f45242','9e41bbb2eb'):
            row = self.row(suffix)
            self.assertFalse(self.eligible(row, '2026-11-19'))
            self.assertTrue(self.eligible(row, '2026-11-20'))
        self.assertFalse(self.eligible(self.row('d7f428faae'), '2026-11-20'))

    def test_personal_essay_preserves_month_precision(self):
        row = self.row('5862a43bd1')
        self.assertFalse(self.eligible(row, '2026-11-15'))
        self.assertTrue(self.eligible(row, '2026-12-07'))
        self.assertEqual(row['voice']['name'], 'Dario Amodei')

    def test_other_authors_proposal_stays_reported(self):
        self.assertEqual(self.row('94bc2a6cd2')['epistemic_force'], 'quoted_position')
        self.assertEqual(self.row('cb37808f4f')['voice']['name'], 'Jared Kaplan')

    def test_developer_blog_additions(self):
        self.assertEqual(self.db.execute("SELECT count(*) FROM sources WHERE canonical LIKE '%claude.dev/blog/%' AND published_at > '2026-10-30' AND published_at <= '2026-12-07'").fetchone()[0], 5)


if __name__ == '__main__':
    unittest.main()
