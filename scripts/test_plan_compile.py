#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_plan_compile.py — tests for the mechanical plan compiler.

Run: python3 scripts/test_plan_compile.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import plan_compile as P  # noqa: E402

BANK = ROOT / 'bank'
RT = 'rt:00003'       # 8 notes, template [2]*8
CT = 'ct:ref_037:L01'  # 8 notes, steps length 7
CD = 'cd:00001'       # 3 notes, steps [-2, 0]


def run_cli(*args, stdin=None):
    return subprocess.run([sys.executable, str(HERE / 'plan_compile.py'), *args],
                          input=stdin, capture_output=True, text=True,
                          encoding='utf-8', timeout=120)


def base_plan() -> dict:
    return {
        'title': 'test', 'meter': '4/4', 'key': 'Bb', 'bpm': 96,
        'provenance': ['blueprint bp:ref_037 — adapted', 'motif mt:01007 returns'],
        'lines': [
            {
                'line': 1, 'section': 'verse',
                'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                'rhythm': {'card': RT},
                'contour': {'card': CT, 'start_midi': 60},
                'cadence': {'card': CD, 'override_last_midi': 60},
                'entry_rest_16': 4,
            },
            {
                'line': 2, 'section': 'verse',
                'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
                'rhythm': {'card': RT, 'fit': 'cycle'},
                'contour': {'card': CT, 'start_midi': 62, 'fit': 'cycle'},
                'melisma': {'positions': [3, 8]},
            },
            {
                'line': 3, 'section': 'chorus',
                'lyrics': 'لَيْسَ الْجَمَالُ بِمِئْزَرٍ',
                'free': {
                    'reason': 'link',
                    'notes': [
                        {'midi': 65, 'dur_16': 2}, {'midi': 67, 'dur_16': 2},
                        {'midi': 65, 'dur_16': 4}, {'midi': 63, 'dur_16': 2},
                        {'midi': 62, 'dur_16': 2}, {'midi': 60, 'dur_16': 4},
                        {'midi': 62, 'dur_16': 2}, {'midi': 65, 'dur_16': 2},
                        {'midi': 60, 'dur_16': 4},
                    ],
                },
            },
        ],
    }


