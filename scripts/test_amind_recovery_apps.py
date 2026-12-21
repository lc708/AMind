"""Offline checks of the December 21 application changes."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIELD = ROOT/'skills/amind-fde'
ENGINEERING = ROOT/'skills/amind-engineering'
EVAL = ROOT/'skills/eval-improve'
sys.path[:0] = [str(p/'scripts') for p in (FIELD, ENGINEERING, EVAL)]
import evidence
import mcp_skill_audit as mcp
import sample_budget as samples
from refresh_amind_sources import rows
from amind_source_recovery import cached

RELEASE = ROOT/'release/amind-v1-increment-2026-12-21'
CHECKS = ROOT/'reviews/2026-12-21-update/validation'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def run(script, path, expected):
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.run([sys.executable, '-I', '-B', str(script), str(path)],
                             cwd=tmp,capture_output=True,text=True,timeout=20)
    if out.returncode != expected:
        raise AssertionError(out.stderr or out.stdout)
    return json.loads(out.stdout) if expected != 2 else out.stderr


class Field(unittest.TestCase):
    def test_prior_locators_and_roles(self):
        old = read(ROOT/'reviews/2026-12-20-skills/validation/fde-sources.json')
        current = read(CHECKS/'fde-sources.json')
        self.assertLessEqual(old['verified_locators'].items(),current['verified_locators'].items())
        self.assertEqual((len(current['captures']),len(current['verified_locators'])),(34,76))
        for key in ('job','staff','usrole','manager'):
            self.assertTrue(current['captures'][key]['in_observed_listing'])

    def test_field_to_main(self):
        current = read(CHECKS/'fde-sources.json')
        claims = {c['claim_id']:c['evidence'][0] for c in rows(RELEASE/'delta/atomic-claims.jsonl.gz')}
        new = {c['id']:c for s in read(ROOT/'reviews/2026-12-22-update/validation/fde-2026-12-21.json')['sources'] for c in s['claims'] if 'amind_claim_id' in c}
        self.assertEqual(len(new),10)
        self.assertEqual(set(new),{r['field_id'] for r in current['main_index_links']})
        for link in current['main_index_links']:
            self.assertEqual(link['claim_id'],new[link['field_id']]['amind_claim_id'])
            item=claims[link['claim_id']]
            self.assertEqual((item['analysis_unit_id'],item['passage_id']),(link['unit_id'],link['passage_id']))
            self.assertIn(link['locator'],item['exact_quote'])

    def test_archive_timestamps_and_limit(self):
        archived = evidence.find(read(evidence.DATA),kind='archive')
        self.assertEqual({r['id'] for r in archived},{'retention','edgecases','modelcard'})
        for row in archived:
            self.assertIn('2023',row['limit'])
            self.assertIsNone(row['date'])
            self.assertTrue(row['archived_at'].startswith('2023-11-29'))
            self.assertTrue(row['archive_url'].endswith(row['url']))

    def test_new_queries(self):
        for query,key in [('MCP 技能 默认值','mcpskills'),('留存 协议','retention'),('任务分布 代表性','taskmix')]:
            self.assertEqual(evidence.find(read(evidence.DATA),query)[0]['id'],key)


class MCP(unittest.TestCase):
    def setUp(self):
        self.card=read(ENGINEERING/'assets/mcp-skill-check.json')

    def test_cli(self):
        out=run(ENGINEERING/'scripts/mcp_skill_audit.py',ENGINEERING/'assets/mcp-skill-check.json',0)
        self.assertEqual(out['status'],'evidence_consistent')
        self.assertEqual(out['plan_default'],'off')

    def test_source_binding(self):
        raw=cached(RELEASE,'https://code.claude.com/docs/en/mcp')
        for token in (b'disableDirectMcpSkills',b'Keep disabled',b'January 21, 2027',b'2.1.331',b'2.1.347'):
            self.assertIn(token,raw)

    def test_independent_controls(self):
        for server in ('direct','plugin','connector'):
            out=mcp.review(dict(self.card,server=server,disableDirectMcpSkills=None))
            self.assertIn('verify_managed_disableDirectMcpSkills',out['checks'])
            out=mcp.review(dict(self.card,server=server,connector_policy='unset'))
            self.assertIn('verify_connector_keep_disabled',out['checks'])

    def test_date_boundary(self):
        for day, status in [('2026-12-17','unconfirmed'),('2027-01-20','off'),('2027-01-21','announced_on')]:
            out=mcp.review(dict(self.card,as_of=day))
            self.assertEqual(out['plan_default'],status)
            self.assertEqual(out['status'],'review')

    def test_thresholds(self):
        old=dict(self.card,client_version='2.1.331')
        self.assertEqual(mcp.review(old)['plan_default'],'unconfirmed')
        self.assertEqual(mcp.review(dict(old,server='direct'))['plan_default'],'off')
        self.assertIn('below_documented_client_minimum',mcp.review(dict(old,server='direct',client_version='2.1.99'))['checks'])

    def test_ineligible_session_does_not_inherit_plan(self):
        for item in [dict(eligibility='excluded'),dict(eligibility='unknown'),dict(session='sdk'),dict(sign_in='key')]:
            self.assertEqual(mcp.review(dict(self.card,**item))['plan_default'],'unconfirmed')

    def test_mismatch_and_missing_observation(self):
        self.assertIn('observed_outcome_conflicts_with_goal',mcp.review(dict(self.card,observed_skill='loaded'))['checks'])
        self.assertIn('no_skill_observation',mcp.review(dict(self.card,observed_skill='untested'))['checks'])
        self.assertIn('stated_policy_blocks_requested_use',mcp.review(dict(self.card,goal='use',observed_skill='loaded'))['checks'])

    def test_opt_in(self):
        opt=dict(self.card,goal='use',observed_skill='loaded',connector_policy='enabled')
        self.assertEqual(mcp.review(opt)['status'],'evidence_consistent')
        self.assertEqual(mcp.review(dict(opt,server='plugin'))['status'],'review')
        self.assertEqual(mcp.review(dict(opt,plan='max'))['plan_default'],'on')

    def test_bad_input(self):
        for item in [dict(plan='business'),dict(as_of='2026-02-31'),dict(client_version='latest'),dict(disableDirectMcpSkills=1)]:
            with self.assertRaises(ValueError):
                mcp.review(dict(self.card,**item))


class Budget(unittest.TestCase):
    def setUp(self):
        self.plan=read(EVAL/'assets/sample-budget.json')

    def test_subset_probability(self):
        self.assertAlmostEqual(samples.pass_at_k(4,2,2),5/6)
        self.assertEqual(samples.pass_at_k(10,0,10),0)
        self.assertEqual(samples.pass_at_k(10,10,1),1)

    def test_first_attempt_is_ordered(self):
        out=run(EVAL/'scripts/sample_budget.py',EVAL/'assets/sample-budget.json',0)
        a=out['variants']['baseline']['aggregate']
        b=out['variants']['candidate']['aggregate']
        self.assertEqual((a['first_attempt_rate'],b['first_attempt_rate']),(0.5,0.0))
        self.assertEqual(a['pass_at_k']['3'],b['pass_at_k']['3'])
        self.assertGreater(b['pass_at_k']['1'],a['pass_at_k']['1'])

    def test_error_is_not_an_incorrect_model_answer(self):
        self.plan['variants']['candidate']['format']=['error','unscored']
        out=samples.audit(self.plan)
        self.assertEqual(out['status'],'incomplete')
        self.assertIsNone(out['variants']['candidate']['aggregate'])
        self.assertEqual(out['variants']['candidate']['unresolved']['format'],dict(missing=1,error=1,unscored=1))

    def test_variant_population(self):
        self.plan['variants']['candidate'].pop('exception')
        with self.assertRaises(ValueError):
            samples.audit(self.plan)

    def test_no_overbudget_or_unknown_outcomes(self):
        for entries in [['pass']*4,['unknown'],[True]]:
            self.plan['variants']['candidate']['exception']=entries
            with self.assertRaises(ValueError):
                samples.audit(self.plan)

    def test_no_duplicate_or_impossible_budget(self):
        for data in [dict(tasks=['a','a']),dict(k=[1,1]),dict(k=[False]),dict(k=[4]),dict(attempts_per_task=0)]:
            with self.assertRaises(ValueError):
                samples.audit(dict(self.plan,**data))
        with self.assertRaises(ValueError):
            samples.parse_unique([('a',1),('a',2)])


if __name__ == '__main__':
    unittest.main()
