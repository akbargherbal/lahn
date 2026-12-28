#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for tools/artifact_checks.py (deterministic v0.8.0 artifact metrics)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / 'tools'))
import artifact_checks as AC  # noqa: E402

SECTIONS = [('intro', 1, 2), ('verse', 3, 4), ('chorus', 5, 8), ('verse', 9, 28),
            ('chorus', 29, 32), ('verse', 33, 42), ('outro', 43, 44)]


def _section_of(ln):
    for sec, a, b in SECTIONS:
        if a <= ln <= b:
            return sec
    raise ValueError(ln)


def make_fixture(root: Path):
    """Small 44-line session matching the real manifest/plan shapes."""
    lines_plan = []
    lines_asm = []
    man_lines = []
    blocks_txt = []
    for ln in range(1, 45):
        sec = _section_of(ln)
        card = f'test:{(ln - 1) // 2}'
        seg = (ln - 1) % 2
        lines_plan.append({
            'line': ln, 'section': sec, 'role': 'verse', 'lyrics': 'كلمة',
            'rhythm': {'card': None}, 'contour': {'card': None, 'start_midi': None},
            'melisma': {'positions': []},
        })
        lines_asm.append({
            'line': ln, 'section': sec, 'role': 'verse', 'lyrics': 'كلمة',
            'phrase': {'card': card, 'segment': seg, 'start_midi': 60},
            'melisma': {'positions': [1]}, 'entry_rest_16': 0,
        })
        pitches = [60, 62]
        if ln == 31:
            pitches = [60, 68]
        if ln == 22:
            pitches = [60, 72]
        man_lines.append({
            'line': ln, 'section': sec, 'source': 'full_bank', 'pitches': pitches,
            'durs_16': [8, 8], 'transforms': {'entry_rest_16': 0}, 'n_notes': 2,
            'tokens': ['كلمة', '_'], 'cards': {'phrase': card},
        })
        blocks_txt.append(f'% provenance: line {ln}: phrase {card} seg {seg}/1 — full_bank')
        blocks_txt.append('C8D8z16|')
        blocks_txt.append('w: كلمة _')
    plan = {
        'title': 't', 'meter': '4/4', 'key': 'D', 'scale_map': 'diatonic', 'bpm': 90,
        'min_midi': 40, 'max_midi': 96, 'design_order': [1], 'provenance': [],
        'plan': {'climax_line': 31, 'calm_line': 1, 'motif_card': None, 'motif_return_lines': []},
        'post_join_review': [], 'lines': lines_plan, 'duration_prior': {},
    }
    plan_asm = dict(plan)
    plan_asm['lines'] = lines_asm
    plan_asm['provenance'] = ['blueprint test']
    choices = {'provenance': ['blueprint test'], 'plan': plan_asm['plan'], 'lines': lines_asm}
    manifest = {
        'format': 1, 'plan': {'title': 't', 'key': 'D', 'meter': '4/4', 'design': plan_asm['plan'],
                             'motif_returns': []},
        'lines': man_lines, 'warnings': [],
        'summary': {
            'n_lines': 44, 'full_bank_lines': 44, 'partial_bank_lines': 0, 'free_lines': 0,
            'phrase_lines': 44, 'phrase_line_share': 1.0, 'bank_note_share': 1.0,
            'bpm': 90.0, 'nominal_duration_s': 100.0, 'total_ticks_32': 1408,
            'rest_share_estimate': 0.25, 'trailing_padding_share': 0.0,
            'trailing_padding_ticks_32': 0, 'fit_cycle_counts': {'any': 0},
        },
    }
    work = root / 'work'
    work.mkdir(parents=True)
    (work / 'plan.json').write_text(json.dumps(plan, ensure_ascii=False), encoding='utf-8')
    (work / 'plan_002.json').write_text(json.dumps(plan_asm, ensure_ascii=False), encoding='utf-8')
    (work / 'choices.json').write_text(json.dumps(choices, ensure_ascii=False), encoding='utf-8')
    (work / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False), encoding='utf-8')
    work_abc = 'X:1\nT:t\nM:4/4\nL:1/32\nQ:1/4=90\nK:D\n' + '\n'.join(blocks_txt) + '\n'
    (work / 'work.abc').write_text(work_abc, encoding='utf-8')
    score = ('X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=90\n'
             'V: Vocal clef=treble\nV: Ins clef=treble\nK:D\n'
             'V: Vocal\nC8D8z16|\nV: Ins\nZ|\n')
    (root / 'score.abc').write_text(score, encoding='utf-8')
    (root / 'ajam_f9cb7bf5.txt').write_text('style prompt\nLyrics:\n---\n[Intro]\nكلمة\n', encoding='utf-8')


