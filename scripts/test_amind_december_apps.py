"""Offline contracts for the December 20 refresh of three application skills."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FDE = ROOT / 'skills/amind-fde'
ENG = ROOT / 'skills/amind-engineering'
EVAL = ROOT / 'skills/eval-improve'
for directory in (ROOT/'scripts', FDE/'scripts', ENG/'scripts', EVAL/'scripts'):
    sys.path.insert(0, str(directory))

import check_amind_capability_map as capability
import compare_runs
import evidence
import integration_checks as checks
import onboarding_contract as onboarding
import pilot_readiness
import report_eval


def data(path):
    return json.loads(path.read_text(encoding='utf-8'))


def call(script, *args, cwd=None, code=0):
    command = [sys.executable, '-B', str(script), *map(str, args)]
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=45)
    if result.returncode != code:
        raise AssertionError((command, result.stdout[-450:], result.stderr[-450:]))
    return json.loads(result.stdout)


class FieldUpdate(unittest.TestCase):
    def setUp(self):
        self.index = data(evidence.DATA)
        self.card = data(FDE/'assets/shadow-readiness.json')

    def test_old_sources_and_locators_preserved(self):
        old = data(ROOT/'reviews/2026-12-09-fde/sources.json')
        new = data(ROOT/'reviews/2026-12-20-skills/validation/fde-sources.json')
        self.assertEqual((len(new['captures']), len(new['verified_locators'])), (29,66))
        self.assertLessEqual(old['verified_locators'].items(), new['verified_locators'].items())
        for key, source in old['captures'].items():
            self.assertEqual(new['captures'][key]['url'], source['url'])
        for key in ('manager', 'usrole', 'job', 'staff'):
            self.assertTrue(new['captures'][key]['in_observed_listing'])
        self.assertEqual(len(new['field_article_paths']),5)

    def test_field_search_and_separate_attribution(self):
        for text, name in [('基础设施 容量','infra'),('FDE infrastructure','infra'),('MCP 网关','infra'),
                           ('团队管理','manager'),('Cresta','cresta'),('模型选型 误报','six')]:
            with self.subTest(query=text):
                self.assertEqual(evidence.find(self.index,text)[0]['id'],name)
        articles = evidence.find(self.index,kind='field')
        self.assertEqual(len(articles),5)
        row = evidence.find(self.index,ident='infra-08')[0]
        self.assertEqual((row['date'],row['author']),('2026-12-14','Alexander Bricken'))
        self.assertEqual(evidence.find(self.index,ident='cresta')[0]['kind'],'case')

    def test_shadow_blocks_and_keeps_incomplete_items(self):
        result = pilot_readiness.review(self.card)
        self.assertEqual(result['status'],'blocked')
        self.assertIn('evaluation',result['outstanding'])
        self.assertIn('isolation',result['outstanding'])
        self.assertNotIn('data',result['outstanding'])

    def test_scope_exclusions_and_missing_evidence(self):
        card = dict(stage='mock', scope='synthetic', checks={'cases':dict(state='documented',owner='lead')})
        self.assertEqual(pilot_readiness.review(card)['outstanding'],['data','cases'])
        card['checks']['cases']['evidence']='set-v2'
        card['checks']['data'] = dict(state='not_applicable',owner='lead',reason='pure mock')
        self.assertEqual(pilot_readiness.review(card)['status'],'ready_for_review')
        card['checks']['gateway'] = dict(state='blocked')
        self.assertEqual(pilot_readiness.review(card)['outstanding'],['gateway'])

    def test_live_boundaries_cannot_be_waived(self):
        for item in ('authority', 'isolation', 'rollback'):
            card = dict(self.card,checks={item:dict(state='not_applicable',owner='a',reason='rush')})
            with self.assertRaises(ValueError):
                pilot_readiness.review(card)
        for checks_in in ({'missing':{}}, {'runtime':dict(state='not_applicable')},
                          {'runtime':dict(state='yes')}, {'traces':dict(evidence=True)}):
            with self.assertRaises(ValueError):
                pilot_readiness.review(dict(self.card,checks=checks_in))

    def test_standalone_planner_and_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            local=Path(tmp)/'field'
            shutil.copytree(FDE,local)
            result=call(local/'scripts/pilot_readiness.py',local/'assets/shadow-readiness.json',cwd=tmp)
            self.assertEqual(result['status'],'blocked')
            result=call(local/'scripts/evidence.py','--kind','field','--list','--json',cwd=tmp)
            self.assertEqual(len(result['results']),5)


class EngineeringUpdate(unittest.TestCase):
    def fixture(self, mode):
        return data(ENG/'assets/integration'/(mode+'.json'))

    def test_all_twelve_quickstarts_and_retained_local_route(self):
        upstream=data(ENG/'references/upstream-capabilities.json')
        self.assertEqual(len(upstream['entries']),117)
        names=[Path(i['path']).stem for i in upstream['entries'] if 'managed-agents-quickstarts/' in i['path']]
        self.assertEqual(len(names),12)
        resolved=set()
        for name in names:
            config=json.loads(onboarding.plan(name=name)['files']['agent-config.json'])
            resolved.add(config['source']['name'])
            self.assertEqual(config['tools'],[])
            self.assertFalse(config['external_deployment'])
        self.assertEqual(resolved | {'performance-tuner'},set(onboarding.templates()))
        retained=json.loads(onboarding.plan(name='performance-tuner')['files']['agent-config.json'])
        self.assertEqual(retained['source']['origin'],'retained_local_template')

    def test_alias_preserves_hash_and_workflow(self):
        for name, canonical in onboarding.ALIASES.items():
            mapped=onboarding.plan(name=name)['files']
            local=onboarding.plan(name=canonical)['files']
            self.assertEqual(mapped['workflow.json'],local['workflow.json'])
            source=json.loads(mapped['agent-config.json'])['source']
            self.assertEqual(source['requested_name'],name)
            self.assertEqual(source['sha256'],json.loads(local['agent-config.json'])['source']['sha256'])
        with self.assertRaises(ValueError):
            onboarding.plan(name='../stock-watchlist-scanner')

    def test_map_fences_and_companion_reporter(self):
        raw=b'# Title\n````md\n## fake\n```\n# fake2\n````\n~~~\n# hidden\n~~~\n## Actual\n'
        self.assertEqual(capability.markdown_sections('file.md',raw),
                         [{'line':1,'heading':'Title'},{'line':10,'heading':'Actual'}])
        self.assertFalse(capability.markdown_sections('file.py',raw))
        receipt=data(ROOT/'reviews/2026-12-20-skills/validation/upstream.json')
        self.assertEqual(capability.check()['source_commit'],receipt['source_commit'])
        self.assertEqual(len(receipt['eval_files']),7)
        self.assertEqual(receipt['eval_files']['shared/evals/report/build-report-lite.mjs'],
                         hashlib.sha256((EVAL/'scripts/build-report.mjs').read_bytes()).hexdigest())

    def test_vision_nonuniform_scaling_and_padding(self):
        card=self.fixture('vision')
        self.assertEqual(checks.vision(card)['source_point'],[700,340])
        for point in ([9,20],[610,20],[10,19],[10,420]):
            self.assertEqual(checks.vision(dict(card,point=point))['reason'],'padding')
        self.assertEqual(checks.vision(dict(card,point=[616,20]))['reason'],'outside_canvas')
        self.assertEqual(checks.vision(dict(card,point=[10,20]))['source_point'],[100,40])
        self.assertEqual(checks.vision(dict(card,current_view='next'))['status'],'recapture')
        for point in ([True,30],[-1,0],[float('nan'),20],[float('inf'),2]):
            with self.assertRaises(ValueError):
                checks.vision(dict(card,point=point))

    def test_thread_replay_requires_complete_matching_history(self):
        card=self.fixture('thread')
        result=checks.thread(card)
        self.assertEqual(result['status'],'reconcile')
        self.assertEqual(result['missing_or_unresolved'],['notify'])
        self.assertEqual(result['preserve_recorded_results'],['reserve'])
        card['effects'].pop()
        self.assertEqual(checks.thread(card)['status'],'reconcile')
        card['tool_ids'].pop()
        for change, expected in [({},'review_full_history_replay'),({'history_complete':False},'restore_history'),
                              ({'actual_context':'new'},'stop_context_mismatch'),({'replayed':True},'review_stateless_fallback'),
                              ({'event':'thread_unsupported_request'},'review_stateless_fallback')]:
            state=checks.thread(dict(card,**change))
            self.assertEqual(state['status'],expected)
            self.assertFalse(state['retry'])
        card['effects']*=2
        with self.assertRaises(ValueError):
            checks.thread(card)

    def test_thread_uncertain_result_never_retried(self):
        card=dict(self.fixture('thread'),effects=[],tool_ids=[])
        for event in ('timeout','stream_interrupted','thread_continue_in_flight','thread_already_continued'):
            state=checks.thread(dict(card,event=event))
            self.assertEqual(state['status'],'reconcile')
            self.assertFalse(state['retry'])

    def test_forward_fixes_and_partial_observation(self):
        card=self.fixture('outcomes')
        result=checks.outcomes(card)
        self.assertEqual((result['population'],result['observed'],result['both'],result['either']),(3,2,1,2))
        self.assertEqual(result['observed_revert_rate'],.5)
        self.assertEqual(result['observed_followup_rate'],1.)
        self.assertEqual(result['incomplete_ids'],['three'])
        self.assertIsNone(checks.outcomes(dict(card,window_days=10))['observed_revert_rate'])
        with self.assertRaises(ValueError):
            checks.outcomes(dict(card,changes=card['changes']*2))

    def test_tool_from_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            for mode in checks.MODES:
                result=call(ENG/'scripts/integration_checks.py',mode,ENG/'assets/integration'/(mode+'.json'),cwd=tmp)
                self.assertEqual(result,checks.MODES[mode](self.fixture(mode)))


class EvaluationUpdate(unittest.TestCase):
    def flow(self, missing=False):
        work=tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root=Path(work.name).resolve()
        demo=root/'fixture'
        shutil.copytree(EVAL/'assets/offline-demo',demo)
        # Explicit synthetic durations exercise parsing and matching only.
        template="""import json,sys
