#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_duration_prior.py — tests for advisory duration/BPM prior."""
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

import duration_prior as DP  # noqa: E402


class DurationPriorTest(unittest.TestCase):
    def test_char_count_includes_harakat_and_ignores_non_arabic(self):
        text = 'يَا أَيُّهَا الْمُغْتَابُنَا'
        n = DP.count_arabic_chars(text)
        self.assertEqual(n, 26)  # letters + harakat; spaces excluded
        self.assertEqual(DP.count_arabic_chars('ABC 123 [Intro | guitar] —،؛'), 0)
        doc = '''style prompt in English
Lyrics:
---
[Intro | guitar]
يَا أَيُّهَا الْمُغْتَابُنَا
جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا...
'''
        self.assertEqual(DP.count_poem_chars(doc),
                         DP.count_arabic_chars('يَا أَيُّهَا الْمُغْتَابُنَا')
                         + DP.count_arabic_chars('جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا...'))
        self.assertGreater(DP.count_poem_chars(doc), 0)

    def test_prior_and_estimate_are_advisory_range(self):
        prior = DP.load_prior(ROOT / 'refs')
        self.assertEqual(prior['source_refs'], 177)
        self.assertLess(prior['chars_per_second']['p25'], prior['chars_per_second']['median'])
        self.assertLess(prior['chars_per_second']['median'], prior['chars_per_second']['p75'])
        bpm = prior['bpm_reference']
        self.assertLessEqual(bpm['min'], bpm['median'])
        self.assertLessEqual(bpm['median'], bpm['max'])
        est = DP.estimate_chars(1192, prior)
        self.assertEqual(est['char_count'], 1192)
        self.assertTrue(260 <= est['estimate_seconds'] <= 310)
        lo, hi = est['usual_range_seconds']
        blo, bhi = est['broad_range_seconds']
        self.assertLessEqual(lo, hi)
        self.assertLessEqual(blo, lo)
        self.assertLessEqual(hi, bhi)
        self.assertIn('توصية', est['note'])
        self.assertEqual(est['basis'], 'arabic_letters_with_harakat')

    def test_missing_refs_fail_cleanly_cli(self):
        with tempfile.TemporaryDirectory(prefix='dp_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'poem.txt'
            src.write_text('يَا أَيُّهَا الْمُغْتَابُنَا\n', encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'duration_prior.py'),
                 '--source', str(src), '--refs', str(td / 'missing'), '--compact'],
                capture_output=True, text=True, encoding='utf-8', timeout=60)
            self.assertEqual(cp.returncode, 2)
            doc = json.loads(cp.stdout)
            self.assertEqual(doc['status'], 'error')
            cp2 = subprocess.run(
                [sys.executable, str(HERE / 'duration_prior.py'),
                 '--source', str(src), '--compact'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp2.returncode, 0, cp2.stderr)
            ok = json.loads(cp2.stdout)
            self.assertEqual(ok['status'], 'ok')
            self.assertIn('estimate_text', ok['estimate'])


if __name__ == '__main__':
    unittest.main()
