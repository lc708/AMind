"""Offline regressions for release evidence, paired waits and external measurements."""
import copy
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from refresh_amind_sources import rows, normalize

ROOT = Path(__file__).resolve().parents[1]
ENG = ROOT/'skills/amind-engineering'
EVAL = ROOT/'skills/eval-improve'
FDE = ROOT/'skills/amind-fde'
BATCH = ROOT/'release/amind-v1-increment-2026-12-22'
PREV = ROOT/'release/amind-v1-increment-2026-12-21'
CHECKS = ROOT/'reviews/2026-12-22-update/validation'


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def load(skill,name):
    spec = importlib.util.spec_from_file_location(name,skill/'scripts'/(name+'.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


eng = load(ENG,'release_evidence')
ev = load(EVAL,'latency_frontier')
econ = load(FDE,'economic_index')
fde = load(FDE,'evidence')


class Release(unittest.TestCase):
    def setUp(self):
        self.plugin = read(ENG/'assets/plugin-rollout.json')
        self.cli = read(ENG/'assets/cli-turn.json')

    def test_served_can_lag_latest(self):
        result=eng.review(self.plugin)
        self.assertFalse(result['latest_is_served'])
        self.assertEqual(result['status'],'member_verified')
        self.assertEqual(eng.review(dict(self.plugin,target='r18'))['status'],'target_not_served')

    def test_member_evidence_required(self):
        for change,reason in [(dict(member_observed=None),'missing_evidence'),(dict(served=None),'missing_evidence'),
                              (dict(member_observed='r16'),'member_version_mismatch')]:
            self.assertEqual(eng.review({**self.plugin,**change})['status'],reason)

    def test_earlier_answer_never_fills_current_result(self):
        self.assertEqual(eng.review(self.cli)['status'],'current_result_verified')
        for patch,reason in [(dict(structured_output=None),'missing_structured_output'),
                             (dict(result_turn='turn-a'),'turn_mismatch'),(dict(result_turn=None),'missing_turn'),
                             (dict(earlier_results=['turn-b']),'turn_mismatch'),(dict(schema_valid=False),'schema_not_verified'),
                             (dict(version='2.1.332'),'verify_version_contract')]:
            self.assertEqual(eng.review({**self.cli,**patch})['status'],reason)

    def test_invalid_evidence(self):
        for patch in [dict(schema_valid=1),dict(version='latest'),dict(earlier_results={}),dict(kind='unrecognized')]:
            with self.assertRaises(ValueError):
                eng.review({**self.cli,**patch})

    def test_standalone_entrypoints(self):
        with tempfile.TemporaryDirectory() as path:
            for root,script,fixture in [(ENG,'release_evidence','plugin-rollout'),(ENG,'release_evidence','cli-turn'),
                                         (EVAL,'latency_frontier','paired-latency')]:
                args=[sys.executable,'-I','-B',str(root/'scripts'/(script+'.py')),str(root/'assets'/(fixture+'.json'))]
                self.assertIn('status',json.loads(subprocess.check_output(args,cwd=path)))


class Paired(unittest.TestCase):
    def setUp(self):
        self.data = read(EVAL/'assets/paired-latency.json')

    def test_order_independent(self):
        self.assertEqual(ev.compare(self.data)['status'],'candidate_for_validation')
        a=copy.deepcopy(self.data)
        a['candidate'].reverse()
        self.assertEqual(ev.compare(a),ev.compare(self.data))

    def test_failure_waits_count(self):
        self.data['candidate'][1].update(outcome='timeout',end_to_end_ms=2000)
        result=ev.compare(self.data)
        self.assertEqual(result['candidate']['accuracy'],0.5)
        self.assertEqual(result['candidate']['p95_end_to_end_ms'],2000)
        self.assertEqual(result['lost_passes'],['invoice/1'])
        self.assertEqual(set(result['blockers']),{'below_quality_floor','accuracy_regression','additional_errors','no_tail_improvement'})

    def test_missing_cost_blocks(self):
        del self.data['candidate'][0]['cost']
        r=ev.compare(self.data)
        self.assertEqual(r['blockers'],['incomplete_cost'])
        self.assertIsNone(r['candidate']['total_cost'])

    def test_cost_increase(self):
        self.data['candidate'][0]['cost']=1
        self.assertIn('higher_cost',ev.compare(self.data)['blockers'])

    def test_invalid_trials(self):
        for key,value in [('cost',True),('end_to_end_ms',float('nan')),('end_to_end_ms',-1),
                          ('outcome','excluded'),('trial_id','invoice/1'),('trial_id','not-paired')]:
            a=copy.deepcopy(self.data)
            a['candidate'][0][key]=value
            with self.assertRaises(ValueError):
                ev.compare(a)

    def test_missing_trial(self):
        self.data['candidate'].pop()
        with self.assertRaises(ValueError):
            ev.compare(self.data)


class ExternalData(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        self.manifest=dict(release='2026-10',data_through='2026-10-31',version='1.0',
                           schema=dict.fromkeys(econ.HEADER,'String'),files={})
        for f in econ.FILES:
            self.write(f)

    def write(self,name,stop='2026-11-01',copies=1):
        p=self.folder/name
        with p.open('w',newline='') as h:
            dest=csv.writer(h)
            dest.writerow(econ.HEADER)
            for _ in range(copies):
                dest.writerow(['2026-10-01',stop,'GLOBAL','global','overall',0,econ.METRICS[0],0,'a, b\nc','-'])
        self.manifest['files'][name]=dict(rows=copies,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        (self.folder/'manifest.json').write_text(json.dumps(self.manifest))

    def test_missing_vs_zero_and_quoted_newlines(self):
        r=econ.summarize(self.folder)
        self.assertEqual(r['rows'],3)
        self.assertEqual(r['files']['claude_ai.csv']['latest_global_overall'],dict(zip(econ.METRICS,[0,None])))

    def test_corrupted_export(self):
        (self.folder/'claude_ai.csv').write_text('corrupt')
        with self.assertRaisesRegex(ValueError,'hash'):
            econ.summarize(self.folder)

    def test_bad_interval_or_duplicate(self):
        for patch in [dict(stop='2026-10-31'),dict(copies=2)]:
            self.write('claude_code.csv',**patch)
            with self.assertRaises(ValueError):
                econ.summarize(self.folder)

    def test_fde_links_across_editions(self):
        check=read(CHECKS/'fde-sources.json')
        field=read(ROOT/'reviews/2026-12-22-methods/validation/fde-0.4.0.json')
        linked={c['id']:(s,c) for s in field['sources'] for c in s['claims'] if c.get('amind_claim_id')}
        self.assertEqual(len(linked),22)
        self.assertEqual((len(check['captures']),len(check['verified_locators'])),(39,88))
        units={u['analysis_unit_id']:u for r in (PREV,BATCH) for u in rows(r/'delta/analysis-units.jsonl.gz')}
        claims={c['claim_id']:c['evidence'][0] for r in (PREV,BATCH) for c in rows(r/'delta/atomic-claims.jsonl.gz')}
        for link in check['main_index_links']:
            s,c=linked.pop(link['field_id'])
            self.assertEqual(c['amind_claim_id'],link['claim_id'])
            evidence=claims[c['amind_claim_id']]
            self.assertEqual(evidence['passage_id'],link['passage_id'])
            self.assertEqual(evidence['analysis_unit_id'],link['unit_id'])
            self.assertIn(c['locator'],evidence['exact_quote'])
            self.assertEqual(normalize(s['url']),normalize(units[link['unit_id']]['canonical']))
        self.assertFalse(linked)

    def test_fde_queries(self):
        for q,key in [('课程完成','academyapi'),('经济指数 缺失值','indexschema'),('评分器 相关误差','graderchecks'),
                      ('质量底线','speedstudy'),('模糊任务','judgment')]:
            self.assertEqual(fde.find(read(fde.DATA),q)[0]['id'],key)


if __name__=='__main__':
    unittest.main()
