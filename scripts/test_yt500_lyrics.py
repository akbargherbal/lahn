#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_yt500_lyrics.py — اختبار مطابقة كلمات YT500 ومحاذاتها وبناء بطاقات phrase C."""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'scripts' / 'yt500_lyrics.py'
sys.path.insert(0, str(ROOT / 'scripts'))
import abclib  # noqa: E402
import intake_c  # noqa: E402
import yt500_lyrics as Y  # noqa: E402

ABC = '''X:1
T:
M:4/4
L:1/32
Q:1/4=120
V: Vocal clef=treble name="Vocal Melody" snm="Vocal"
V: Ins clef=treble name="Ins Melody" snm="Inst."
K:C
% verse
V: Vocal
"C"C8D8E8F8|G8A8B8c8|
V: Ins
c'8d'8e'8f'8|c'8d'8e'8f'8|
% verse
V: Vocal
"C"C8D8E8F8|G8A8B8c8|
V: Ins
c'8d'8e'8f'8|c'8d'8e'8f'8|
'''

LRC = '[00:00.00] يا ليل يا عين\n[00:02.00] يا ليل يا عين\n[00:04.00] كلام بلا لحن\n'


def _track():
    t = {'track_id': 'YT500/shard-01/v', 'video_id': 'v', 'title': 'Test Song',
         'artist': 'Elissa', 'transcribe_status': 'ok', 'abc': ABC, 'key': 'C', 'duration_s': 10}
    rec, why = intake_c.normalize_track(t)
    assert rec is not None, why
    return rec


def _make_db(path: Path):
    con = sqlite3.connect(str(path))
    con.executescript('''
CREATE TABLE artists (id INTEGER PRIMARY KEY, slug TEXT, name_ar TEXT, name_en TEXT);
CREATE TABLE songs (id INTEGER PRIMARY KEY, artist_id INTEGER, title_ar TEXT, title_en TEXT,
                    normalized_title TEXT, duration_sec INTEGER);
CREATE TABLE lyrics (id INTEGER PRIMARY KEY, song_id INTEGER, text TEXT, is_preferred INTEGER,
                     quality_score REAL, has_synced INTEGER, kind TEXT);
''')
    con.execute("INSERT INTO artists VALUES (1,'elissa','إليسا','Elissa')")
    con.execute("INSERT INTO songs VALUES (1,1,NULL,'Test Song','test song',200)")
    con.execute("INSERT INTO lyrics VALUES (1,1,?,1,1.0,1,'synced')", (LRC,))
    con.commit()
    con.close()


class LyricsTest(unittest.TestCase):
    def test_parse_lrc(self):
        out = Y.parse_lrc(LRC)
        self.assertEqual([round(x['time'], 2) for x in out], [0.0, 2.0, 4.0])
        self.assertEqual(out[0]['text'], 'يا ليل يا عين')

    def test_align_tokens_deterministic_and_bounds(self):
        a = Y.align_tokens(['a', 'b', 'c'], 5)
        b = Y.align_tokens(['a', 'b', 'c'], 5)
        self.assertEqual(a, b)
        self.assertEqual(sum(a), 5)
        self.assertTrue(all(x >= 1 for x in a))
        self.assertIsNone(Y.align_tokens(['a', 'b', 'c'], 2))
        self.assertIsNone(Y.align_tokens(['a', 'b', 'c'], 20))

    def test_cli_builds_trusted_phrase_cards(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'tracks.jsonl'
            src.write_text(json.dumps(_track(), ensure_ascii=False) + '\n', encoding='utf-8')
            db = td / 'lyrics.db'
            _make_db(db)
            bank = td / 'bank'
            bank.mkdir()
            (bank / 'cards_c.jsonl').write_text('', encoding='utf-8')
            rep = td / 'rep.json'
            cp = subprocess.run([sys.executable, str(SCRIPT), '--source', str(src),
                                 '--lyrics-db', str(db), '--bank', str(bank), '--report', str(rep)],
                                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp.returncode, 0, cp.stderr)
            phrases = [json.loads(l) for l in (bank / 'phrases_c.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertTrue(phrases)
            for c in phrases:
                self.assertEqual(c['unit_type'], 'phrase')
                self.assertEqual(c['tier'], 'C')
                self.assertTrue(c['features'].get('lyrics_trusted') is True)
                self.assertTrue(c['features'].get('synced_lyrics') is True)
                self.assertEqual(c['adaptation_handles'], Y.bank_a.ADAPT['phrase'])
                parsed = abclib.read_abc(c['abc'], strict=True, require_lyrics=True)
                self.assertTrue(parsed.get('ok'), parsed.get('errors'))
                self.assertEqual(c['n_notes'], len(parsed['events']))
                self.assertEqual(c['n_lines'], len(c['lines']))
                self.assertEqual(c['n_lines'] in (2, 3, 4), True)
                # full A phrase field set
                for k in ('abc', 'text', 'n_words', 'n_syllables', 'n_notes', 'n_melisma',
                          'key', 'meter', 'bpm', 'l_unit', 'line_start', 'line_end',
                          'lyric_group_id', 'usage_limit_per_score'):
                    self.assertIn(k, c)
            cards = [json.loads(l) for l in (bank / 'cards_c.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual({c['unit_type'] for c in cards}, {'phrase'})
            report = json.loads(rep.read_text(encoding='utf-8'))
            self.assertEqual(report['synced_matched'], 1)
            self.assertGreaterEqual(report['phrases_c'], 1)

    def test_unmatched_track_produces_no_cards(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            tr = _track()
            tr['title'] = 'Different Unknown Title'
            src = td / 'tracks.jsonl'
            src.write_text(json.dumps(tr, ensure_ascii=False) + '\n', encoding='utf-8')
            db = td / 'lyrics.db'
            _make_db(db)
            bank = td / 'bank'
            bank.mkdir()
            (bank / 'cards_c.jsonl').write_text('', encoding='utf-8')
            rep = td / 'rep.json'
            cp = subprocess.run([sys.executable, str(SCRIPT), '--source', str(src),
                                 '--lyrics-db', str(db), '--bank', str(bank), '--report', str(rep)],
                                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(cp.returncode, 0, cp.stderr)
            report = json.loads(rep.read_text(encoding='utf-8'))
            self.assertEqual(report['phrases_c'], 0)
            self.assertEqual((bank / 'phrases_c.jsonl').read_text(encoding='utf-8').strip(), '')


if __name__ == '__main__':
    unittest.main()
