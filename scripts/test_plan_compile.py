#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_plan_compile.py — tests for the mechanical plan compiler.

Run: python3 scripts/test_plan_compile.py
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
import plan_compile as P  # noqa: E402

BANK = ROOT / 'bank'
RT = 'rt:00003'       # 8 notes, template [2]*8
CT = 'ct:ref_037:L01'  # 8 notes, steps length 7
CD = 'cd:00001'       # 3 notes, steps [-2, 0]


def run_cli(*args, stdin=None):
    return subprocess.run([sys.executable, str(HERE / 'plan_compile.py'), *args],
                          input=stdin, capture_output=True, text=True,
                          encoding='utf-8', timeout=120)


def base_plan() -> dict:
    return {
        'title': 'test', 'meter': '4/4', 'key': 'Bb', 'bpm': 96,
        'provenance': ['blueprint bp:ref_037 — adapted', 'motif mt:01007 returns'],
        'lines': [
            {
                'line': 1, 'section': 'verse',
                'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                'rhythm': {'card': RT},
                'contour': {'card': CT, 'start_midi': 60},
                'cadence': {'card': CD, 'override_last_midi': 60},
                'entry_rest_16': 4,
            },
            {
                'line': 2, 'section': 'verse',
                'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
                'rhythm': {'card': RT, 'fit': 'cycle'},
                'contour': {'card': CT, 'start_midi': 62, 'fit': 'cycle'},
                'melisma': {'positions': [3, 8]},
            },
            {
                'line': 3, 'section': 'chorus',
                'lyrics': 'لَيْسَ الْجَمَالُ بِمِئْزَرٍ',
                'free': {
                    'reason': 'link',
                    'notes': [
                        {'midi': 65, 'dur_16': 2}, {'midi': 67, 'dur_16': 2},
                        {'midi': 65, 'dur_16': 4}, {'midi': 63, 'dur_16': 2},
                        {'midi': 62, 'dur_16': 2}, {'midi': 60, 'dur_16': 4},
                        {'midi': 62, 'dur_16': 2}, {'midi': 65, 'dur_16': 2},
                        {'midi': 60, 'dur_16': 4},
                    ],
                },
            },
        ],
    }


