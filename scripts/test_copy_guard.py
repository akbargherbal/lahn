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


class CopyGuardTest(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
