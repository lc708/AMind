"""Replay source, edition and attribution checks without making network requests."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata
import unittest

import curate_amind_december_20 as plan
from refresh_amind_snapshot import Snapshot
from refresh_amind_sources import changelog_entries, rows

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'skills/amind/data'
BATCH = ROOT/'release/amind-v1-increment-2026-12-20'
BASE = ROOT/'release/amind-v1-increment-2026-12-19'
sys.path.insert(0, str(DATA.parent/'scripts'))
import lifecycle
import query


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def raw(release, url):
    key = hashlib.sha256(url.encode()).hexdigest()
    r = read(release/'sources/requests'/(key+'.json'))
    payload = gzip.decompress((release/r['raw_path']).read_bytes())
    if not r['ok'] or r['requested_url'] != url or hashlib.sha256(payload).hexdigest() != r['raw_sha256']:
        raise ValueError('capture drift')
    return payload


def compact(value):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', value)).casefold()


class December20Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = read(DATA/'manifest.json')
        cls.rules = lifecycle.load_records(DATA, cls.manifest)
        cls.db = sqlite3.connect((DATA/'amind-full-index.sqlite3').as_uri()+'?mode=ro&immutable=1', uri=True)
        cls.db.row_factory = sqlite3.Row
        cls.unit = {r['analysis_unit_id']: r for r in rows(BATCH/'delta/analysis-units.jsonl.gz')}
        cls.claims = rows(BATCH/'delta/atomic-claims.jsonl.gz')
        cls.decisions = rows(BATCH/'delta/source-decisions.jsonl')

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def row(self, suffix):
        result = self.db.execute(query.INDEX_SELECT+' WHERE c.claim_id LIKE ?', ('%'+suffix,)).fetchall()
        self.assertEqual(len(result), 1, suffix)
        return query.enriched_row(result[0], {})

    def eligible(self, suffix, date):
        return lifecycle.assess(self.row(suffix), self.rules, date,
                                self.manifest['source_observation_cutoff'])['eligible']

    def test_merged_population_and_history(self):
        self.assertGreaterEqual(self.manifest['source_observation_cutoff'],'2026-12-20')
        frozen = read(BATCH/'manifest.json')
        self.assertEqual(frozen['base_release_id'], BASE.name)
        for file, table, key, count in [('analysis-units','sources','analysis_unit_id',1948),
                                         ('atomic-claims','claims','claim_id',181397)]:
            with gzip.open(BATCH/'data'/(file+'.jsonl.gz'),'rt') as stream:
                ids = {json.loads(line)[key] for line in stream}
            self.assertEqual(len(ids),count)
            self.assertLessEqual(ids, {r[0] for r in self.db.execute(f'SELECT {key} FROM {table}')})
        self.assertEqual(len(rows(BATCH/'data/passages.jsonl.gz')), 25023)
        rules = rows(BATCH/'data/current-status.jsonl')
        self.assertEqual(len(rules), 254)
        self.assertEqual(self.rules[:254], rules)
        self.assertEqual(self.rules[:243], rows(BASE/'data/current-status.jsonl'))
        self.assertEqual(len(rows(DATA/'evidence-kernel.jsonl')), 54)

    def test_classification_is_not_a_publication_count(self):
        self.assertEqual(Counter(r['disposition'] for r in self.decisions),
                         dict(new_work=9, revised_work=3, baseline_redirect_alias=6, unchanged_body=11))
        self.assertEqual(sum(r.get('publication_partition')=='historical_backfill' for r in self.decisions), 9)
        self.assertEqual(max(u['published_at'] for u in self.unit.values()), '2026-12-18')
        self.assertTrue(all(plan.local_day(u['observed_at']) == '2026-12-20' for u in self.unit.values()))
        self.assertEqual(len(self.claims), 403)
        self.assertEqual(len(rows(BATCH/'delta/passages.jsonl.gz')), 49)

    def test_split_feed_fields_survive_chunk_boundaries(self):
        record = '{"slug":"example-note","publishedDate":"2026-12-10"}'
        def pack(parts):
            return ''.join('<script>self.__next_f.push([1,'+json.dumps(x)+'])</script>' for x in parts).encode()
        for i in range(1, len(record)):
            self.assertEqual(changelog_entries(pack([record[:i], record[i:]])), {'example-note':'2026-12-10'})
        self.assertEqual(changelog_entries(record.encode()), {'example-note':'2026-12-10'})
        with self.assertRaises(ValueError):
            changelog_entries(pack([record, record.replace('12-10','12-11')]))

    def test_changelog_is_bound_to_both_native_captures(self):
        previous = changelog_entries(raw(BASE, plan.CHANGELOG))
        current = changelog_entries(raw(BATCH, plan.CHANGELOG))
        self.assertEqual(previous, current)
        self.assertEqual(len(current), 377)
        self.assertEqual(max(current.values()), '2026-12-18')
        population = {u['canonical']:u['published_at'] for u in rows(BATCH/'data/analysis-units.jsonl.gz')}
        recent = {k:v for k,v in current.items() if v >= '2026-12-07'}
        self.assertEqual(len(recent), 81)
        for slug in recent.keys() | plan.NOTES:
            self.assertEqual(population[plan.CHANGELOG+'/'+slug], current[slug])
        self.assertFalse(self.eligible('dd21c1df40','2026-12-09'))
        self.assertTrue(self.eligible('dd21c1df40','2026-12-10'))

    def test_dated_backfills_do_not_reopen_outdated_rollouts(self):
        for earlier,later in [('59e52962fa','19bdee949c'),('c06e3d0379','0a577a41f4')]:
            self.assertEqual([self.eligible(x,'2026-12-16') for x in [earlier,later]],[True,False])
            self.assertEqual([self.eligible(x,'2026-12-17') for x in [earlier,later]],[False,True])
        self.assertTrue(self.eligible('306d527717','2026-12-20'))
        self.assertFalse(self.eligible('177f79cb85','2026-12-20'))

    def test_public_job_dates_and_edition_dates_are_distinct(self):
        board, jobs = plan.read_board(BATCH)
        self.assertEqual(plan.local_day(board['completed_at']), '2026-12-20')
        for suffix, key in [('13083ed23d','5099753008'),('fb629e822c','5302966008')]:
            claim = self.row(suffix)
            self.assertEqual(claim['attribution_class'],'reported_or_quoted_position')
            self.assertEqual(claim['source_published_at'],jobs[key]['first_published'][:10])
            self.assertFalse(self.eligible(suffix,'2026-12-19'))
            self.assertTrue(self.eligible(suffix,'2026-12-20'))

    def test_revision_switch_and_future_model_boundary(self):
        self.assertEqual([self.eligible(s,'2026-12-19') for s in ('f31749397b','5b7484f79f')],[True,False])
        self.assertEqual([self.eligible(s,'2026-12-20') for s in ('f31749397b','5b7484f79f')],[False,True])
        self.assertEqual(self.row('5b7484f79f')['epistemic_force'],'forecast')
        self.assertEqual(self.row('edf4027e7b')['epistemic_force'],'qualified')
        self.assertEqual(self.row('edf4027e7b')['voice']['name'],'Sam McCandlish')

    def test_roadmap_archive_keeps_the_closed_promise_in_history(self):
        self.assertTrue(self.eligible('988ef5b1a4','2026-12-18'))
        self.assertFalse(self.eligible('7698806830','2026-12-19'))
        self.assertTrue(self.eligible('7698806830','2026-12-20'))
        self.assertFalse(self.eligible('e5a8dc49cc','2026-12-20'))
        self.assertIn('December 15',self.row('7698806830')['exact_quote'])
        self.assertIn('December 18',self.row('7698806830')['exact_quote'])

    def test_partner_credits_remain_reported_positions(self):
        partner = [c for c in self.claims if c['voice']['voice_type']=='third_party_quote']
        self.assertEqual((len(partner),len({c['voice']['name'] for c in partner})),(20,7))
        for c in partner:
            self.assertEqual(c['epistemic_force'],'quoted_position')
            self.assertNotEqual(c['voice']['organization'],'Anthropic')
        row = self.row('94a28736a1')
        self.assertEqual((row['voice']['name'],row['voice']['organization']), ('Ram Ramalingam','Accenture'))
        self.assertEqual(row['attribution_class'],'reported_or_quoted_position')
        self.assertEqual(self.row('14a3f4db12')['voice']['name'],'Steve Corfield')
        self.assertEqual(self.row('15bb8d8ad3')['epistemic_force'],'forecast')

    def test_uncredited_quotes_do_not_gain_a_speaker(self):
        quote = '> “Example text”'
        unit = dict(canonical=plan.ACADEMY)
        self.assertFalse(list(Snapshot.attributed_spans(unit,quote)))
        self.assertFalse(list(Snapshot.attributed_spans(dict(canonical=plan.NOTICE),quote+'\n\nSomeone\n\nLead, Company')))
        with self.assertRaises(ValueError):
            list(Snapshot.attributed_spans(unit,quote+'\n\nSomeone\n\nMissing affiliation'))

    def test_companion_locators_and_context_only_references(self):
        coverage = read(BATCH/'audits/field-coverage.json')
        self.assertEqual((coverage['sources'],coverage['indexed_sources'],coverage['passage_bound']),(29,27,64))
        # Replay the exact 0.2.0 input even when the installed field package moves on.
        fde = ROOT/'reviews/2026-12-21-update/validation/fde-2026-12-20.json'
        self.assertEqual(coverage['evidence_sha256'],hashlib.sha256(fde.read_bytes()).hexdigest())
        locators = {x['id']:compact(x['locator']) for src in read(fde)['sources'] for x in src['claims']}
        self.assertEqual(len(locators),66)
        passages = {p['passage_id']:p for p in rows(BATCH/'data/passages.jsonl.gz')}
        for entry in coverage['outcomes']:
            for key,ids in entry['locator_passages'].items():
                needle = locators.pop(key)
                if not ids:
                    self.assertIn(entry['id'],('kevin','index'))
                    self.assertIn(needle, compact(raw(BATCH, entry['url']).decode()))
                for pid in ids:
                    self.assertIn(needle,compact(passages[pid]['text']))
                    self.assertIn(passages[pid]['analysis_unit_id'],entry['new_units']+entry['retained_units'])
        self.assertFalse(locators)

    def test_failed_entry_points_preserve_their_checkpoints(self):
        before = read(BASE/'audits/source-checkpoints.json')
        after = read(BATCH/'audits/source-checkpoints.json')
        self.assertEqual(len(after),97)
        incomplete = {key for key,state in after.items() if state['status']!='ingestion_verified'}
        self.assertEqual(incomplete,set(read(BATCH/'audits/discovery-summary.json')['failed_sources']))
        self.assertEqual(len(incomplete),8)
        for key in incomplete:
            self.assertEqual(after[key]['last_success_at'],before[key]['last_success_at'])
        self.assertFalse(read(BATCH/'audits/collection-summary.json')['failed'])

    def test_curation_replay_and_quotes(self):
        audit = read(BATCH/'curation/curation-audit.json')
        self.assertEqual((audit['reviewed_claims'],audit['new_statuses'],audit['human_gold_promotions']),(41,11,0))
        source = BATCH/'audits/curation-inputs'/(audit['delta_sha256']+'.jsonl.gz')
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),audit['delta_sha256'])
        replay = plan.apply_claim_reviews(rows(source),rows(BATCH/'curation/claim-reviews.jsonl'),
                                          rows(BATCH/'curation/source-scope-notes.jsonl'))
        self.assertEqual(replay,self.claims)

    def test_targeted_supplements_keep_prior_dates_elsewhere(self):
        existing = {t['theme_id']: t for t in rows(BASE/'data/theme-catalog.jsonl')}
        for theme in rows(BATCH/'data/theme-catalog.jsonl'):
            key = theme['theme_id']
            self.assertEqual(theme['count_scope'],BATCH.name)
            if key in plan.SUPPLEMENT_UPDATES:
                self.assertEqual(theme['supplement_as_of'],'2026-12-20')
                self.assertLess(set(existing[key]['supplement_claim_ids']),set(theme['supplement_claim_ids']))
            else:
                for field in ('current_supplement_zh','supplement_as_of','supplement_claim_ids'):
                    self.assertEqual(theme[field],existing[key][field])


if __name__ == '__main__':
    unittest.main()