class PlanCompileTest(unittest.TestCase):
    def test_compile_real_cards_and_free_line(self):
        text, man = P.compile_plan(base_plan(), BANK)
        parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        self.assertTrue(parsed.get('ok'), parsed.get('errors'))
        self.assertIn('% provenance manual (unverified): blueprint bp:ref_037', text)
        self.assertEqual(man['plan']['provenance'][1], 'motif mt:01007 returns')
        self.assertEqual([r['line'] for r in man['lines']], [1, 2, 3])
        self.assertEqual(man['summary']['n_lines'], 3)
        self.assertEqual(man['summary']['full_bank_lines'], 2)
        self.assertEqual(man['summary']['partial_bank_lines'], 0)
        self.assertEqual(man['summary']['free_lines'], 1)
        self.assertAlmostEqual(man['summary']['full_bank_line_share'], 2 / 3)
        self.assertAlmostEqual(man['summary']['free_line_share'], 1 / 3)
        # Exact nominal duration from compiled work.abc ticks and BPM.
        self.assertEqual(man['summary']['bpm'], 96)
        self.assertGreater(man['summary']['total_ticks_32'], 0)
        expected_s = round((man['summary']['total_ticks_32'] / 8.0) * 60.0 / 96.0, 2)
        self.assertAlmostEqual(man['summary']['nominal_duration_s'], expected_s, places=2)

        l1, l2, l3 = man['lines']
        # line 1: exact card data, cadence applied backward from override 60
        self.assertEqual(l1['source'], 'full_bank')
        self.assertEqual(l1['components'], {'rhythm': 'bank', 'contour': 'bank', 'cadence': 'bank'})
        self.assertEqual(l1['cards'], {'rhythm': RT, 'contour': CT, 'cadence': CD})
        self.assertEqual(l1['transforms']['rhythm_fit_effect']['mode'], 'exact')
        self.assertFalse(l1['transforms']['rhythm_fit_effect']['changed'])
        self.assertEqual(l1['transforms']['contour_fit_effect']['mode'], 'exact')
        self.assertEqual(l1['durs_16'], [2] * 8)
        self.assertEqual(l1['n_notes'], 8)
        base_p = [60]
        for st in [0, 1, -1, -7, 2, 1, 2]:
            base_p.append(base_p[-1] + st)
        base_p[-3:] = [62, 60, 60]
        self.assertEqual(l1['pitches'], base_p)
        self.assertEqual(l1['tokens'], abclib.syllabify_tokens('يَا أَيُّهَا الْمُغْتَابُنَا'))
        self.assertIn('full_bank', l1['provenance'])
        self.assertIn(RT, l1['provenance'])

        # line 2: explicit cycle fit and melisma positions chosen by caller
        self.assertEqual(l2['cards'], {'rhythm': RT, 'contour': CT, 'cadence': None})
        self.assertEqual(l2['components'], {'rhythm': 'bank_adapted', 'contour': 'bank_adapted',
                                            'cadence': 'none'})
        self.assertEqual(l2['source'], 'full_bank')
        self.assertEqual(l2['bank_rhythm_share'], 1.0)
        self.assertEqual(l2['bank_pitch_share'], 1.0)
        self.assertEqual(l2['bank_note_share'], 1.0)
        reff = l2['transforms']['rhythm_fit_effect']
        self.assertEqual(reff['mode'], 'cycle')
        self.assertEqual((reff['source_len'], reff['target_len']), (8, 12))
        self.assertTrue(reff['changed'])
        self.assertEqual((reff['added'], reff['removed']), (4, 0))
        ceff = l2['transforms']['contour_fit_effect']
        self.assertEqual(ceff['mode'], 'cycle')
        self.assertEqual((ceff['source_len'], ceff['target_len']), (7, 11))
        self.assertTrue(ceff['changed'])
        self.assertEqual(l2['durs_16'], [2] * 12)
        self.assertEqual(l2['n_notes'], 12)
        steps = [0, 1, -1, -7, 2, 1, 2, 0, 1, -1, -7]
        p2 = [62]
        for st in steps:
            p2.append(p2[-1] + st)
        self.assertEqual(l2['pitches'], p2)
        self.assertEqual(l2['tokens'][2], '_')
        self.assertEqual(l2['tokens'][7], '_')
        self.assertEqual(len(l2['tokens']), 12)
        self.assertEqual(l2['tokens'].count('_'), 2)

        # line 3: free line, reason recorded, no card claimed
        self.assertEqual(l3['source'], 'free')
        self.assertEqual(l3['cards'], {'rhythm': None, 'contour': None, 'cadence': None})
        self.assertEqual(l3['free_reason'], 'link')
        self.assertIn('free', l3['provenance'])
        self.assertEqual(l3['tokens'], abclib.syllabify_tokens('لَيْسَ الْجَمَالُ بِمِئْزَرٍ'))

    def test_join_lines_opt_in_carries_open_bar(self):
        p = base_plan()
        t_default, m_default = P.compile_plan(p, BANK)
        p_false = json.loads(json.dumps(p))
        p_false['join_lines'] = False
        t_false, m_false = P.compile_plan(p_false, BANK)
        self.assertEqual(t_default, t_false)
        self.assertEqual(m_default, m_false)
        self.assertNotIn('join_lines', m_default['plan'])

        p_join = json.loads(json.dumps(p))
        p_join['join_lines'] = True
        t_join, m_join = P.compile_plan(p_join, BANK)
        self.assertNotEqual(t_default, t_join)
        self.assertTrue(m_join['plan'].get('join_lines'))
        self.assertIn('joined_line_boundaries', m_join['summary'])
        self.assertGreater(m_join['summary']['joined_line_boundaries'], 0)
        self.assertLessEqual(m_join['summary']['trailing_padding_ticks_32'],
                             m_default['summary']['trailing_padding_ticks_32'])
        parsed = abclib.read_abc(t_join, strict=True, require_lyrics=True)
        self.assertTrue(parsed.get('ok'), parsed.get('errors'))
        self.assertTrue(all(b['len'] == 32 for b in parsed['bars']))
        import verify_provenance as VP
        import check as C
        import yue2_export as YX
        rep = VP.verify(t_join, p_join, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        tdoc = C.load_thresholds(ROOT / 'thresholds.json')
        gate = C.check_score(t_join, tdoc, gate=True, filename='work.abc')
        self.assertEqual(gate['status'], 'accepted', gate)
        native, sidecar = YX.export_score(t_join)
        self.assertIn('V: Vocal', native)
        labels = sidecar['native']['sections_by_bar']
        self.assertEqual(len(labels), sidecar['native']['n_bars'])
        self.assertEqual(labels[0], 'verse')
        self.assertIn('chorus', labels)

        p_bad = json.loads(json.dumps(p))
        p_bad['join_lines'] = 'yes'
        with self.assertRaises(P.PlanError):
            P.compile_plan(p_bad, BANK)

    def test_deterministic_and_checker_accepts(self):
        t1, m1 = P.compile_plan(base_plan(), BANK)
        t2, m2 = P.compile_plan(base_plan(), BANK)
        self.assertEqual(t1, t2)
        self.assertEqual(json.dumps(m1, sort_keys=True), json.dumps(m2, sort_keys=True))
        with tempfile.TemporaryDirectory(prefix='plan_compile_', dir='/tmp/opencode') as tmp:
            work = Path(tmp) / 'work.abc'
            work.write_text(t1, encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(work),
                 '--compact', '--maqam', 'Ajam'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            rep = json.loads(cp.stdout)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertEqual(rep['status'], 'accepted')
            self.assertEqual(rep['n_structural_errors'], 0)
            self.assertIn('duration_s', rep['metrics'])
            self.assertGreater(rep['metrics']['duration_s'], 0)
            self.assertEqual(rep['metrics']['pitch_span_semitones'],
                             rep['metrics']['midi_max'] - rep['metrics']['midi_min'])
            self.assertEqual(m1['summary']['rest_share_estimate'], rep['metrics']['rest_share'])
            self.assertNotIn('comparison', rep)
            cp2 = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(work),
                 '--compact', '--compare'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            rep2 = json.loads(cp2.stdout)
            self.assertEqual(cp2.returncode, 0, cp2.stderr)
            comp = rep2['comparison']
            self.assertTrue(comp['advisory_only'])
            self.assertEqual(len(comp['section_blocks']), 2)  # verse, chorus
            self.assertEqual(comp['section_blocks'][0]['section'], 'verse')
            self.assertIn('adjacent_openings', comp)
            self.assertEqual(comp['adjacent_openings']['definition'],
                             comp['definition_notes']['adjacent_openings'])
            self.assertIn('peak_vs_rest', comp)
            self.assertEqual(comp['duration']['nominal_duration_s'],
                             rep2['metrics']['duration_s'])
            self.assertEqual(comp['vocal_range']['span_semitones'],
                             rep2['metrics']['pitch_span_semitones'])
            self.assertIn('prosody', comp)
            self.assertNotIn('comparison_warning', rep2)

    def test_native_compare_locations_use_lyric_line_numbers(self):
        plan = base_plan()
        # long syllable on a short first note so prosody reports at line 1
        plan['lines'][0]['rhythm']['durs_16'] = [1, 2, 2, 2, 2, 2, 2, 2]
        text, _ = P.compile_plan(plan, BANK)
        with tempfile.TemporaryDirectory(prefix='compare_lines_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            work.write_text(text, encoding='utf-8')
            score = td / 'score.abc'
            side = td / 'score.sidecar.json'
            cp_exp = subprocess.run(
                [sys.executable, str(HERE / 'yue2_export.py'), str(work),
                 '-o', str(score), '--sidecar', str(side)],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp_exp.returncode, 0, cp_exp.stderr)
            cp = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(score),
                 '--sidecar', str(side), '--compare', '--compact'],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            comp = json.loads(cp.stdout)['comparison']
            n_lines = 3
            pros = comp['prosody']['positions']
            self.assertTrue(pros)
            for pos in pros:
                self.assertGreaterEqual(pos['line'], 1)
                self.assertLessEqual(pos['line'], n_lines)
                self.assertIn('source_line', pos)
            for pair in comp['adjacent_openings']['pairs']:
                self.assertTrue(1 <= pair['line_a'] <= n_lines)
                self.assertTrue(1 <= pair['line_b'] <= n_lines)
                self.assertIn('source_line_a', pair)
            for win in comp['motif_repeats']['repeated_windows']:
                for loc in win['locations']:
                    self.assertTrue(1 <= loc['line'] <= n_lines)
                    self.assertIn('source_line', loc)

    def test_register_transposition_and_target_mean(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        plan['lines'][0]['contour'] = {'card': CT, 'start_midi': 55,
                                      'transpose_semitones': 2,
                                      'target_mean_midi': 68}
        _, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['transforms']['transpose_semitones'], 2)
        self.assertIn('transpose +2', row['provenance'])
        self.assertIn('target_mean 68', row['provenance'])
        self.assertTrue(all(40 <= p <= 96 for p in row['pitches']))

    def test_errors_reject_bad_plans(self):
        cases = []
        p = base_plan()
        p['lines'][0]['rhythm']['card'] = 'rt:does_not_exist'
        cases.append(('unknown_card', p))
        p = base_plan()
        p['lines'][0]['rhythm']['card'] = CT
        cases.append(('wrong_card_type', p))
        p = base_plan()
        del p['lines'][0]['rhythm']
        del p['lines'][0]['contour']
        del p['lines'][0]['cadence']
        cases.append(('missing_source', p))
        p = base_plan()
        p['lines'][0]['melisma'] = {'positions': [1]}
        cases.append(('strict_length_mismatch', p))
        p = base_plan()
        p['lines'][0]['melisma'] = {'positions': [99]}
        cases.append(('bad_melisma_position', p))
        p = base_plan()
        p['lines'][0]['contour']['start_midi'] = 127
        cases.append(('out_of_range', p))
        p = base_plan()
        del p['lines'][2]['free']['reason']
        cases.append(('free_reason_missing', p))
        p = base_plan()
        p['lines'][0]['free'] = {'reason': 'x', 'notes': [{'midi': 60, 'dur_16': 2}]}
        cases.append(('mixed_free_and_bank', p))
        for name, plan in cases:
            with self.subTest(name=name):
                with self.assertRaises(P.PlanError):
                    P.compile_plan(plan, BANK)

    def test_explicit_unrelated_replacement_is_not_full_bank(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        line = plan['lines'][0]
        line['rhythm']['durs_16'] = [1] * 8
        line['contour']['steps'] = [0] * 7
        line['cadence'] = {'card': CD, 'override_last_midi': 60}
        _, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['source'], 'partial_bank')
        self.assertEqual(row['components'], {'rhythm': 'explicit', 'contour': 'explicit',
                                             'cadence': 'bank'})
        self.assertEqual(row['bank_rhythm_share'], 0.0)
        self.assertEqual(row['bank_pitch_share'], round(3 / 8, 4))
        self.assertEqual(row['bank_note_share'], 0.0)
        self.assertIsNone(row['cards']['rhythm'])
        self.assertIsNone(row['cards']['contour'])
        self.assertEqual(row['transforms']['rhythm_replaced_card'], RT)
        self.assertEqual(row['transforms']['contour_replaced_card'], CT)
        reff = row['transforms']['rhythm_fit_effect']
        ceff = row['transforms']['contour_fit_effect']
        self.assertEqual(reff['mode'], 'manual')
        self.assertTrue(reff['changed'])
        self.assertEqual((reff['source_len'], reff['target_len']), (8, 8))
        self.assertEqual(reff['changed_count'], 8)
        self.assertEqual(reff['changed_share'], 1.0)
        self.assertEqual(reff['l1_change_share'], 0.5)
        self.assertFalse(reff['light_adaptation'])
        self.assertEqual(ceff['mode'], 'manual')
        self.assertTrue(ceff['changed'])
        self.assertIn('replaced card', row['provenance'])
        self.assertIn('partial_bank', row['provenance'])
        self.assertNotIn('full_bank', row['provenance'])

    def test_bank_shares_separate_rhythm_pitch_and_both(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        line = plan['lines'][0]
        line['contour'] = {'steps': [0] * 7, 'start_midi': 60}
        _, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['components'], {'rhythm': 'bank', 'contour': 'explicit',
                                             'cadence': 'bank'})
        self.assertEqual(row['bank_rhythm_share'], 1.0)
        self.assertEqual(row['bank_pitch_share'], round(3 / 8, 4))
        self.assertEqual(row['bank_note_share'], round(3 / 8, 4))
        self.assertLess(man['summary']['bank_note_share'], 1.0)

    def test_light_adaptation_stays_bank_adapted(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        line = plan['lines'][0]
        line['rhythm']['durs_16'] = [4] + [2] * 7
        _, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['components']['rhythm'], 'bank_adapted')
        self.assertEqual(row['source'], 'full_bank')
        reff = row['transforms']['rhythm_fit_effect']
        self.assertEqual(reff['changed_count'], 1)
        self.assertEqual(reff['changed_share'], 0.125)
        self.assertEqual(reff['l1_change_share'], 0.125)
        self.assertEqual(reff['similarity'], 0.875)
        self.assertTrue(reff['light_adaptation'])

    def test_partial_bank_and_explicit_only_lines(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        line = plan['lines'][0]
        # bank rhythm + bank cadence + explicit contour (no contour card)
        line['contour'] = {'steps': [0] * 7, 'start_midi': 60}
        _, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['source'], 'partial_bank')
        self.assertEqual(row['components'], {'rhythm': 'bank', 'contour': 'explicit',
                                             'cadence': 'bank'})
        self.assertIn('partial_bank', row['provenance'])
        self.assertEqual(man['summary']['partial_bank_lines'], 1)
        self.assertEqual(man['summary']['full_bank_lines'], 0)

        plan2 = base_plan()
        plan2['lines'] = [plan2['lines'][0]]
        line2 = plan2['lines'][0]
        line2['rhythm'] = {'template': [2] * 8}
        line2['contour'] = {'steps': [0] * 7, 'start_midi': 60}
        line2.pop('cadence', None)
        _, man2 = P.compile_plan(plan2, BANK)
        row2 = man2['lines'][0]
        self.assertEqual(row2['source'], 'free')
        self.assertEqual(row2['components'], {'rhythm': 'explicit', 'contour': 'explicit',
                                              'cadence': 'none'})
        self.assertEqual(man2['summary']['free_lines'], 1)

    def test_motif_returns_generated_from_compiled_facts(self):
        plan = base_plan()
        plan['provenance'] = []
        plan['motif_returns'] = [{'lines': [1, 2]}]
        text, man = P.compile_plan(plan, BANK)
        gen = man['plan']['provenance_generated']
        self.assertEqual(len(gen), 1)
        self.assertIn('motif returns [1, 2]', gen[0])
        self.assertIn('line 1 start=60 end=60', gen[0])
        self.assertIn(f'cadence={CD}', gen[0])
        self.assertIn(f'rhythm={RT}', gen[0])
        self.assertIn(f'% provenance: {gen[0]}', text)
        self.assertEqual(len(man['plan']['motif_returns'][0]['facts']), 2)
        self.assertFalse(man['plan']['provenance_manual_unverified'])

        plan2 = base_plan()
        plan2['provenance'] = []
        plan2['motif_returns'] = [{'lines': [1, 2]}]
        plan2['lines'][1]['contour']['start_midi'] = 67
        _, man2 = P.compile_plan(plan2, BANK)
        self.assertNotEqual(gen[0], man2['plan']['provenance_generated'][0])
        self.assertIn('line 2 start=67', man2['plan']['provenance_generated'][0])

        bad = base_plan()
        bad['motif_returns'] = [{'lines': [1, 99]}]
        with self.assertRaises(P.PlanError):
            P.compile_plan(bad, BANK)
        bad2 = base_plan()
        bad2['motif_returns'] = [{'lines': [1, 1]}]
        with self.assertRaises(P.PlanError):
            P.compile_plan(bad2, BANK)

    def test_explicit_list_wrong_length_rejected(self):
        plan = base_plan()
        plan['lines'] = [plan['lines'][0]]
        plan['lines'][0]['rhythm']['durs_16'] = [1] * 7
        with self.assertRaises(P.PlanError):
            P.compile_plan(plan, BANK)
        plan2 = base_plan()
        plan2['lines'] = [plan2['lines'][0]]
        plan2['lines'][0]['contour']['steps'] = [0] * 6
        with self.assertRaises(P.PlanError):
            P.compile_plan(plan2, BANK)

    def test_compile_C_card_records_tier_and_source(self):
        with tempfile.TemporaryDirectory(dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            bank_dir = td / 'bank'
            bank_dir.mkdir()
            cards = {}
            with (BANK / 'cards.jsonl').open(encoding='utf-8') as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    if any(f'"{cid}"' in line for cid in (RT, CT, CD)):
                        c = json.loads(line)
                        cards[c['id']] = c
            with (bank_dir / 'cards.jsonl').open('w', encoding='utf-8') as fh:
                for cid in (CT, CD):
                    fh.write(json.dumps(cards[cid], ensure_ascii=False) + '\n')
            c_rt = dict(cards[RT])
            c_rt['id'] = 'yt_rt:test'
            c_rt['tier'] = 'C'
            c_rt['ref'] = 'yt_v1'
            c_rt['lyric_group_id'] = 'yt_v1'
            c_rt['source_track_id'] = 'YT500/t/v1'
            with (bank_dir / 'cards_c.jsonl').open('w', encoding='utf-8') as fh:
                fh.write(json.dumps(c_rt, ensure_ascii=False) + '\n')
            plan = base_plan()
            plan['provenance'] = []
            plan['lines'] = [plan['lines'][0]]
            plan['lines'][0]['rhythm'] = {'card': 'yt_rt:test'}
            text, man = P.compile_plan(plan, bank_dir)
            row = man['lines'][0]
            self.assertEqual(row['card_meta']['rhythm']['tier'], 'C')
            self.assertEqual(row['card_meta']['rhythm']['ref'], 'yt_v1')
            self.assertEqual(row['card_meta']['rhythm']['source_track_id'], 'YT500/t/v1')
            self.assertIn('[tier C; yt_v1]', row['provenance'])
            self.assertIn('[tier C; yt_v1]', text)
            self.assertEqual(row['source'], 'full_bank')

    def test_entry_rest_carried_from_cards_and_override(self):
        RT_REST = 'rt:00360'          # 8 notes, first_rest_mode_16 = 2
        CT_GAP = 'ct:ref_039:L37'     # 8 notes, gap_before_16 = 13
        plan = base_plan()
        line = plan['lines'][0]
        line['rhythm'] = {'card': RT_REST}
        line['contour'] = {'card': CT_GAP, 'start_midi': 60}
        line.pop('entry_rest_16', None)
        text, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['transforms']['entry_rest_16'], 2)
        self.assertEqual(row['transforms']['entry_rest'],
                         {'value': 2, 'source': 'rhythm_card', 'override': False,
                          'card': RT_REST})
        music = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith(('%', 'w:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:', '#'))][0]
        self.assertTrue(music.startswith('z4'), music[:12])

        # rhythm first rest 0 -> carry contour gap
        plan['lines'][0]['rhythm'] = {'card': RT}
        _text, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['transforms']['entry_rest_16'], 13)
        self.assertEqual(row['transforms']['entry_rest'],
                         {'value': 13, 'source': 'contour_card', 'override': False,
                          'card': CT_GAP})
        music = [ln for ln in _text.splitlines() if ln.strip() and not ln.startswith(('%', 'w:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:', '#'))][0]
        self.assertTrue(music.startswith('z'), music[:12])

        # explicit value wins and is marked as override
        plan['lines'][0]['entry_rest_16'] = 4
        _text, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['transforms']['entry_rest_16'], 4)
        self.assertEqual(row['transforms']['entry_rest'],
                         {'value': 4, 'source': 'explicit', 'override': True,
                          'card': None})

        # explicit zero also wins over card carry
        plan['lines'][0]['entry_rest_16'] = 0
        _text, man = P.compile_plan(plan, BANK)
        row = man['lines'][0]
        self.assertEqual(row['transforms']['entry_rest_16'], 0)
        self.assertTrue(row['transforms']['entry_rest']['override'])
        music = [ln for ln in _text.splitlines() if ln.strip() and not ln.startswith(('%', 'w:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:', '#'))][0]
        self.assertFalse(music.startswith('z'), music[:12])

    def test_verify_provenance_reports_entry_rest(self):
        import verify_provenance as VP  # noqa: WPS433
        plan = base_plan()
        text, _man = P.compile_plan(plan, BANK)
        rep = VP.verify(text, plan, BANK)
        row = rep['lines'][0]
        self.assertEqual(row['entry_rest']['value'], 4)
        self.assertTrue(row['entry_rest']['override'])

    def test_plan_block_and_post_join_review_recorded_without_music_change(self):
        base_text, _ = P.compile_plan(base_plan(), BANK)
        plan = base_plan()
        plan['plan'] = {
            'mood': 'حنين هادئ ثم ذروة',
            'climax_line': 3, 'calm_line': 1,
            'motif_card': 'mt:01007', 'motif_return_lines': [1, 3],
        }
        plan['post_join_review'] = [
            {'line': 2, 'adjustment': 'entry_rest_16 0→4', 'reason': 'نَفَس عند انتقال القسم'},
        ]
        text, man = P.compile_plan(plan, BANK)
        self.assertEqual([ln for ln in text.splitlines() if not ln.startswith('%')],
                         [ln for ln in base_text.splitlines() if not ln.startswith('%')])
        self.assertNotIn('post-join review', base_text)
        self.assertIn('post-join review: line 2 entry_rest_16 0→4 — نَفَس عند انتقال القسم', text)
        self.assertEqual(man['plan']['design']['climax_line'], 3)
        self.assertEqual(man['plan']['post_join_review'][0]['line'], 2)
        bad = base_plan()
        bad['post_join_review'] = [{'line': 99, 'adjustment': 'x'}]
        with self.assertRaises(P.PlanError):
            P.compile_plan(bad, BANK)
        bad2 = base_plan()
        bad2['post_join_review'] = [{'line': 1, 'reason': 'بلا تعديل'}]
        with self.assertRaises(P.PlanError):
            P.compile_plan(bad2, BANK)

    def test_join_breaths_add_full_bar_silence_in_both_voices(self):
        import verify_provenance as VP  # noqa: WPS433
        import yue2_export as YX  # noqa: WPS433
        base_text, base_man = P.compile_plan(base_plan(), BANK)
        self.assertNotIn('join_breaths', base_man)
        self.assertNotIn('V: Vocal', base_text)
        plan = base_plan()
        plan['plan'] = {'join_breaths': [{'after_line': 1, 'rest_16': 16}]}
        text, man = P.compile_plan(plan, BANK)
        self.assertIn('V: Vocal', text)
        self.assertIn('V: Ins', text)
        self.assertIn('% breath: after line 1 1 full silent bar(s), rest_16=16', text)
        self.assertEqual(man['join_breaths'], [{
            'after_line': 1, 'rest_16': 16, 'n_bars': 1,
            'bar_units_16': 16, 'bar_ticks_32': 32,
            'full_bar_silence': True, 'voices': ['Vocal', 'Ins'],
        }])
        self.assertEqual(man['summary']['join_breaths'], 1)
        self.assertEqual(man['summary']['join_breath_bars'], 1)
        base_vocal = abclib.read_abc(base_text, strict=True, require_lyrics=True)
        vocal = abclib.read_abc(text, voice='Vocal', strict=True, require_lyrics=True)
        ins = abclib.read_abc(text, voice='Ins', strict=True, require_lyrics=False)
        self.assertTrue(vocal['ok'], vocal['errors'])
        self.assertTrue(ins['ok'], ins['errors'])
        self.assertEqual(len(vocal['bars']), len(base_vocal['bars']) + 1)
        self.assertEqual(len(ins['bars']), len(vocal['bars']))
        self.assertEqual(vocal['total_ticks'], ins['total_ticks'])
        self.assertEqual(vocal['n_notes'], base_vocal['n_notes'])
        self.assertEqual(man['lines'][0]['tokens'], base_man['lines'][0]['tokens'])
        rep = VP.verify(text, plan, BANK)
        self.assertTrue(rep['pass'], rep.get('issues'))
        self.assertEqual(rep['join_breaths'][0]['rest_16'], 16)
        with tempfile.TemporaryDirectory(prefix='join_breath_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            work.write_text(text, encoding='utf-8')
            out = td / 'score.abc'
            cp = subprocess.run(
                [sys.executable, str(HERE / 'yue2_export.py'), str(work),
                 '-o', str(out)],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            exported = out.read_text(encoding='utf-8')
            self.assertIn('V: Vocal', exported)
            self.assertIn('V: Ins', exported)
        # more bars are allowed (multiple of one full bar)
        plan2 = base_plan()
        plan2['plan'] = {'join_breaths': [{'after_line': 2, 'rest_16': 32}]}
        text2, man2 = P.compile_plan(plan2, BANK)
        self.assertEqual(man2['join_breaths'][0]['n_bars'], 2)
        self.assertTrue(VP.verify(text2, plan2, BANK)['pass'])

    def test_join_breaths_validation_rejects_bad_requests(self):
        base = base_plan()
        cases = [
            ([{'after_line': 1, 'rest_16': 4}], ('rest_16=4', 'مازورة كاملة', '16')),
            ([{'after_line': 3, 'rest_16': 16}], ('after_line=3', 'السطر الأخير')),
            ([{'after_line': 99, 'rest_16': 16}], ('after_line=99', 'غير موجود')),
            ([{'after_line': 1, 'rest_16': 0}], ('rest_16',)),
            ([{'after_line': 1}], ('rest_16', 'مطلوب')),
            ([{'rest_16': 16}], ('after_line', 'مطلوب')),
            ([{'after_line': 1, 'rest_16': 16}, {'after_line': 1, 'rest_16': 16}],
             ('تكرار', 'after_line=1')),
            ('bad', ('قائمة',)),
        ]
        for breaths, pieces in cases:
            p = base_plan()
            p['plan'] = {'join_breaths': breaths}
            with self.assertRaises(P.PlanError, msg=str(breaths)) as ctx:
                P.compile_plan(p, BANK)
            for piece in pieces:
                self.assertIn(piece, str(ctx.exception))
        p = base_plan()
        p['join_lines'] = True
        p['plan'] = {'join_breaths': [{'after_line': 1, 'rest_16': 16}]}
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(p, BANK)
        self.assertIn('join_lines', str(ctx.exception))
        # empty or absent list stays byte-identical to no-breath compile
        base_text, base_man = P.compile_plan(base_plan(), BANK)
        p_empty = base_plan()
        p_empty['plan'] = {'join_breaths': []}
        text_empty, man_empty = P.compile_plan(p_empty, BANK)
        self.assertEqual(text_empty, base_text)
        self.assertEqual(man_empty, base_man)
        # bar-aligned units differ by meter: 12 units in 3/4, 8 in 2/4
        self.assertEqual(
            P._parse_join_breaths([{'after_line': 1, 'rest_16': 12}],
                                  [1, 2, 3], '3/4')[0]['n_bars'], 1)
        self.assertEqual(
            P._parse_join_breaths([{'after_line': 1, 'rest_16': 8}],
                                  [1, 2, 3], '2/4')[0]['n_bars'], 1)

    def test_bpm_table_rest_estimate_and_bulk_cycle_warning(self):
        _default_text, default_man = P.compile_plan(base_plan(), BANK)
        self.assertEqual(default_man['warnings'], [])
        text, man = P.compile_plan(base_plan(), BANK, include_review=True)
        self.assertIn('rest_share_estimate', man['summary'])
        self.assertIsInstance(man['summary']['rest_share_estimate'], float)
        self.assertEqual(man['summary']['fit_cycle_counts']['rhythm'], 1)
        self.assertEqual(man['summary']['fit_cycle_counts']['contour'], 1)
        self.assertEqual(man['summary']['fit_cycle_counts']['any'], 1)
        self.assertFalse(any(w.get('code') == 'bulk_cycle_fit' for w in man['warnings']))
        self.assertTrue(any(w.get('code') == 'trailing_padding_high' for w in man['warnings']))

        bulk = base_plan()
        line = bulk['lines'][1]
        l1 = json.loads(json.dumps(line))
        l2 = json.loads(json.dumps(line))
        l1['line'], l2['line'] = 1, 2
        bulk['lines'] = [l1, l2]
        _bulk_text, bulk_man = P.compile_plan(bulk, BANK, include_review=True)
        self.assertEqual(bulk_man['summary']['fit_cycle_counts']['rhythm'], 2)
        self.assertTrue(any(w.get('code') == 'bulk_cycle_fit' for w in bulk_man['warnings']))

        with tempfile.TemporaryDirectory(prefix='plan_bpm_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            man_path = td / 'manifest.json'
            plan_path.write_text(json.dumps(base_plan(), ensure_ascii=False), encoding='utf-8')
            cp = run_cli('--plan', str(plan_path), '--out', str(work_path),
                         '--manifest', str(man_path), '--bpm-table', '96,48',
                         '--bank', str(BANK))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            table_man = json.loads(man_path.read_text(encoding='utf-8'))
            table = table_man['summary']['duration_by_bpm']
            self.assertAlmostEqual(table['96'], table_man['summary']['nominal_duration_s'], places=2)
            self.assertAlmostEqual(table['48'], round(table['96'] * 2, 2), places=2)
            bad = run_cli('--plan', str(plan_path), '--out', str(work_path),
                          '--bpm-table', '0', '--bank', str(BANK))
            self.assertEqual(bad.returncode, 1)

    def test_trailing_padding_metric_and_warning(self):
        text, man = P.compile_plan(base_plan(), BANK, include_review=True)
        self.assertEqual(man['summary']['trailing_padding_ticks_32'], 56)
        self.assertAlmostEqual(man['summary']['trailing_padding_share'], round(56 / 192, 4))
        w = next(w for w in man['warnings'] if w.get('code') == 'trailing_padding_high')
        self.assertEqual(w['severity'], 'advisory')
        self.assertEqual(w['threshold'], 0.15)
        parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        lm = abclib.liveliness_metrics(parsed)
        self.assertEqual(lm['trailing_padding_ticks_32'], 56)
        self.assertAlmostEqual(lm['trailing_padding_share'], round(56 / 192, 4))

        # No-padding plan: one free line that fills exactly one 4/4 bar (16 units).
        clean = base_plan()
        line = json.loads(json.dumps(clean['lines'][2]))
        line['free']['notes'] = [
            {'midi': m, 'dur_16': d}
            for m, d in zip([65, 67, 65, 63, 62, 60, 62, 65, 60], [2, 2, 2, 2, 2, 2, 2, 1, 1])
        ]
        clean['lines'] = [line]
        _t, clean_man = P.compile_plan(clean, BANK, include_review=True)
        self.assertEqual(clean_man['summary']['trailing_padding_ticks_32'], 0)
        self.assertEqual(clean_man['summary']['trailing_padding_share'], 0.0)
        self.assertFalse(any(w.get('code') == 'trailing_padding_high'
                             for w in clean_man['warnings']))

        with tempfile.TemporaryDirectory(prefix='plan_pad_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            work = td / 'work.abc'
            work.write_text(text, encoding='utf-8')
            cp = subprocess.run(
                [sys.executable, str(HERE / 'check.py'), str(work), '--compact',
                 '--thresholds', str(ROOT / 'thresholds.json')],
                capture_output=True, text=True, encoding='utf-8', timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr)
            rep = json.loads(cp.stdout)
            self.assertAlmostEqual(rep['metrics']['trailing_padding_share'], round(56 / 192, 4))
            self.assertTrue(any(w.get('code') == 'trailing_padding_high'
                                for w in rep['warnings']))

    def test_duration_far_from_prior_advisory(self):
        plan = base_plan()
        nominal = P.compile_plan(plan, BANK)[1]['summary']['nominal_duration_s']
        plan['duration_prior'] = {
            'estimate_seconds': nominal,
            'broad_range_seconds': [max(0.1, nominal - 2), nominal + 2],
        }
        _text, man = P.compile_plan(plan, BANK, include_review=True)
        self.assertFalse(any(w.get('code') == 'duration_far_from_prior'
                             for w in man['warnings']))

        far = base_plan()
        far['duration_prior'] = {
            'estimate_seconds': 150.0,
            'broad_range_seconds': [100.0, 200.0],
        }
        text, man_far = P.compile_plan(far, BANK, include_review=True)
        self.assertTrue(text.startswith('X:1'))
        w = next(w for w in man_far['warnings']
                 if w.get('code') == 'duration_far_from_prior')
        self.assertEqual(w['severity'], 'advisory')
        self.assertEqual(w['threshold'], [100.0, 200.0])
        d = w['detail']
        beats = man_far['summary']['total_ticks_32'] / 8.0
        self.assertAlmostEqual(d['needed_beats_quarters'][0], round(100 * 96 / 60.0, 2))
        self.assertAlmostEqual(d['suggested_bpm_range'][0], round(beats * 60.0 / 200.0, 1))
        # Malformed/absent prior never fails the plan.
        for bad in (None, 'x', {'broad_range_seconds': [1]},
                    {'broad_range_seconds': ['a', 2]}, {'broad_range_seconds': [5, 1]}):
            p2 = base_plan()
            p2['duration_prior'] = bad
            _t, m2 = P.compile_plan(p2, BANK, include_review=True)
            self.assertFalse(any(x.get('code') == 'duration_far_from_prior'
                                 for x in m2['warnings']))
        with tempfile.TemporaryDirectory(prefix='plan_dur_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            plan_path.write_text(json.dumps(far, ensure_ascii=False), encoding='utf-8')
            cp = run_cli('--plan', str(plan_path), '--out', str(td / 'w.abc'),
                         '--manifest', str(td / 'm.json'), '--bank', str(BANK))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            mj = json.loads((td / 'm.json').read_text(encoding='utf-8'))
            self.assertEqual(mj['warnings'], [])
            cp_rev = run_cli('--plan', str(plan_path), '--out', str(td / 'w.abc'),
                             '--manifest', str(td / 'm_review.json'), '--bank', str(BANK),
                             '--review')
            self.assertEqual(cp_rev.returncode, 0, cp_rev.stderr)
            mjr = json.loads((td / 'm_review.json').read_text(encoding='utf-8'))
            self.assertTrue(any(x.get('code') == 'duration_far_from_prior'
                                for x in mjr['warnings']))

    def test_cli_exit_codes_and_manifest(self):
        with tempfile.TemporaryDirectory(prefix='plan_cli_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            man_path = td / 'manifest.json'
            plan_path.write_text(json.dumps(base_plan(), ensure_ascii=False), encoding='utf-8')
            cp = run_cli('--plan', str(plan_path), '--out', str(work_path),
                         '--manifest', str(man_path), '--bank', str(BANK))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertTrue(work_path.exists())
            man = json.loads(man_path.read_text(encoding='utf-8'))
            self.assertEqual(man['format'], 'lahn-plan-manifest-v2')
            self.assertEqual(man['summary']['free_lines'], 1)

            bad = base_plan()
            bad['lines'][0]['rhythm']['card'] = 'rt:does_not_exist'
            bad_path = td / 'bad.json'
            bad_path.write_text(json.dumps(bad, ensure_ascii=False), encoding='utf-8')
            cp_bad = run_cli('--plan', str(bad_path), '--out', str(td / 'no.abc'),
                             '--bank', str(BANK))
            self.assertEqual(cp_bad.returncode, 1)
            self.assertIn('غير موجودة', cp_bad.stderr)
            self.assertFalse((td / 'no.abc').exists())

            cp_missing = run_cli('--plan', str(td / 'missing.json'), '--bank', str(BANK))
            self.assertEqual(cp_missing.returncode, 2)
            cp_bank = run_cli('--plan', str(plan_path), '--out', str(td / 'no2.abc'),
                              '--bank', str(td / 'no_bank'))
            self.assertEqual(cp_bank.returncode, 2)
            cp_schema = run_cli('--schema')
            self.assertEqual(cp_schema.returncode, 0, cp_schema.stderr)
            schema = json.loads(cp_schema.stdout)
            self.assertIn('--bpm-table', schema['cli_flags'])
            self.assertIn('--compact', schema['cli_flags'])
            self.assertIn('rest_share_estimate', schema['manifest_summary_keys'])
            self.assertIn('summary_keys', schema)

    def test_cli_summary_compact_and_pure_stdout(self):
        with tempfile.TemporaryDirectory(prefix='plan_summary_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            plan_path = td / 'plan.json'
            work_path = td / 'work.abc'
            man_path = td / 'manifest.json'
            work2 = td / 'work2.abc'
            man2 = td / 'manifest2.json'
            plan_path.write_text(json.dumps(base_plan(), ensure_ascii=False), encoding='utf-8')
            cp = run_cli('--plan', str(plan_path), '--out', str(work_path),
                         '--manifest', str(man_path), '--compact', '--bank', str(BANK))
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertLessEqual(len(cp.stdout), 2048)
            summ = json.loads(cp.stdout)
            self.assertEqual(summ['status'], 'ok')
            self.assertEqual(summ['warnings'], [])
            self.assertEqual(summ['out'], str(work_path))
            self.assertEqual(summ['manifest'], str(man_path))
            for key in ('n_lines', 'full_bank_lines', 'partial_bank_lines', 'free_lines',
                        'phrase_lines', 'phrase_line_share', 'bpm', 'nominal_duration_s',
                        'total_ticks_32', 'rest_share_estimate', 'trailing_padding_share'):
                self.assertIn(key, summ)
            cp_plain = run_cli('--plan', str(plan_path), '--out', str(work2),
                               '--manifest', str(man2), '--bank', str(BANK))
            self.assertEqual(cp_plain.returncode, 0, cp_plain.stderr)
            self.assertEqual(work_path.read_bytes(), work2.read_bytes())
            self.assertEqual(man_path.read_bytes(), man2.read_bytes())
            self.assertGreater(len(cp_plain.stdout), len(cp.stdout))
            # Without --out stdout is pure work.abc; --compact is accepted.
            cp_pure = run_cli('--plan', str(plan_path), '--compact', '--bank', str(BANK))
            self.assertEqual(cp_pure.returncode, 0, cp_pure.stderr)
            self.assertTrue(cp_pure.stdout.startswith('X:1'))
            self.assertEqual(cp_pure.stdout, work_path.read_text(encoding='utf-8'))
            # --review exposes advisory warning codes in the summary, default empty.
            cp_rev = run_cli('--plan', str(plan_path), '--out', str(work_path),
                             '--manifest', str(man_path), '--review',
                             '--compact', '--bank', str(BANK))
            self.assertEqual(cp_rev.returncode, 0, cp_rev.stderr)
            rev_summ = json.loads(cp_rev.stdout)
            self.assertTrue(rev_summ['warnings'])
            self.assertEqual(work_path.read_bytes(), work2.read_bytes())

    def test_scale_map_diatonic_and_opt_out(self):
        # ref_037 is in Dm; mapping its contour onto D major must stay in D major.
        p = base_plan()
        p['key'] = 'D'
        p['scale_map'] = 'diatonic'
        for ln in p['lines']:
            if 'contour' in ln:
                ln['contour'].pop('cadence', None)
                ln.pop('cadence', None)
                ln['contour'].pop('fit', None)
        # use one exact 8-note card line only (no cadence/free)
        pl = {
            'title': 'scale test', 'meter': '4/4', 'key': 'D', 'scale_map': 'diatonic',
            'bpm': 96, 'lines': [{
                'line': 1, 'section': 'verse',
                'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                'rhythm': {'card': RT},
                'contour': {'card': CT, 'start_midi': 62},
                'entry_rest_16': 0,
            }],
        }
        _, man = P.compile_plan(pl, BANK)
        row = man['lines'][0]
        sm = row['transforms']['scale_map']
        self.assertTrue(sm.get('applied'))
        self.assertEqual(sm.get('source_key'), 'Dm')
        self.assertEqual(sm.get('target_key'), 'D')
        pcs = abclib.target_scale_pcs('D')
        self.assertTrue(all(p % 12 in pcs for p in row['pitches']), row['pitches'])
        self.assertIn('scale_map Dm→D', row['provenance'])

        pl['scale_map'] = 'chromatic'
        _, man2 = P.compile_plan(pl, BANK)
        self.assertFalse(man2['lines'][0]['transforms']['scale_map'].get('applied'))
        self.assertNotEqual(row['pitches'], man2['lines'][0]['pitches'])

        # old plans without header scale_map stay chromatic
        pl.pop('scale_map')
        _, man3 = P.compile_plan(pl, BANK)
        self.assertEqual(man3['lines'][0]['transforms']['scale_map']['mode'], 'chromatic')
        self.assertEqual(man2['lines'][0]['pitches'], man3['lines'][0]['pitches'])

        # explicit contour.steps are untouched even with diatonic header
        pl['scale_map'] = 'diatonic'
        pl['lines'][0]['contour']['steps'] = [2, 2, 1, 2, 2, 2, 1]
        _, man4 = P.compile_plan(pl, BANK)
        self.assertEqual(man4['lines'][0]['transforms']['scale_map']['mode'], 'explicit')
        self.assertEqual(man4['lines'][0]['pitches'][-1] - man4['lines'][0]['pitches'][0], 12)

        # map helper falls back without source key
        out, info = abclib.map_steps_to_scale([2, 2, 1], 60, None, 'D')
        self.assertIsNone(out)
        self.assertEqual(info['mode'], 'none')

    def test_modal_key_spelling_parity_in_planner_compiler(self):
        for key in ('D Kurd', 'D Nahawand', 'D Hijaz', 'D Ajam', 'Dphr',
                    'D Kurd :', 'D Kurd (Phrygian)', 'K:D Kurd'):
            with self.subTest(key=key):
                info = abclib.parse_key_scale(key)
                self.assertIsNotNone(info)
                self.assertEqual(info['tonic_pc'], 2)
        self.assertEqual(abclib.parse_key_scale('D Kurd')['intervals'],
                         abclib.parse_key_scale('Dphr')['intervals'])
        self.assertEqual(abclib.parse_key_scale('D Ajam')['intervals'],
                         abclib.parse_key_scale('D major')['intervals'])
        self.assertEqual(abclib.key_alternations('D Kurd'), abclib.key_alternations('Dm'))
        self.assertEqual(abclib.key_alternations('Dphr'), abclib.key_alternations('Dm'))
        self.assertEqual(abclib.key_alternations('D Ajam'), abclib.key_alternations('D'))

        def compile_key(key):
            pl = base_plan()
            pl['lines'] = [pl['lines'][0]]
            pl['key'] = key
            pl['scale_map'] = 'diatonic'
            return P.compile_plan(pl, BANK)

        text_k, man_k = compile_key('D Kurd')
        text_p, man_p = compile_key('Dphr')
        self.assertIn('K:D Kurd', text_k)
        self.assertIn('K:Dphr', text_p)
        self.assertTrue(man_k['lines'][0]['transforms']['scale_map'].get('applied'))
        self.assertEqual(man_k['lines'][0]['pitches'], man_p['lines'][0]['pitches'])
        text_n, man_n = compile_key('D Nahawand')
        text_m, man_m = compile_key('Dm')
        self.assertIn('K:D Nahawand', text_n)
        self.assertTrue(man_n['lines'][0]['transforms']['scale_map'].get('applied'))
        self.assertEqual(man_n['lines'][0]['pitches'], man_m['lines'][0]['pitches'])

    def phrase_plan(self, durs_override=None):
        pl = {
            'title': 'phrase test', 'meter': '4/4', 'key': 'D',
            'scale_map': 'diatonic', 'bpm': 80,
            'lines': [
                {'line': 1, 'section': 'verse',
                 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                 'melisma': {'positions': list(range(9, 21))},
                 'phrase': {'card': 'ref_001:e01', 'segment': 0, 'start_midi': 62}},
                {'line': 2, 'section': 'verse',
                 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
                 'melisma': {'positions': list(range(11, 18))},
                 'phrase': {'card': 'ref_001:e01', 'segment': 1, 'start_midi': 62}},
            ],
        }
        if durs_override is not None:
            pl['lines'][0]['phrase']['durs_16'] = durs_override
        return pl

    def test_phrase_segments_compile_and_provenance(self):
        pl = self.phrase_plan()
        text, man = P.compile_plan(pl, BANK)
        parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        self.assertTrue(parsed.get('ok'), parsed.get('errors'))
        self.assertEqual(man['summary']['phrase_lines'], 2)
        self.assertAlmostEqual(man['summary']['phrase_line_share'], 1.0)
        self.assertEqual(man['summary']['full_bank_lines'], 2)
        pcs = abclib.target_scale_pcs('D')
        for row in man['lines']:
            self.assertEqual(row['components'].get('phrase'), 'bank')
            self.assertEqual(row['cards'].get('phrase'), 'ref_001:e01')
            self.assertEqual(row['source'], 'full_bank')
            self.assertEqual(row['bank_note_share'], 1.0)
            self.assertTrue(all(p % 12 in pcs for p in row['pitches']))
            self.assertTrue(row['transforms']['scale_map']['applied'])
            self.assertIn('phrase ref_001:e01 seg', row['provenance'])

        # light duration adaptation stays bank_adapted/full_bank
        with (BANK / 'cards.jsonl').open(encoding='utf-8') as fh:
            card = [json.loads(x) for x in fh
                    if '"ref_001:e01"' in x and '"unit_type": "phrase"' in x][0]
        seg0 = P._phrase_segments(card)[0]
        durs = list(seg0['durs_16'])
        durs[0] = durs[0] + 1
        _, man2 = P.compile_plan(self.phrase_plan(durs_override=durs), BANK)
        r = man2['lines'][0]
        self.assertEqual(r['components']['phrase'], 'bank_adapted')
        self.assertEqual(r['source'], 'full_bank')
        self.assertTrue(r['transforms']['phrase_fit_effect']['light_adaptation'])

    def test_phrase_segments_must_be_complete_and_ordered(self):
        pl = self.phrase_plan()
        pl['lines'] = pl['lines'][:1]
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        self.assertIn('كل مقاطعها', str(ctx.exception))

        pl = self.phrase_plan()
        pl['lines'][0]['phrase']['segment'] = 1
        pl['lines'][0]['melisma'] = {'positions': list(range(9, 18))}
        pl['lines'][1]['phrase']['segment'] = 0
        pl['lines'][1]['melisma'] = {'positions': list(range(11, 21))}
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        self.assertIn('بالترتيب', str(ctx.exception))

        pl = self.phrase_plan()
        pl['lines'][0].pop('melisma')
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        self.assertIn('عدد نوتات المقطع', str(ctx.exception))

        pl = self.phrase_plan()
        pl['lines'][0]['rhythm'] = {'card': RT}
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        self.assertIn('phrase', str(ctx.exception))

        # Partial phrase message names card, required segments, and lines.
        pl = self.phrase_plan()
        pl['lines'] = pl['lines'][:1]
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        msg = str(ctx.exception)
        for piece in ('ref_001:e01', '[0, 1]', 'الأسطر: [1]', 'أضف المقاطع الناقصة'):
            self.assertIn(piece, msg)

    def test_phrase_card_reuse_as_complete_runs(self):
        pl = self.phrase_plan()
        l1, l2 = pl['lines']
        pl['lines'] = [
            dict(l1, line=1),
            dict(l2, line=2),
            dict(l1, line=3),
            dict(l2, line=4),
        ]
        text, man = P.compile_plan(pl, BANK)
        parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        self.assertTrue(parsed.get('ok'), parsed.get('errors'))
        self.assertEqual(man['summary']['n_lines'], 4)
        self.assertEqual(man['summary']['phrase_lines'], 4)
        import verify_provenance as VP
        import check as C
        rep = VP.verify(text, pl, BANK)
        self.assertTrue(rep['pass'], rep['issues'])
        tdoc = C.load_thresholds(ROOT / 'thresholds.json')
        gate = C.check_score(text, tdoc, gate=True, filename='work.abc')
        self.assertEqual(gate['status'], 'accepted', gate)
        import yue2_export as YX
        native, _sidecar = YX.export_score(text)
        self.assertIn('V: Vocal', native)

        # A second run must still be complete: dropping its last line fails.
        bad = json.loads(json.dumps(pl))
        bad['lines'] = bad['lines'][:3]
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(bad, BANK)
        self.assertIn('ref_001:e01', str(ctx.exception))
        self.assertIn('الأسطر: [3]', str(ctx.exception))

    def test_cadence_diatonic_mapping_and_actionable_error(self):
        pl = base_plan()
        pl['key'] = 'D'
        pl['scale_map'] = 'diatonic'
        pl['lines'] = [pl['lines'][0]]
        pl['lines'][0]['cadence'] = {'card': 'cd:00004', 'override_last_midi': 62}
        pl['lines'][0]['entry_rest_16'] = 0
        text, man = P.compile_plan(pl, BANK)
        row = man['lines'][0]
        self.assertEqual(row['pitches'][-3:], [64, 62, 62])
        pcs = abclib.target_scale_pcs('D')
        self.assertTrue(all(p % 12 in pcs for p in row['pitches']))
        self.assertTrue(row['transforms']['cadence_scale_map']['mapped'])
        self.assertIn('scale_map D#m→D', row['provenance'])

        pl_ch = json.loads(json.dumps(pl))
        pl_ch['lines'][0]['cadence']['scale_map'] = 'chromatic'
        _t, man_ch = P.compile_plan(pl_ch, BANK)
        self.assertEqual(man_ch['lines'][0]['pitches'][-3:], [63, 62, 62])
        self.assertNotIn('cadence_scale_map', man_ch['lines'][0]['transforms'])

        # A-M1: missing source key and raw out-of-scale must fail loudly, not emit C natural.
        pl_bad = json.loads(json.dumps(pl))
        pl_bad['lines'][0]['cadence'] = {'card': 'yt_cd:00015', 'override_last_midi': 74}
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl_bad, BANK)
        msg = str(ctx.exception)
        for piece in ('yt_cd:00015', 'MIDI 72', 'خارج السلّم', 'chromatic'):
            self.assertIn(piece, msg)
        pl_bad['lines'][0]['cadence']['scale_map'] = 'chromatic'
        _t, man_raw = P.compile_plan(pl_bad, BANK)
        self.assertEqual(man_raw['lines'][0]['pitches'][-3:], [72, 74, 74])

        # Missing source key but raw stays in target scale is left as is.
        pl_ok = json.loads(json.dumps(pl))
        pl_ok['lines'][0]['cadence'] = {'card': 'yt_cd:00013', 'override_last_midi': 74}
        _t, man_ok = P.compile_plan(pl_ok, BANK)
        self.assertEqual(man_ok['lines'][0]['pitches'][-3:], [76, 76, 74])

    def test_instrument_absent_keeps_single_voice_byte_identical(self):
        base_text, base_man = P.compile_plan(base_plan(), BANK)
        empty = base_plan()
        empty['instrument'] = []
        text2, man2 = P.compile_plan(empty, BANK)
        self.assertEqual(text2, base_text)
        self.assertEqual(man2, base_man)
        self.assertNotIn('instrument', base_man)
        self.assertNotIn('V: Ins', base_text)
        self.assertNotIn('V: Vocal', base_text)

    def test_literal_sections_preserved_without_invented_returns(self):
        p = base_plan()
        p['lines'][0]['section'] = 'tag'
        p['lines'][1]['section'] = 'tag'
        p['lines'][2]['section'] = 'return'
        text, man = P.compile_plan(p, BANK)
        self.assertEqual([x['section'] for x in man['lines']],
                         ['tag', 'tag', 'return'])
        self.assertEqual(man['plan'].get('motif_returns'), [])
        self.assertNotIn('chorus', text.lower())

    def test_answer_block_natural_start_matches_mapping_and_keeps_vocal_bytes(self):
        plain = base_plan()
        plain['scale_map'] = 'diatonic'
        base_text, base_man = P.compile_plan(plain, BANK)
        card = P._load_instrument_cards({'ip:ref_001:005'}, BANK)['ip:ref_001:005']
        data = P._instrument_card_timeline(card, 0)
        mids = [e['midi'] for e in data['events']]
        mapped, _info = abclib.map_pitches_to_scale(mids, data['key'], plain['key'])
        self.assertIsNotNone(mapped)
        p = base_plan()
        p['scale_map'] = 'diatonic'
        p['instrument'] = [{'role': 'answer', 'after_line': 2,
                            'card': 'ip:ref_001:005', 'start_midi': mapped[0]}]
        text, man = P.compile_plan(p, BANK)
        block = man['instrument']['blocks'][0]
        self.assertEqual(block['role'], 'answer')
        self.assertEqual(block['placement'], {'after_line': 2})
        self.assertEqual(block['source_track_id'], card.get('source_track_id'))
        reg = block['adaptation']['register']
        self.assertEqual(reg['requested_start_midi'], mapped[0])
        self.assertEqual(reg['mapped_start_midi'], mapped[0])
        self.assertEqual(block['adaptation']['scale_mapping']['mode'], 'diatonic')
        self.assertEqual(man['lines'], base_man['lines'])
        # vocal-only output remains byte identical when instrument is added as empty list
        empty = base_plan()
        empty['scale_map'] = 'diatonic'
        empty['instrument'] = []
        self.assertEqual(P.compile_plan(empty, BANK)[0], base_text)

    def test_instrument_blocks_compile_to_aligned_two_voices(self):
        plain = base_plan()
        base_text, base_man = P.compile_plan(plain, BANK)
        p = base_plan()
        p['instrument'] = [
            {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60},
            {'role': 'interlude', 'after_line': 1, 'card': 'ip:ref_001:014',
             'start_midi': 60, 'scale_map': 'chromatic'},
            {'role': 'outro', 'after_line': 3, 'card': 'ip:ref_001:023', 'start_midi': 60},
        ]
        text, man = P.compile_plan(p, BANK)
        self.assertIn('V: Ins', text)
        self.assertIn('V: Vocal', text)
        self.assertIn('% section: intro', text)
        self.assertIn('% section: interlude', text)
        self.assertIn('% section: outro', text)
        self.assertIn('% provenance: instrument 0: intro before_line 1', text)
        vocal = abclib.read_abc(text, voice='Vocal', strict=True, require_lyrics=True)
        ins = abclib.read_abc(text, voice='Ins', strict=True, require_lyrics=False)
        self.assertTrue(vocal['ok'], vocal['errors'])
        self.assertTrue(ins['ok'], ins['errors'])
        self.assertEqual(len(vocal['bars']), len(ins['bars']))
        self.assertEqual(vocal['total_ticks'], ins['total_ticks'])
        self.assertEqual(vocal['n_notes'], sum(r['n_notes'] for r in base_man['lines']))
        # vocal line manifest and vocal shares stay untouched; instrument counted separately
        self.assertEqual(man['lines'], base_man['lines'])
        for k in ('n_lines', 'full_bank_lines', 'partial_bank_lines', 'free_lines',
                  'full_bank_line_share', 'partial_bank_line_share', 'free_line_share',
                  'phrase_lines', 'phrase_line_share', 'bank_rhythm_share',
                  'bank_pitch_share', 'bank_note_share', 'mean_line_bank_note_share'):
            self.assertEqual(man['summary'][k], base_man['summary'][k], k)
        inst = man['instrument']
        self.assertEqual(inst['summary']['n_blocks'], 3)
        self.assertEqual(inst['summary']['bank_blocks'], 3)
        self.assertEqual(inst['summary']['n_notes'], ins['n_notes'])
        self.assertEqual(inst['summary']['n_bars'], 11)
        self.assertEqual([b['role'] for b in inst['blocks']], ['intro', 'interlude', 'outro'])
        self.assertEqual([b['placement'] for b in inst['blocks']],
                         [{'before_line': 1}, {'after_line': 1}, {'after_line': 3}])
        self.assertEqual([b['card'] for b in inst['blocks']],
                         ['ip:ref_001:001', 'ip:ref_001:014', 'ip:ref_001:023'])
        self.assertTrue(all(b['source'] == 'bank' for b in inst['blocks']))
        self.assertTrue(all(b['tier'] == 'A' for b in inst['blocks']))
        self.assertTrue(all(b['n_bars'] in (1, 2, 3, 4) for b in inst['blocks']))
        self.assertTrue(all(0.0 <= b['rest_share'] <= 1.0 for b in inst['blocks']))
        # vocal bar count grows by instrument bars; instrument notes are not in vocal shares
        self.assertEqual(len(vocal['bars']), len(abclib.read_abc(base_text, strict=True, require_lyrics=True)['bars']) + 11)

    def test_instrument_scale_mapping_chromatic_and_explicit_edits(self):
        card_id = 'ip:ref_001:001'
        p_d = base_plan()
        p_d['scale_map'] = 'diatonic'
        p_d['instrument'] = [{'role': 'intro', 'before_line': 1, 'card': card_id,
                              'start_midi': 60, 'scale_map': 'diatonic'}]
        p_c = base_plan()
        p_c['scale_map'] = 'chromatic'
        p_c['instrument'] = [{'role': 'intro', 'before_line': 1, 'card': card_id,
                              'start_midi': 60, 'scale_map': 'chromatic'}]
        _td, md = P.compile_plan(p_d, BANK)
        _tc, mc = P.compile_plan(p_c, BANK)
        bd = md['instrument']['blocks'][0]
        bc = mc['instrument']['blocks'][0]
        self.assertTrue(bd['scale_mapping']['applied'])
        self.assertFalse(bc['scale_mapping']['applied'])
        self.assertEqual(bc['pitches'][0], 60)
        target_pcs = abclib.target_scale_pcs('Bb')
        self.assertTrue(all(p % 12 in target_pcs for p in bd['pitches']))
        self.assertNotEqual(bd['pitches'], bc['pitches'])
        # explicit notes: light adaptation vs explicit replacement
        base_pitches = list(bc['pitches'])
        light = list(base_pitches)
        light[0] = light[0] + 1
        p_l = json.loads(json.dumps(p_c))
        p_l['instrument'][0]['notes'] = light
        _tl, ml = P.compile_plan(p_l, BANK)
        bl = ml['instrument']['blocks'][0]
        self.assertEqual(bl['source'], 'bank_adapted')
        self.assertEqual(bl['components'], {'instrument': 'bank_adapted'})
        self.assertIn('instrument.notes', bl['explicit_edits'])
        self.assertEqual(ml['instrument']['summary']['adapted_note_share'], 1.0)
        self.assertEqual(ml['instrument']['summary']['bank_note_share'], 0.0)
        heavy = [p + 1 for p in base_pitches]
        p_e = json.loads(json.dumps(p_c))
        p_e['instrument'][0]['notes'] = heavy
        _te, me = P.compile_plan(p_e, BANK)
        be = me['instrument']['blocks'][0]
        self.assertEqual(be['source'], 'explicit')
        self.assertEqual(be['components'], {'instrument': 'explicit'})
        self.assertEqual(me['instrument']['summary']['explicit_note_share'], 1.0)
        # explicit steps path is accepted and recorded
        steps = [b - a for a, b in zip(base_pitches, base_pitches[1:])]
        p_s = json.loads(json.dumps(p_c))
        p_s['instrument'][0]['steps'] = steps
        _ts, ms = P.compile_plan(p_s, BANK)
        self.assertEqual(ms['instrument']['blocks'][0]['source'], 'bank')
        self.assertIn('instrument.steps', ms['instrument']['blocks'][0]['explicit_edits'])

    def test_instrument_validation_errors_are_actionable(self):
        good = {'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60}
        cases = [
            ([{'role': 'banana', 'before_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60}],
             ('instrument[0]', 'role', 'intro')),
            ([{'role': 'intro', 'before_line': 1, 'after_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60}],
             ('instrument[0]', 'before_line أو after_line')),
            ([dict(good, before_line=0)], ('instrument[0]', 'before_line', 'المتاح')),
            ([dict(good, before_line=9)], ('instrument[0]', 'before_line', 'المتاح')),
            ([{'role': 'intro', 'after_line': 1, 'card': 'ip:ref_001:001', 'start_midi': 60},
              {'role': 'interlude', 'before_line': 2, 'card': 'ip:ref_001:014', 'start_midi': 60}],
             ('يتعارض', 'instrument[0]', 'instrument[1]')),
            ([dict(good, card='ip:missing:1')], ('instrument[0]', 'ip:missing:1')),
            ([dict(good, card='ref_001:e01')], ('instrument[0]', 'ref_001:e01')),
            ([dict(good, card='ip:ref_002:001')], ('meter mismatch', '2/4', '4/4')),
            ([{'role': 'intro', 'before_line': 1, 'card': 'ip:ref_001:001'}],
             ('instrument[0]', 'start_midi')),
            ([dict(good, start_midi=5)], ('instrument[0]', 'خارج المدى')),
            ([dict(good, scale_map='weird')], ('instrument[0]', 'scale_map')),
            ([dict(good, notes=[60, 62])], ('instrument[0]', 'notes', '16')),
            ([dict(good, segment=0)], ('instrument[0]', 'segment')),
        ]
        for blocks, pieces in cases:
            p = base_plan()
            p['instrument'] = blocks
            with self.assertRaises(P.PlanError, msg=str(blocks)) as ctx:
                P.compile_plan(p, BANK)
            msg = str(ctx.exception)
            for piece in pieces:
                self.assertIn(piece, msg, f'{piece!r} missing from {msg!r}')
        # join_lines cannot combine with instrument blocks (whole-bar blocks)
        p = base_plan()
        p['join_lines'] = True
        p['instrument'] = [good]
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(p, BANK)
        self.assertIn('join_lines', str(ctx.exception))
        # no card mixing: instrument card in a vocal line
        p = base_plan()
        p['lines'][2]['free'] = None
        p['lines'][2]['phrase'] = {'card': 'ip:ref_001:001', 'segment': 0, 'start_midi': 60}
        p['lines'] = p['lines'][2:3]
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(p, BANK)
        self.assertIn('بنك الآلة', str(ctx.exception))

    def test_actionable_error_messages_and_fit_contract(self):
        # Out-of-range start_midi shows card, requested start, and legal range.
        pl = base_plan()
        pl['lines'] = [pl['lines'][0]]
        pl['lines'][0]['contour'] = {'card': CT, 'start_midi': 20}
        pl['lines'][0].pop('cadence', None)
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        msg = str(ctx.exception)
        for piece in ('خارج المدى', CT, 'start_midi المطلوب 20', 'المدى الصالح لـstart_midi'):
            self.assertIn(piece, msg)

        # Explicit contour steps length error names required/actual, card, and options.
        pl = base_plan()
        pl['lines'] = [pl['lines'][0]]
        pl['lines'][0]['contour'] = {'card': CT, 'start_midi': 60, 'steps': [1, 2, 3]}
        pl['lines'][0].pop('cadence', None)
        with self.assertRaises(P.PlanError) as ctx:
            P.compile_plan(pl, BANK)
        msg = str(ctx.exception)
        for piece in ('contour.steps', '(3)', '(7)', CT, 'trim/tile', 'fit="cycle"'):
            self.assertIn(piece, msg)

        # trim/tile stay preview-only: explicit fit values are strict/cycle.
        with self.assertRaises(P.PlanError) as ctx:
            P._fit_list([1, 2], 3, 'trim', 'contour.steps', 9)
        msg = str(ctx.exception)
        for piece in ("fit='trim'", 'strict', 'cycle', 'trim/tile'):
            self.assertIn(piece, msg)


if __name__ == '__main__':
    unittest.main()
