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
        pl['lines'][0]['entry_rest_16'] = 2
        text, man = PC.compile_plan(pl, BANK)
        rep = V.verify(text, pl, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertFalse(rep['manual_provenance_unverified'])
        self.assertEqual(man['plan']['provenance_generated'], [])
        self.assertEqual(rep['summary']['phrase_lines'], 2)
        self.assertAlmostEqual(rep['summary']['phrase_line_share'], 1.0)
        self.assertEqual(rep['lines'][0]['components'].get('phrase'), 'bank')
        self.assertIsNotNone(rep['lines'][0]['fit_effects']['phrase'])
        self.assertEqual(rep['lines'][0]['adaptation']['entry_rest_16'], 2)
        self.assertEqual(rep['lines'][0]['adaptation']['entry_rest_source'], 'explicit')
        self.assertIn('first 57', man['lines'][0]['provenance'])
        self.assertIn('last 61', man['lines'][0]['provenance'])
        self.assertIn('explicit_edits none', man['lines'][0]['provenance'])


    def test_adaptation_categories_and_manual_marker(self):
        plan = {
            'title': 'provenance control', 'meter': '4/4', 'key': 'D',
            'scale_map': 'diatonic', 'bpm': 80,
            'provenance': ['blueprint bp:ref_037 — adapted manually'],
            'lines': [
                {'line': 1, 'section': 'verse',
                 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                 'melisma': {'positions': list(range(9, 21))},
                 'entry_rest_16': 2,
                 'phrase': {'card': 'ref_001:e01', 'segment': 0, 'start_midi': 62}},
                {'line': 2, 'section': 'verse',
                 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
                 'melisma': {'positions': list(range(11, 18))},
                 'phrase': {'card': 'ref_001:e01', 'segment': 1, 'start_midi': 62}},
            ],
        }
        text, man = PC.compile_plan(plan, BANK)
        line = man['lines'][0]
        adapt = line['adaptation']
        self.assertEqual(adapt['lyrics'], {'syllables': 8, 'notes': 20})
        self.assertEqual(adapt['melisma']['positions'], 12)
        self.assertEqual(adapt['entry_rest_16'], 2)
        self.assertEqual(adapt['entry_rest_source'], 'explicit')
        self.assertTrue(adapt['scale_mapping']['applied'])
        self.assertEqual(adapt['scale_mapping']['source_key'], 'Fm')
        self.assertEqual(adapt['scale_mapping']['target_key'], 'D')
        self.assertEqual(adapt['scale_mapping']['mapped_notes'], 20)
        self.assertIsInstance(adapt['scale_mapping']['snapped_notes'], int)
        self.assertEqual(adapt['explicit_edits'], [])
        self.assertIn('adaptation: lyrics 8s/20n', line['provenance'])
        self.assertIn('scale_map Fm→D', line['provenance'])
        self.assertIn('scale_map Fm→D', text)
        self.assertIn('% provenance manual (unverified): blueprint bp:ref_037', text)
        self.assertEqual(man['plan']['provenance_generated'], [])
        self.assertTrue(man['plan']['provenance_manual_unverified'])
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertTrue(rep['manual_provenance_unverified'])
        self.assertEqual(rep['score_provenance']['manual_count'], 1)
        self.assertEqual(rep['score_provenance']['generated_count'], 0)
        self.assertEqual(rep['lines'][0]['adaptation'], adapt)

    def test_overclaim_a_motif_rework_is_manual_not_generated(self):
        plan = {
            'title': 'A overclaim', 'meter': '4/4', 'key': 'D',
            'scale_map': 'diatonic', 'bpm': 80,
            'provenance': [
                'motif mt:01270 (rising 4-note figure) — reworked at phrase openings '
                'and cadences (lines 3, 7, 23, 31, 34, 41, 43)'
            ],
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
        text, man = PC.compile_plan(plan, BANK)
        self.assertEqual(man['plan']['provenance_generated'], [])
        self.assertIn('phrase ref_001:e01 seg 0/1', man['lines'][0]['provenance'])
        self.assertEqual(man['lines'][0]['adaptation']['explicit_edits'], [])
        self.assertNotIn('% provenance: motif mt:01270', text)
        self.assertIn('% provenance manual (unverified): motif mt:01270', text)
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertTrue(rep['manual_provenance_unverified'])
        self.assertEqual(rep['score_provenance']['manual_count'], 1)
        self.assertEqual(rep['score_provenance']['generated_count'], 0)
        self.assertTrue(any('phrase ref_001:e01' in (r['provenance'] or '')
                            for r in rep['lines']))

    def test_overclaim_b_line_end_and_sections_are_not_generated(self):
        free = {
            'reason': 'link',
            'notes': [
                {'midi': 65, 'dur_16': 2}, {'midi': 67, 'dur_16': 2},
                {'midi': 65, 'dur_16': 4}, {'midi': 63, 'dur_16': 2},
                {'midi': 62, 'dur_16': 2}, {'midi': 60, 'dur_16': 4},
                {'midi': 62, 'dur_16': 2}, {'midi': 65, 'dur_16': 2},
                {'midi': 64, 'dur_16': 4},
            ],
        }
        sections = ['intro', 'verse', 'chorus', 'verse', 'chorus', 'verse', 'outro']
        plan = {
            'title': 'B overclaim', 'meter': '4/4', 'key': 'D', 'bpm': 84,
            'provenance': ['blueprint bp:ref_038 — adapted; 8 sections preserved; A3 outro ending'],
            'motif_returns': [{'lines': [7]}],
            'lines': [
                {'line': i + 1, 'section': sec, 'lyrics': 'لَيْسَ الْجَمَالُ بِمِئْزَرٍ',
                 'free': json.loads(json.dumps(free))}
                for i, sec in enumerate(sections)
            ],
        }
        plan['lines'][-1]['free']['notes'][-1]['midi'] = 64
        text, man = PC.compile_plan(plan, BANK)
        self.assertEqual(len(man['lines']), 7)
        self.assertEqual(man['lines'][-1]['pitches'][-1], 64)
        self.assertEqual(man['lines'][-1]['adaptation']['register']['last_midi'], 64)
        self.assertIn('last 64', man['lines'][-1]['provenance'])
        gen = '\n'.join(man['plan']['provenance_generated'])
        self.assertIn('motif returns [7]', gen)
        self.assertIn('line 7 start=65 end=64', gen)
        self.assertNotIn('A3 outro', gen)
        self.assertNotIn('8 sections', gen)
        self.assertNotIn('8 sections preserved; A3 outro ending', gen)
        self.assertIn('% provenance manual (unverified):', text)
        self.assertTrue(man['plan']['provenance_manual_unverified'])
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertTrue(rep['manual_provenance_unverified'])
        self.assertEqual(rep['score_provenance']['generated_count'], 1)
        self.assertEqual(rep['score_provenance']['manual_count'], 1)


    def test_answer_block_verified_and_card_tamper_reported(self):
        plan = TP.base_plan()
        plan['scale_map'] = 'diatonic'
        plan['instrument'] = [
            {'role': 'answer', 'after_line': 2, 'card': 'ip:ref_001:005', 'start_midi': 70},
        ]
        text, man = PC.compile_plan(plan, BANK)
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['instrument']['n_blocks'], 1)
        self.assertTrue(rep['instrument']['blocks'][0]['verified'])
        bad = json.loads(json.dumps(plan))
        bad['instrument'][0]['card'] = 'ip:ref_001:004'
        rep_bad = V.verify(text, bad, BANK)
        self.assertFalse(rep_bad['pass'])
        self.assertTrue(any(i.get('code') == 'instrument_block_mismatch'
                            for i in rep_bad['issues']))

    def test_instrument_blocks_verify_bar_alignment_and_tamper(self):
        plain = TP.base_plan()
        plain_rep = V.verify(PC.compile_plan(plain, BANK)[0], plain, BANK)
        self.assertNotIn('instrument', plain_rep)
        plan = TP.base_plan()
        plan['scale_map'] = 'diatonic'
        plan['instrument'] = [
            {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60},
            {'role': 'interlude', 'after_line': 1, 'card': 'ip:ref_001:014',
             'start_midi': 60, 'scale_map': 'chromatic'},
            {'role': 'outro', 'after_line': 3, 'card': 'ip:ref_001:023', 'start_midi': 60},
        ]
        text, man = PC.compile_plan(plan, BANK)
        rep = V.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        self.assertEqual(rep['status'], 'ok')
        self.assertEqual(rep['issues'], [])
        self.assertIn('instrument', rep)
        inst = rep['instrument']
        self.assertEqual(inst['n_blocks'], 3)
        self.assertEqual(inst['verified_blocks'], 3)
        self.assertEqual(inst['verified_share'], 1.0)
        self.assertTrue(inst['bar_alignment'])
        self.assertEqual(inst['n_bars'], man['instrument']['summary']['n_bars'])
        self.assertEqual(inst['n_notes'], man['instrument']['summary']['n_notes'])
        self.assertEqual(inst['bank_note_share'], 1.0)
        self.assertTrue(all(b['verified'] for b in inst['blocks']))
        self.assertTrue(all(r['verified'] for r in rep['lines']))
        # vocal summary fields stay unchanged compared with the instrument-free plan
        for k in ('n_lines', 'full_bank_lines', 'partial_bank_lines', 'free_lines',
                  'bank_note_share', 'bank_rhythm_share', 'bank_pitch_share'):
            self.assertEqual(rep['summary'][k], plain_rep['summary'][k], k)
        # brief includes the instrument summary
        brep = V._brief_report(rep)
        self.assertIn('instrument', brep)
        self.assertEqual(brep['instrument']['verified_blocks'], 3)
        # tamper a provenance string only: block mismatch but bars still aligned
        bad_prov = text.replace('% provenance: instrument 1:',
                                '% provenance: instrument 1: tampered', 1)
        rep_p = V.verify(bad_prov, plan, BANK)
        self.assertFalse(rep_p['pass'])
        self.assertTrue(any(i.get('code') == 'instrument_block_mismatch'
                            for i in rep_p['issues']))
        self.assertTrue(rep_p['instrument']['bar_alignment'])
        # tamper Vocal rest block of an instrument block: bar alignment fails
        old_block = 'V: Vocal\nZ|Z|Z|Z|\nV: Ins'
        self.assertIn(old_block, text)
        bad_bars = text.replace(old_block, 'V: Vocal\nZ|Z|Z|\nV: Ins', 1)
        rep_b = V.verify(bad_bars, plan, BANK)
        self.assertFalse(rep_b['pass'])
        self.assertFalse(rep_b['instrument']['bar_alignment'])
        self.assertTrue(any(i.get('code') == 'instrument_bar_alignment'
                            for i in rep_b['issues']))


if __name__ == '__main__':
    unittest.main()
