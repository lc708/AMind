"""Verify recovered sources, archival boundaries, authorship and date-sensitive search."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import re
import unicodedata
import unittest

import amind_source_recovery as recovery
import curate_amind_december_21 as plan
from refresh_amind_sources import rows, normalize, sha

ROOT=Path(__file__).resolve().parents[1]
BATCH=ROOT/'release/amind-v1-increment-2026-12-21'
BASE=ROOT/'release/amind-v1-increment-2026-12-20'
DATA=ROOT/'skills/amind/data'
sys.path.insert(0,str(DATA.parent/'scripts'))
import lifecycle
import query


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class December21(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest=read(DATA/'manifest.json')
        cls.rules=lifecycle.load_records(DATA,cls.manifest)
        cls.db=sqlite3.connect((DATA/'amind-full-index.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True)
        cls.db.row_factory=sqlite3.Row
        cls.units={u['analysis_unit_id']:u for u in rows(BATCH/'delta/analysis-units.jsonl.gz')}
        cls.claims=rows(BATCH/'delta/atomic-claims.jsonl.gz')
        cls.report=read(BATCH/'audits/source-recovery.json')
        cls.summary=cls.report['outcomes']

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def row(self,key):
        result=self.db.execute(query.INDEX_SELECT+' WHERE c.claim_id LIKE ?',('%'+key,)).fetchall()
        self.assertEqual(len(result),1,key)
        return query.enriched_row(result[0],{})

    def state(self,key,day):
        return lifecycle.assess(self.row(key),self.rules,day,self.manifest['source_observation_cutoff'])

    def test_installed_population_and_history(self):
        self.assertEqual((self.manifest['skill_version'],self.manifest['source_observation_cutoff']),('1.8.0',plan.DATE))
        self.assertEqual(self.manifest['previous_release_id'],BASE.name)
        self.assertEqual((len(self.units),len(self.claims),len(rows(BATCH/'delta/passages.jsonl.gz'))),(26,388,121))
        self.assertEqual(self.db.execute('select count(*) from sources').fetchone()[0],1974)
        self.assertEqual(self.db.execute('select count(*) from claims').fetchone()[0],181785)
        self.assertEqual(len(rows(DATA/'passages.jsonl.gz')),25144)
        self.assertEqual(len(self.rules),278)
        self.assertEqual(self.rules[:254],rows(BASE/'data/current-status.jsonl'))
        self.assertEqual(len(rows(DATA/'evidence-kernel.jsonl')),54)

    def test_field_references_across_both_editions(self):
        def compact(value):
            return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', value)).casefold()

        audit=read(BATCH/'audits/field-coverage.json')
        evidence=ROOT/'skills/amind-fde/references/evidence.json'
        self.assertEqual(sha(evidence.read_bytes()),audit['evidence_sha256'])
        field={s['id']:s for s in read(evidence)['sources']}
        passages={p['passage_id']:p for p in rows(BATCH/'data/passages.jsonl.gz')}
        bound=0
        for entry in audit['outcomes']:
            source=field.pop(entry['id'])
            self.assertEqual(source['url'],entry['url'])
            locators={c['id']:compact(c['locator']) for c in source['claims']}
            for key,ids in entry['locator_passages'].items():
                needle=locators.pop(key)
                if not ids:
                    self.assertIn(entry['id'],('index','kevin'))
                    raw=recovery.cached(BATCH,source['url'])
                    self.assertEqual(sha(raw),entry['raw_sha256'])
                    self.assertIn(needle,compact(raw.decode()))
                else:
                    bound+=1
                for pid in ids:
                    passage=passages[pid]
                    self.assertIn(needle,compact(passage['text']))
                    self.assertIn(passage['analysis_unit_id'],entry['new_units']+entry['retained_units'])
            self.assertFalse(locators)
        self.assertFalse(field)
        self.assertEqual((len(audit['outcomes']),bound),(34,74))
        self.assertEqual((audit['indexed_sources'],audit['locators'],audit['passage_bound']),(32,76,bound))

    def test_all_eight_replayed(self):
        self.assertEqual(recovery.recovery_report(BATCH,BASE),self.report)
        self.assertEqual((len(self.summary),self.report['unique_failed_urls']),(8,16))
        self.assertEqual(set(self.summary),set(self.manifest['source_coverage']['failed_entry_points']))
        self.assertEqual(read(BATCH/'audits/checkpoint-verification.json')['advanced'],89)
        previous=read(BASE/'audits/source-checkpoints.json')
        current=read(BATCH/'audits/source-checkpoints.json')
        for key in self.summary:
            self.assertEqual(current[key]['last_success_at'],previous[key]['last_success_at'])
            self.assertEqual(current[key]['status'],'failed_discovery')

    def test_selected_bodies_do_not_mask_failed_discovery(self):
        audit=read(BATCH/'audits/collection-summary.json')
        self.assertEqual((audit['live_captures'],audit['archived_bodies'],audit['failed']),(43,9,[]))
        self.assertEqual(Counter(r['disposition'] for r in rows(BATCH/'delta/source-decisions.jsonl')),
                         dict(unchanged_body=8,baseline_redirect_alias=6,editorial_or_template_change=12,new_work=26))
        comparison=read(BATCH/'audits/discovery-comparison.json')
        self.assertEqual((comparison['added'],comparison['absent']),(48,8))
        self.assertEqual(set(comparison['changelog_added']),{plan.WEEK,plan.GA})

    def test_archived_children_and_attachments(self):
        report=self.summary['anthropic-historical-policy-seeds']
        self.assertEqual(len(report['confirmed_alternate_attachments']),2)
        self.assertEqual(len(report['responses']),9)
        parent=normalize(recovery.UK)
        self.assertNotIn(parent,{u['canonical'] for u in self.units.values()})
        for r in report['responses'].values():
            u=self.units[r['analysis_unit_id']]
            self.assertEqual(u['canonical'],normalize(r['canonical']))
            self.assertEqual(plan.local_day(u['observed_at']),'2023-11-30')
            self.assertFalse(u['published_at'])
            self.assertNotIn('\u00ad', (ROOT/u['text_path']).read_text())

    def test_archive_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            test=Path(tmp)
            (test/'sources').mkdir()
            index=read(BATCH/'sources/archive-index.json')
            index[0]['raw_path']='../other'
            (test/'sources/archive-index.json').write_text(json.dumps(index))
            with self.assertRaisesRegex(ValueError,'archive path'):
                recovery.archive_bodies(test)
        with self.assertRaises(ValueError):
            recovery.archived_request(recovery.archive_bodies(BATCH),dict(url=recovery.UK,archive_sha256='bad'))

    def test_wrong_attachment_identity_rejected(self):
        link=dict(url='retired',anchor_text='title')
        replacement=dict(url='https://example.org/doc.pdf',unit_id='a',raw_sha256='1',anchors=['title'])
        with self.assertRaises(ValueError):
            recovery.archived_links(dict(body_links=[link]),{'retired':replacement},
                {replacement['url']:dict(analysis_unit_id='a',raw_sha256='2')})

    def test_archival_availability_and_current_policy(self):
        for key in ('d88f1bac8b','8d3fa3dee1','04899401f6'):
            self.assertFalse(self.state(key,'2023-10-05')['eligible'])
            self.assertTrue(self.state(key,'2023-11-30')['eligible'])
            self.assertIn('historical_only',self.state(key,plan.DATE)['reasons'])
            self.assertEqual(self.row(key)['voice']['name'],'Anthropic')

    def test_dario_reconciliation(self):
        self.assertEqual(len(self.summary['dario-archive']['reviewed_works']),7)
        article=self.summary['dario-verified-written-seeds']
        self.assertEqual((len(article['reviewed_works']),article['matched_lines']),(5,193))
        self.assertNotIn(article['analysis_unit_id'],self.units)
        self.assertEqual(self.row('034c6020b6')['voice']['name'],'Dario Amodei')
        self.assertFalse(any('548 Market' in c['evidence'][0]['exact_quote'] for c in self.claims))

    def test_profile_is_not_an_archive(self):
        entries=[r for key,r in self.summary.items() if 'notebook' in key]
        self.assertEqual(len(entries),3)
        self.assertTrue(all(r['outcome']=='partial_public_profile_only' and not r['profile_has_posts'] for r in entries))
        self.assertFalse(any('substack.com' in u['canonical'] for u in self.units.values()))

    def test_bibliography_and_coauthor_scope(self):
        group=self.summary['jared-kaplan-publications']
        self.assertEqual((len(group['papers']),sum(group['directory_rows'].values())),(12,159))
        for r in group['papers'].values():
            uid=r['analysis_unit_id']
            self.assertGreater(len(self.units[uid]['authors']),1)
            cs=[c for c in self.claims if c['evidence'][0]['analysis_unit_id']==uid]
            self.assertTrue(cs)
            for c in cs:
                self.assertIn('Kaplan',c['voice']['name'])
                self.assertNotIn(c['voice']['name'],('Anthropic','Jared Kaplan'))
                self.assertFalse(c['voice']['organization'])
        self.assertEqual(self.row('1beb0e7ab2')['voice']['name'],'Jared Kaplan')

    def test_edition_not_first_submission(self):
        self.assertFalse(self.state('ce14b89e62','2021-07-07')['eligible'])
        self.assertTrue(self.state('ce14b89e62','2021-07-14')['eligible'])
        self.assertEqual(self.state('314024108b','2022-02-02')['publication_availability'],'uncertain')

    def test_corrected_rollout(self):
        for key in ('090a239a42','d2e4e1652a','755fd25027'):
            self.assertTrue(self.state(key,'2026-12-17')['eligible'])
            self.assertFalse(self.state(key,'2026-12-18')['eligible'])
        self.assertTrue(self.state('d3b2acdd98',plan.DATE)['eligible'])
        self.assertFalse(self.state('2cbbeb528d','2026-12-17')['eligible'])
        self.assertTrue(self.state('2cbbeb528d','2026-12-18')['eligible'])

    def test_announced_is_not_effective(self):
        self.assertEqual(self.row('4178ae3af9')['epistemic_force'],'forecast')
        self.assertTrue(self.state('8f25c344d3','2027-01-20')['eligible'])
        self.assertFalse(self.state('8f25c344d3','2027-01-21')['eligible'])
        self.assertTrue(self.state('7d58890441','2027-01-21')['eligible'])

    def test_review_replay_and_exact_bonds(self):
        audit=read(BATCH/'curation/curation-audit.json')
        self.assertEqual((audit['reviewed_claims'],audit['human_gold_promotions']),(34,0))
        path=BATCH/'audits/curation-inputs'/(audit['delta_sha256']+'.jsonl.gz')
        self.assertEqual(sha(path.read_bytes()),audit['delta_sha256'])
        reviews=rows(BATCH/'curation/claim-reviews.jsonl')
        scopes=rows(BATCH/'curation/source-scope-notes.jsonl')
        self.assertEqual(plan.apply_claim_reviews(rows(path),reviews,scopes),self.claims)
        reviews[0]['exact_quote_sha256']='0'*64
        with self.assertRaises(ValueError):
            plan.apply_claim_reviews(rows(path),reviews,scopes)

    def test_local_theme_scope(self):
        prior={t['theme_id']:t for t in rows(BASE/'data/theme-catalog.jsonl')}
        for t in rows(DATA/'theme-catalog.jsonl'):
            key=t['theme_id']
            if key in plan.SUPPLEMENT_UPDATES:
                self.assertEqual(t['supplement_as_of'],plan.DATE)
                self.assertLess(set(prior[key]['supplement_claim_ids']),set(t['supplement_claim_ids']))
            else:
                self.assertEqual(t['supplement_claim_ids'],prior[key]['supplement_claim_ids'])


if __name__=='__main__':
    unittest.main()
