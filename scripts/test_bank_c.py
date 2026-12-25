#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_bank_c.py — اختبار bank_c.py: مخطط C، توافق مزايا A، حتمية، وعدم لمس A."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'scripts' / 'bank_c.py'
sys.path.insert(0, str(ROOT / 'scripts'))
import bank_c  # noqa: E402


def _bar(notes, meter='4/4', length=16.0):
    return {'bar': 0, 'meter': meter, 'length16': length, 'notes': notes}


def _notes(seq):
    out = []
    off = 0.0
    for dur, midi in seq:
        out.append({'off16': off, 'dur16': dur, 'midi': midi})
        off += dur
    return out


def _track(tid, vid):
    seq = [(4, 60), (4, 62), (4, 64), (4, 65)]
    bn = _notes(seq)
    line_notes = [{'start16': n['off16'], 'dur16': n['dur16'], 'midi': n['midi']} for n in bn]
    lines = [
        {'line': 0, 'section': 'verse', 'start_bar': 0, 'n_bars': 1,
         'bars': [_bar(bn)], 'notes': line_notes},
        {'line': 1, 'section': 'chorus', 'start_bar': 1, 'n_bars': 1,
         'bars': [_bar(bn)], 'notes': line_notes},
    ]
    return {'track_id': tid, 'video_id': vid, 'bpm': 100, 'lines': lines}


class BankCTest(unittest.TestCase):
    def setUp(self):
        self.tracks = [_track('YT/t1', 'v1'), _track('YT/t2', 'v2')]

    def test_units_types_and_fields(self):
        g = bank_c.build_units(self.tracks)
        rhythm = bank_c.finalize_rhythm(g['rhythm'], {'yt_v1': 'YT/t1', 'yt_v2': 'YT/t2'})
        motifs = bank_c.finalize_motifs(g['motif'], {'yt_v1': 'YT/t1', 'yt_v2': 'YT/t2'})
        cadences = bank_c.finalize_cadences(g['cadence'], {'yt_v1': 'YT/t1', 'yt_v2': 'YT/t2'})
        cards = bank_c.make_cards(rhythm + motifs + cadences)
        self.assertTrue(cards)
        types = {c['unit_type'] for c in cards}
        self.assertEqual(types, {'rhythm_template', 'motif', 'cadence'})
        self.assertFalse(types & {'blueprint', 'contour', 'breath', 'phrase'})
        for c in cards:
            self.assertEqual(c['tier'], 'C')
            self.assertTrue(c['ref'].startswith('yt_'))
            self.assertEqual(c['lyric_group_id'], c['ref'])
            self.assertTrue(c['source_track_id'])
            self.assertIn('features', c)
            self.assertIn('adaptation_handles', c)
            self.assertIn('excerpt', c)
            self.assertEqual(c['style'], 'pop')
        # motif requires repetition >= 2
        self.assertTrue(all(u['occurrences'] >= 2 for u in motifs))
        # ids disjoint from A ids
        a_ids = set()
        for line in (ROOT / 'bank' / 'cards.jsonl').read_text(encoding='utf-8').splitlines():
            if line.strip():
                a_ids.add(json.loads(line)['id'])
        self.assertFalse({c['id'] for c in cards} & a_ids)

    def test_feature_schema_parity_with_a(self):
        g = bank_c.build_units(self.tracks)
        units = (bank_c.finalize_rhythm(g['rhythm'], {'yt_v1': 'YT/t1'})
                 + bank_c.finalize_motifs(g['motif'], {'yt_v1': 'YT/t1'})
                 + bank_c.finalize_cadences(g['cadence'], {'yt_v1': 'YT/t1'}))
        cards = bank_c.make_cards(units)
        a_keys: dict[str, set] = {}
        for line in (ROOT / 'bank' / 'cards.jsonl').read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            c = json.loads(line)
            a_keys.setdefault(c['unit_type'], set()).update((c.get('features') or {}).keys())
        for c in cards:
            t = c['unit_type']
            self.assertFalse(a_keys[t] - set(c['features'].keys()), (t, a_keys[t] - set(c['features'].keys())))

    def test_cli_deterministic_and_a_bank_unchanged(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'tracks.jsonl'
            src.write_text('\n'.join(json.dumps(t, ensure_ascii=False) for t in self.tracks) + '\n',
                           encoding='utf-8')
            bank = td / 'bank'
            bank.mkdir()
            (bank / 'cards.jsonl').write_text(
                (ROOT / 'bank' / 'cards.jsonl').read_text(encoding='utf-8').splitlines()[0] + '\n',
                encoding='utf-8')
            before = hashlib.sha256((bank / 'cards.jsonl').read_bytes()).hexdigest()
            for _ in range(2):
                r = subprocess.run([sys.executable, str(SCRIPT), '--source', str(src),
                                    '--bank', str(bank)], capture_output=True, text=True, encoding='utf-8')
                self.assertEqual(r.returncode, 0, r.stderr)
                if _ == 0:
                    first = (bank / 'cards_c.jsonl').read_bytes()
                else:
                    self.assertEqual((bank / 'cards_c.jsonl').read_bytes(), first)
            self.assertEqual(hashlib.sha256((bank / 'cards.jsonl').read_bytes()).hexdigest(), before)
            rep = json.loads((bank / 'bank_report_c.json').read_text(encoding='utf-8'))
            self.assertEqual(rep['tier'], 'C')
            self.assertEqual(rep['tracks_loaded'], 2)
            for t in ('rhythm_template', 'motif', 'cadence'):
                self.assertTrue(rep['schema_parity'][t]['ok'], rep['schema_parity'][t])
            self.assertTrue((bank / 'cards_c.jsonl').exists())


if __name__ == '__main__':
    unittest.main()
