#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for copy_guard.py (exact/near copy rejection vs refs)."""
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
import copy_guard as G  # noqa: E402
import plan_compile as P  # noqa: E402


def _normal_work() -> str:
    plan = {
        'title': 'guard', 'meter': '4/4', 'key': 'Bb', 'bpm': 96,
        'lines': [{
            'line': 1, 'section': 'verse',
            'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
            'rhythm': {'card': 'rt:00003'},
            'contour': {'card': 'ct:ref_037:L01', 'start_midi': 60},
            'cadence': {'card': 'cd:00001', 'override_last_midi': 60},
            'entry_rest_16': 4,
        }],
    }
    text, _ = P.compile_plan(plan, ROOT / 'bank')
    return text


FIXTURE = HERE / 'fixtures' / 'copy_guard_scale_regression.json'


def _lines_to_abc(lines, title='fixture'):
    """Build a minimal work ABC from sanitized line patterns (no lyrics)."""
    parts = ['X:1', f'T:{title}', 'M:4/4', 'L:1/16', 'K:D']
    cur_key = 'D'
    for line in lines:
        if line['key'] != cur_key:
            parts.append('K:' + line['key'])
            cur_key = line['key']
        acc = {}
        toks = []
        fill = 0
        for m, d in zip(line['pitches'], line['durs_16']):
            d = int(d)
            if fill == 16:
                toks.append('|')
                fill = 0
            if fill + d > 16:
                rest = 16 - fill
                toks.append('z' if rest == 1 else f'z{rest}')
                toks.append('|')
                fill = 0
            toks.append(abclib.format_abc_note(
                int(m), cur_key, acc_state=acc, unit_ticks=2,
                dur_ticks=d * 2))
            fill += d
        if fill < 16:
            rest = 16 - fill
            toks.append('z' if rest == 1 else f'z{rest}')
        toks.append('|')
        parts.append(' '.join(toks))
        parts.append('w: ' + ' '.join(['a'] * len(line['pitches'])))
    return '\n'.join(parts) + '\n'


