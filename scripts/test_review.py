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

import abclib  # noqa: E402
import check as C  # noqa: E402
import plan_compile as P  # noqa: E402
import review as RV  # noqa: E402
import test_plan_compile as TP  # noqa: E402
import yue2_abc  # noqa: E402
import yue2_check  # noqa: E402
import yue2_export  # noqa: E402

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

    def test_review_copy_guard_matches_vocal_in_dual_voice(self):
        base = {
            'title': 'dual review', 'meter': '4/4', 'key': 'D',
            'scale_map': 'chromatic', 'bpm': 80,
            'lines': [
                {'line': 1, 'section': 'verse',
                 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                 'phrase': {'card': 'ref_001:e01', 'segment': 0, 'start_midi': 60},
                 'melisma': {'positions': list(range(9, 21))}},
                {'line': 2, 'section': 'verse',
                 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
                 'phrase': {'card': 'ref_001:e01', 'segment': 1, 'start_midi': 60},
                 'melisma': {'positions': list(range(11, 18))}},
            ],
        }
        dual = dict(base, instrument=[
            {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_004:001', 'start_midi': 62},
        ])
        vocal_text, _ = P.compile_plan(base, BANK)
        dual_text, _ = P.compile_plan(dual, BANK)
        with tempfile.TemporaryDirectory(prefix='review_dual_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            vocal_work = td / 'vocal.abc'
            dual_work = td / 'dual.abc'
            vocal_work.write_text(vocal_text, encoding='utf-8')
            dual_work.write_text(dual_text, encoding='utf-8')
            rep_vocal = RV.review(vocal_work)
            rep_dual = RV.review(dual_work)
            self.assertEqual(rep_dual['copy_guard']['matches'],
                             rep_vocal['copy_guard']['matches'])
            self.assertEqual(rep_dual['copy_guard']['scale_robust_matches'],
                             rep_vocal['copy_guard']['scale_robust_matches'])
            self.assertTrue(rep_dual['copy_guard']['matches'])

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


    def _instrument_plan(self):
        p = TP.base_plan()
        p['scale_map'] = 'diatonic'
        p['instrument'] = [
            {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60},
            {'role': 'outro', 'after_line': 3, 'card': 'ip:ref_001:023', 'start_midi': 60},
        ]
        return p

    def test_two_voice_export_has_aligned_ins_notes_and_sidecar(self):
        plan = self._instrument_plan()
        work, man = P.compile_plan(plan, BANK)
        self.assertEqual(C.check_score(work, self.tdoc, gate=True)['status'], 'accepted')
        native, side = yue2_export.export_score(work)
        nv = yue2_check.validate_text(native)
        self.assertTrue(nv['ok'], nv['errors'])
        score = yue2_abc.parse(native)
        expected_notes = man['instrument']['summary']['n_notes']
        self.assertEqual(len(score.voices['Ins'].notes), expected_notes)
        self.assertEqual(score.voices['Ins'].chords, [])
        self.assertEqual(len(score.voices['Vocal'].bars), len(score.voices['Ins'].bars))
        self.assertEqual(score.voices['Vocal'].bars, score.voices['Ins'].bars)
        # final written bar is Z in both voices
        ins_lines = [l.strip() for i, l in enumerate(native.splitlines())
                     if i > 0 and native.splitlines()[i - 1].strip() == 'V: Ins']
        voc_lines = [l.strip() for i, l in enumerate(native.splitlines())
                     if i > 0 and native.splitlines()[i - 1].strip() == 'V: Vocal']
        self.assertTrue(ins_lines and ins_lines[-1].endswith('Z|'))
        self.assertTrue(voc_lines and voc_lines[-1].endswith('Z|'))
        self.assertTrue(side['native']['ins_notes_added'])
        self.assertEqual(side['native']['ins_summary']['n_notes'], expected_notes)
        self.assertGreater(len(side['native']['ins_summary']['source_comments']), 0)
        self.assertEqual([n['lyric'] for n in side['notes'] if n['lyric']],
                         [n['lyric'] for n in side['notes'] if n['lyric']])
        # native gate and full check accept the exported two-voice score
        ngate = C.check_score(native, self.tdoc, gate=True, sidecar=side,
                              filename='score.abc')
        self.assertEqual(ngate['status'], 'accepted', ngate['structural_errors'])
        # replacing Ins notes by rests in the same native bars keeps vocal metrics/warnings
        def rest_out_ins(text: str) -> str:
            lines = text.splitlines()
            out = []
            i = 0
            while i < len(lines):
                if lines[i].strip() == 'V: Ins':
                    out.append(lines[i])
                    i += 1
                    while i < len(lines) and lines[i].startswith(('M:', 'K:')):
                        out.append(lines[i])
                        i += 1
                    if i < len(lines):
                        bars = lines[i].strip().split('|')
                        out.append('|'.join('Z' if b.strip() else '' for b in bars))
                        i += 1
                    continue
                out.append(lines[i])
                i += 1
            return '\n'.join(out) + '\n'
        full_inst = C.check_score(native, self.tdoc, sidecar=side, filename='score.abc')
        full_rest = C.check_score(rest_out_ins(native), self.tdoc,
                                  sidecar={**side, 'lyrics': side['lyrics']},
                                  filename='score.abc')
        self.assertEqual(full_inst['metrics'], full_rest['metrics'])
        self.assertEqual(full_inst['warnings'], full_rest['warnings'])

    def test_no_instrument_export_sidecar_legacy_shape(self):
        work, _ = P.compile_plan(TP.base_plan(), BANK)
        native, side = yue2_export.export_score(work)
        self.assertTrue(yue2_check.validate_text(native)['ok'])
        self.assertEqual(side['native'], {
            'bpm': 96, 'unit_length': '1/32', 'n_bars': side['native']['n_bars'],
            'groups': side['native']['groups'],
            'sections_by_bar': side['native']['sections_by_bar'],
            'chords_added': False, 'ins_notes_added': False,
            'ins_strategy': 'full-bar rests (native minimum); add instrumental notes in a later revision if desired',
        })
        self.assertNotIn('ins_summary', side['native'])
        self.assertEqual(list(side['native'].keys()),
                         ['bpm', 'unit_length', 'n_bars', 'groups', 'sections_by_bar',
                          'chords_added', 'ins_notes_added', 'ins_strategy'])

    def test_work_gate_rejects_broken_ins_voice(self):
        plan = TP.base_plan()
        plan['scale_map'] = 'diatonic'
        plan['instrument'] = [
            {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60},
        ]
        work, _ = P.compile_plan(plan, BANK)
        lines = work.splitlines()
        ins_idx = next(i for i, l in enumerate(lines) if l.strip() == 'V: Ins')
        # chord in Ins
        bad_chord = list(lines)
        bad_chord[ins_idx + 1] = '"C"' + bad_chord[ins_idx + 1]
        rep = C.check_score('\n'.join(bad_chord) + '\n', self.tdoc, gate=True)
        self.assertEqual(rep['status'], 'rejected')
        self.assertTrue(any(e['code'] == 'ins_chord' for e in rep['structural_errors']))
        # bar-count mismatch
        bad_count = list(lines)
        parts = bad_count[ins_idx + 1].split('|')
        bad_count[ins_idx + 1] = '|'.join(parts[1:])
        rep = C.check_score('\n'.join(bad_count) + '\n', self.tdoc, gate=True)
        self.assertEqual(rep['status'], 'rejected')
        self.assertTrue(any(e['code'] in ('ins_bar_count', 'ins_bar_mismatch')
                            for e in rep['structural_errors']))
        # malformed bar length in Ins
        bad_len = list(lines)
        bad_len[ins_idx + 1] = bad_len[ins_idx + 1].replace('z16F16', 'z16F16z16', 1)
        rep = C.check_score('\n'.join(bad_len) + '\n', self.tdoc, gate=True)
        self.assertEqual(rep['status'], 'rejected')
        self.assertTrue(any(e['code'] in ('ins_structure', 'ins_bar_mismatch')
                            for e in rep['structural_errors']))
        # final Ins rest bar must be written Z|
        last_ins_idx = max(i for i, l in enumerate(lines) if l.strip() == 'V: Ins')
        bad_final = list(lines)
        lastbar = bad_final[last_ins_idx + 1].strip()
        self.assertTrue(lastbar.endswith('|'))
        segs = lastbar[:-1].split('|')
        segs[-1] = 'z32'
        bad_final[last_ins_idx + 1] = '|'.join(segs) + '|'
        rep = C.check_score('\n'.join(bad_final) + '\n', self.tdoc, gate=True)
        self.assertEqual(rep['status'], 'rejected')
        self.assertTrue(any(e['code'] == 'ins_final_bar_not_Z'
                            for e in rep['structural_errors']))
        # native mode rejects broken Ins structurally
        native, side = yue2_export.export_score(work)
        bad_native = native.replace('V: Ins\n', 'V: Ins\n', 1)
        ins_line = next(i for i, l in enumerate(bad_native.splitlines())
                        if l.strip() == 'V: Vocal')
        # chord note in Ins breaks yue2 strict validation
        nlines = bad_native.splitlines()
        idx_ins = next(i for i, l in enumerate(nlines) if l.strip() == 'V: Ins')
        nlines[idx_ins + 1] = '"C"' + nlines[idx_ins + 1]
        rep_n = C.check_score('\n'.join(nlines) + '\n', self.tdoc, gate=True)
        self.assertEqual(rep_n['status'], 'rejected')

    def test_review_form_measures_info_only_with_variants_and_exit_zero(self):
        cases = []
        base = TP.base_plan()
        joined = dict(base, plan={'join_breaths': [{'after_line': 1, 'rest_16': 16}]})
        inst = self._instrument_plan()
        inst_joined = dict(inst, plan={'join_breaths': [{'after_line': 1, 'rest_16': 16}]})
        cases.extend([
            ('vocal_only', base, False, 0),
            ('vocal_joined', joined, False, 1),
            ('instrument', inst, True, 0),
            ('instrument_joined', inst_joined, True, 1),
        ])
        with tempfile.TemporaryDirectory(prefix='review_form_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            for name, plan, has_inst, expected_joins in cases:
                with self.subTest(case=name):
                    work, _ = P.compile_plan(plan, BANK)
                    native, side = yue2_export.export_score(work)
                    work_path = td / f'{name}.work.abc'
                    score_path = td / f'{name}.score.abc'
                    side_path = td / f'{name}.side.json'
                    plan_path = td / f'{name}.plan.json'
                    work_path.write_text(work, encoding='utf-8')
                    score_path.write_text(native, encoding='utf-8')
                    side_path.write_text(json.dumps(side, ensure_ascii=False),
                                         encoding='utf-8')
                    plan_path.write_text(json.dumps(plan, ensure_ascii=False),
                                         encoding='utf-8')
                    rep = RV.review(work_path, score_path=score_path,
                                    sidecar_path=side_path, plan_path=plan_path)
                    fm = rep['form_measures']
                    self.assertTrue(fm['info_only'])
                    self.assertEqual(fm['timing_source'], 'score')
                    for key in ('total_duration_s', 'first_vocal_s',
                                'instrument_active_bars', 'instrument_total_bars',
                                'instrument_note_time_share',
                                'instrument_note_time_share_of_notes',
                                'vocal_rest_share', 'join_breath_bars'):
                        self.assertIsNotNone(fm.get(key), key)
                    score = yue2_abc.parse(native)
                    vocal = score.voices['Vocal']
                    first_vocal = min(t for t, _p, _d in vocal.notes)
                    total = sum(length for _s, length, _m in vocal.bars)
                    self.assertEqual(
                        fm['total_duration_s'],
                        round(float(total) * 60.0 / score.bpm, 2))
                    self.assertEqual(
                        fm['first_vocal_s'],
                        round(float(first_vocal) * 60.0 / score.bpm, 2))
                    self.assertEqual(fm['join_breath_bars'], expected_joins)
                    self.assertEqual(fm['instrument_total_bars'], len(vocal.bars))
                    self.assertGreater(fm['vocal_rest_share'], 0)
                    self.assertLess(fm['vocal_rest_share'], 1)
                    if has_inst:
                        self.assertGreater(fm['instrument_note_time_share'], 0)
                        self.assertGreater(fm['instrument_active_bars'], 0)
                        self.assertLessEqual(fm['instrument_active_bars'],
                                             fm['instrument_total_bars'])
                        self.assertTrue(fm['instrument_before_vocal'])
                        self.assertGreater(fm['pre_vocal_instrument_notes'], 0)
                        self.assertGreater(fm['pre_vocal_instrument_s'], 0)
                    else:
                        self.assertEqual(fm['instrument_note_time_share'], 0.0)
                        self.assertEqual(fm['instrument_active_bars'], 0)
                        self.assertFalse(fm['instrument_before_vocal'])
                        self.assertIsNone(fm['first_instrument_s'])
                        self.assertEqual(fm['pre_vocal_instrument_notes'], 0)
                    self.assertEqual(
                        rep['work_report']['warnings'],
                        C.check_score(work, self.tdoc, filename=str(work_path))['warnings'])
                    self.assertNotIn('form_measures', rep['advisory_codes'])
                    self.assertFalse(any(
                        str(c).startswith(('form_', 'ins_')) for c in rep['advisory_codes']))
                    cp = subprocess.run(
                        [sys.executable, str(HERE / 'review.py'),
                         '--work', str(work_path), '--score', str(score_path),
                         '--sidecar', str(side_path), '--plan', str(plan_path),
                         '--compact'],
                        capture_output=True, text=True, encoding='utf-8', timeout=180)
                    self.assertEqual(cp.returncode, 0, cp.stderr)
                    cli_rep = json.loads(cp.stdout)
                    self.assertTrue(cli_rep['form_measures']['info_only'])

    def test_review_form_measures_return_evidence_and_plan_optional(self):
        plan = self._instrument_plan()
        plan['lines'][0]['section'] = 'chorus'
        work, _ = P.compile_plan(plan, BANK)
        native, side = yue2_export.export_score(work)
        with tempfile.TemporaryDirectory(prefix='review_form_ret_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            (td / 'work.abc').write_text(work, encoding='utf-8')
            (td / 'score.abc').write_text(native, encoding='utf-8')
            (td / 'side.json').write_text(json.dumps(side, ensure_ascii=False),
                                          encoding='utf-8')
            (td / 'plan.json').write_text(json.dumps(plan, ensure_ascii=False),
                                          encoding='utf-8')
            rep = RV.review(td / 'work.abc', score_path=td / 'score.abc',
                            sidecar_path=td / 'side.json', plan_path=td / 'plan.json')
            ret = rep['form_measures']['repeated_section_return']
            self.assertEqual(ret['status'], 'measured')
            self.assertEqual(ret['repeated_sections'].get('chorus'), 2)
            self.assertEqual(ret['selected_section'], 'chorus')
            self.assertIsNotNone(ret['pitch_similarity'])
            self.assertIsNotNone(ret['contour_similarity'])
            self.assertEqual(len(ret['comparisons']), 1)
            self.assertEqual(ret['comparisons'][0]['occurrence'], 2)
            self.assertEqual(ret['comparisons'][0]['lines'], [3])
            # Without --plan the timing fields still work, but plan-based return
            # evidence and join-breath count are explicitly not checked.
            rep_no_plan = RV.review(td / 'work.abc')
            fm = rep_no_plan['form_measures']
            self.assertEqual(fm['timing_source'], 'work')
            self.assertIsNotNone(fm['first_vocal_s'])
            self.assertIsNone(fm['join_breath_bars'])
            self.assertEqual(fm['repeated_section_return']['status'], 'not_checked')

    def test_review_instrument_block_informational_only(self):
        plan = self._instrument_plan()
        work, _ = P.compile_plan(plan, BANK)
        native, side = yue2_export.export_score(work)
        with tempfile.TemporaryDirectory(prefix='review_inst_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            (td / 'work.abc').write_text(work, encoding='utf-8')
            (td / 'score.abc').write_text(native, encoding='utf-8')
            (td / 'side.json').write_text(json.dumps(side, ensure_ascii=False), encoding='utf-8')
            (td / 'plan.json').write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
            rep = RV.review(td / 'work.abc', score_path=td / 'score.abc',
                            sidecar_path=td / 'side.json', plan_path=td / 'plan.json')
            self.assertIn('instrument', rep)
            inst = rep['instrument']
            self.assertTrue(inst['info_only'])
            self.assertEqual(inst['n_notes'], 35)
            self.assertGreater(inst['n_bars'], 0)
            self.assertGreater(inst['range_semitones'], 0)
            self.assertEqual(inst['source']['tiers'], {'A': 2})
            self.assertEqual(inst['source']['roles'], {'intro': 1, 'outro': 1})
            self.assertIn('ip:ref_001:001', inst['source']['cards'])
            self.assertNotIn('instrument', rep['advisory_codes'])
            # informational only: no new warnings compared to the underlying check reports
            self.assertEqual(rep['work_report']['warnings'],
                             C.check_score(work, self.tdoc, filename=str(td / 'work.abc'))
                             ['warnings'])
            # no instrument -> no instrument key and unchanged advisory codes
            plan0 = TP.base_plan()
            work0, _ = P.compile_plan(plan0, BANK)
            native0, side0 = yue2_export.export_score(work0)
            (td / 'work0.abc').write_text(work0, encoding='utf-8')
            (td / 'score0.abc').write_text(native0, encoding='utf-8')
            (td / 'side0.json').write_text(json.dumps(side0, ensure_ascii=False), encoding='utf-8')
            (td / 'plan0.json').write_text(json.dumps(plan0, ensure_ascii=False), encoding='utf-8')
            rep0 = RV.review(td / 'work0.abc', score_path=td / 'score0.abc',
                             sidecar_path=td / 'side0.json', plan_path=td / 'plan0.json')
            self.assertNotIn('instrument', rep0)
            self.assertFalse(any(c.startswith('ins_') for c in rep0['advisory_codes']))


if __name__ == '__main__':
    unittest.main()
