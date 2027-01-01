#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_plan_scaffold.py — tests for plan scaffold and atomic writes."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import plan_compile as PC  # noqa: E402
import plan_scaffold as S  # noqa: E402

POEM = '''classical arabic, melismatic, symphonic metal, Maqam Ajam, Mood: heroic.
Lyrics:
---
[Intro | single clean guitar]
يَا أَيُّهَا الْمُغْتَابُنَا
جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا...

[Verse 1 | powerful vocals]
يَا أَيُّهَا الْمُغْتَابُنَا

[Chorus | full orchestra — Ajam]
لَيْسَ الْجَمَالُ بِمِئْزَرٍ
فَاعْلَمْ وَإِنْ رُدِّيتَ بُرْدَا...

[Outro | clean guitar]
ذَهَبَ ٱلَّذِينَ أُحِبُّهُمْ
وَبَقِيتُ مِثْلَ السَّيْفِ فَرْدَا...
'''


def _run_cli(*args):
    return subprocess.run([sys.executable, str(HERE / 'plan_scaffold.py'), *args],
                          capture_output=True, text=True, encoding='utf-8', timeout=120)


class PlanScaffoldTest(unittest.TestCase):
    def test_scaffold_parses_sections_order_and_duplicates(self):
        plan = S.scaffold_from_text(POEM, meter='4/4', key='D', bpm='80', title='test')
        self.assertEqual(plan['title'], 'test')
        self.assertEqual((plan['meter'], plan['key'], plan['bpm']), ('4/4', 'D', 80))
        self.assertEqual(plan.get('scale_map'), 'diatonic')
        self.assertEqual(plan['min_midi'], 40)
        self.assertEqual(plan['max_midi'], 96)
        self.assertEqual(len(plan['lines']), 7)
        self.assertEqual([l['line'] for l in plan['lines']], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual([l['section'] for l in plan['lines']],
                         ['intro', 'intro', 'verse', 'chorus', 'chorus', 'outro', 'outro'])
        self.assertEqual([l['role'] for l in plan['lines']],
                         ['opening', 'opening', 'verse', 'hook', 'hook', 'closing', 'closing'])
        self.assertEqual(plan['lines'][0]['lyrics'], plan['lines'][2]['lyrics'])
        self.assertEqual(plan['plan'], {
            'mood': '', 'climax_line': None, 'calm_line': None,
            'motif_card': None, 'motif_return_lines': [], 'join_breaths': [],
        })
        self.assertEqual(plan['post_join_review'], [])
        self.assertEqual(plan['design_order'], [1, 2, 3, 4, 5, 6, 7])
        anchored = S.scaffold_from_text(POEM, meter='4/4', key='D', bpm='80',
                                        climax_line=5, calm_line=2)
        self.assertEqual(anchored['design_order'][:2], [5, 2])
        self.assertEqual(anchored['design_order'][2:], [1, 3, 4, 6, 7])
        self.assertEqual(anchored['plan']['climax_line'], 5)
        self.assertEqual(anchored['plan']['calm_line'], 2)
        self.assertIn('لَيْسَ الْجَمَالُ', plan['lines'][3]['lyrics'])
        for l in plan['lines']:
            self.assertEqual(l['rhythm'], {'card': None})
            self.assertEqual(l['contour'], {'card': None, 'start_midi': None})
            self.assertEqual(l['melisma'], {'positions': []})
            self.assertTrue(abclib.syllabify_tokens(l['lyrics']))
        dumped = json.dumps(plan, ensure_ascii=False)
        self.assertNotIn('classical arabic', dumped)
        self.assertNotIn('[Intro', dumped)
        # Advisory duration prior is attached, with a wide range and no gate.
        dp = plan.get('duration_prior') or {}
        self.assertEqual(dp.get('basis'), 'arabic_letters_with_harakat')
        self.assertGreater(dp.get('char_count') or 0, 0)
        self.assertGreater(dp.get('estimate_seconds') or 0, 0)
        lo, hi = dp['usual_range_seconds']
        self.assertLessEqual(lo, hi)
        self.assertIn('توصية', dp.get('note', ''))

    def test_scaffold_44_line_sample_if_present(self):
        sample = ROOT / 'local_workspace' / 'ajam_f9cb7bf5.txt'
        if not sample.exists():
            self.skipTest('local sample not present')
        plan = S.scaffold_from_text(sample.read_text(encoding='utf-8'),
                                    meter='4/4', key='D', bpm='80')
        self.assertEqual(len(plan['lines']), 44)
        self.assertEqual(plan['lines'][0]['lyrics'], plan['lines'][2]['lyrics'])
        self.assertEqual(plan['lines'][-1]['role'], 'closing')
        self.assertEqual(len({l['section'] for l in plan['lines']}), 4)

    def test_scaffold_placeholders_give_clear_compiler_error(self):
        plan = S.scaffold_from_text(POEM, meter='4/4', key='D', bpm='80')
        with self.assertRaises(PC.PlanError) as ctx:
            PC.compile_plan(plan, ROOT / 'bank')
        self.assertIn('rhythm.card', str(ctx.exception))

    def test_scaffold_bad_inputs(self):
        with self.assertRaises(S.ScaffoldError):
            S.scaffold_from_text('no arabic lines here\n')
        # Missing lyrics stop and direct the agent to the owner; never point to placeholder lyrics.
        with self.assertRaises(S.ScaffoldError) as ctx:
            S.scaffold_from_text('X:1\nT:\nM:2/4\nL:1/16\nK:Cm\nV: Vocal\nc2d2|\n')
        msg = str(ctx.exception)
        for phrase in ('توقّف', 'اسأل المالك', 'كلمات', 'آ / لا', 'المراجع'):
            self.assertIn(phrase, msg)
        # Legitimate Arabic words made of the same letters are not rejected.
        legit = S.scaffold_from_text('آه لا\n', meter='4/4', key='D', bpm='80')
        self.assertEqual(len(legit['lines']), 1)
        self.assertEqual(legit['lines'][0]['lyrics'], 'آه لا')
        with self.assertRaises(S.ScaffoldError):
            S.scaffold_from_text(POEM, meter='nope')
        with self.assertRaises(S.ScaffoldError):
            S.scaffold_from_text(POEM, min_midi='90', max_midi='50')
        with self.assertRaises(S.ScaffoldError):
            S.scaffold_from_text(POEM, bpm='0')

    def test_atomic_write_preserves_target_on_replace_failure(self):
        with tempfile.TemporaryDirectory(prefix='atomic_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            target = td / 'plan.json'
            target.write_text('old\n', encoding='utf-8')
            with mock.patch.object(os, 'replace', side_effect=OSError('boom')):
                with self.assertRaises(OSError):
                    abclib.atomic_write_text(target, 'new\n')
            self.assertEqual(target.read_text(encoding='utf-8'), 'old\n')
            leftovers = [p.name for p in td.iterdir() if p.name != 'plan.json']
            self.assertEqual(leftovers, [])
            abclib.atomic_write_text(target, 'new\n')
            self.assertEqual(target.read_text(encoding='utf-8'), 'new\n')
            self.assertEqual([p.name for p in td.iterdir()], ['plan.json'])

    def test_cli_exit_codes_and_out(self):
        with tempfile.TemporaryDirectory(prefix='scaffold_cli_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            src = td / 'poem.txt'
            src.write_text(POEM, encoding='utf-8')
            out = td / 'plan.json'
            cp = _run_cli('--source', str(src), '--meter', '4/4', '--key', 'D',
                          '--bpm', '80', '--title', 'T', '--min-midi', '45',
                          '--max-midi', '88', '--out', str(out), '--compact')
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            j = json.loads(cp.stdout)
            self.assertEqual(out.read_text(encoding='utf-8').strip(), cp.stdout.strip())
            self.assertEqual(j['min_midi'], 45)
            self.assertEqual(j['max_midi'], 88)
            self.assertEqual(len(j['lines']), 7)
            self.assertEqual(cp.stdout.count('\n'), 1)

            cp_meter = _run_cli('--source', str(src), '--meter', 'bad', '--compact')
            self.assertEqual(cp_meter.returncode, 1)
            self.assertEqual((json.loads(cp_meter.stdout).get('error') or {}).get('code'),
                             'invalid_input')
            notes_only = td / 'notes_only.abc'
            notes_only.write_text('X:1\nM:2/4\nL:1/16\nK:Cm\nV: Vocal\nc2d2|\n', encoding='utf-8')
            missing_out = td / 'should_not_exist.json'
            cp_missing_lyrics = _run_cli('--source', str(notes_only), '--out',
                                         str(missing_out), '--compact')
            self.assertEqual(cp_missing_lyrics.returncode, 1)
            err = (json.loads(cp_missing_lyrics.stdout).get('error') or {})
            self.assertEqual(err.get('code'), 'invalid_input')
            self.assertIn('اسأل المالك', err.get('message', ''))
            self.assertIn('آ / لا', err.get('message', ''))
            self.assertFalse(missing_out.exists())
            cp_missing = _run_cli('--source', str(td / 'missing.txt'), '--compact')
            self.assertEqual(cp_missing.returncode, 2)
            self.assertEqual((json.loads(cp_missing.stdout).get('error') or {}).get('code'),
                             'unavailable')
            cp_schema = _run_cli('--schema', '--compact')
            self.assertEqual(cp_schema.returncode, 0, cp_schema.stderr)
            schema = json.loads(cp_schema.stdout)
            self.assertIn('--schema', schema['cli_flags'])
            self.assertIn('lines', schema['output_top_keys'])


if __name__ == '__main__':
    unittest.main()
