#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_line_helper.py — tests for the mechanical line helper.

Run: python3 scripts/test_line_helper.py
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

import abclib  # noqa: E402
import check  # noqa: E402
import line_helper  # noqa: E402


def run_cli(*args, stdin=None):
    return subprocess.run([sys.executable, str(HERE / 'line_helper.py'), *args],
                          input=stdin, capture_output=True, text=True, encoding='utf-8', timeout=120)


def _spec(doc: dict, tmp: Path, name: str = 'spec.json') -> Path:
    p = tmp / name
    p.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
    return p


class LineHelperTest(unittest.TestCase):
    def test_syllabify_matches_abclib(self):
        text = 'وَ مُحَلِّلُ'
        cp = run_cli('syllabify', '--text', text, '--json')
        self.assertEqual(cp.returncode, 0, cp.stderr)
        data = json.loads(cp.stdout)
        expected = abclib.syllabify('وَ') + abclib.syllabify('مُحَلِّلُ')
        self.assertEqual(data['lines'], [expected])
        cp2 = run_cli('syllabify', '--text', text)
        self.assertEqual(cp2.stdout.strip().split(), expected)

    def test_syllabify_tokens_whitespace_safe(self):
        text = 'يَا أَيُّهَا الْمُغْتَابُنَا'
        expected = []
        for w in text.split():
            expected.extend(abclib.syllabify(w))
        toks = abclib.syllabify_tokens(text)
        self.assertEqual(toks, expected)
        self.assertTrue(toks)
        self.assertTrue(all(tok and not any(ch.isspace() for ch in tok) for tok in toks))
        self.assertEqual(' '.join(toks).split(), toks)
        # Raw syllabify is per-word by contract.
        self.assertEqual(abclib.syllabify('يَا'), expected[:1])

    def test_format_line_valid_and_exact_tokens(self):
        doc = {
            'meter': '4/4', 'key': 'Dphr', 'section': 'verse', 'bpm': 90,
            'provenance': 'rhythm rt:1 + contour ct:1 adapted',
            'start_rest_16': 2,
            'notes': [
                {'midi': 62, 'dur_16': 2}, {'midi': 62, 'dur_16': 2},
                {'midi': 69, 'dur_16': 4}, {'midi': 69, 'dur_16': 2},
                {'midi': 69, 'dur_16': 2}, {'midi': 65, 'dur_16': 2},
            ],
            'tokens': ['وَ', 'مُ', 'حَلْ', '_', 'لِ', '_'],
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            cp = run_cli('format-line', '--spec', str(_spec(doc, tmpd)))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            parsed = abclib.read_abc(cp.stdout, strict=True, require_lyrics=True)
            self.assertTrue(parsed.get('ok'), parsed.get('errors'))
            evs = parsed['events']
            self.assertEqual([e['midi'] for e in evs], [n['midi'] for n in doc['notes']])
            self.assertEqual([e['dur'] // 2 for e in evs], [n['dur_16'] for n in doc['notes']])
            self.assertEqual([e['lyric'] for e in evs], doc['tokens'])
            self.assertIn('% section: verse', cp.stdout)
            self.assertIn('% provenance: rhythm rt:1 + contour ct:1 adapted', cp.stdout)
            # The leading rest is before the first note.
            self.assertEqual(evs[0]['start'], 4)

    def test_format_line_cross_bar_tie_and_padding(self):
        doc = {
            'meter': '4/4', 'key': 'C', 'section': 'verse',
            'notes': [
                {'midi': 60, 'dur_16': 14},
                {'midi': 62, 'dur_16': 4},
            ],
            'tokens': ['لا', '_', '_'],
        }
        # 14+4 = 18 sixteenths -> bar 1 has 16, note 1 must split/tie across bar 1->2.
        doc['notes'] = [{'midi': 60, 'dur_16': 14}, {'midi': 62, 'dur_16': 4}]
        # 3 tokens mismatch 2 notes -> add third note
        doc['notes'].append({'midi': 64, 'dur_16': 2})
        with tempfile.TemporaryDirectory() as tmp:
            cp = run_cli('format-line', '--spec', str(_spec(doc, Path(tmp))))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertIn('-|', cp.stdout)
            parsed = abclib.read_abc(cp.stdout, strict=True, require_lyrics=True)
            self.assertTrue(parsed.get('ok'), parsed.get('errors'))
            self.assertEqual(sum(1 for e in parsed['events'] if e.get('crosses_bar')), 1)
            self.assertEqual([e['midi'] for e in parsed['events']], [60, 62, 64])
            # Padded to full bars.
            self.assertTrue(all(b['len'] == 32 for b in parsed['bars']))

    def test_format_line_rejects_wrong_token_count(self):
        doc = {
            'meter': '4/4', 'key': 'C',
            'notes': [{'midi': 60, 'dur_16': 4}],
            'tokens': ['وَ', '_'],
        }
        with tempfile.TemporaryDirectory() as tmp:
            cp = run_cli('format-line', '--spec', str(_spec(doc, Path(tmp))))
            self.assertEqual(cp.returncode, 1)
            self.assertIn('لا يساوي عدد النغمات', cp.stderr)

    def test_adapt_phrase_transpose_register_tokens_edits(self):
        bank = ROOT / 'bank'
        card = None
        with (bank / 'cards.jsonl').open(encoding='utf-8') as fh:
            for line in fh:
                c = json.loads(line)
                if c.get('id') == 'ref_001:e01':
                    card = c
                    break
        self.assertIsNotNone(card)
        orig = abclib.read_abc(card['excerpt'], strict=True, require_lyrics=True)
        orig_notes = [int(e['midi']) for e in orig['events']]
        n = len(orig_notes)
        new_tokens = list([e['lyric'] for e in orig['events']])
        new_tokens[0] = 'جَ'
        new_tokens[-1] = 'رْ'
        edits = {str(i): 60 + (i % 5) for i in range(6, n - 5, 6)}
        doc = {
            'section': 'chorus', 'provenance': 'adapted from ref_001:e01',
            'key': 'Gm', 'semitones': 2, 'target_mean': 62,
            'first_midi': 64, 'last_midi': 60,
            'tokens': new_tokens, 'note_edits': edits,
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            spec = _spec(doc, tmpd)
            cp = run_cli('adapt-phrase', '--card-id', 'ref_001:e01',
                         '--spec', str(spec), '--bank', str(bank))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            out_text = cp.stdout
            parsed = abclib.read_abc(out_text, strict=True, require_lyrics=True)
            self.assertTrue(parsed.get('ok'), parsed.get('errors'))
            self.assertEqual(len(parsed['events']), n)
            self.assertEqual([e['lyric'] for e in parsed['events']], new_tokens)
            self.assertEqual(parsed['events'][0]['midi'], 64)
            self.assertEqual(parsed['events'][-1]['midi'], 60)
            # All notes are within the accepted vocal range.
            self.assertTrue(all(40 <= int(e['midi']) <= 96 for e in parsed['events']))
            # Edits landed on the requested events.
            for i, m in edits.items():
                self.assertEqual(parsed['events'][int(i)]['midi'], m)
            # Output passes the strict checker and is not a long literal copy.
            T = check.load_thresholds(ROOT / 'thresholds.json')
            rep = check.check_score(out_text, T, native=False)
            self.assertEqual(rep['exit_code'], 0, rep['structural_errors'])
            self.assertNotIn('authenticity', rep)

    def test_load_C_phrase_card_from_cards_c(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            (td / 'cards.jsonl').write_text('', encoding='utf-8')
            line = next(l for l in (ROOT / 'bank' / 'cards.jsonl').read_text(encoding='utf-8').splitlines()
                        if '"ref_001:e01"' in l)
            c = json.loads(line)
            c['id'] = 'yt_ph:test'
            c['tier'] = 'C'
            c['ref'] = 'yt_v1'
            (td / 'cards_c.jsonl').write_text(json.dumps(c, ensure_ascii=False) + '\n', encoding='utf-8')
            got = __import__('line_helper')._load_card('yt_ph:test', td)
            self.assertEqual(got['tier'], 'C')
            self.assertEqual(got['ref'], 'yt_v1')

    def test_standard_rest_convention(self):
        base = {
            'meter': '4/4', 'key': 'C', 'section': 'verse',
            'notes': [{'midi': 60, 'dur_16': 4}],
            'tokens': ['لا'],
        }
        with tempfile.TemporaryDirectory() as tmp:
            # one full-bar leading rest -> Z (not lowercase z)
            doc = dict(base, start_rest_16=16)
            cp = run_cli('format-line', '--spec', str(_spec(doc, Path(tmp))))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            music = [ln for ln in cp.stdout.splitlines() if ln.strip() and not ln.startswith(('%', 'w:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:', '#'))][0]
            self.assertTrue(music.startswith('Z|'), music)
            self.assertTrue(abclib.read_abc(cp.stdout, strict=True, require_lyrics=True).get('ok'))

            # two full-bar rests coalesce to Z2
            doc = dict(base, start_rest_16=32)
            cp = run_cli('format-line', '--spec', str(_spec(doc, Path(tmp))))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            music = [ln for ln in cp.stdout.splitlines() if ln.strip() and not ln.startswith(('%', 'w:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:', '#'))][0]
            self.assertTrue(music.startswith('Z2|'), music)
            parsed = abclib.read_abc(cp.stdout, strict=True, require_lyrics=True)
            self.assertTrue(parsed.get('ok'))
            self.assertEqual(parsed['events'][0]['start'], 64)

            # partial rest inside a bar stays lowercase; trailing pad stays lowercase
            doc = dict(base, start_rest_16=4)
            cp = run_cli('format-line', '--spec', str(_spec(doc, Path(tmp))))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            music = [ln for ln in cp.stdout.splitlines() if ln.strip() and not ln.startswith(('%', 'w:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:', '#'))][0]
            self.assertTrue(music.startswith('z8C'), music)
            self.assertNotIn('Z', music)

    def test_adapt_phrase_rejects_bad_token_count(self):
        doc = {'semitones': 0, 'tokens': ['وَ']}
        with tempfile.TemporaryDirectory() as tmp:
            cp = run_cli('adapt-phrase', '--card-id', 'ref_001:e01',
                         '--spec', str(_spec(doc, Path(tmp))), '--bank', str(ROOT / 'bank'))
            self.assertEqual(cp.returncode, 1)
            self.assertIn('لا يساوي عدد نغمات المقتطف', cp.stderr)


if __name__ == '__main__':
    unittest.main()
