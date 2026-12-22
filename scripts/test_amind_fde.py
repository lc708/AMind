"""Offline regressions for the independently installable AMind FDE package."""
import datetime
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FDE = ROOT / 'skills/amind-fde'


def load(name):
    spec = importlib.util.spec_from_file_location(name, FDE / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


evidence, pilot = load('evidence'), load('pilot_value')
DATA = json.loads(evidence.DATA.read_text())
SOURCES = {s['id']: s for s in DATA['sources']}


class FieldEvidence(unittest.TestCase):
    def test_provenance_and_unique_ids(self):
        snapshot = json.loads((ROOT / 'reviews/2026-12-22-methods/validation/fde-sources.json').read_text())
        self.assertEqual(DATA['observed'], snapshot['observed'])
        self.assertEqual(set(SOURCES), set(snapshot['captures']))
        self.assertEqual(snapshot['verified_locators'],
                         {c['id']: c['locator'] for s in SOURCES.values() for c in s['claims']})
        self.assertEqual(snapshot['field_article_paths'],
                         sorted(s['url'].split('claude.com')[-1] for s in SOURCES.values()
                                if s['kind'] == 'field'))
        self.assertEqual(len(SOURCES), len(DATA['sources']))
        self.assertEqual(len(SOURCES), len({s['url'] for s in SOURCES.values()}))
        for key, s in SOURCES.items():
            capture = snapshot['captures'][key]
            self.assertEqual(capture['url'], s['url'])
            self.assertRegex(capture['html_sha256'], r'^[a-f0-9]{64}$')
            self.assertGreater(capture['bytes'], 0)
            self.assertTrue(s['url'].startswith('https://'))
            if s['date']:
                self.assertLessEqual(datetime.date.fromisoformat(s['date']),
                                     datetime.date.fromisoformat(DATA['observed']))
            for field in ('author', 'topics', 'kind', 'claims', 'limit', 'title'):
                self.assertTrue(s[field], key)
            for i, claim in enumerate(s['claims'], 1):
                self.assertEqual(claim['id'], f'{key}-{i:02}')
                self.assertTrue(claim['locator'] and claim['summary'])

    def test_collection_and_entire_five_phase_sequence(self):
        self.assertEqual({s['id'] for s in evidence.find(DATA, kind='field')},
                         {'agents', 'fold', 'modern', 'always', 'infra'})
        self.assertEqual(SOURCES['agents']['date'], '2026-12-07')
        self.assertEqual(SOURCES['modern']['date'], '2026-09-23')
        self.assertEqual([c['locator'][:2] for c in SOURCES['agents']['claims']],
                         [f'{i:02}' for i in range(1, 14)])

    def test_attribution_is_preserved(self):
        for key, kind in [('episode', 'interview'), ('primer', 'personal'), ('talk', 'talk'),
                          ('academy', 'program'), ('curative', 'case'), ('job', 'role'),
                          ('dxc', 'partner'), ('work', 'research')]:
            self.assertEqual(SOURCES[key]['kind'], kind)
        self.assertEqual([c['locator'] for c in SOURCES['episode']['claims']], ['00:09:33', '00:13:32'])
        self.assertIsNone(SOURCES['job']['date'])

    def test_chinese_and_english_discovery(self):
        for query, key in [('影子 验收', 'agents'), ('shadow', 'agents'), ('回滚', 'agents'),
                           ('访谈 FDE', 'episode'), ('Khurana', 'episode'), ('选客', 'episode'),
                           ('代码现代化', 'modern'), ('常驻', 'always'), ('subagents', 'fold'),
                           ('Steve Corfield', 'academy'), ('Paul Smith', 'dxc')]:
            self.assertEqual(evidence.find(DATA, query)[0]['id'], key, query)
        voices = evidence.find(DATA, '言论')
        self.assertEqual({s['id'] for s in voices}, {'episode', 'talk', 'primer', 'academy', 'dxc'})
        self.assertTrue(all(c.get('speaker') for s in voices for c in s['claims']))

    def test_exact_trace_and_misses(self):
        rows = evidence.find(DATA, ident='agents-10')
        self.assertEqual(len(rows), 1)
        self.assertEqual([c['id'] for c in rows[0]['claims']], ['agents-10'])
        self.assertIn('影子', rows[0]['claims'][0]['summary'])
        self.assertFalse(evidence.find(DATA, ident='agents-00'))
        self.assertFalse(evidence.find(DATA, '不存在的企业案例'))
        self.assertFalse(evidence.find(DATA, '!!!'))

    def test_standalone_copy_from_unrelated_cwd(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'standalone'
            shutil.copytree(FDE, base)
            cmd = [sys.executable, '-I', '-B', str(base / 'scripts/evidence.py'), '--json']
            r = subprocess.run(cmd + ['--id', 'episode-02'], cwd=tmp, check=True,
                               capture_output=True, text=True)
            self.assertEqual(json.loads(r.stdout)['results'][0]['id'], 'episode')
            r = subprocess.run(cmd + ['--id', 'missing'], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(json.loads(r.stdout)['results'], [])


class PilotEconomics(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((FDE / 'assets/pilot.json').read_text())

    def test_unknown_cash_is_not_zero(self):
        result = pilot.estimate(self.data)
        self.assertEqual(result['monthly_uses'], 600)
        self.assertEqual(result['hours_released_monthly'], 50)
        self.assertEqual(result['operating_cost_monthly'], 1080)
        for key in ('net_cash_monthly', 'payback_months', 'first_year_cash_roi'):
            self.assertIsNone(result[key])
        del self.data['cash_per_hour']
        self.assertEqual(result, pilot.estimate(self.data))

    def test_cash_payback_and_year_one_denominator(self):
        result = pilot.estimate(dict(self.data, cash_per_hour=40))
        self.assertEqual(result['net_cash_monthly'], 920)
        self.assertAlmostEqual(result['payback_months'], 9000 / 920)
        self.assertAlmostEqual(result['first_year_cash_roi'], 2040 / 21960)

    def test_more_manual_work_is_visible(self):
        result = pilot.estimate(dict(self.data, after_minutes=13, cash_per_hour=0))
        self.assertEqual(result['hours_released_monthly'], -10)
        self.assertEqual(result['net_cash_monthly'], -1080)
        self.assertIsNone(result['payback_months'])

    def test_no_usage_or_cost(self):
        result = pilot.estimate(dict(self.data, cash_per_hour=10, adoption=0, fixed_monthly=0, setup_cost=0))
        self.assertEqual(result['net_cash_monthly'], 0)
        self.assertIsNone(result['first_year_cash_roi'])
        self.assertIsNone(result['payback_months'])

    def test_missing_and_bad_inputs(self):
        for change in [dict(adoption=40), dict(adoption=False), dict(eligible_cases=2.3),
                       dict(currency=' '), dict(after_minutes=None), dict(unknown_field=1),
                       dict(setup_cost=-1), dict(cash_per_hour=float('nan')), dict(fixed_monthly=float('inf'))]:
            with self.assertRaises(ValueError):
                pilot.estimate(dict(self.data, **change))
        del self.data['after_minutes']
        with self.assertRaises(ValueError):
            pilot.estimate(self.data)


if __name__ == '__main__':
    unittest.main(verbosity=2)