p=json.load(sys.stdin)
c=p['context']
variant=c['variant']
t=0.003 if variant=='baseline' else 0.001
text=p['input']['text'].upper()
if variant=='v1' and c['case_id']=='val-a' and c['rep']==1:
    text='mismatch'
    if MISSING: t=None
json.dump(dict(output=text,model='synthetic-fixture',synthetic=True,cost_usd=0,final_request_s=t),sys.stdout)
"""
        (demo/'app.py').write_text(template.replace('MISSING',str(missing)))
        for variant in ('baseline','v1'):
            result=call(EVAL/'scripts/run_eval.py','--card',demo/'experiment.json','--flow',root/'flow',
                        '--variant',variant,'--split','val','--reps',2,'--execute',cwd=demo)
            self.assertEqual(result['status'],'complete')
        return root/'flow'

    def compare(self,flow,metric='final_request_s',code=0):
        return call(EVAL/'scripts/compare_runs.py','--flow',flow,'--candidate','v1','--split','val',
                    '--reps',2,'--metric',metric,'--bootstrap',120,code=code)

    def test_request_comparison_and_grade_regression_are_separate(self):
        flow=self.flow()
        t=self.compare(flow)
        self.assertEqual(t['measured_observations'],{'baseline':8,'v1':8})
        self.assertEqual(t['complete_pairs'],4)
        self.assertEqual(t['measurement_source'],'adapter_last_successful_request')
        self.assertEqual(t['direction'],'lower')
        self.assertAlmostEqual(t['improvement'],.002)
        self.assertTrue(t['identity_verified'])
        self.assertEqual(self.compare(flow,'quality')['regressed_case_ids'],['val-a'])
        self.assertNotIn('measurement_source',self.compare(flow,'latency_s'))
        self.assertEqual(compare_runs.assess(flow,'v1','val',2,samples=120)['decision'],'do_not_promote')
        call(EVAL/'scripts/report_eval.py',flow)
        report=data(flow/'report-data.json')
        self.assertEqual(report['variants'][1]['repeatability']['quality']['changed_case_ids'],['val-a'])
        self.assertEqual(report['variants'][1]['latency_samples'],8)
        self.assertEqual(report['variants'][1]['repeatability']['quality']['changed_fraction_of_complete'],.25)
        self.assertIn('Within-case repeatability',(flow/'report-full.html').read_text())

    def test_missing_request_time_blocks_verdict_without_losing_grades(self):
        flow=self.flow(missing=True)
        t=self.compare(flow,code=2)
        self.assertEqual((t['verdict'],t['complete_pairs']),('incomplete',3))
        self.assertEqual(t['measured_observations'],{'baseline':8,'v1':7})
        self.assertNotIn('improvement',t)
        self.assertEqual(self.compare(flow,'quality')['complete_pairs'],4)
        summary=report_eval.summarize(flow)['variants'][1]
        self.assertEqual(summary['final_request_samples'],7)
        self.assertEqual(summary['latency_samples'],8)
        self.assertEqual(summary['scored_observations'],8)

    def test_request_identity_and_direction(self):
        flow=self.flow()
        for options in ({'allow_legacy':True},{'direction':'higher'}):
            with self.assertRaises(ValueError):
                compare_runs.compare(flow,'v1','val','final_request_s',2,**options)
        with (flow/'v1/results.jsonl').open('a') as out:
            out.write('\n')
        self.assertEqual(self.compare(flow,code=2)['verdict'],'invalid')

    def test_partial_repetition_does_not_imply_stability(self):
        metric={'id':'quality','kind':'binary'}
        rows=[dict(prompt_id='a',rep=i,status='ok',grade={'quality':i}) for i in range(2)]
        rows.extend([dict(prompt_id='b',rep=0,status='ok',grade={'quality':1}),
                     dict(prompt_id='b',rep=1,status='failed',grade={'quality':0})])
        result=report_eval.repeatability(rows,['a','b','c'],2,metric)
        self.assertEqual(result['status'],'incomplete')
        self.assertEqual(result['incomplete_case_ids'],['b','c'])
        self.assertEqual(result['complete_cases'],1)
        self.assertEqual(result['mean_within_case_range'],1.)
        self.assertEqual(report_eval.repeatability(rows,['a'],1,metric)['status'],'not_measured')
        self.assertIsNone(report_eval.repeatability([],['a'],2,metric)['changed_fraction_of_complete'])

    def test_valid_zero_and_reject_bool_or_negative(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'results.jsonl'
            p.write_text(''.join(json.dumps(dict(prompt_id='a',rep=i,status='ok',final_request_s=x,
                        grade={'final_request_s':22}))+'\n' for i,x in enumerate([0,True,-1,'1',None])))
            t=compare_runs.read_rows(p,'final_request_s',request_time=True)
            self.assertEqual([v for _,v in t.values()],[0,None,None,None,None])
            self.assertEqual(compare_runs.read_rows(p,'final_request_s')[('a',0)][1],22)

    def test_failed_run_with_null_grade_keeps_the_missing_observation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'results.jsonl'
            p.write_text(json.dumps(dict(prompt_id='a',rep=0,status='failed',grade=None))+'\n')
            for rows in (compare_runs.read_rows(p,'final_request_s',request_time=True),
                         compare_runs.read_rows(p,'quality')):
                self.assertEqual(rows,{('a',0):('failed',None)})


if __name__ == '__main__':
    unittest.main()
