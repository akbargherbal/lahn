#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_review.py — tests for check.py --gate and production-line review.py."""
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

import check as C  # noqa: E402
import plan_compile as P  # noqa: E402
import review as RV  # noqa: E402
import test_plan_compile as TP  # noqa: E402

BANK = ROOT / 'bank'
THRESH = ROOT / 'thresholds.json'


def _plan_with_prior() -> dict:
    plan = TP.base_plan()
    plan['duration_prior'] = {
        'estimate_seconds': 150.0,
        'broad_range_seconds': [100.0, 200.0],
    }
    return plan


def _cadence_work_text(final_note: str, key: str = 'D') -> str:
    notes = f'D4E4F4G4A4G4F4{final_note}4'
    return (
        f'X:1\nT:t\nM:4/4\nL:1/32\nQ:1/4=96\nK:{key}\n'
        '% section: verse\n% provenance: synthetic cadence fixture\n'
        f'{notes}|\nw: ' + ' '.join(['يَا'] * 8) + '\n'
    )


class GateAndReviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tdoc = C.load_thresholds(THRESH)

    def test_check_gate_has_no_warnings_and_same_exit_codes(self):
        plan = TP.base_plan()
        text, _ = P.compile_plan(plan, BANK)
        gate = C.check_score(text, self.tdoc, gate=True, filename='work.abc',
                             include_by_line=True, include_compare=True)
        self.assertEqual(gate['status'], 'accepted')
        self.assertEqual(gate['exit_code'], 0)
        self.assertEqual(gate['blocking_errors'], 0)
        self.assertGreater(gate['n_bars'], 0)
        self.assertIsNotNone(gate['duration_s'])
        for key in ('warnings', 'n_warnings', 'maqam_note', 'by_line',
                    'comparison', 'fingerprint', 'outcome'):
            self.assertNotIn(key, gate)

        full = C.check_score(text, self.tdoc, filename='work.abc')
        self.assertGreater(full['n_warnings'], 0)

        broken = text.replace('w:', 'x', 1)
        gate_bad = C.check_score(broken, self.tdoc, gate=True, filename='bad.abc')
        self.assertEqual(gate_bad['status'], 'rejected')
        self.assertEqual(gate_bad['exit_code'], 1)
        self.assertGreater(gate_bad['blocking_errors'], 0)

    def test_check_gate_cli(self):
        plan = TP.base_plan()
        text, _ = P.compile_plan(plan, BANK)
        with tempfile.TemporaryDirectory(prefix='gate_cli_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            work.write_text(text, encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(work), '--gate',
                 '--compact', '--thresholds', str(THRESH)],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            rep = json.loads(cp.stdout)
            self.assertTrue(rep.get('gate'))
            self.assertNotIn('warnings', rep)
            self.assertEqual(rep['status'], 'accepted')

    def test_review_full_report_copy_guard_and_plan_warnings(self):
        plan = _plan_with_prior()
        text, _ = P.compile_plan(plan, BANK)
        with tempfile.TemporaryDirectory(prefix='review_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            plan_path = td / 'plan.json'
            work.write_text(text, encoding='utf-8')
            plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
            ledger = td / 'usage.jsonl'
            rep = RV.review(work, plan_path=plan_path, ledger_path=ledger)
            self.assertEqual(rep['work_report']['status'], 'accepted')
            self.assertTrue(rep['work_report']['warnings'])
            self.assertIn('trailing_padding_high', rep['advisory_codes'])
            codes = [w.get('code') for w in rep['plan_review']['warnings']]
            self.assertIn('duration_far_from_prior', codes)
            self.assertTrue(rep['copy_guard']['ok'])
            self.assertTrue(ledger.is_file())
            self.assertIsNotNone(rep['ledger'])
            self.assertIn('by_line', rep['work_report'])
            self.assertIn('comparison', rep['work_report'])

            cp = subprocess.run(
                [sys.executable, str(HERE / 'review.py'), '--work', str(work),
                 '--plan', str(plan_path), '--compact', '--schema'],
                capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertIn('review.py', cp.stdout)

    def test_review_flags_copy_matches_with_1_based_lines_and_fail_flag(self):
        copy_text = (ROOT / 'refs' / 'ref_001.abc').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory(prefix='review_copy_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'copy.abc'
            work.write_text(copy_text, encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'review.py'), '--work', str(work),
                 '--compact', '--fail-on-copy'],
                capture_output=True, text=True, encoding='utf-8', timeout=180)
            self.assertEqual(cp.returncode, 1, cp.stderr)
            rep = json.loads(cp.stdout)
            self.assertFalse(rep['copy_guard']['ok'])
            self.assertTrue(rep['copy_guard']['matches'])
            self.assertTrue(all(isinstance(m.get('line'), int) and m['line'] >= 1
                                for m in rep['copy_guard']['matches']))

    def test_advisory_final_cadence_a_b_tonic_and_gate_isolation(self):
        cases = {
            'A_B2_in_D': ('B,,', 'D', 47, 2, False),
            'B_E4_in_D': ('E', 'D', 64, 2, False),
            'tonic_D_in_D': ('D', 'D', 62, 2, True),
        }
        for name, (note, key, midi, tonic_pc, matches) in cases.items():
            with self.subTest(case=name):
                text = _cadence_work_text(note, key)
                full = C.check_score(text, self.tdoc, filename='work.abc',
                                     include_by_line=True, include_compare=True)
                self.assertEqual(full['exit_code'], 0)
                fc = full['comparison']['final_cadence']
                self.assertEqual(fc['final_pitch'], midi)
                self.assertEqual(fc['final_pitch_class'], midi % 12)
                self.assertEqual(fc['key'], 'D')
                self.assertEqual(fc['tonic_pc'], tonic_pc)
                self.assertIs(fc['matches_tonic'], matches)
                self.assertTrue(fc['note'])
                self.assertIn('مسموحة', fc['note'])
                gate = C.check_score(text, self.tdoc, filename='work.abc',
                                     include_by_line=True, include_compare=True, gate=True)
                self.assertEqual(gate['exit_code'], 0)
                self.assertNotIn('comparison', gate)
                self.assertNotIn('final_cadence', gate)
                with tempfile.TemporaryDirectory(prefix='cadence_review_', dir='/tmp/opencode') as tmp:
                    work = Path(tmp) / 'work.abc'
                    work.write_text(text, encoding='utf-8')
                    cp = subprocess.run(
                        [sys.executable, str(HERE / 'review.py'), '--work', str(work),
                         '--compact'],
                        capture_output=True, text=True, encoding='utf-8', timeout=180)
                    self.assertEqual(cp.returncode, 0, cp.stderr)
                    rep = json.loads(cp.stdout)
                    rfc = rep['work_report']['comparison']['final_cadence']
                    self.assertEqual(rfc['final_pitch'], midi)
                    self.assertIs(rfc['matches_tonic'], matches)
                    self.assertEqual(rep['cadence_context']['status'], 'not_checked')

    def test_final_cadence_unknown_key_does_not_crash(self):
        text = _cadence_work_text('D', 'qz')
        rep = C.check_score(text, self.tdoc, filename='unknown.abc',
                            include_compare=True)
        self.assertEqual(rep['status'], 'accepted')
        fc = rep['comparison']['final_cadence']
        self.assertEqual(fc['key'], 'qz')
        self.assertIsNone(fc['tonic_pc'])
        self.assertIsNone(fc['matches_tonic'])

    def test_review_plan_cadence_context_choice_and_missing_plan(self):
        plan = TP.base_plan()
        plan['lines'] = [plan['lines'][0]]
        text, _ = P.compile_plan(plan, BANK)
        with tempfile.TemporaryDirectory(prefix='cadence_plan_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            plan_path = td / 'plan.json'
            work.write_text(text, encoding='utf-8')
            plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
            rep = RV.review(work, plan_path=plan_path)
            ctx = rep['cadence_context']
            self.assertEqual(ctx['status'], 'checked')
            self.assertTrue(ctx['plan_supplied'])
            self.assertEqual(ctx['final_line'], 1)
            self.assertTrue(ctx['has_cadence_choice'])
            self.assertEqual(ctx['cadence_card'], TP.CD)
            self.assertEqual(ctx['override_last_midi'], 60)
            self.assertFalse(ctx['explicit_steps'])

            no_plan = RV.review(work)
            self.assertEqual(no_plan['cadence_context']['status'], 'not_checked')
            self.assertIsNone(no_plan['cadence_context']['has_cadence_choice'])

            plan_no_cad = TP.base_plan()
            plan_no_cad_path = td / 'plan_no_cad.json'
            plan_no_cad_path.write_text(json.dumps(plan_no_cad, ensure_ascii=False),
                                        encoding='utf-8')
            no_cad_text, _ = P.compile_plan(plan_no_cad, BANK)
            work_no_cad = td / 'work_no_cad.abc'
            work_no_cad.write_text(no_cad_text, encoding='utf-8')
            rep_no = RV.review(work_no_cad, plan_path=plan_no_cad_path)
            self.assertEqual(rep_no['cadence_context']['status'], 'checked')
            self.assertFalse(rep_no['cadence_context']['has_cadence_choice'])

            missing = RV.review(work, plan_path=td / 'does_not_exist.json')
            self.assertEqual(missing['cadence_context']['status'], 'unknown')
            self.assertIn('error', missing['cadence_context'])

    def test_review_with_score_and_sidecar(self):
        plan = TP.base_plan()
        text, _ = P.compile_plan(plan, BANK)
        with tempfile.TemporaryDirectory(prefix='review_score_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            score = td / 'score.abc'
            sidecar = td / 'score.sidecar.json'
            work.write_text(text, encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'yue2_export.py'), str(work),
                 '-o', str(score), '--sidecar', str(sidecar)],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            rep = RV.review(work, score_path=score, sidecar_path=sidecar)
            self.assertIsNotNone(rep['score_report'])
            self.assertEqual(rep['score_report']['status'], 'accepted')
            self.assertTrue(rep['score_report']['warnings'] is not None)


if __name__ == '__main__':
    unittest.main()
