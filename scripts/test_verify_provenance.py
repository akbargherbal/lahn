#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_verify_provenance.py — tests for the provenance verifier.

Run: python3 scripts/test_verify_provenance.py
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

import plan_compile as PC  # noqa: E402
import test_plan_compile as TP  # noqa: E402
import verify_provenance as V  # noqa: E402

BANK = ROOT / 'bank'


def run_cli(*args):
    return subprocess.run([sys.executable, str(HERE / 'verify_provenance.py'), *args],
                          capture_output=True, text=True, encoding='utf-8', timeout=120)


class VerifyProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.plan = TP.base_plan()
        self.text, self.manifest = PC.compile_plan(self.plan, BANK)

    def test_compiled_plan_passes_and_reports_shares(self):
        default_rep = V.verify(self.text, self.plan, BANK)
        self.assertEqual(default_rep['warnings'], [])
        rep = V.verify(self.text, self.plan, BANK, include_review=True)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['status'], 'ok')
        self.assertEqual(rep['summary']['n_lines'], 3)
        self.assertEqual(rep['summary']['verified_lines'], 3)
        self.assertAlmostEqual(rep['summary']['verified_share'], 1.0)
        self.assertEqual(rep['summary']['full_bank_lines'], 2)
        self.assertEqual(rep['summary']['partial_bank_lines'], 0)
        self.assertEqual(rep['summary']['free_lines'], 1)
        self.assertAlmostEqual(rep['summary']['full_bank_line_share'], 2 / 3)
        self.assertAlmostEqual(rep['summary']['free_line_share'], 1 / 3)
        self.assertTrue(all(r['verified'] for r in rep['lines']))
        self.assertEqual(rep['lines'][2]['source'], 'free')
        self.assertEqual(rep['lines'][0]['components'],
                         {'rhythm': 'bank', 'contour': 'bank', 'cadence': 'bank'})
        self.assertEqual(rep['lines'][0]['fit_effects']['rhythm']['mode'], 'exact')
        self.assertEqual(rep['lines'][1]['fit_effects']['rhythm']['mode'], 'cycle')
        self.assertTrue(rep['lines'][1]['fit_effects']['contour']['changed'])
        self.assertEqual(rep['lines'][1]['components']['rhythm'], 'bank_adapted')
        self.assertEqual(rep['lines'][0]['bank_note_share'], 1.0)
        self.assertEqual(rep['lines'][2]['bank_note_share'], 0.0)
        self.assertIn('bank_note_share', rep['summary'])
        self.assertIn('rest_share_estimate', rep['summary'])
        self.assertEqual(rep['summary']['fit_cycle_counts']['rhythm'], 1)
        self.assertFalse(any(w.get('code') == 'bulk_cycle_fit' for w in rep['warnings']))
        self.assertTrue(any(w.get('code') == 'trailing_padding_high' for w in rep['warnings']))
        self.assertAlmostEqual(rep['summary']['trailing_padding_share'], round(56 / 192, 4))
        self.assertTrue(rep['manual_provenance_unverified'])
        self.assertEqual(rep['score_provenance']['manual_count'], 2)

    def test_bulk_cycle_warning_does_not_change_exit(self):
        bulk = TP.base_plan()
        line = bulk['lines'][1]
        l1 = json.loads(json.dumps(line))
        l2 = json.loads(json.dumps(line))
        l1['line'], l2['line'] = 1, 2
        bulk['lines'] = [l1, l2]
        text, _ = PC.compile_plan(bulk, BANK)
        rep = V.verify(text, bulk, BANK, include_review=True)
        self.assertTrue(rep['pass'])
        self.assertEqual(rep['summary']['fit_cycle_counts']['rhythm'], 2)
        self.assertTrue(any(w.get('code') == 'bulk_cycle_fit' for w in rep['warnings']))
        with tempfile.TemporaryDirectory(prefix='verify_cycle_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            plan_path.write_text(json.dumps(bulk, ensure_ascii=False), encoding='utf-8')
            work_path.write_text(text, encoding='utf-8')
            cp = run_cli('--work', str(work_path), '--plan', str(plan_path),
                         '--bank', str(BANK), '--compact')
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertTrue(json.loads(cp.stdout)['pass'])

    def test_duration_far_from_prior_mirrored(self):
        plan = TP.base_plan()
        plan['duration_prior'] = {
            'estimate_seconds': 150.0,
            'broad_range_seconds': [100.0, 200.0],
        }
        text, _man = PC.compile_plan(plan, BANK)
        default_rep = V.verify(text, plan, BANK)
        self.assertEqual(default_rep['warnings'], [])
        rep = V.verify(text, plan, BANK, include_review=True)
        self.assertTrue(rep['pass'], rep['issues'])
        codes = [w.get('code') for w in rep['warnings']]
        self.assertIn('duration_far_from_prior', codes)
        self.assertIn('nominal_duration_s', rep['summary'])

    def test_edit_note_or_provenance_fails(self):
        edited = self.text.replace('C4C4_D4C4F,4=D4|', 'C4C4_D4C4F,4=E4|', 1)
        self.assertNotEqual(edited, self.text)
        rep = V.verify(edited, self.plan, BANK)
        self.assertFalse(rep['pass'])
        self.assertEqual(rep['status'], 'mismatch')
        self.assertTrue(any(i.get('code') == 'line_mismatch' and 'music' in i.get('fields', [])
                            for i in rep['issues']))
        self.assertLess(rep['summary']['verified_share'], 1.0)

        edited_prov = self.text.replace('rhythm rt:00003;', 'rhythm rt:99999;', 1)
        rep2 = V.verify(edited_prov, self.plan, BANK)
        self.assertFalse(rep2['pass'])
        self.assertTrue(any('provenance' in i.get('fields', []) for i in rep2['issues']))

        edited_w = self.text.replace('w: يَا أَ يُّ هَا', 'w: يَا أَ يُّ هَا _', 1)
        rep3 = V.verify(edited_w, self.plan, BANK)
        self.assertFalse(rep3['pass'])

        edited_header = self.text.replace('K:Bb', 'K:C', 1)
        rep4 = V.verify(edited_header, self.plan, BANK)
        self.assertFalse(rep4['pass'])

    def test_unknown_card_and_free_lines(self):
        bad_plan = TP.base_plan()
        bad_plan['lines'][0]['rhythm']['card'] = 'rt:no_such_card'
        with self.assertRaises(PC.PlanError):
            V.verify(self.text, bad_plan, BANK)

        # Free-only plan still verifies, with free share 1.0 and bank share 0.0.
        plan = TP.base_plan()
        plan['lines'] = [plan['lines'][2]]
        text, _ = PC.compile_plan(plan, BANK)
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['summary']['full_bank_lines'], 0)
        self.assertEqual(rep['summary']['partial_bank_lines'], 0)
        self.assertEqual(rep['summary']['free_lines'], 1)
        self.assertAlmostEqual(rep['summary']['free_line_share'], 1.0)
        self.assertAlmostEqual(rep['summary']['full_bank_line_share'], 0.0)

    def test_partial_bank_and_generated_provenance_report(self):
        plan = TP.base_plan()
        plan['lines'] = [plan['lines'][0]]
        plan['provenance'] = []
        plan['motif_returns'] = [{'lines': [1]}]
        plan['lines'][0]['contour'] = {'steps': [0] * 7, 'start_midi': 60}
        text, _ = PC.compile_plan(plan, BANK)
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['summary']['partial_bank_lines'], 1)
        self.assertEqual(rep['summary']['full_bank_lines'], 0)
        self.assertEqual(rep['lines'][0]['source'], 'partial_bank')
        self.assertEqual(rep['lines'][0]['components']['contour'], 'explicit')
        self.assertFalse(rep['manual_provenance_unverified'])
        self.assertEqual(rep['score_provenance']['manual_count'], 0)
        self.assertEqual(rep['score_provenance']['generated_count'], 1)

    def test_brief_and_schema_cli(self):
        with tempfile.TemporaryDirectory(prefix='verify_brief_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            plan_path.write_text(json.dumps(self.plan, ensure_ascii=False), encoding='utf-8')
            work_path.write_text(self.text, encoding='utf-8')
            out_path = td / 'brief.json'
            cp = run_cli('--work', str(work_path), '--plan', str(plan_path),
                         '--bank', str(BANK), '--brief', '--compact', '--out', str(out_path))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            brief = json.loads(cp.stdout)
            self.assertTrue(brief.get('brief'))
            for key in ('status', 'pass', 'verified_lines', 'n_lines', 'verified_share',
                        'issues', 'issues_count', 'manual_provenance_unverified',
                        'fit_cycle_counts', 'warnings'):
                self.assertIn(key, brief)
            self.assertTrue(brief['pass'])
            self.assertEqual(brief['issues_count'], 0)
            self.assertTrue(brief['manual_provenance_unverified'])
            self.assertEqual(out_path.read_text(encoding='utf-8').strip(), cp.stdout.strip())
            sc = run_cli('--schema', '--compact')
            self.assertEqual(sc.returncode, 0, sc.stderr)
            schema = json.loads(sc.stdout)
            self.assertIn('--brief', schema['cli_flags'])
            self.assertIn('verified_lines', schema['brief_keys'])

    def test_cli_exit_codes_and_out(self):
        with tempfile.TemporaryDirectory(prefix='verify_prov_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            out_path = td / 'report.json'
            plan_path.write_text(json.dumps(self.plan, ensure_ascii=False), encoding='utf-8')
            work_path.write_text(self.text, encoding='utf-8')

            cp = run_cli('--work', str(work_path), '--plan', str(plan_path),
                         '--bank', str(BANK), '--compact', '--out', str(out_path))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            rep = json.loads(cp.stdout)
            self.assertTrue(rep['pass'])
            self.assertEqual(json.loads(out_path.read_text(encoding='utf-8')), rep)

            bad_work = td / 'bad.abc'
            bad_work.write_text(self.text.replace('C4C4_D4C4F,4=D4|', 'C4C4_D4C4F,4=E4|', 1),
                                encoding='utf-8')
            cp_bad = run_cli('--work', str(bad_work), '--plan', str(plan_path),
                             '--bank', str(BANK), '--compact')
            self.assertEqual(cp_bad.returncode, 1)
            self.assertFalse(json.loads(cp_bad.stdout)['pass'])

            bad_plan = TP.base_plan()
            bad_plan['lines'][0]['rhythm']['card'] = 'rt:no_such_card'
            bad_plan_path = td / 'bad_plan.json'
            bad_plan_path.write_text(json.dumps(bad_plan, ensure_ascii=False), encoding='utf-8')
            cp_bad_plan = run_cli('--work', str(work_path), '--plan', str(bad_plan_path),
                                  '--bank', str(BANK), '--compact')
            self.assertEqual(cp_bad_plan.returncode, 1)

            cp_missing_work = run_cli('--work', str(td / 'missing.abc'),
                                      '--plan', str(plan_path), '--bank', str(BANK))
            self.assertEqual(cp_missing_work.returncode, 2)
            cp_missing_plan = run_cli('--work', str(work_path),
                                      '--plan', str(td / 'missing.json'), '--bank', str(BANK))
            self.assertEqual(cp_missing_plan.returncode, 2)
            cp_missing_bank = run_cli('--work', str(work_path), '--plan', str(plan_path),
                                      '--bank', str(td / 'no_bank'))
            self.assertEqual(cp_missing_bank.returncode, 2)

    def test_phrase_plan_verifies_and_reports_phrase_share(self):
        pl = {
            'title': 'phrase verify', 'meter': '4/4', 'key': 'D',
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
        text, _man = PC.compile_plan(pl, BANK)
        rep = V.verify(text, pl, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['summary']['phrase_lines'], 2)
        self.assertAlmostEqual(rep['summary']['phrase_line_share'], 1.0)
        self.assertEqual(rep['lines'][0]['components'].get('phrase'), 'bank')
        self.assertIsNotNone(rep['lines'][0]['fit_effects']['phrase'])


if __name__ == '__main__':
    unittest.main()