class ArtifactChecksTest(unittest.TestCase):
    def test_interval_runs_and_pattern(self):
        r = AC.interval_runs([60, 62, 64, 60, 62, 64], 2)
        self.assertEqual(r['windows'], 4)
        self.assertEqual(r['repeated'], 1)
        self.assertEqual(AC.find_pattern([60, 62, 64, 65], [2, 2]), 0)
        self.assertIsNone(AC.find_pattern([60, 62, 64], [2, -2]))

    def test_parse_work_and_orphan_classification(self):
        with tempfile.TemporaryDirectory(prefix='artfix_', dir='/tmp/opencode') as tmp:
            p = Path(tmp) / 'work.abc'
            p.write_text(
                'X:1\n% provenance: line 1: x\nz8C4D4z20|\nz16E4z12|\nw: a\n'
                '% provenance: line 2: y\nC8z24|\nw: b\n', encoding='utf-8')
            blocks = AC.parse_work_lines(p)
            self.assertEqual([b['line'] for b in blocks], [1, 2])
            orph = AC.orphan_bars(blocks)
            self.assertEqual(len(orph), 2)
            self.assertEqual(orph[0]['line'], 1)
            self.assertFalse(orph[0]['is_last_bar'])  # mid-line orphan
            self.assertTrue(orph[1]['is_last_bar'])   # line-end orphan

    def test_measure_session_on_fixture(self):
        with tempfile.TemporaryDirectory(prefix='artsess_', dir='/tmp/opencode') as tmp:
            root = Path(tmp)
            make_fixture(root)
            r = AC.measure_session('T', root, BASE, run_review=False)
            self.assertEqual(r['H1']['phrase_lines'], 44)
            self.assertEqual(r['H1']['phrase_blocks'], 22)
            self.assertEqual(r['H1']['unique_phrase_cards'], 22)
            self.assertEqual(r['H1']['reused_cards'], {})
            self.assertFalse(r['H3']['scaffold_has_phrase_slot'])
            self.assertEqual(r['H3']['final_line_sources'], {'phrase': 44})
            self.assertEqual(r['H5']['orphan_tail_bars'], 44)
            self.assertEqual(r['H5']['orphan_at_line_end'], 44)
            self.assertEqual(r['H5']['orphan_mid_line'], 0)
            self.assertEqual(r['H5']['sum_line_padding_units_16'], 0)
            self.assertEqual(r['H8']['score_ins'], {'bars': 1, 'rest_bars': 1, 'notes': 0})
            self.assertEqual(r['H9']['global_max_midi'], 72)
            self.assertEqual(r['H9']['global_max_lines'], [22])
            self.assertFalse(r['H9']['climax_line_contains_global_max'])
            self.assertEqual(r['R2']['intro_bars'], 2)
            self.assertEqual(r['R2']['first_vocal_onset_seconds'], 0.0)
            self.assertEqual(len(r['H9']['sections']), 7)

    def test_missing_artifact_fails_clearly(self):
        with tempfile.TemporaryDirectory(prefix='artmiss_', dir='/tmp/opencode') as tmp:
            with self.assertRaises(FileNotFoundError):
                AC.measure_session('X', Path(tmp), BASE, run_review=False)

    def test_cli_writes_json_and_markdown(self):
        with tempfile.TemporaryDirectory(prefix='artcli_', dir='/tmp/opencode') as tmp:
            root = Path(tmp)
            make_fixture(root / 'sess')
            out = root / 'out.json'
            md = root / 'out.md'
            cp = subprocess.run([
                sys.executable, str(BASE / 'tools' / 'artifact_checks.py'),
                '--session', f'T={root / "sess"}', '--out', str(out), '--markdown', str(md),
                '--no-review',
            ], capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            data = json.loads(out.read_text(encoding='utf-8'))
            self.assertEqual(data['T']['summary']['n_lines'], 44)
            self.assertIn('## جدول موجز', md.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
