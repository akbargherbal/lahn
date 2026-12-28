#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Checkpoint guard for v0.6.0 (owner trial 7.5–8/10).

These tests pin the behaviors that made v0.6.0 the quality checkpoint. They are
not new product rules; if one fails, a later change weakened the checkpoint.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCRIPTS = BASE / 'scripts'
BANK = BASE / 'bank'
sys.path.insert(0, str(SCRIPTS))

import abclib  # noqa: E402
import check as C  # noqa: E402
import plan_assemble as A  # noqa: E402
import plan_compile as P  # noqa: E402
import plan_scaffold as S  # noqa: E402
import retrieve as R  # noqa: E402
import review as RV  # noqa: E402
import verify_provenance as V  # noqa: E402

POEM = '''[Verse 1]
يَا أَيُّهَا الْمُغْتَابُنَا
جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا
'''


def phrase_plan():
    return {
        'title': 'checkpoint phrase', 'meter': '4/4', 'key': 'D',
        'scale_map': 'diatonic', 'bpm': 80,
        'lines': [
            {'line': 1, 'section': 'verse',
             'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
             'melisma': {'positions': list(range(9, 21))},
             'phrase': {'card': 'ref_001:e01', 'segment': 0, 'start_midi': 62}},
            {'line': 2, 'section': 'verse',
             'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
             'melisma': {'positions': list(range(11, 18))},
             'phrase': {'card': 'ref_001:e01', 'segment': 1, 'start_midi': 62}},
        ],
    }


class CheckpointV060Test(unittest.TestCase):
    def test_scaffold_scale_map_and_anchor_order(self):
        plan = S.scaffold_from_text(POEM, meter='4/4', key='D', bpm=80,
                                    climax_line=2, calm_line=1)
        self.assertEqual(plan['scale_map'], 'diatonic')
        self.assertEqual(plan['design_order'], [2, 1])

    def test_phrase_plan_compiles_in_scale_without_default_warnings(self):
        plan = phrase_plan()
        text, man = P.compile_plan(plan, BANK)
        parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        self.assertTrue(parsed.get('ok'), parsed.get('errors'))
        self.assertEqual(man['warnings'], [])
        self.assertEqual(man['summary']['phrase_lines'], 2)
        self.assertAlmostEqual(man['summary']['phrase_line_share'], 1.0)
        pcs = abclib.target_scale_pcs('D')
        for row in man['lines']:
            self.assertEqual(row['components'].get('phrase'), 'bank')
            self.assertEqual(row['source'], 'full_bank')
            self.assertTrue(all(p % 12 in pcs for p in row['pitches']))
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['warnings'], [])

    def test_checkpoint_default_has_no_instrument_side_effects(self):
        plan = phrase_plan()
        text, man = P.compile_plan(plan, BANK)
        self.assertNotIn('instrument', man)
        self.assertNotIn('V: Ins', text)
        self.assertNotIn('V: Vocal', text)
        with tempfile.TemporaryDirectory(prefix='ckpt_review_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            plan_path = td / 'plan.json'
            work.write_text(text, encoding='utf-8')
            plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
            rep = RV.review(work, plan_path=plan_path)
            self.assertNotIn('instrument', rep)
            expected_codes = [w.get('code') for w in rep['work_report'].get('warnings') or []]
            if (rep.get('copy_guard') or {}).get('scale_robust_matches'):
                expected_codes.append('copy_guard_scale_robust')
            self.assertEqual(rep['advisory_codes'], expected_codes)

    def test_gate_is_structural_only_and_keeps_exit_codes(self):
        text, _ = P.compile_plan(phrase_plan(), BANK)
        tdoc = C.load_thresholds(BASE / 'thresholds.json')
        gate = C.check_score(text, tdoc, gate=True, filename='work.abc',
                             include_by_line=True, include_compare=True)
        self.assertEqual(gate['status'], 'accepted')
        self.assertEqual(gate['exit_code'], 0)
        for key in ('warnings', 'n_warnings', 'by_line', 'comparison', 'maqam_note'):
            self.assertNotIn(key, gate)
        broken = text.replace('w:', 'x', 1)
        bad = C.check_score(broken, tdoc, gate=True, filename='bad.abc')
        self.assertEqual(bad['status'], 'rejected')
        self.assertEqual(bad['exit_code'], 1)

    def test_production_review_owns_full_report_and_copy_guard(self):
        plan = phrase_plan()
        text, _ = P.compile_plan(plan, BANK)
        with tempfile.TemporaryDirectory(prefix='ckpt_review_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            plan_path = td / 'plan.json'
            work.write_text(text, encoding='utf-8')
            plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
            rep = RV.review(work, plan_path=plan_path)
            self.assertEqual(rep['work_report']['status'], 'accepted')
            self.assertIn('copy_guard', rep)
            self.assertIn('by_line', rep['work_report'])
            self.assertIn('comparison', rep['work_report'])
            self.assertIn('advisory_codes', rep)

    def test_worksheet_briefs_optional_and_phrase_uncapped(self):
        self.assertIsNone(R.PHRASE_LIMIT_PER_SCORE)
        with tempfile.TemporaryDirectory(prefix='ckpt_ws_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            inp = td / 'input.json'
            inp.write_text(json.dumps({
                'title': 'ckpt', 'meter': '4/4', 'key': 'D', 'bpm': 80,
                'lines': [{'line': 1, 'section': 'verse',
                           'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                           'role': 'verse', 'energy': 0.5}],
            }, ensure_ascii=False), encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(SCRIPTS / 'plan_worksheet.py'),
                 '--input', str(inp), '--summary', '--compact'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            doc = json.loads(cp.stdout)
            self.assertEqual(doc['status'], 'ok')

    def test_plan_assemble_refuses_missing_choice(self):
        plan = S.scaffold_from_text(POEM, meter='4/4', key='D', bpm=80)
        with self.assertRaises(A.AssembleError):
            A.assemble_plan(plan, {'lines': [{'line': 1,
                                              'rhythm': {'card': 'rt:00003'}}]}, BANK)


if __name__ == '__main__':
    unittest.main()
