#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_plan_assemble.py — tests for the mechanical plan-writing helper."""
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

import plan_assemble as A  # noqa: E402
import plan_compile as PC  # noqa: E402
import plan_scaffold as S  # noqa: E402

BANK = ROOT / 'bank'
POEM = '''[Verse 1]
يَا أَيُّهَا الْمُغْتَابُنَا
لَيْسَ الْجَمَالُ بِمِئْزَرٍ
'''


def _notes(n: int, start: int = 62) -> list[dict]:
    return [{'midi': start + (i % 3), 'dur_16': 2} for i in range(n)]


def _base() -> dict:
    return S.scaffold_from_text(POEM, meter='4/4', key='D', bpm=80,
                                climax_line=2, calm_line=1)


def _choices() -> dict:
    return {
        'lines': [
            {'line': 1, 'free': {'reason': 'link', 'notes': _notes(8)},
             'entry_rest_16': 0},
            {'line': 2, 'free': {'reason': 'link', 'notes': _notes(9)},
             'entry_rest_16': 0},
        ],
    }


def _run_cli(*args):
    return subprocess.run([sys.executable, str(HERE / 'plan_assemble.py'), *args],
                          capture_output=True, text=True, encoding='utf-8', timeout=120)


class PlanAssembleTest(unittest.TestCase):
    def test_full_assemble_writes_valid_plan_and_compiles(self):
        plan, meta = A.assemble_plan(_base(), _choices(), BANK)
        self.assertEqual(meta['status'], 'ok')
        self.assertTrue(meta['complete'])
        self.assertEqual(meta['lines_updated'], [1, 2])
        self.assertEqual(plan['design_order'], [2, 1])
        self.assertEqual(plan['lines'][0]['free']['reason'], 'link')
        text, man = PC.compile_plan(plan, BANK)
        self.assertTrue(text.startswith('X:1'))
        self.assertEqual(man['summary']['free_lines'], 2)

    def test_refuses_missing_values_unknown_cards_and_lyrics_edits(self):
        ch = _choices()
        ch['lines'][0] = {'line': 1, 'rhythm': {'card': 'rt:00003'},
                          'contour': {'card': 'ct:ref_037:L01'}}
        with self.assertRaises(A.AssembleError) as ctx:
            A.assemble_plan(_base(), ch, BANK)
        self.assertIn('start_midi', str(ctx.exception))

        ch = _choices()
        ch['lines'][0]['free']['notes'] = _notes(2)
        with self.assertRaises(A.AssembleError):
            A.assemble_plan(_base(), ch, BANK)

        ch = _choices()
        ch['lines'][0]['rhythm'] = {'card': 'rt:99999'}
        ch['lines'][0].pop('free')
        with self.assertRaises(A.AssembleError):
            A.assemble_plan(_base(), ch, BANK)

        ch = _choices()
        ch['lines'][0]['lyrics'] = 'كَلَامٌ آخَرُ'
        with self.assertRaises(A.AssembleError) as ctx:
            A.assemble_plan(_base(), ch, BANK)
        self.assertIn('كلمات', str(ctx.exception))

        ch = _choices()
        ch['lines'] = ch['lines'][:1]
        with self.assertRaises(A.AssembleError) as ctx:
            A.assemble_plan(_base(), ch, BANK)
        self.assertIn('بلا اختيار', str(ctx.exception))

    def test_join_lines_header_is_copied_and_validated(self):
        ch = _choices()
        ch['join_lines'] = True
        plan, _meta = A.assemble_plan(_base(), ch, BANK)
        self.assertIs(plan.get('join_lines'), True)
        bad = _choices()
        bad['join_lines'] = 'yes'
        with self.assertRaises(A.AssembleError):
            A.assemble_plan(_base(), bad, BANK)

    def test_partial_lines_keeps_other_lines_untouched(self):
        ch = {'lines': [_choices()['lines'][0]]}
        plan, meta = A.assemble_plan(_base(), ch, BANK, lines_filter={1})
        self.assertEqual(meta['lines_updated'], [1])
        self.assertFalse(meta['complete'])
        self.assertIsNone(plan['lines'][1].get('free'))
        self.assertEqual(plan['lines'][1]['rhythm'], {'card': None})
        with self.assertRaises(A.AssembleError):
            A.assemble_plan(_base(), ch, BANK, lines_filter={1, 2})

    def test_cli_exit_codes_out_and_schema(self):
        with tempfile.TemporaryDirectory(prefix='assemble_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            base = td / 'plan.json'
            choices = td / 'choices.json'
            out = td / 'plan_002.json'
            base.write_text(json.dumps(_base(), ensure_ascii=False), encoding='utf-8')
            choices.write_text(json.dumps(_choices(), ensure_ascii=False), encoding='utf-8')
            cp = _run_cli('--plan', str(base), '--choices', str(choices),
                          '--out', str(out), '--bank', str(BANK), '--compact')
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            j = json.loads(cp.stdout)
            self.assertEqual(j['status'], 'ok')
            self.assertTrue(out.is_file())
            written = json.loads(out.read_text(encoding='utf-8'))
            self.assertEqual(written['lines'][0]['free']['reason'], 'link')

            bad = td / 'bad.json'
            bad.write_text(json.dumps({'lines': [{'line': 9, 'free': {'reason': 'x', 'notes': []}}]}),
                           encoding='utf-8')
            cp_bad = _run_cli('--plan', str(base), '--choices', str(bad),
                              '--out', str(out), '--compact')
            self.assertEqual(cp_bad.returncode, 1)
            self.assertEqual((json.loads(cp_bad.stdout).get('error') or {}).get('code'),
                             'invalid_input')

            cp_missing = _run_cli('--plan', str(td / 'nope.json'), '--choices', str(choices),
                                  '--out', str(out), '--compact')
            self.assertEqual(cp_missing.returncode, 2)

            cp_schema = _run_cli('--schema', '--compact')
            self.assertEqual(cp_schema.returncode, 0, cp_schema.stderr)
            schema = json.loads(cp_schema.stdout)
            self.assertIn('--choices', schema['cli_flags'])
            self.assertEqual(schema.get('fit_values'), ['strict', 'cycle'])
            self.assertEqual(schema.get('preview_only_fit_modes'), ['trim', 'tile'])

    def test_actionable_errors_for_fit_and_midi_range(self):
        ch = {'lines': [{
            'line': 1,
            'rhythm': {'card': 'rt:00003'},
            'contour': {'card': 'ct:ref_037:L01', 'start_midi': 60, 'fit': 'trim'},
            'entry_rest_16': 0,
        }]}
        with self.assertRaises(A.AssembleError) as ctx:
            A.assemble_plan(_base(), ch, BANK, lines_filter={1})
        msg = str(ctx.exception)
        for piece in ("fit='trim'", 'line 1', 'strict', 'cycle', 'trim/tile'):
            self.assertIn(piece, msg)

        ch = {'lines': [{
            'line': 1,
            'rhythm': {'card': 'rt:00003'},
            'contour': {'card': 'ct:ref_037:L01', 'start_midi': 20},
            'entry_rest_16': 0,
        }]}
        with self.assertRaises(A.AssembleError) as ctx:
            A.assemble_plan(_base(), ch, BANK, lines_filter={1})
        msg = str(ctx.exception)
        for piece in ('خارج المدى', 'start_midi المطلوب 20', 'المدى الصالح لـstart_midi',
                      'ct:ref_037:L01'):
            self.assertIn(piece, msg)


if __name__ == '__main__':
    unittest.main()