class CopyGuardTest(unittest.TestCase):
    def test_dual_voice_reads_vocal_only_like_single_voice(self):
        base = {
            'title': 'dual guard', 'meter': '4/4', 'key': 'D',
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
        vocal_text, _ = P.compile_plan(base, ROOT / 'bank')
        dual_text, _ = P.compile_plan(dual, ROOT / 'bank')
        rep_vocal = G.guard_text(vocal_text)
        rep_dual = G.guard_text(dual_text)
        self.assertEqual(rep_dual['n_lines_checked'], 2)
        self.assertEqual(rep_dual['matches'], rep_vocal['matches'])
        self.assertEqual(rep_dual['scale_robust_matches'], rep_vocal['scale_robust_matches'])
        self.assertGreater(len(rep_vocal['matches']), 0)

    def test_exact_reference_lines_flagged(self):
        text = (ROOT / 'refs' / 'ref_001.abc').read_text(encoding='utf-8')
        rep = G.guard_text(text)
        self.assertFalse(rep['ok'])
        self.assertTrue(rep['matches'])
        self.assertTrue(any(m['type'] == 'exact' for m in rep['matches']))

    def test_new_line_passes(self):
        rep = G.guard_text(_normal_work())
        self.assertTrue(rep['ok'], rep)
        self.assertEqual(rep['n_lines_checked'], 1)

    def test_single_changed_note_passes_where_exact_would_fail(self):
        rep_orig = G.guard_text((ROOT / 'refs' / 'ref_001.abc').read_text(encoding='utf-8'))
        self.assertFalse(rep_orig['ok'])
        ok = G.guard_text(_normal_work())
        self.assertTrue(ok['ok'])

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            bad = Path(tmp) / 'copy.abc'
            bad.write_text((ROOT / 'refs' / 'ref_001.abc').read_text(encoding='utf-8'), encoding='utf-8')
            cp = subprocess.run([sys.executable, str(HERE / 'copy_guard.py'),
                                 '--work', str(bad), '--compact'],
                                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp.returncode, 1)
            self.assertFalse(json.loads(cp.stdout)['ok'])
            good = Path(tmp) / 'good.abc'
            good.write_text(_normal_work(), encoding='utf-8')
            cp2 = subprocess.run([sys.executable, str(HERE / 'copy_guard.py'),
                                  '--work', str(good), '--compact'],
                                 capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp2.returncode, 0)
            self.assertTrue(json.loads(cp2.stdout)['ok'])

    def test_check_copy_guard_flag(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            bad = Path(tmp) / 'copy.abc'
            bad.write_text((ROOT / 'refs' / 'ref_001.abc').read_text(encoding='utf-8'), encoding='utf-8')
            cp = subprocess.run([sys.executable, str(HERE / 'check.py'), str(bad),
                                 '--compact', '--copy-guard'],
                                capture_output=True, text=True, encoding='utf-8')
            rep = json.loads(cp.stdout)
            self.assertIn('copy_guard', rep)
            self.assertFalse(rep['copy_guard']['ok'])
            self.assertEqual(cp.returncode, 1)


    def test_scale_robust_regression_fixtures_and_old_logic(self):
        fixture = json.loads(FIXTURE.read_text(encoding='utf-8'))
        exp = fixture['expected']
        for name in ('A', 'B'):
            with self.subTest(session=name):
                sess = fixture['sessions'][name]
                text = _lines_to_abc(sess['lines'], title=f'fixture_{name}')
                rep = G.guard_text(text)
                old_lines = sorted({m['line'] for m in rep['matches']})
                self.assertEqual(old_lines, sess['old_matched_lines'])
                self.assertEqual(len(rep['matches']), exp[name]['old_match_count'])
                self.assertFalse(rep['ok'])
                scale_lines = sorted({m['line'] for m in rep['scale_robust_matches']})
                self.assertEqual(scale_lines, sess['scale_matched_lines'])
                self.assertEqual(rep['scale_robust_count'], exp[name]['scale_match_count'])
                new_lines = sorted(set(scale_lines) - set(old_lines))
                self.assertEqual(new_lines, sess['new_unflagged_scale_lines'])
                self.assertEqual(len(new_lines), exp[name]['new_unflagged_scale_count'])
                for m in rep['scale_robust_matches']:
                    self.assertEqual(m['type'], G.SCALE_MATCH_MODE)
                    self.assertEqual(m['n_notes'], len(sess['lines'][m['line'] - 1]['pitches']))
                    self.assertIn('candidate_key', m)
                    self.assertIn('ref_key', m)
                self.assertEqual(rep['thresholds']['min_scale_notes'], 10)
                self.assertEqual(rep['thresholds']['scale_match_mode'],
                                 G.SCALE_MATCH_MODE)

    def test_scale_robust_control_false_positives_are_zero(self):
        fixture = json.loads(FIXTURE.read_text(encoding='utf-8'))
        controls = fixture['false_positive_controls']
        self.assertEqual(len(controls), fixture['expected']['false_positive_control_lines'])
        rep = G.guard_text(_lines_to_abc(controls, title='composed_controls'))
        self.assertEqual(rep['scale_robust_count'],
                         fixture['expected']['false_positive_matches'])
        self.assertEqual(rep['scale_robust_matches'], [])

    def test_scale_robust_match_is_advisory_only(self):
        fixture = json.loads(FIXTURE.read_text(encoding='utf-8'))
        sess = fixture['sessions']['A']
        line_no = sess['new_unflagged_scale_lines'][0]
        one_line = [sess['lines'][line_no - 1]]
        text = _lines_to_abc(one_line, title='scale_advisory')
        rep = G.guard_text(text)
        self.assertTrue(rep['ok'])
        self.assertEqual(rep['matches'], [])
        self.assertEqual(rep['scale_robust_count'], 1)
        self.assertFalse(rep['scale_robust_matches'][0]['line'] != 1)
        # Deterministic across repeated runs.
        self.assertEqual(rep, G.guard_text(text))
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            work.write_text(text, encoding='utf-8')
            cp = subprocess.run([sys.executable, str(HERE / 'copy_guard.py'),
                                 '--work', str(work), '--compact'],
                                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp.returncode, 0, cp.stderr)
            cg = json.loads(cp.stdout)
            self.assertTrue(cg['ok'])
            self.assertEqual(cg['scale_robust_count'], 1)
            cp_review = subprocess.run(
                [sys.executable, str(HERE / 'review.py'), '--work', str(work),
                 '--compact'],
                capture_output=True, text=True, encoding='utf-8', timeout=180)
            self.assertEqual(cp_review.returncode, 0, cp_review.stderr)
            rev = json.loads(cp_review.stdout)
            self.assertTrue(rev['copy_guard']['ok'])
            self.assertIn('copy_guard_scale_robust', rev['advisory_codes'])
            cp_fail = subprocess.run(
                [sys.executable, str(HERE / 'review.py'), '--work', str(work),
                 '--compact', '--fail-on-copy'],
                capture_output=True, text=True, encoding='utf-8', timeout=180)
            self.assertEqual(cp_fail.returncode, 0, cp_fail.stderr)
            cp_gate = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(work), '--gate',
                 '--compact'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp_gate.returncode, 0, cp_gate.stderr)
            gate = json.loads(cp_gate.stdout)
            self.assertEqual(gate['status'], 'accepted')
            self.assertEqual(gate['exit_code'], 0)
            self.assertNotIn('scale_robust_matches', gate)
            self.assertNotIn('comparison', gate)
            cp_schema = subprocess.run(
                [sys.executable, str(HERE / 'copy_guard.py'), '--schema', '--compact'],
                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp_schema.returncode, 0, cp_schema.stderr)
            schema = json.loads(cp_schema.stdout)
            self.assertIn('scale_robust_matches', schema['output_top_keys'])


if __name__ == '__main__':
    unittest.main()
