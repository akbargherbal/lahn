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

import check as C  # noqa: E402
import plan_assemble as A  # noqa: E402
import plan_compile as PC  # noqa: E402
import plan_scaffold as S  # noqa: E402
import plan_worksheet as W  # noqa: E402
import retrieve as R  # noqa: E402
import verify_provenance as V  # noqa: E402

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


    def test_attached_answer_paths_gate_verify_and_never_autofill(self):
        base = {
            'title': 'w3 answer', 'meter': '4/4', 'key': 'D', 'scale_map': 'diatonic',
            'bpm': 80,
            'lines': [
                {'line': 1, 'section': 'verse', 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا'},
                {'line': 2, 'section': 'verse', 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا'},
            ],
        }
        choices = {'lines': [
            {'line': 1, 'phrase': {'card': 'ref_001:e01', 'segment': 0, 'start_midi': 57},
             'melisma': {'positions': list(range(9, 21))}},
            {'line': 2, 'phrase': {'card': 'ref_001:e01', 'segment': 1, 'start_midi': 57},
             'melisma': {'positions': list(range(11, 18))}},
        ]}
        tdoc = C.load_thresholds(ROOT / 'thresholds.json')
        # choices omit instrument -> assembled plan has no instrument at all
        plan_plain, _ = A.assemble_plan(base, choices, BANK)
        self.assertNotIn('instrument', plan_plain)
        plan_omit, _ = A.assemble_plan(
            base, {'lines': json.loads(json.dumps(choices['lines'], ensure_ascii=False))}, BANK)
        self.assertEqual(plan_plain, plan_omit)
        text_plain, man_plain = PC.compile_plan(plan_plain, BANK)
        self.assertNotIn('V: Ins', text_plain)
        gate_plain = C.check_score(text_plain, tdoc, gate=True, filename='plain.abc')
        self.assertEqual(gate_plain['status'], 'accepted')
        self.assertEqual(gate_plain['exit_code'], 0)
        vrep_plain = V.verify(text_plain, plan_plain, BANK)
        self.assertTrue(vrep_plain['pass'], vrep_plain['issues'])
        self.assertNotIn('instrument', vrep_plain)
        # explicit attached answer after the panel last line, copied from the
        # worksheet's read-only optional block (worksheet writes no choices/instrument)
        bank_obj = R.Bank(BANK, split='all')
        ws = W.run_worksheet(dict(base, seed=12345), bank_obj)
        self.assertNotIn('instrument', ws)
        self.assertNotIn('choices', ws)
        ws_opt = next(o for p in ws['phrase_cards']['panels'] for o in p['options']
                      if isinstance(o.get('answer'), dict))
        block = ws_opt['answer']['instrument_block']
        self.assertEqual(block, {
            'role': 'answer', 'after_line': 2,
            'card': ws_opt['answer']['id'],
            'start_midi': ws_opt['answer']['natural_start_midi'],
        })
        ch_answer = json.loads(json.dumps(choices, ensure_ascii=False))
        ch_answer['instrument'] = [block]
        plan_ans, meta = A.assemble_plan(base, ch_answer, BANK)
        self.assertTrue(meta['complete'])
        self.assertEqual(len(plan_ans['instrument']), 1)
        text_ans, man_ans = PC.compile_plan(plan_ans, BANK)
        self.assertIn('V: Ins', text_ans)
        self.assertEqual(man_ans['lines'], man_plain['lines'])
        self.assertEqual(man_ans['instrument']['blocks'][0]['role'], 'answer')
        self.assertEqual(man_ans['instrument']['blocks'][0]['placement'], {'after_line': 2})
        gate_ans = C.check_score(text_ans, tdoc, gate=True, filename='answer.abc')
        self.assertEqual(gate_ans['status'], 'accepted')
        self.assertEqual(gate_ans['exit_code'], 0)
        vrep_ans = V.verify(text_ans, plan_ans, BANK)
        self.assertTrue(vrep_ans['pass'], vrep_ans['issues'])
        self.assertEqual(vrep_ans['instrument']['n_blocks'], 1)
        # vocal shares unchanged by adding the answer
        for k in ('n_lines', 'full_bank_lines', 'free_lines', 'phrase_lines',
                  'bank_note_share', 'bank_pitch_share', 'bank_rhythm_share'):
            self.assertEqual(vrep_ans['summary'][k], vrep_plain['summary'][k], k)
        # tampered answer card id in plan or text is reported
        bad_card = ('ip:ref_001:004' if block['card'] != 'ip:ref_001:004'
                    else 'ip:ref_001:005')
        bad_plan = json.loads(json.dumps(plan_ans))
        bad_plan['instrument'][0]['card'] = bad_card
        vbad_plan = V.verify(text_ans, bad_plan, BANK)
        self.assertFalse(vbad_plan['pass'])
        self.assertTrue(any(i.get('code') == 'instrument_block_mismatch'
                            for i in vbad_plan['issues']))
        bad_text = text_ans.replace(f"card {block['card']}", f"card {bad_card}", 1)
        vbad_text = V.verify(bad_text, plan_ans, BANK)
        self.assertFalse(vbad_text['pass'])
        self.assertTrue(any(i.get('code') == 'instrument_block_mismatch'
                            for i in vbad_text['issues']))

    def test_repeat_reuse_and_new_card_paths_pass_with_literal_sections(self):
        l1 = 'يَا أَيُّهَا الْمُغْتَابُنَا'
        l2 = 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا'
        base = {
            'title': 'w4 repeats', 'meter': '4/4', 'key': 'D', 'scale_map': 'diatonic',
            'bpm': 80,
            'lines': [
                {'line': 1, 'section': 'verse', 'role': 'verse', 'lyrics': l1},
                {'line': 2, 'section': 'verse', 'role': 'verse', 'lyrics': l2},
                {'line': 3, 'section': 'tag', 'role': 'tag', 'lyrics': l1},
                {'line': 4, 'section': 'tag', 'role': 'tag', 'lyrics': l2},
            ],
        }

        def _choices(card: str, n0: int, n1: int) -> dict:
            return {'lines': [
                {'line': 1, 'phrase': {'card': card, 'segment': 0, 'start_midi': 57},
                 'melisma': {'positions': list(range(8, n0))}},
                {'line': 2, 'phrase': {'card': card, 'segment': 1, 'start_midi': 57},
                 'melisma': {'positions': list(range(10, n1))}},
                {'line': 3, 'phrase': {'card': card, 'segment': 0, 'start_midi': 57},
                 'melisma': {'positions': list(range(8, n0))}},
                {'line': 4, 'phrase': {'card': card, 'segment': 1, 'start_midi': 57},
                 'melisma': {'positions': list(range(10, n1))}},
            ]}

        tdoc = C.load_thresholds(ROOT / 'thresholds.json')
        paths = {
            'reuse_same_card': _choices('ref_001:e01', 20, 17),
            'new_card': _choices('ref_002:e02', 19, 20),
        }
        for label, choices in paths.items():
            with self.subTest(path=label):
                plan, meta = A.assemble_plan(base, choices, BANK)
                self.assertTrue(meta['complete'])
                self.assertNotIn('instrument', plan)
                self.assertEqual([x['section'] for x in plan['lines']],
                                 ['verse', 'verse', 'tag', 'tag'])
                self.assertEqual([x['role'] for x in plan['lines']],
                                 ['verse', 'verse', 'tag', 'tag'])
                text, man = PC.compile_plan(plan, BANK)
                self.assertEqual([x['section'] for x in man['lines']],
                                 ['verse', 'verse', 'tag', 'tag'])
                self.assertEqual(man['plan'].get('motif_returns'), [])
                gate = C.check_score(text, tdoc, gate=True, filename=f'{label}.abc')
                self.assertEqual(gate['status'], 'accepted')
                self.assertEqual(gate['exit_code'], 0)
                vrep = V.verify(text, plan, BANK)
                self.assertTrue(vrep['pass'], vrep['issues'])
                self.assertFalse(vrep['summary'].get('invented_sections'))

    def test_instrument_header_is_copied_validated_and_actionable(self):
        ch = _choices()
        ch['instrument'] = [
            {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 62},
            {'role': 'outro', 'after_line': 2, 'card': 'ip:ref_001:023', 'start_midi': 62},
        ]
        plan, meta = A.assemble_plan(_base(), ch, BANK)
        self.assertEqual(len(plan['instrument']), 2)
        self.assertTrue(meta['complete'])
        text, man = PC.compile_plan(plan, BANK)
        self.assertIn('V: Ins', text)
        self.assertEqual([b['role'] for b in man['instrument']['blocks']], ['intro', 'outro'])
        self.assertEqual(plan['instrument'][0]['card'], 'ip:ref_001:001')
        # no instrument in choices -> absent from assembled plan
        plan_plain, _ = A.assemble_plan(_base(), _choices(), BANK)
        self.assertNotIn('instrument', plan_plain)
        # partial assembly still validates the instrument blocks it copied
        part_ch = {'lines': [_choices()['lines'][0]],
                   'instrument': ch['instrument'][:1]}
        partial, pmeta = A.assemble_plan(_base(), part_ch, BANK, lines_filter={1})
        self.assertFalse(pmeta['complete'])
        self.assertEqual(len(partial['instrument']), 1)
        # actionable errors name block index, role/placement/card and available lines
        good = {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 62}
        cases = [
            ([{'role': 'banana', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 62}],
             ('instrument[0]', 'role')),
            ([dict(good, card='ip:nope:1')], ('instrument[0]', 'ip:nope:1')),
            ([dict(good, before_line=9)], ('instrument[0]', 'before_line', 'المتاح')),
            ([{'role': 'intro', 'before_line': 1, 'after_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 62}],
             ('instrument[0]', 'before_line أو after_line')),
            ([{'role': 'intro', 'after_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 62},
              {'role': 'interlude', 'before_line': 2, 'card': 'ip:ref_001:014', 'start_midi': 62}],
             ('يتعارض', 'instrument[0]', 'instrument[1]')),
            ([dict(good, card='ip:ref_002:001')], ('meter mismatch', '2/4', '4/4')),
            ([dict(good, start_midi=5)], ('instrument[0]', 'خارج المدى')),
        ]
        for blocks, pieces in cases:
            bad = _choices()
            bad['instrument'] = blocks
            with self.assertRaises(A.AssembleError, msg=str(blocks)) as ctx:
                A.assemble_plan(_base(), bad, BANK)
            msg = str(ctx.exception)
            for piece in pieces:
                self.assertIn(piece, msg, f'{piece!r} missing from {msg!r}')


if __name__ == '__main__':
    unittest.main()
