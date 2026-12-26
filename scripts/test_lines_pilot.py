#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for lines_pilot.py (whole-line shelf pilot, opt-in only)."""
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

import lines_pilot as L  # noqa: E402
import copy_guard as G  # noqa: E402


class LinesPilotTest(unittest.TestCase):
    def test_extract_dedup_and_no_lyrics(self):
        res = L.extract_lines(ROOT / 'refs', limit=30)
        lines = res['lines']
        self.assertEqual(len(lines), 30)
        self.assertEqual(res['stats']['unique_extracted'], 30)
        sigs = {(tuple(x['pitches']), tuple(x['durs_16'])) for x in lines}
        self.assertEqual(len(sigs), len(lines))
        for x in lines:
            self.assertNotIn('text', x)
            self.assertNotIn('tokens', x)
            self.assertNotIn('lyrics', x)
            self.assertGreaterEqual(x['n_notes'], 4)
            self.assertEqual(len(x['pitches']), len(x['durs_16']))
            self.assertTrue(x['source_shared_with_reference'])

    def test_search_uses_soft_pattern_and_unranked(self):
        res = L.extract_lines(ROOT / 'refs', limit=40)
        shelf = res['lines']
        target = shelf[0]
        out = L.search_shelf(shelf, {'n_syllables': target['n_syllables'],
                                     'pattern': target['pattern']}, top=5, diverse=True)
        self.assertEqual(out['n_candidates'], 5)
        for c in out['candidates']:
            self.assertNotIn('score', c)
            self.assertIn('reason', c)
            self.assertIn('copy_guard', c['note'])

    def test_unadapted_shelf_line_is_flagged_by_copy_guard(self):
        # a reference file itself is an unadapted shelf source: guard must flag it
        shelf = L.extract_lines(ROOT / 'refs', limit=1)['lines'][0]
        ref_id = shelf['ref']
        text = (ROOT / 'refs' / f'{ref_id}.abc').read_text(encoding='utf-8')
        rep = G.guard_text(text)
        self.assertFalse(rep['ok'])
        self.assertTrue(any(m['ref'] == ref_id for m in rep['matches']))

    def test_cli_extract_and_search(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            out = Path(tmp) / 'shelf.jsonl'
            cp = subprocess.run([sys.executable, str(HERE / 'lines_pilot.py'), 'extract',
                                 '--out', str(out), '--limit', '10'],
                                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertEqual(len(out.read_text(encoding='utf-8').splitlines()), 10)
            cp2 = subprocess.run([sys.executable, str(HERE / 'lines_pilot.py'), 'search',
                                  '--shelf', str(out), '--need',
                                  json.dumps({'n_syllables': 10}), '--top', '5', '--compact'],
                                 capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp2.returncode, 0, cp2.stderr)
            self.assertEqual(json.loads(cp2.stdout)['n_candidates'], 5)

    def test_default_retrieve_has_no_line_pilot_type(self):
        import retrieve as R
        self.assertNotIn('line_pilot', R.UNIT_TYPES)
        lib = R.Librarian(R.Bank(ROOT / 'bank'))
        self.assertEqual(lib.retrieve({'type': 'contour', 'top': 3})['status'], 'ok')


if __name__ == '__main__':
    unittest.main()