class PlanCompileTest(unittest.TestCase):
    def test_compile_real_cards_and_free_line(self):
        text, man = P.compile_plan(base_plan(), BANK)
        parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        self.assertTrue(parsed.get('ok'), parsed.get('errors'))
        self.assertIn('% provenance: blueprint bp:ref_037', text)
        self.assertEqual(man['plan']['provenance'][1], 'motif mt:01007 returns')
        self.assertEqual([r['line'] for r in man['lines']], [1, 2, 3])
        self.assertEqual(man['summary']['n_lines'], 3)
        self.assertEqual(man['summary']['bank_lines'], 2)
        self.assertEqual(man['summary']['free_lines'], 1)
        self.assertAlmostEqual(man['summary']['bank_line_share'], 2 / 3)

        l1, l2, l3 = man['lines']
        # line 1: exact card data, cadence applied backward from override 60
        self.assertEqual(l1['source'], 'bank')
        self.assertEqual(l1['cards'], {'rhythm': RT, 'contour': CT, 'cadence': CD})
        self.assertEqual(l1['durs_16'], [2] * 8)
        self.assertEqual(l1['n_notes'], 8)
        base_p = [60]
        for st in [0, 1, -1, -7, 2, 1, 2]:
            base_p.append(base_p[-1] + st)
        base_p[-3:] = [62, 60, 60]
        self.assertEqual(l1['pitches'], base_p)
        self.assertEqual(l1['tokens'], abclib.syllabify_tokens('يَا أَيُّهَا الْمُغْتَابُنَا'))
        self.assertIn('bank-backed', l1['provenance'])
        self.assertIn(RT, l1['provenance'])

        # line 2: explicit cycle fit and melisma positions chosen by caller
        self.assertEqual(l2['cards'], {'rhythm': RT, 'contour': CT, 'cadence': None})
        self.assertEqual(l2['durs_16'], [2] * 12)
        self.assertEqual(l2['n_notes'], 12)
        steps = [0, 1, -1, -7, 2, 1, 2, 0, 1, -1, -7]
        p2 = [62]
        for st in steps:
            p2.append(p2[-1] + st)
        self.assertEqual(l2['pitches'], p2)
        self.assertEqual(l2['tokens'][2], '_')
        self.assertEqual(l2['tokens'][7], '_')
        self.assertEqual(len(l2['tokens']), 12)
        self.assertEqual(l2['tokens'].count('_'), 2)

        # line 3: free line, reason recorded, no card claimed
        self.assertEqual(l3['source'], 'free')
        self.assertEqual(l3['cards'], {'rhythm': None, 'contour': None, 'cadence': None})
        self.assertEqual(l3['free_reason'], 'link')
        self.assertIn('free', l3['provenance'])
        self.assertEqual(l3['tokens'], abclib.syllabify_tokens('لَيْسَ الْجَمَالُ بِمِئْزَرٍ'))

    def test_deterministic_and_checker_accepts(self):
        t1, m1 = P.compile_plan(base_plan(), BANK)
        t2, m2 = P.compile_plan(base_plan(), BANK)
        self.assertEqual(t1, t2)
        self.assertEqual(json.dumps(m1, sort_keys=True), json.dumps(m2, sort_keys=True))
        with tempfile.TemporaryDirectory(prefix='plan_compile_', dir='/tmp/opencode') as tmp:
            work = Path(tmp) / 'work.abc'
            work.write_text(t1, encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(work),
                 '--compact', '--maqam', 'Ajam'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            rep = json.loads(cp.stdout)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertEqual(rep['status'], 'accepted')
            self.assertEqual(rep['n_structural_errors'], 0)

    def test_register_transposition_and_target_mean(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        plan['lines'][0]['contour'] = {'card': CT, 'start_midi': 55,
                                      'transpose_semitones': 2,
                                      'target_mean_midi': 68}
        _, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['transforms']['transpose_semitones'], 2)
        self.assertIn('transpose +2', row['provenance'])
        self.assertIn('target_mean 68', row['provenance'])
        self.assertTrue(all(40 <= p <= 96 for p in row['pitches']))

    def test_errors_reject_bad_plans(self):
        cases = []
        p = base_plan()
        p['lines'][0]['rhythm']['card'] = 'rt:does_not_exist'
        cases.append(('unknown_card', p))
        p = base_plan()
        p['lines'][0]['rhythm']['card'] = CT
        cases.append(('wrong_card_type', p))
        p = base_plan()
        del p['lines'][0]['rhythm']
        del p['lines'][0]['contour']
        del p['lines'][0]['cadence']
        cases.append(('missing_source', p))
        p = base_plan()
        p['lines'][0]['melisma'] = {'positions': [1]}
        cases.append(('strict_length_mismatch', p))
        p = base_plan()
        p['lines'][0]['melisma'] = {'positions': [99]}
        cases.append(('bad_melisma_position', p))
        p = base_plan()
        p['lines'][0]['contour']['start_midi'] = 127
        cases.append(('out_of_range', p))
        p = base_plan()
        del p['lines'][2]['free']['reason']
        cases.append(('free_reason_missing', p))
        p = base_plan()
        p['lines'][0]['free'] = {'reason': 'x', 'notes': [{'midi': 60, 'dur_16': 2}]}
        cases.append(('mixed_free_and_bank', p))
        for name, plan in cases:
            with self.subTest(name=name):
                with self.assertRaises(P.PlanError):
                    P.compile_plan(plan, BANK)

    def test_cli_exit_codes_and_manifest(self):
        with tempfile.TemporaryDirectory(prefix='plan_cli_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            man_path = td / 'manifest.json'
            plan_path.write_text(json.dumps(base_plan(), ensure_ascii=False), encoding='utf-8')
            cp = run_cli('--plan', str(plan_path), '--out', str(work_path),
                         '--manifest', str(man_path), '--bank', str(BANK))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertTrue(work_path.exists())
            man = json.loads(man_path.read_text(encoding='utf-8'))
            self.assertEqual(man['format'], 'lahn-plan-manifest-v1')
            self.assertEqual(man['summary']['free_lines'], 1)

            bad = base_plan()
            bad['lines'][0]['rhythm']['card'] = 'rt:does_not_exist'
            bad_path = td / 'bad.json'
            bad_path.write_text(json.dumps(bad, ensure_ascii=False), encoding='utf-8')
            cp_bad = run_cli('--plan', str(bad_path), '--out', str(td / 'no.abc'),
                             '--bank', str(BANK))
            self.assertEqual(cp_bad.returncode, 1)
            self.assertIn('غير موجودة', cp_bad.stderr)
            self.assertFalse((td / 'no.abc').exists())

            cp_missing = run_cli('--plan', str(td / 'missing.json'), '--bank', str(BANK))
            self.assertEqual(cp_missing.returncode, 2)
            cp_bank = run_cli('--plan', str(plan_path), '--out', str(td / 'no2.abc'),
                              '--bank', str(td / 'no_bank'))
            self.assertEqual(cp_bank.returncode, 2)


if __name__ == '__main__':
    unittest.main()
