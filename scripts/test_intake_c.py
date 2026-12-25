#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_intake_c.py — اختبار intake_c.py على ABC ثنائي الصوت مصطنع."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'scripts' / 'intake_c.py'
sys.path.insert(0, str(ROOT / 'scripts'))
import intake_c  # noqa: E402


ABC_OK = '''X:1
T:
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:C
% intro
V: Vocal
"C"z32|z32|z32|z32|
V: Ins
c'8d'8e'8f'8|c'8d'8e'8f'8|c'8d'8e'8f'8|c'8d'8e'8f'8|
% verse
V: Vocal
"Am"C8D8E8F8|G8A8B8c8|C8D8E8F8|G8A8B8c8|
V: Ins
c'8d'8e'8f'8|c'8d'8e'8f'8|c'8d'8e'8f'8|c'8d'8e'8f'8|
'''

ABC_BAD = ABC_OK.replace('K:C\n', 'K:C\nTHIS IS NOT ABC\n')


def _shard(tracks):
    return {'version': 1, 'tracks': tracks}


class IntakeCTest(unittest.TestCase):
    def test_vocal_only_and_lines(self):
        t = {'track_id': 'YT/t1', 'transcribe_status': 'ok', 'abc': ABC_OK,
             'title': 'T', 'artist': 'A', 'video_id': 'v', 'duration_s': 10, 'key': 'C'}
        rec, why = intake_c.normalize_track(t)
        self.assertIsNone(why)
        self.assertEqual(rec['track_id'], 'YT/t1')
        self.assertEqual(rec['bpm'], 120)
        self.assertEqual(rec['n_bars'], 8)
        # 4+4+4+4 vocal notes only; Ins notes are different pitches (39..65 region)
        notes = [n for ln in rec['lines'] for n in ln['notes']]
        self.assertEqual(len(notes), 16)
        self.assertEqual([n['midi'] for n in notes][:4], [60, 62, 64, 65])
        self.assertEqual([ln['section'] for ln in rec['lines']], ['intro', 'verse'])
        # 1/16 timeline: note of 8 units at L:1/32 = 1 quarter = 4 sixteenths
        self.assertEqual(notes[0]['start16'], 0.0)
        self.assertEqual(notes[1]['start16'], 4.0)

    def test_no_abc_flagged(self):
        rec, why = intake_c.normalize_track({'track_id': 'YT/t2', 'transcribe_status': 'no-abc'})
        self.assertIsNone(rec)
        self.assertEqual(why['reason'], 'no_abc')

    def test_bad_abc_flagged_not_crash(self):
        t = {'track_id': 'YT/t3', 'transcribe_status': 'ok', 'abc': ABC_BAD}
        rec, why = intake_c.normalize_track(t)
        self.assertIsNone(rec)
        self.assertEqual(why['reason'], 'parse_error')

    def test_cli_deterministic_and_flagged(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            sh = td / 'abc'
            sh.mkdir()
            (sh / 'shard-01.json').write_text(json.dumps(_shard([
                {'track_id': 'YT/t1', 'transcribe_status': 'ok', 'abc': ABC_OK, 'artist': 'A', 'title': 'T'},
                {'track_id': 'YT/t2', 'transcribe_status': 'no-abc'},
            ])), encoding='utf-8')
            out = td / 'out'
            a = subprocess.run([sys.executable, str(SCRIPT), '--in-shards', str(sh), '--out', str(out)],
                               capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(a.returncode, 0, a.stderr)
            first = (out / 'tracks.jsonl').read_bytes()
            b = subprocess.run([sys.executable, str(SCRIPT), '--in-shards', str(sh), '--out', str(out)],
                               capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(b.returncode, 0, b.stderr)
            self.assertEqual((out / 'tracks.jsonl').read_bytes(), first)
            rep = json.loads((out / 'intake_c_report.json').read_text(encoding='utf-8'))
            self.assertEqual(rep['tracks_ok'], 1)
            self.assertEqual(rep['flagged'], 1)
            self.assertEqual(rep['notes_vocal'], 16)


if __name__ == '__main__':
    unittest.main()
