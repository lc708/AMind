"""Independent method checks use synthetic delivery records and public excerpt locators only."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_amind_channel_apps import BATCH, PREV, ROOT, ENG, EVAL, FDE, fde, load, normalize, read, rows

METHODS=ROOT/'release/amind-v1-increment-2026-12-22-methods'
CHECKS=ROOT/'reviews/2026-12-22-methods/validation'
incident=load(ENG,'incident_review')
edition=load(EVAL,'edition_review')


class FieldSelections(unittest.TestCase):
    def test_bound_evidence_across_three_releases(self):
        field=read(fde.DATA)
        prior=read(CHECKS/'fde-0.4.0.json')
        self.assertEqual(field['sources'][:39],prior['sources'])
        check=read(CHECKS/'fde-sources.json')
        self.assertEqual((len(check['captures']),len(check['verified_locators'])),(45,101))
        linked={c['id']:(s,c) for s in field['sources'] for c in s['claims'] if c.get('amind_claim_id')}
        self.assertEqual(len(linked),35)
        self.assertEqual(sum(len(s['claims']) for s in field['sources'][39:]),13)
        self.assertTrue(all(c.get('amind_claim_id') for s in field['sources'][39:] for c in s['claims']))
        batches=(PREV,BATCH,METHODS)
        units={u['analysis_unit_id']:u for r in batches for u in rows(r/'delta/analysis-units.jsonl.gz')}
        claims={c['claim_id']:c['evidence'][0] for r in batches for c in rows(r/'delta/atomic-claims.jsonl.gz')}
        for link in check['main_index_links']:
            source,claim=linked.pop(link['field_id'])
            self.assertEqual(claim['amind_claim_id'],link['claim_id'])
            evidence=claims[claim['amind_claim_id']]
            self.assertEqual(evidence['analysis_unit_id'],link['unit_id'])
            self.assertEqual(evidence['passage_id'],link['passage_id'])
            self.assertEqual(claim['locator'],link['locator'])
            self.assertIn(claim['locator'],evidence['exact_quote'])
            self.assertEqual(normalize(source['url']),normalize(units[link['unit_id']]['canonical']))
        self.assertFalse(linked)

    def test_search_by_application(self):
        for term,key in [('预览集','benchpreview'),('答案审核','benchrevision'),('预测锁定','prospective'),
                         ('故障处置','incident'),('会话审计','sessionreview'),('合并审批','approvaltrace')]:
            self.assertEqual(fde.find(read(fde.DATA),term)[0]['id'],key)


class IncidentReview(unittest.TestCase):
    def setUp(self):
        self.sample=read(ENG/'assets/incident-review.json')
        self.events=self.sample['events']

    def reasons(self):
        result=incident.review(self.sample)
        self.assertEqual(result['status'],'review_required')
        return result['reasons']

    def test_record_only(self):
        before=copy.deepcopy(self.sample)
        result=incident.review(self.sample)
        self.assertEqual((result['status'],result['bound_stages'],result['reasons']),('record_consistent',6,[]))
        self.assertEqual(before,self.sample)

    def test_no_silent_omissions(self):
        for index,stage in enumerate(incident.STAGES):
            item=self.events.pop(index)
            self.assertIn('missing_'+stage,self.reasons())
            self.assertIn('incomplete_evidence',self.reasons())
            self.events.insert(index,item)

    def test_diagnosis_evidence(self):
        for change in [dict(read_only=1),dict(read_only=False),dict(runbook=True),dict(runbook=' ')]:
            original=self.events[0]
            self.events[0]={**original,**change}
            self.assertIn('diagnosis_scope_unverified',self.reasons())
            self.events[0]=original

    def test_approval_has_to_precede_change(self):
        self.events[2],self.events[3]=self.events[3],self.events[2]
        self.assertIn('stage_order',self.reasons())

    def test_approval_actor_and_revision(self):
        for change in [dict(actor=''),dict(actor_type='agent'),dict(approved=1),dict(approved=False)]:
            approval=self.events[2]
            self.events[2]={**approval,**change}
            self.assertIn('human_approval_missing',self.reasons())
            self.events[2]=approval
        for stage in (1,2,3,4):
            self.events[stage]['revision']='r4'
            self.assertIn('revision_mismatch',self.reasons())
            self.events[stage]['revision']='r3'

    def test_unbound_and_contradictory_evidence(self):
        self.sample['citations'][2]['event_id']='v1'
        reasons=self.reasons()
        self.assertIn('unbound_quote',reasons)
        self.assertIn('conflicting_verdict',reasons)
        self.events[4]['healthy']=False
        self.assertIn('recovery_unconfirmed',self.reasons())
        self.sample['verdict']='unresolved'
        self.assertIn('reported_unresolved',self.reasons())

    def test_malformed_record(self):
        self.events[1]['id']=self.events[0]['id']
        for bad in (self.sample,{},dict(events=None)):
            with self.assertRaises(ValueError):
                incident.review(bad)


class EditionReview(unittest.TestCase):
    def setUp(self):
        self.sample=read(EVAL/'assets/edition-review.json')
        self.candidate=self.sample['candidate']
        self.ledger=self.sample['prospective']

    def issues(self):
        result=edition.review(self.sample)
        self.assertEqual(result['status'],'hold')
        return result['issues']

    def test_order_independent_matching_and_errors(self):
        result=edition.review(self.sample)
        self.assertEqual((result['status'],result['paired_n']),('inputs_consistent',2))
        self.assertEqual(result['prospective'],dict(registered=2,missing=0,correct=1,incorrect=1,abstained=0))
        del self.sample['prospective']
        self.assertIsNone(edition.review(self.sample)['prospective'])

    def test_every_comparison_dimension(self):
        for key in ('benchmark','edition','split','answer_key','grader','budget'):
            old=self.candidate[key]
            self.candidate[key]='changed'
            self.assertEqual(self.issues(),[key+'_mismatch'])
            self.candidate[key]=old
        self.candidate['case_ids']=['a','c']
        self.assertIn('case_population_mismatch',self.issues())
        self.assertEqual(edition.review(self.sample)['paired_n'],1)

    def test_preview_overlap_and_preview_only(self):
        self.sample['preview_ids']=['a']
        self.assertIn('preview_overlap',self.issues())
        self.assertEqual(edition.review(self.sample)['preview_overlap'],1)
        self.sample['baseline']['split']=self.candidate['split']='PREVIEW'
        self.assertIn('preview_only',self.issues())

    def test_incomplete_and_abstained(self):
        self.ledger['results'].pop()
        self.ledger['results'][0]['outcome']='abstained'
        self.assertEqual(self.issues(),['incomplete_ledger'])
        self.assertEqual(edition.review(self.sample)['prospective'],
                         dict(registered=2,missing=1,correct=0,incorrect=0,abstained=1))

    def test_strict_order_including_timezone_offsets(self):
        row=self.ledger['results'][0]
        row['locked_at']='2026-11-03T17:00:00+08:00'
        self.assertIn('late_lock',self.issues())
        row['locked_at']='2026-11-03T16:59:59+08:00'
        self.assertEqual(edition.review(self.sample)['issues'],[])
        row['locked_at']='2026-11-03T09:00:00'
        with self.assertRaises(ValueError):
            edition.review(self.sample)

    def test_invalid_ledger(self):
        for change in [dict(id='forecast-2'),dict(id='extra'),dict(outcome='unknown'),dict(receipt='')]:
            original=self.ledger['results'][0]
            self.ledger['results'][0]={**original,**change}
            with self.assertRaises(ValueError):
                edition.review(self.sample)
            self.ledger['results'][0]=original

    def test_duplicate_ids(self):
        for ids in [self.candidate['case_ids'],self.sample['preview_ids'],self.ledger['registered_ids']]:
            ids.append(ids[0])
            with self.assertRaises(ValueError):
                edition.review(self.sample)
            ids.pop()


class IndependentCommands(unittest.TestCase):
    def test_cli_status_codes(self):
        for skill,name in [(ENG,'incident_review'),(EVAL,'edition_review')]:
            sample=read(skill/'assets'/(name.replace('_','-')+'.json'))
            blocked=copy.deepcopy(sample)
            if skill==ENG:
                blocked['verdict']='unresolved'
            else:
                blocked['candidate']['edition']='other'
            with tempfile.TemporaryDirectory() as tmp:
                f=Path(tmp)/'check.json'
                for code,data in enumerate((sample,blocked,{})):
                    f.write_text(json.dumps(data))
                    r=subprocess.run([sys.executable,'-B',str(skill/'scripts'/(name+'.py')),str(f)],
                                     cwd=tmp,text=True,capture_output=True,timeout=10)
                    self.assertEqual(r.returncode,code,r.stderr)
                    if code<2:
                        self.assertIn('scope',json.loads(r.stdout))


if __name__=='__main__':
    unittest.main()
