#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_plan_worksheet.py — tests for read-only line compatibility worksheet."""
from __future__ import annotations

import contextlib
import gzip
import hashlib
import io
import json
import os
import re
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
import plan_assemble as A  # noqa: E402
import plan_compile as PC  # noqa: E402
import plan_worksheet as W  # noqa: E402
import retrieve as R  # noqa: E402

BANK_DIR = ROOT / 'bank'
THRESH = ROOT / 'thresholds.json'


def base_doc() -> dict:
    return {
        'meter': '4/4', 'key': 'D', 'bpm': 80,
        'min_midi': 40, 'max_midi': 96, 'used': [], 'seed': 12345,
        'lines': [
            {
                'line': 1, 'section': 'verse', 'role': 'verse', 'energy': 0.55,
                'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا',
                'prev_end_midi': 60, 'target_last_midi': 60,
            },
            {
                'line': 2, 'section': 'verse', 'role': 'verse', 'energy': 0.55,
                'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا',
                'melisma': {'positions': [3, 8]},
            },
        ],
    }


def write_brief(td: Path, kind: str) -> Path:
    p = td / f'{kind}_brief.json'
    p.write_text(json.dumps({
        'status': 'ok',
        'groups': [{'unit_type': kind, 'candidates': [
            {'id': 'bp:ref_110' if kind == 'blueprint' else 'mt:01007', 'type': kind}]}],
    }, ensure_ascii=False), encoding='utf-8')
    return p


def _run_cli(*args, stdin=None):
    return subprocess.run([sys.executable, str(HERE / 'plan_worksheet.py'), *args],
                          input=stdin, capture_output=True, text=True,
                          encoding='utf-8', timeout=240)


class PlanWorksheetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tdoc = R.load_thresholds(THRESH)
        cls.bank = R.Bank(BANK_DIR, thresholds_doc=cls.tdoc, split='all')
        cls.bank.ensure_instrument_cards()

    def test_fit_preview_modes(self):
        self.assertEqual(W._fit_preview([1, 2, 3], 3), ('exact', [1, 2, 3], 0, 0))
        self.assertEqual(W._fit_preview([1, 2, 3, 4], 2), ('trim', [1, 2], 0, 2))
        self.assertEqual(W._fit_preview([1, 2], 5), ('tile', [1, 2, 1, 2, 1], 3, 0))
        self.assertEqual(W._fit_preview([1, 2], 0), ('trim', [], 0, 2))

    def test_required_notes_match_compiler_and_melisma(self):
        doc = base_doc()
        rep = W.run_worksheet(doc, self.bank)
        l1, l2 = rep['lines']
        syl2 = abclib.syllabify_tokens(doc['lines'][1]['lyrics'])
        tokens, positions, n_notes = PC._tokens_for_line(
            syl2, doc['lines'][1]['melisma'], 2)
        self.assertEqual(l1['syllable_count'], len(abclib.syllabify_tokens(doc['lines'][0]['lyrics'])))
        self.assertEqual(l2['syllable_count'], len(syl2))
        self.assertEqual(l2['n_notes'], n_notes)
        self.assertEqual(l2['melisma_positions'], positions)
        self.assertGreater(l2['n_notes'], l2['syllable_count'])

    def test_tokens_and_syllable_weights_are_advisory(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        l2 = rep['lines'][1]
        self.assertEqual(len(l2['tokens']), l2['n_notes'])
        self.assertEqual(len(l2['syllable_weights']), len(l2['tokens']))
        self.assertIsNone(l2['syllable_weights'][l2['tokens'].index('_')])
        self.assertTrue(all(w in ('long', 'short', None) for w in l2['syllable_weights']))
        self.assertEqual(abclib.syllable_weight('يَا'), 'long')
        self.assertEqual(abclib.syllable_weight('أَ'), 'short')
        self.assertIsNone(abclib.syllable_weight('_'))
        self.assertTrue(any('target_last_midi' in n for n in l2['notes']))

    def test_exact_length_rows_first_and_previews_match_requirements(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        for line in rep['lines']:
            for key, req_key in (('rhythm', 'required_len'), ('contour', 'required_steps')):
                rows = line[key]
                self.assertTrue(rows, key)
                modes = [r['fit']['mode'] for r in rows]
                if 'exact' in modes:
                    first_non = next((i for i, m in enumerate(modes) if m != 'exact'), len(modes))
                    self.assertNotIn('exact', modes[first_non:])
                for r in rows:
                    self.assertEqual(len(r['preview_durs_16' if key == 'rhythm' else 'preview_steps']),
                                     r[req_key])
                    if r['fit']['mode'] == 'exact':
                        self.assertEqual(r['source_len' if key == 'rhythm' else 'steps_len'],
                                         r[req_key])

    def test_exact_preference_default_and_off(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        self.assertTrue(rep['header']['exact_len'])
        for line in rep['lines']:
            self.assertEqual(line['exact_preference']['rhythm'], 'exact')
            self.assertEqual(line['exact_preference']['contour'], 'exact')
            self.assertTrue(any(r['fit']['mode'] == 'exact' for r in line['rhythm']))
            self.assertTrue(any(r['fit']['mode'] == 'exact' for r in line['contour']))
            self.assertTrue(any(r.get('fallback_alternative') and r['fit']['mode'] != 'exact'
                                for r in line['rhythm']))
            self.assertTrue(any(r.get('fallback_alternative') and r['fit']['mode'] != 'exact'
                                for r in line['contour']))
        rep_off = W.run_worksheet(dict(base_doc(), exact_len=False), self.bank)
        self.assertFalse(rep_off['header']['exact_len'])
        self.assertEqual({l['exact_preference']['rhythm'] for l in rep_off['lines']}, {'off'})
        self.assertTrue(any(r['fit']['mode'] != 'exact'
                            for l in rep_off['lines'] for r in l['rhythm']))

    def test_exact_preference_falls_back_when_no_exact_card(self):
        real = R.Librarian.retrieve

        def fake_retrieve(self, need, top_override=None, top_max=R.TOP_MAX):
            if need.get('exact_len'):
                return {'status': 'ok', 'groups': [{'unit_type': need.get('type'), 'candidates': []}],
                        'notes': []}
            return real(self, need, top_override=top_override, top_max=top_max)

        with mock.patch.object(R.Librarian, 'retrieve', fake_retrieve):
            rep = W.run_worksheet(base_doc(), self.bank)
        for line in rep['lines']:
            self.assertEqual(line['exact_preference']['rhythm'], 'fallback')
            self.assertEqual(line['exact_preference']['contour'], 'fallback')
            self.assertTrue(line['rhythm'] and line['contour'])

    def test_legal_start_ranges_stay_in_bounds(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        checked = 0
        for line in rep['lines']:
            for c in line['contour']:
                if not c['fits_range']:
                    self.assertIsNone(c['legal_start_range'])
                    continue
                lo, hi = c['legal_start_range']
                self.assertLessEqual(lo, hi)
                path = [0]
                for st in c['preview_steps']:
                    path.append(path[-1] + st)
                for start in (lo, hi):
                    pitches = [start + x for x in path]
                    self.assertTrue(all(rep['header']['min_midi'] <= p <= rep['header']['max_midi']
                                        for p in pitches))
                    checked += 1
        self.assertGreater(checked, 0)
        # A contour wider than the allowed range must have no legal start.
        geo = W._contour_geometry([20, -20], 40, 50, None)
        self.assertFalse(geo['fits_range'])
        self.assertIsNone(geo['legal_start_range'])

    def test_near_previous_start_behavior(self):
        doc = base_doc()
        doc['lines'][0]['prev_end_midi'] = 62
        rep = W.run_worksheet(doc, self.bank)
        line = rep['lines'][0]
        for c in line['contour']:
            if not c['fits_range']:
                continue
            lo, hi = c['legal_start_range']
            self.assertTrue(lo <= c['nearest_to_prev'] <= hi)
            for s in c['near_prev_starts']:
                self.assertTrue(lo <= s <= hi)
                self.assertLessEqual(abs(s - 62), 2)
            if c['nearest_to_prev'] is not None:
                self.assertEqual(c['end_pitch_near_prev'],
                                 c['nearest_to_prev'] + sum(c['preview_steps']))

    def test_cadence_preview_uses_target_and_rejects_too_long(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        line1 = rep['lines'][0]
        self.assertEqual(line1['cadence_preview_basis'], 'target_last_midi')
        self.assertTrue(line1['cadence'])
        for cd in line1['cadence']:
            if not cd['valid_for_line']:
                continue
            self.assertEqual(cd['final_pitch'], 60)
            self.assertEqual(cd['resulting_segment'][-1], 60)
            seg = cd['resulting_segment']
            for i in range(len(cd['steps'])):
                self.assertEqual(seg[i], seg[i + 1] - cd['steps'][i])
            self.assertEqual(cd['covers_notes'], len(cd['steps']) + 1)

        short = {
            'meter': '4/4', 'key': 'D', 'bpm': 80,
            'lines': [{'line': 1, 'section': 'verse', 'role': 'verse',
                       'lyrics': 'مَا', 'target_last_midi': 60}],
        }
        rep_short = W.run_worksheet(short, self.bank)
        sh_line = rep_short['lines'][0]
        self.assertEqual(sh_line['n_notes'], 1)
        invalids = [cd for cd in sh_line['cadence'] if not cd['valid_for_line']]
        self.assertTrue(invalids)
        for cd in invalids:
            self.assertIsNone(cd['resulting_segment'])
            self.assertIsNone(cd['final_pitch'])

    def test_used_flags_and_no_choice_fields(self):
        first = W.run_worksheet(base_doc(), self.bank)
        used_ids = sorted({r['id'] for l in first['lines']
                           for key in ('rhythm', 'contour', 'cadence')
                           for r in l[key]})
        doc = base_doc()
        doc['used'] = used_ids
        rep = W.run_worksheet(doc, self.bank)
        used_set = set(used_ids)
        forbidden = {'chosen', 'selected', 'recommended', 'pick', 'best'}
        for line in rep['lines']:
            for key in ('rhythm', 'contour', 'cadence'):
                for row in line[key]:
                    self.assertEqual(row['already_used'], row['id'] in used_set)
                    self.assertFalse(forbidden & set(row))
        self.assertNotIn('choice', json.dumps(rep, ensure_ascii=False).lower())

    def test_deterministic_and_worksheet_does_not_choose(self):
        doc = base_doc()
        r1 = W.run_worksheet(doc, self.bank)
        r2 = W.run_worksheet(doc, self.bank)
        self.assertEqual(json.dumps(r1, sort_keys=True, ensure_ascii=False),
                         json.dumps(r2, sort_keys=True, ensure_ascii=False))
        # Each row has previews and fit effects but no selected plan source field.
        for line in r1['lines']:
            self.assertTrue(line['rhythm'] and line['contour'] and line['cadence'])
            self.assertNotIn('plan_line', line)

    def test_seed_diversification_is_reproducible_and_recorded(self):
        doc = base_doc()
        r1 = W.run_worksheet(doc, self.bank, instrument_roles=['intro', 'outro'])
        self.assertEqual(r1['header']['seed'], 12345)
        self.assertEqual(r1['header']['excluded_refs'],
                         ['ref_037', 'ref_038', 'ref_039', 'ref_040', 'ref_041'])
        p1 = r1['phrase_cards']['panels'][0]
        # Same seed and input reproduce identical output after a different run.
        r_other = W.run_worksheet(dict(doc, seed=54321), self.bank,
                                  instrument_roles=['intro', 'outro'])
        self.assertEqual(r_other['header']['seed'], 54321)
        p_other = r_other['phrase_cards']['panels'][0]
        self.assertNotEqual(p1['shortlist_ids'], p_other['shortlist_ids'])
        self.assertNotEqual([o['id'] for o in p1['options']],
                            [o['id'] for o in p_other['options']])
        self.assertNotEqual(
            [[c['id'] for c in g['candidates']] for g in r1['instrument']['groups']],
            [[c['id'] for c in g['candidates']] for g in r_other['instrument']['groups']])
        r1_again = W.run_worksheet(doc, self.bank, instrument_roles=['intro', 'outro'])
        self.assertEqual(json.dumps(r1, sort_keys=True, ensure_ascii=False),
                         json.dumps(r1_again, sort_keys=True, ensure_ascii=False))
        # No seed in header: a random seed is drawn and recorded; fixing it reruns identically.
        no_seed = json.loads(json.dumps(doc, ensure_ascii=False))
        no_seed.pop('seed', None)
        r_random = W.run_worksheet(no_seed, self.bank)
        seed = r_random['header']['seed']
        self.assertIsInstance(seed, int)
        r_fixed = W.run_worksheet(dict(no_seed, seed=seed), self.bank)
        self.assertEqual(json.dumps(r_random, sort_keys=True, ensure_ascii=False),
                         json.dumps(r_fixed, sort_keys=True, ensure_ascii=False))
        # CLI --seed overrides header seed and is recorded; bad seed is rejected.
        with tempfile.TemporaryDirectory(prefix='worksheet_seed_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            inp = td / 'input.json'
            inp.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
            cp = _run_cli('--input', str(inp), '--seed', '777', '--compact',
                          '--allow-missing-briefs')
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            self.assertEqual(json.loads(cp.stdout)['header']['seed'], 777)
            bad = _run_cli('--input', str(inp), '--seed', 'abc', '--compact',
                           '--allow-missing-briefs')
            self.assertEqual(bad.returncode, 1)
            schema = json.loads(_run_cli('--schema').stdout)
            self.assertIn('--seed', schema['cli_flags'])
            self.assertIn('seed', schema['input_header_keys'])
            self.assertIn('excluded_refs', schema['header_output_keys'])

    def test_own_poem_refs_normalized_excluded_and_compressed_layout(self):
        doc = base_doc()
        # Input without diacritics/punctuation still matches the bank refs.
        plain = json.loads(json.dumps(doc, ensure_ascii=False))
        plain['lines'][0]['lyrics'] = 'يا ايها المغتابنا!'
        plain['lines'][1]['lyrics'] = 'جهلا بنا وولدت عبدا'
        plain['lines'][1].pop('melisma', None)
        rep = W.run_worksheet(plain, self.bank, instrument_roles=['intro', 'answer'])
        self.assertEqual(rep['header']['excluded_refs'],
                         ['ref_037', 'ref_038', 'ref_039', 'ref_040', 'ref_041'])
        excluded = set(rep['header']['excluded_refs'])
        for panel in rep['phrase_cards']['panels']:
            for opt in panel['options'] + panel.get('reuse_options', []):
                self.assertNotIn(opt.get('ref'), excluded)
                self.assertFalse(any(str(opt.get('id')).startswith(f'{r}:') for r in excluded))
        for line in rep['lines']:
            for kind in ('phrase', 'rhythm', 'contour', 'cadence'):
                for row in line[kind]:
                    self.assertNotIn(row.get('ref'), excluded)
        for g in rep['instrument']['groups']:
            for c in g['candidates']:
                self.assertFalse(any(str(c['id']).startswith(f'ip:{r}:') for r in excluded))
        # Neutral lyrics not in the bank: no exclusions.
        neutral = {
            'meter': '4/4', 'key': 'D', 'bpm': 80, 'scale_map': 'diatonic',
            'min_midi': 40, 'max_midi': 96, 'used': [], 'seed': 1,
            'lines': [
                {'line': 1, 'section': 'verse', 'lyrics': 'سَطْرٌ جَدِيدٌ لَيْسَ مِنْ نَصِّ الْبَنْكِ'},
                {'line': 2, 'section': 'verse', 'lyrics': 'سَطْرٌ ثَانٍ مُخْتَلِفٌ تَمَامًا هُنَا'},
            ],
        }
        rep_n = W.run_worksheet(neutral, self.bank)
        self.assertEqual(rep_n['header']['excluded_refs'], [])
        # Normalization unifies hamza/alef/teh marbuta/yeh and strips marks/punctuation.
        self.assertEqual(W._norm_poem_line('أَإِآٱ مُدَرَّسَةٌ، مَبْنًى!'),
                         W._norm_poem_line('اااا مدرسه مبني'))
        # Compressed refs layout (refs.jsonl.gz) works for own-poem matching.
        with tempfile.TemporaryDirectory(prefix='own_poem_refs_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            entry = {
                'id': 'ref_999', 'lines': [{'text': 'سَطْرٌ فَرِيدٌ جِدًّا لِاخْتِبَارِ الْقَارِئِ'}],
            }
            with gzip.open(td / 'refs.jsonl.gz', 'wt', encoding='utf-8') as fh:
                fh.write(json.dumps({'name': 'ref_999.json',
                                     'text': json.dumps(entry, ensure_ascii=False)},
                                    ensure_ascii=False) + '\n')
            found = W._own_poem_refs(
                [{'lyrics': 'سطر فريد جدا لاختبار القارئ!'}], td / 'refs')
            self.assertEqual(found, ['ref_999'])

    def test_cli_exit_codes_out_and_brief(self):
        with tempfile.TemporaryDirectory(prefix='worksheet_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            bp = write_brief(td, 'blueprint')
            motif = write_brief(td, 'motif')
            inp = td / 'input.json'
            inp.write_text(json.dumps(base_doc(), ensure_ascii=False), encoding='utf-8')
            before = hashlib.sha256(inp.read_bytes()).hexdigest()
            out = td / 'worksheet.json'
            cp = _run_cli('--input', str(inp), '--compact', '--brief', '--out', str(out),
                          '--blueprint-brief', str(bp), '--motif-brief', str(motif),
                          '--bank', str(BANK_DIR), '--thresholds', str(THRESH))
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            j = json.loads(cp.stdout)
            self.assertEqual(j.get('status'), 'ok')
            self.assertTrue(j.get('brief'))
            self.assertEqual(j['header']['briefs']['blueprint']['first_id'], 'bp:ref_110')
            self.assertEqual(j['header']['briefs']['motif']['first_id'], 'mt:01007')
            self.assertTrue(out.exists())
            self.assertEqual(out.read_text(encoding='utf-8').strip(), cp.stdout.strip())
            self.assertEqual(hashlib.sha256(inp.read_bytes()).hexdigest(), before)

            bad = td / 'bad.json'
            bad.write_text('{not json', encoding='utf-8')
            cp_bad = _run_cli('--input', str(bad), '--compact')
            self.assertEqual(cp_bad.returncode, 1)
            self.assertEqual((json.loads(cp_bad.stdout).get('error') or {}).get('code'),
                             'invalid_input')

            bad_schema = td / 'bad_schema.json'
            bad_schema.write_text(json.dumps({'lines': []}), encoding='utf-8')
            cp_schema = _run_cli('--input', str(bad_schema), '--compact',
                                 '--blueprint-brief', str(bp), '--motif-brief', str(motif))
            self.assertEqual(cp_schema.returncode, 1)

            cp_missing = _run_cli('--input', str(td / 'missing.json'), '--compact')
            self.assertEqual(cp_missing.returncode, 2)
            self.assertEqual((json.loads(cp_missing.stdout).get('error') or {}).get('code'),
                             'unavailable')

            cp_schema = _run_cli('--schema', '--compact')
            self.assertEqual(cp_schema.returncode, 0, cp_schema.stderr)
            schema = json.loads(cp_schema.stdout)
            self.assertIn('--schema', schema['cli_flags'])
            self.assertIn('briefs', schema['input_header_keys'])
            self.assertIn('--lines', schema['cli_flags'])
            self.assertIn('phrase', schema['line_keys'])
            self.assertEqual(schema.get('plan_fit_values'), ['strict', 'cycle'])
            self.assertEqual(schema.get('preview_only_fit_modes'), ['trim', 'tile'])

    def test_briefs_are_optional_and_recorded_when_passed(self):
        with tempfile.TemporaryDirectory(prefix='worksheet_briefs_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            inp = td / 'input.json'
            inp.write_text(json.dumps(base_doc(), ensure_ascii=False), encoding='utf-8')
            # No briefs: worksheet runs normally (v0.6.0 optional briefs).
            missing = _run_cli('--input', str(inp), '--compact')
            self.assertEqual(missing.returncode, 0, missing.stderr or missing.stdout)
            mj = json.loads(missing.stdout)
            self.assertEqual(mj['status'], 'ok')
            self.assertNotIn('briefs', mj['header'])
            bad = td / 'bad_brief.json'
            bad.write_text(json.dumps({'status': 'error', 'groups': []}), encoding='utf-8')
            bp = write_brief(td, 'blueprint')
            invalid = _run_cli('--input', str(inp), '--compact',
                               '--blueprint-brief', str(bad), '--motif-brief', str(bp))
            self.assertEqual(invalid.returncode, 0, invalid.stderr or invalid.stdout)
            ij = json.loads(invalid.stdout)
            self.assertIn('blueprint', ij['header']['briefs_invalid'])
            self.assertEqual(ij['header']['briefs']['blueprint']['status'], 'invalid')
            # Header paths work without CLI flags.
            doc = base_doc()
            doc['briefs'] = {'blueprint': str(bp), 'motif': str(write_brief(td, 'motif'))}
            inp_header = td / 'input_header.json'
            inp_header.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
            ok = _run_cli('--input', str(inp_header), '--compact')
            self.assertEqual(ok.returncode, 0, ok.stderr or ok.stdout)
            self.assertFalse(json.loads(ok.stdout)['header']['briefs_missing'])

    def test_cli_lines_summary_and_real_brief(self):
        with tempfile.TemporaryDirectory(prefix='worksheet_w2_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            bp = write_brief(td, 'blueprint')
            motif = write_brief(td, 'motif')
            inp = td / 'input.json'
            inp.write_text(json.dumps(base_doc(), ensure_ascii=False), encoding='utf-8')
            out = td / 'worksheet_full.json'
            # Structured summary to stdout, full JSON to file.
            cp = _run_cli('--input', str(inp), '--compact', '--summary', '--out', str(out),
                          '--blueprint-brief', str(bp), '--motif-brief', str(motif),
                          '--bank', str(BANK_DIR), '--thresholds', str(THRESH))
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            summ = json.loads(cp.stdout)
            self.assertTrue(summ.get('summary'))
            self.assertEqual(summ['n_lines'], 2)
            self.assertIn('top_id', summ['lines'][0]['rhythm'])
            self.assertTrue(out.is_file())
            full = json.loads(out.read_text(encoding='utf-8'))
            self.assertEqual(len(full['lines'][0]['rhythm'][0]['preview_durs_16']),
                             full['lines'][0]['rhythm'][0]['required_len'])
            # Summary shows candidate ids and rhythm total units in candidate order.
            sr = summ['lines'][0]['rhythm']
            fr = full['lines'][0]['rhythm']
            self.assertEqual(sr['candidate_ids'], [r['id'] for r in fr])
            self.assertEqual(sr['candidate_total_note_units_16'],
                             [r.get('total_note_units_16') for r in fr])
            self.assertEqual(sr['top_total_note_units_16'], fr[0].get('total_note_units_16'))
            self.assertLess(len(cp.stdout), len(json.dumps(full, ensure_ascii=False)))

            # Partial rerun by --lines keeps only the requested line.
            partial = _run_cli('--input', str(inp), '--compact', '--lines', '2-2',
                               '--blueprint-brief', str(bp), '--motif-brief', str(motif),
                               '--bank', str(BANK_DIR), '--thresholds', str(THRESH))
            self.assertEqual(partial.returncode, 0, partial.stderr or partial.stdout)
            pj = json.loads(partial.stdout)
            self.assertEqual([l['line'] for l in pj['lines']], [2])
            self.assertEqual(pj['header']['lines_filter'], [2])

            bad_lines = _run_cli('--input', str(inp), '--compact', '--lines', '9',
                                 '--blueprint-brief', str(bp), '--motif-brief', str(motif),
                                 '--bank', str(BANK_DIR), '--thresholds', str(THRESH))
            self.assertEqual(bad_lines.returncode, 1)
            self.assertEqual((json.loads(bad_lines.stdout).get('error') or {}).get('code'),
                             'invalid_input')

            # Brief rows are genuinely shorter than full rows.
            brief_cp = _run_cli('--input', str(inp), '--compact', '--brief',
                                '--blueprint-brief', str(bp), '--motif-brief', str(motif),
                                '--bank', str(BANK_DIR), '--thresholds', str(THRESH))
            self.assertEqual(brief_cp.returncode, 0, brief_cp.stderr or brief_cp.stdout)
            bj = json.loads(brief_cp.stdout)
            self.assertTrue(bj.get('brief'))
            self.assertIn('preview_durs_16', bj['lines'][0]['rhythm'][0])
            self.assertIn('template', bj['lines'][0]['rhythm'][0])
            self.assertIn('preview_steps', bj['lines'][0]['contour'][0])
            self.assertIn('legal_start_range', bj['lines'][0]['contour'][0])
            self.assertNotIn('near_prev_starts', bj['lines'][0]['contour'][0])
            self.assertLess(len(brief_cp.stdout), len(json.dumps(full, ensure_ascii=False)))

    def test_cli_loads_bank_once(self):
        with tempfile.TemporaryDirectory(prefix='worksheet_bank_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            bp = write_brief(td, 'blueprint')
            motif = write_brief(td, 'motif')
            inp = td / 'input.json'
            inp.write_text(json.dumps(base_doc(), ensure_ascii=False), encoding='utf-8')
            buf = io.StringIO()
            with mock.patch.object(R, 'Bank', wraps=R.Bank) as bank_cls:
                with contextlib.redirect_stdout(buf):
                    rc = W.main(['--input', str(inp), '--compact', '--brief',
                                 '--blueprint-brief', str(bp), '--motif-brief', str(motif),
                                 '--bank', str(BANK_DIR), '--thresholds', str(THRESH)])
            self.assertEqual(rc, 0)
            self.assertEqual(bank_cls.call_count, 1)


    def test_tier_filter_and_tier_in_rows(self):
        doc = base_doc()
        rep_a = W.run_worksheet(dict(doc, tiers='A'), self.bank)
        line = rep_a['lines'][0]
        tiers_a = {r['tier'] for k in ('rhythm', 'contour', 'cadence') for r in line[k]}
        self.assertEqual(tiers_a, {'A'})
        rep_c = W.run_worksheet(dict(doc, tiers='C'), self.bank)
        line_c = rep_c['lines'][0]
        c_sets = [line_c[k] for k in ('rhythm', 'contour', 'cadence')]
        self.assertTrue(any(c_sets))
        for rows in c_sets:
            self.assertTrue(all(r['tier'] == 'C' for r in rows))
        self.assertEqual(line_c['contour'], [])

    def test_scale_map_preview_and_outside_estimate(self):
        doc = base_doc()
        doc['scale_map'] = 'diatonic'
        rep = W.run_worksheet(doc, self.bank)
        l1 = rep['lines'][0]
        self.assertEqual(rep['header'].get('scale_map'), 'diatonic')
        self.assertEqual(rep['header'].get('scale_map_source'), 'input')
        rows = l1['contour']
        self.assertTrue(rows)
        self.assertTrue(any('scale_map' in r for r in rows))
        r0 = rows[0]
        self.assertIn('outside_target_scale_estimate', r0)
        self.assertIn('mapped_preview_steps', r0)
        # old input without scale_map keeps chromatic but marks legacy fallback
        rep2 = W.run_worksheet(base_doc(), self.bank)
        self.assertEqual(rep2['header'].get('scale_map'), 'chromatic')
        self.assertEqual(rep2['header'].get('scale_map_source'), 'default_legacy')
        self.assertEqual(rep2['lines'][0]['contour'][0]['scale_map']['mode'], 'chromatic')
        summary_text = W._choice_summary_report(rep2, self.bank)
        self.assertIn('scale_map_source=default_legacy', summary_text)
        self.assertIn('input had no scale_map', summary_text)
        self.assertNotIn('input had no scale_map', W._choice_summary_report(rep, self.bank))
        schema = W.SCHEMA
        self.assertIn('scale_map', schema['input_header_keys'])

    def test_phrase_candidates_returned_with_segments(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        self.assertIn('phrase', rep['lines'][0])
        rows = rep['lines'][0]['phrase']
        self.assertTrue(rows)
        r0 = rows[0]
        self.assertEqual(r0['type'], 'phrase')
        self.assertIn('segments', r0)
        self.assertIn('feasible_for_line_segments', r0)
        self.assertIn('source_key', r0)
        self.assertIn('phrase', rep['lines'][0])
        # summary carries phrase candidate ids
        srep = W._summary_report(rep)
        self.assertIn('phrase', srep['lines'][0])
        self.assertIn('candidate_ids', srep['lines'][0]['phrase'])
        # brief still includes phrase rows
        brep = W._brief_report(rep)
        self.assertIn('phrase', brep['lines'][0])

    def test_design_order_echoed_in_header_and_summary(self):
        doc = base_doc()
        doc['design_order'] = [2, 1]
        rep = W.run_worksheet(doc, self.bank)
        self.assertEqual(rep['header'].get('design_order'), [2, 1])
        srep = W._summary_report(rep)
        self.assertEqual(srep.get('design_order'), [2, 1])

    def test_instrument_section_is_opt_in_and_compact(self):
        base = W.run_worksheet(base_doc(), self.bank)
        self.assertNotIn('instrument', base)
        rep = W.run_worksheet(base_doc(), self.bank, instrument_roles=['intro', 'outro'])
        self.assertIn('instrument', rep)
        # خطوط الغناء لم تتغير بإضافة قسم الآلة
        self.assertEqual(json.dumps(base['lines'], ensure_ascii=False, sort_keys=True),
                         json.dumps(rep['lines'], ensure_ascii=False, sort_keys=True))
        inst = rep['instrument']
        self.assertEqual(inst['roles'], ['intro', 'outro'])
        self.assertGreater(inst['n_candidates'], 0)
        self.assertEqual({g['role'] for g in inst['groups']}, {'intro', 'outro'})
        for g in inst['groups']:
            self.assertTrue(g['candidates'])
            for c in g['candidates']:
                self.assertEqual(c['type'], 'instrument_phrase')
                self.assertEqual(c['role'], g['role'])
                self.assertIn(c['tier'], ('A', 'C'))
                self.assertIsNotNone(c['excerpt_preview'])
                self.assertNotIn('chosen', c)
                self.assertIsInstance(c['trailing_rest_16'], int)
                self.assertGreaterEqual(c['trailing_rest_16'], 0)
        self.assertTrue(any('تسليم الآلة إلى الغناء' in n for n in inst['notes']))
        # فلتر الطبقة C يعمل عبر نفس المكتبي
        rep_c = W.run_worksheet(dict(base_doc(), tiers='C'), self.bank,
                                instrument_roles=['intro'])
        self.assertTrue(all(c['tier'] == 'C'
                            for g in rep_c['instrument']['groups']
                            for c in g['candidates']))
        srep = W._summary_report(rep)
        self.assertIn('instrument', srep)
        self.assertEqual(srep['instrument']['n_candidates'], inst['n_candidates'])
        self.assertIn('# instrument (opt-in)', W._choice_summary_report(rep, self.bank))

    def test_instrument_cli_opt_in_and_bad_role(self):
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / 'in.json'
            inp.write_text(json.dumps(base_doc(), ensure_ascii=False), encoding='utf-8')
            r_plain = _run_cli('--input', str(inp), '--allow-missing-briefs', '--compact')
            self.assertEqual(r_plain.returncode, 0)
            plain = json.loads(r_plain.stdout)
            self.assertNotIn('instrument', plain)
            self.assertNotIn('"instrument"', r_plain.stdout)
            r_inst = _run_cli('--input', str(inp), '--allow-missing-briefs', '--compact',
                              '--instrument', 'intro,interlude')
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr)
            with_inst = json.loads(r_inst.stdout)
            self.assertIn('instrument', with_inst)
            self.assertEqual(with_inst['instrument']['roles'], ['intro', 'interlude'])
            self.assertEqual(json.dumps(plain['lines'], ensure_ascii=False, sort_keys=True),
                             json.dumps(with_inst['lines'], ensure_ascii=False, sort_keys=True))
            r_sum = _run_cli('--input', str(inp), '--allow-missing-briefs',
                             '--instrument', 'intro', '--summary', '--brief')
            self.assertEqual(r_sum.returncode, 0, r_sum.stderr)
            self.assertIn('# instrument (opt-in)', r_sum.stdout)
            self.assertIn('I intro', r_sum.stdout)
            self.assertIn('تسليم الآلة إلى الغناء', r_sum.stdout)
            self.assertIn('tr=', r_sum.stdout)
            r_bad = _run_cli('--input', str(inp), '--allow-missing-briefs',
                             '--instrument', 'banana')
            self.assertEqual(r_bad.returncode, 1)
            self.assertIn('invalid_input', r_bad.stdout)
            r_bad_tier = _run_cli('--input', str(inp), '--allow-missing-briefs',
                                  '--instrument', 'intro', '--tiers', 'B')
            self.assertEqual(r_bad_tier.returncode, 1)
            self.assertIn('invalid_input', r_bad_tier.stdout)
            r_schema = _run_cli('--schema')
            self.assertEqual(r_schema.returncode, 0)
            self.assertIn('--instrument', json.loads(r_schema.stdout)['cli_flags'])

    def test_choice_summary_bounded_and_keeps_candidate_ids(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        with tempfile.TemporaryDirectory(prefix='worksheet_choice_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            inp = td / 'input.json'
            inp.write_text(json.dumps(base_doc(), ensure_ascii=False), encoding='utf-8')
            out = td / 'full.json'
            cp = _run_cli('--input', str(inp), '--summary', '--brief', '--compact', '--out', str(out),
                          '--bank', str(BANK_DIR), '--thresholds', str(THRESH))
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            self.assertTrue(cp.stdout.startswith('# choice summary'))
            self.assertIn('P', cp.stdout)
            self.assertIn('R', cp.stdout)
            self.assertIn('C', cp.stdout)
            self.assertIn('D', cp.stdout)
            self.assertIn('pv=', cp.stdout)
            self.assertIn('why=', cp.stdout)
            self.assertIn('why_shown', W._choice_summary_report(rep, self.bank))
            self.assertLessEqual(len(cp.stdout), W.CHOICE_SUMMARY_MAX_CHARS)
            full = json.loads(out.read_text(encoding='utf-8'))
            self.assertNotIn('brief', full)
            self.assertNotIn('summary', full)
            self.assertEqual([l['line'] for l in full['lines']], [1, 2])
            for line, base_line in zip(full['lines'], rep['lines']):
                for kind in ('phrase', 'rhythm', 'contour', 'cadence'):
                    self.assertIn(line[kind][0]['id'], cp.stdout)
                    for row in line[kind]:
                        self.assertIn(row['id'], cp.stdout)
                self.assertEqual([r['id'] for r in line['phrase']],
                                 [r['id'] for r in base_line['phrase']])

    def test_phrase_cards_complete_described_and_shortlisted(self):
        doc = dict(base_doc(), scale_map='diatonic')
        rep = W.run_worksheet(doc, self.bank)
        pc = rep.get('phrase_cards')
        self.assertIsInstance(pc, dict)
        self.assertEqual(pc.get('panel_pool_limit'), W.PANEL_POOL_LIMIT)
        self.assertEqual(pc.get('shortlist_limit'), W.PANEL_SHORTLIST_LIMIT)
        self.assertTrue(pc.get('label_definitions', {}).get('note'))
        panels = pc.get('panels') or []
        self.assertEqual(len(panels), 1)
        panel = panels[0]
        self.assertEqual(panel.get('lines'), [1, 2])
        self.assertEqual(panel.get('start_line'), 1)
        self.assertEqual(panel.get('end_line'), 2)
        opts = panel.get('options') or []
        self.assertTrue(opts)
        self.assertLessEqual(len(opts), W.PANEL_POOL_LIMIT)
        seen_ids = []
        target_syl = [len(abclib.syllabify_tokens(l['lyrics'])) for l in doc['lines']]
        dense = plain = False
        for opt in opts:
            self.assertNotIn(opt.get('id'), seen_ids)
            seen_ids.append(opt.get('id'))
            self.assertEqual(opt.get('n_lines'), 2)
            self.assertEqual(opt.get('type'), 'phrase')
            self.assertEqual(opt.get('panel_lines'), [1, 2])
            segs = opt.get('segments') or []
            self.assertEqual(len(segs), 2)
            for i, seg in enumerate(segs):
                self.assertEqual(seg.get('segment'), i)
                self.assertEqual(seg.get('target_line'), i + 1)
                self.assertEqual(seg.get('n_notes'), len(seg.get('pitches') or []))
                self.assertEqual(seg.get('n_notes'), len(seg.get('durs_16') or []))
                self.assertEqual(seg.get('n_notes'), len(seg.get('source_pitches') or []))
                self.assertIsInstance(seg.get('source_tokens'), list)
                self.assertIn('mapped_pitches', seg)
                self.assertIn('feasible_for_line', seg)
                self.assertEqual(seg.get('required_melisma_extra'),
                                 seg.get('n_notes') - target_syl[i])
                # natural start is per segment (W2) and keeps a reason/basis
                self.assertIn('natural_start_midi', seg)
                self.assertIn(seg.get('natural_start_basis'),
                              ('diatonic_mapped', 'chromatic_source', 'unavailable'))
                self.assertTrue(seg.get('natural_start_midi') is not None
                                or seg.get('natural_start_reason'))
            for key in ('role', 'role_label', 'shape', 'shape_label', 'entry_label',
                        'energy', 'energy_label', 'melisma_rate', 'melisma_label',
                        'density', 'density_label', 'neighbour_share', 'neighbour_label',
                        'source_track_id', 'metrics_basis', 'shortlisted', 'why_shown',
                        'why_in_pool'):
                self.assertIn(key, opt)
            # Labels are consistent with raw values/definitions (display only).
            self.assertEqual(opt.get('energy_label'), W._energy_label(opt.get('energy')))
            self.assertEqual(opt.get('density_label'), W._density_label(opt.get('density')))
            self.assertEqual(opt.get('neighbour_label'),
                             W._neighbour_label(opt.get('neighbour_share')))
            self.assertEqual(opt.get('melisma_label'), W._melisma_label(opt.get('melisma_rate')))
            dense = dense or opt.get('density_label') == 'مزدحم/سريع النَفَس'
            plain = plain or opt.get('neighbour_label') == 'خط قريب من المستقيم'
        self.assertTrue(dense, 'pool must keep dense candidates reachable')
        self.assertTrue(plain, 'pool must keep plain/no-ornament candidates reachable')
        short_ids = panel.get('shortlist_ids') or []
        self.assertTrue(short_ids)
        self.assertLessEqual(len(short_ids), W.PANEL_SHORTLIST_LIMIT)
        by_id = {o['id']: o for o in opts}
        short_opts = [by_id[i] for i in short_ids]
        self.assertTrue(all(o.get('shortlisted') for o in short_opts))
        self.assertTrue(all(o.get('why_shown') for o in short_opts))
        self.assertGreaterEqual(len({o.get('source_track_id') for o in short_opts}), 2)
        self.assertGreaterEqual(len({o.get('role') for o in short_opts}), 2)
        self.assertGreaterEqual(len({o.get('shape') for o in short_opts}), 2)
        self.assertGreaterEqual(len({o.get('energy_label') for o in short_opts}), 2)
        all_ids = [o['id'] for o in opts]
        more_ids = panel.get('more_ids') or []
        self.assertEqual(sorted(short_ids + more_ids), sorted(all_ids))
        self.assertFalse(set(short_ids) & set(more_ids))
        text = W._choice_summary_report(rep, self.bank)
        self.assertLessEqual(len(text), W.CHOICE_SUMMARY_MAX_CHARS)
        self.assertIn('why=', text)
        self.assertIn('nat=', text)
        self.assertIn('--more', text)
        for oid in all_ids:
            self.assertIn(oid, text)
        more_text = W._choice_summary_report(rep, self.bank, show_more=True)
        self.assertLessEqual(len(more_text), W.CHOICE_SUMMARY_MAX_CHARS)
        for oid in all_ids:
            self.assertIn(oid, more_text)
        # full worksheet keeps complete payload, read-only, and deterministic
        self.assertNotIn('choice', json.dumps(rep, ensure_ascii=False).lower())
        rep2 = W.run_worksheet(doc, self.bank)
        self.assertEqual(json.dumps(rep, sort_keys=True, ensure_ascii=False),
                         json.dumps(rep2, sort_keys=True, ensure_ascii=False))

    def test_natural_start_parity_with_compiler_and_manual_override(self):
        doc = dict(base_doc(), scale_map='diatonic')
        rep = W.run_worksheet(doc, self.bank)
        panel = rep['phrase_cards']['panels'][0]
        opt = next(o for o in panel['options']
                   if all(s.get('natural_start_midi') is not None
                          and min(s.get('pitches') or [999]) >= rep['header']['min_midi']
                          and max(s.get('pitches') or [-999]) <= rep['header']['max_midi']
                          for s in o['segments']))
        for i, seg in enumerate(opt['segments']):
            self.assertEqual(seg.get('natural_start_basis'), 'diatonic_mapped')
            self.assertEqual(seg.get('natural_start_midi'), seg.get('pitches')[0])
            self.assertEqual(seg.get('natural_start_midi'), seg.get('mapped_pitches')[0])
            self.assertTrue(seg.get('scale_map', {}).get('applied'))
        # Legacy per-line phrase rows carry the same mapping truth.
        row_seg = rep['lines'][0]['phrase'][0]['segments'][0]
        self.assertIn('natural_start_midi', row_seg)
        # Compiler parity: using natural starts gives the same mapped starts.
        lines = []
        choices = []
        for i, seg in enumerate(opt['segments']):
            ldoc = doc['lines'][i]
            syl = abclib.syllabify_tokens(ldoc['lyrics'])
            extra = seg['n_notes'] - len(syl)
            positions = list(range(len(syl) + 1, len(syl) + extra + 1)) if extra else []
            lines.append({'line': i + 1, 'section': ldoc['section'], 'lyrics': ldoc['lyrics']})
            choices.append({
                'line': i + 1,
                'phrase': {'card': opt['id'], 'segment': i,
                           'start_midi': seg['natural_start_midi']},
                'melisma': {'positions': positions},
            })
        base = {'title': 'parity', 'meter': '4/4', 'key': 'D', 'scale_map': 'diatonic',
                'bpm': 80, 'lines': lines}
        plan, _meta = A.assemble_plan(base, {'lines': choices}, BANK_DIR)
        _text, man = PC.compile_plan(plan, BANK_DIR)
        for i, seg in enumerate(opt['segments']):
            sm = man['lines'][i]['transforms']['scale_map']
            self.assertEqual(sm.get('requested_start_midi'), seg['natural_start_midi'])
            self.assertEqual(sm.get('mapped_start_midi'), seg['natural_start_midi'])
        # Explicit other register is accepted; compiler records requested vs mapped.
        choice_override = json.loads(json.dumps({'lines': choices}, ensure_ascii=False))
        natural0 = opt['segments'][0]['natural_start_midi']
        override_start = natural0 + 2
        choice_override['lines'][0]['phrase']['start_midi'] = override_start
        plan2, _meta2 = A.assemble_plan(base, choice_override, BANK_DIR)
        self.assertEqual(plan2['lines'][0]['phrase']['start_midi'], override_start)
        _text2, man2 = PC.compile_plan(plan2, BANK_DIR)
        sm2 = man2['lines'][0]['transforms']['scale_map']
        self.assertEqual(sm2.get('requested_start_midi'), override_start)
        self.assertEqual(sm2.get('mapped_start_midi'), natural0)
        # Summary exposes natural start values.
        summ = W._summary_report(rep)
        self.assertIn('phrase_cards', summ)
        self.assertIn('natural_starts', summ['phrase_cards']['panels'][0]['options'][0])
        self.assertIn('nat=', W._choice_summary_report(rep, self.bank))

    def test_natural_start_legacy_and_mapping_unavailable(self):
        # Missing scale_map is honestly labeled legacy chromatic (source first pitch).
        rep = W.run_worksheet(base_doc(), self.bank)
        self.assertEqual(rep['header']['scale_map_source'], 'default_legacy')
        panel = rep['phrase_cards']['panels'][0]
        self.assertTrue(panel['options'])
        for opt in panel['options']:
            for seg in opt['segments']:
                self.assertEqual(seg['natural_start_basis'], 'chromatic_source')
                self.assertEqual(seg['natural_start_midi'], seg['source_pitches'][0])
        text = W._choice_summary_report(rep, self.bank)
        self.assertIn('default_legacy', text)
        self.assertIn('nat=', text)
        self.assertIn('changing it is allowed', text)
        # Mapping unavailable yields null with a short reason, never a guessed value.
        card = self.bank.by_id.get(opt['id'])
        self.assertIsInstance(card, dict)
        targets = [{'line': 1, 'syllable_count': 8},
                   {'line': 2, 'syllable_count': 10}]
        fake_info = {'mode': 'none', 'source_ok': True, 'target_ok': True,
                     'source_key': 'Fm', 'target_key': 'D'}
        with mock.patch.object(W.abclib, 'map_pitches_to_scale',
                               return_value=(None, fake_info)):
            mapped, info = W._map_segment_pitches(
                PC._phrase_segments(card)[0], 'Fm', 'diatonic', 'D')
            self.assertIsNone(mapped)
            self.assertEqual(info.get('reason'), 'mapping_failed')
            opt_bad, reason = W._panel_card_option(
                card, targets, scale_mode='diatonic', target_key='D',
                refs_dir=ROOT / 'refs', used_set=set())
        self.assertIsNone(reason)
        for seg in opt_bad['segments']:
            self.assertIsNone(seg['natural_start_midi'])
            self.assertEqual(seg['natural_start_basis'], 'unavailable')
            self.assertEqual(seg['natural_start_reason'], 'mapping_failed')

    def test_attached_same_track_answer_fields_and_summary(self):
        doc = dict(base_doc(), scale_map='diatonic')
        rep = W.run_worksheet(doc, self.bank)
        self.assertNotIn('instrument', rep)
        panel = rep['phrase_cards']['panels'][0]
        with_ans = [o for o in panel['options'] if isinstance(o.get('answer'), dict)]
        without = [o for o in panel['options'] if o.get('answer') is None]
        self.assertTrue(with_ans)
        self.assertTrue(without)
        for opt in with_ans:
            ans = opt['answer']
            card = self.bank.by_id.get(ans['id'])
            self.assertIsInstance(card, dict)
            self.assertEqual(card.get('unit_type'), 'instrument_phrase')
            self.assertEqual(ans.get('role'), 'answer')
            self.assertTrue(ans.get('same_track'))
            self.assertEqual(ans.get('source_track_id'), opt.get('source_track_id'))
            feat = card.get('features') or {}
            data = PC._instrument_card_timeline(card, 0)
            self.assertEqual(ans.get('n_bars'), data['n_bars'])
            self.assertEqual(ans.get('n_notes'), data['n_notes'])
            self.assertEqual(ans.get('rest_share'), data['rest_share'])
            self.assertEqual(ans.get('trailing_rest_16'), W._trailing_rest_16(data))
            self.assertEqual(ans.get('meter'), '4/4')
            self.assertEqual(ans.get('meter'), feat.get('meter'))
            self.assertEqual(ans.get('shape'), feat.get('shape'))
            self.assertIsInstance(ans.get('n_rests'), int)
            self.assertGreaterEqual(ans.get('n_rests'), 0)
            self.assertEqual(ans.get('placement_after_line'), panel.get('end_line'))
            self.assertTrue(ans.get('optional'))
            block = ans.get('instrument_block')
            self.assertEqual(block, {
                'role': 'answer',
                'after_line': panel.get('end_line'),
                'card': ans.get('id'),
                'start_midi': ans.get('natural_start_midi'),
            })
            # natural start is first mapped pitch of the answer excerpt
            mapped, _info = abclib.map_pitches_to_scale(
                ans['source_pitches'], ans['key'], rep['header']['key'])
            self.assertEqual(ans.get('natural_start_midi'), mapped[0])
            self.assertEqual(ans.get('natural_start_basis'), 'diatonic_mapped')
            self.assertEqual(ans.get('mapped_pitches'), mapped)
            others = ans.get('other_same_track_answer_ids') or []
            self.assertEqual(others, sorted(others))
            self.assertNotIn(ans['id'], others)
            for other_id in others:
                other = self.bank.by_id.get(other_id)
                self.assertIsInstance(other, dict)
                self.assertEqual((other.get('features') or {}).get('role'), 'answer')
                self.assertEqual(other.get('source_track_id'), opt.get('source_track_id'))
                self.assertEqual((other.get('features') or {}).get('meter'), '4/4')
        for opt in without:
            self.assertEqual(opt.get('answer_reason'), 'no_same_track_answer')
            self.assertEqual(opt.get('answer_options'), [])
        for opt in with_ans:
            answers = opt.get('answer_options') or []
            self.assertGreaterEqual(len(answers), 1)
            self.assertEqual(answers[0].get('id'), opt['answer'].get('id'))
            self.assertEqual([a.get('n_bars') for a in answers],
                             sorted({a.get('n_bars') for a in answers}))
            for a in answers:
                self.assertTrue(a.get('same_track'))
                self.assertEqual(a.get('source_track_id'), opt.get('source_track_id'))
                self.assertEqual(a.get('meter'), '4/4')
                self.assertEqual(a.get('placement_after_line'), panel.get('end_line'))
                block = a.get('instrument_block')
                self.assertEqual(block, {
                    'role': 'answer',
                    'after_line': panel.get('end_line'),
                    'card': a.get('id'),
                    'start_midi': a.get('natural_start_midi'),
                })
        text = W._choice_summary_report(rep, self.bank)
        shown_ans = [o for o in with_ans if o.get('shortlisted')]
        self.assertTrue(shown_ans)
        for opt in shown_ans:
            self.assertIn(opt['answer']['id'], text)
            for a in opt.get('answer_options') or []:
                self.assertIn(a['id'], text)
                if len(opt.get('answer_options') or []) >= 2:
                    self.assertIn(json.dumps(a['instrument_block'], ensure_ascii=False,
                                             separators=(',', ':')), text)
        self.assertIn('ans_bars=', text)
        self.assertIn('ans_nat=', text)
        self.assertIn('ans_tr=', text)
        self.assertIn('entry_rest_16', text)
        self.assertIn('ins_block=', text)
        self.assertIn('omission is valid', text)
        self.assertIn('never writes instrument', text)
        for opt in shown_ans:
            self.assertIn(json.dumps(opt['answer'].get('instrument_block'),
                                     ensure_ascii=False, separators=(',', ':')), text)
        more_text = W._choice_summary_report(rep, self.bank, show_more=True)
        for opt in with_ans:
            self.assertIn(opt['answer']['id'], more_text)
            for a in opt.get('answer_options') or []:
                self.assertIn(a['id'], more_text)
        summ = W._summary_report(rep)
        self.assertIn('phrase_cards', summ)
        self.assertIn('answer', summ['phrase_cards']['panels'][0]['options'][0])
        self.assertIn('answer_options', summ['phrase_cards']['panels'][0]['options'][0])
        self.assertIn('instrument_block',
                      summ['phrase_cards']['panels'][0]['options'][0]['answer'])
        self.assertNotIn('choice', json.dumps(rep, ensure_ascii=False).lower())
        self.assertNotIn('choices', rep)
        self.assertNotIn('instrument', rep)

    def test_answer_never_borrowed_from_another_track_or_wrong_meter(self):
        card = self.bank.by_id.get('ref_001:e01')
        self.assertIsInstance(card, dict)
        targets = [{'line': 1, 'syllable_count': 8},
                   {'line': 2, 'syllable_count': 10}]
        ans_card = self.bank.by_id.get('ip:ref_001:005')
        self.assertIsInstance(ans_card, dict)
        # only a different track's answer exists -> honest null, never borrowed
        opt, reason = W._panel_card_option(
            card, targets, scale_mode='diatonic', target_key='D',
            refs_dir=ROOT / 'refs', used_set=set(),
            answer_index={'some-other-track': [ans_card]}, meter='4/4')
        self.assertIsNone(reason)
        self.assertIsNone(opt['answer'])
        self.assertEqual(opt['answer_options'], [])
        self.assertEqual(opt['answer_reason'], 'no_same_track_answer')
        # same track but incompatible meter -> honest null with meter reason
        opt2, _ = W._panel_card_option(
            card, targets, scale_mode='diatonic', target_key='D',
            refs_dir=ROOT / 'refs', used_set=set(),
            answer_index={str(card.get('source_track_id')): [ans_card]}, meter='3/8')
        self.assertIsNone(opt2['answer'])
        self.assertEqual(opt2['answer_options'], [])
        self.assertEqual(opt2['answer_reason'], 'no_same_track_answer')
        # direct call with no answer index also does not invent an answer
        opt3, _ = W._panel_card_option(
            card, targets, scale_mode='diatonic', target_key='D',
            refs_dir=ROOT / 'refs', used_set=set(), meter='4/4')
        self.assertIsNone(opt3['answer'])
        self.assertEqual(opt3['answer_options'], [])
        self.assertEqual(opt3['answer_reason'], 'no_same_track_answer')

    def test_answer_options_span_distinct_lengths_and_stay_same_track(self):
        idx = W._instrument_answer_index(self.bank)
        track = None
        for candidate_track, cards in idx.items():
            lengths = set()
            for card in cards:
                try:
                    data = PC._instrument_card_timeline(card, 0)
                except Exception:  # noqa: BLE001
                    continue
                if str(data.get('meter')) == '4/4':
                    lengths.add(int(data.get('n_bars') or 0))
            if len(lengths) >= 3:
                track = candidate_track
                break
        self.assertIsNotNone(track)
        opt = {'id': 'test:option', 'source_track_id': track, 'panel_lines': [1, 2]}
        W._attach_same_track_answer(
            opt, answer_index=idx, meter='4/4', scale_mode='diatonic',
            target_key='D', scale_source='input')
        options = opt.get('answer_options') or []
        self.assertEqual(len(options), 3)
        bars = [a.get('n_bars') for a in options]
        self.assertEqual(bars, sorted(set(bars)))
        self.assertEqual(options[0].get('id'), opt['answer'].get('id'))
        for answer in options:
            card = self.bank.by_id.get(answer['id'])
            self.assertIsInstance(card, dict)
            data = PC._instrument_card_timeline(card, 0)
            self.assertEqual(answer.get('source_track_id'), track)
            self.assertEqual(answer.get('meter'), '4/4')
            self.assertEqual(answer.get('n_bars'), data.get('n_bars'))
            self.assertEqual(answer.get('placement_after_line'), 2)
            self.assertEqual(answer.get('instrument_block'), {
                'role': 'answer',
                'after_line': 2,
                'card': answer.get('id'),
                'start_midi': answer.get('natural_start_midi'),
            })
            self.assertNotIn(answer['id'], answer.get('other_same_track_answer_ids') or [])

    def test_reading_repeat_reuse_cues_and_literal_sections(self):
        doc = {
            'meter': '4/4', 'key': 'D', 'bpm': 80, 'scale_map': 'diatonic',
            'min_midi': 40, 'max_midi': 96, 'used': [],
            'design_order': [3, 1, 2, 4],
            'plan': {'climax_line': 3, 'calm_line': 1},
            'lines': [
                {'line': 1, 'section': 'verse', 'role': 'verse',
                 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا'},
                {'line': 2, 'section': 'verse', 'role': 'verse',
                 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدًا'},
                {'line': 3, 'section': 'return', 'role': 'return',
                 'lyrics': '  يَا   أَيُّهَا الْمُغْتَابُنَا '},
                {'line': 4, 'section': 'return', 'role': 'return',
                 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدًا'},
            ],
        }
        rep = W.run_worksheet(doc, self.bank)
        self.assertNotIn('instrument', rep)
        self.assertNotIn('choices', rep)
        header = rep['header']
        self.assertEqual(header.get('design_order'), [3, 1, 2, 4])
        self.assertEqual(header.get('climax_line'), 3)
        self.assertEqual(header.get('calm_line'), 1)
        reading = rep['reading']
        self.assertTrue(reading.get('literal_tags'))
        self.assertEqual(reading.get('design_order'), [3, 1, 2, 4])
        self.assertEqual(reading.get('climax_line'), 3)
        self.assertEqual(reading.get('calm_line'), 1)
        self.assertEqual(
            [(r['line'], r['section'], r['role']) for r in reading['sections_roles']],
            [(1, 'verse', 'verse'), (2, 'verse', 'verse'),
             (3, 'return', 'return'), (4, 'return', 'return')])
        groups = reading['repeat_groups']
        self.assertEqual([g['lines'] for g in groups], [[1, 3], [2, 4]])
        for g in groups:
            self.assertEqual(g['opportunity'], 'return/reuse opportunity')
            self.assertEqual(g['normalization'], 'whitespace_collapsed_exact')
            self.assertTrue(g['reuse_panels'])
            self.assertEqual(g['reuse_panels'][0]['panel'], 2)
            self.assertIn(1, g['reuse_panels'][0]['reuse_of_panels'])
        panels = rep['phrase_cards']['panels']
        self.assertEqual([p['panel'] for p in panels], [1, 2])
        self.assertFalse(panels[0]['reuse_options'])
        panel2 = panels[1]
        self.assertTrue(panel2['reuse_options'])
        self.assertEqual(panel2['reuse_of_panels'], [1])
        self.assertIn('return/reuse', panel2['reuse_reason'])
        self.assertEqual(panel2['reuse_option_ids'],
                         [o['id'] for o in panel2['reuse_options']])
        self.assertTrue(panel2['reuse_shortlist_ids'])
        for opt in panel2['reuse_options']:
            self.assertEqual(opt['reuse_of_panel'], 1)
            self.assertEqual(opt['reuse_from_lines'], [1, 2])
            self.assertEqual(opt['reuse_target_lines'], [3, 4])
            self.assertEqual(opt['panel_lines'], [3, 4])
            self.assertEqual([sg['target_line'] for sg in opt['segments']], [3, 4])
            if isinstance(opt.get('answer'), dict):
                self.assertEqual(opt['answer']['placement_after_line'], 4)
                self.assertEqual(opt['answer']['instrument_block']['after_line'], 4)
            for a in opt.get('answer_options') or []:
                self.assertEqual(a['placement_after_line'], 4)
                self.assertEqual(a['instrument_block']['after_line'], 4)
        # literal tags stay unchanged; no invented sections or forced returns
        self.assertEqual([(x['line'], x['section'], x['role']) for x in rep['lines']],
                         [(1, 'verse', 'verse'), (2, 'verse', 'verse'),
                          (3, 'return', 'return'), (4, 'return', 'return')])
        dumped = json.dumps(rep, ensure_ascii=False).lower()
        self.assertNotIn('motif_returns', dumped)
        self.assertNotIn('"chorus"', dumped)
        self.assertNotIn('choice', dumped)
        text = W._choice_summary_report(rep, self.bank)
        self.assertLessEqual(len(text), W.CHOICE_SUMMARY_MAX_CHARS)
        self.assertIn('literal sections/roles', text)
        self.assertIn('repeat group 1', text)
        self.assertIn('return/reuse opportunity', text)
        self.assertIn('REUSE earlier panel cards', text)
        self.assertIn('climax_line=3', text)
        more = W._choice_summary_report(rep, self.bank, show_more=True)
        self.assertLessEqual(len(more), W.CHOICE_SUMMARY_MAX_CHARS)
        for oid in panel2['reuse_option_ids']:
            self.assertIn(oid + ' ', more)
        summ = W._summary_report(rep)
        self.assertIn('reading', summ)
        self.assertEqual(summ['reading']['repeat_groups'][0]['lines'], [1, 3])
        self.assertTrue(summ['phrase_cards']['panels'][1]['reuse_options'])
        self.assertIn('reuse_reason', summ['phrase_cards']['panels'][1])

    def test_repeat_span_inside_larger_section_gets_exact_panels_and_reuse(self):
        l1 = 'يَا أَيُّهَا الْمُغْتَابُنَا'
        l2 = 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدَا'
        l3 = 'لَيْسَ الْجَمَالُ بِمِئْزَرٍ'
        l4 = 'وَإِذَا أَتَاكَ مِنَ الْجَمِيلِ مَذَمَّةٌ'
        doc = {
            'meter': '4/4', 'key': 'D', 'bpm': 80, 'scale_map': 'diatonic',
            'min_midi': 40, 'max_midi': 96, 'used': [],
            'lines': [
                {'line': 1, 'section': 'verse', 'role': 'verse', 'lyrics': l1},
                {'line': 2, 'section': 'verse', 'role': 'verse', 'lyrics': l2},
                {'line': 3, 'section': 'verse', 'role': 'verse', 'lyrics': l3},
                {'line': 4, 'section': 'verse', 'role': 'verse', 'lyrics': l4},
                {'line': 5, 'section': 'verse', 'role': 'verse', 'lyrics': l1},
                {'line': 6, 'section': 'verse', 'role': 'verse', 'lyrics': l2},
            ],
        }
        rep = W.run_worksheet(doc, self.bank)
        panels = rep['phrase_cards']['panels']
        self.assertEqual([p['lines'] for p in panels], [[1, 2], [3, 4], [5, 6]])
        later = panels[2]
        self.assertTrue(later['reuse_options'])
        self.assertEqual(later['reuse_of_panels'], [1])
        for opt in later['reuse_options']:
            self.assertEqual(len(opt.get('segments') or []), 2)
            self.assertEqual(opt.get('reuse_from_lines'), [1, 2])
            self.assertEqual(opt.get('reuse_target_lines'), [5, 6])
            self.assertEqual(opt.get('panel_lines'), [5, 6])
        self.assertFalse(panels[0]['reuse_options'])
        # The repeated span did not drag lines 3-4 into a mixed panel.
        self.assertEqual([p['lines'] for p in panels if p['panel'] == 2], [[3, 4]])
        # Non-repeat grouping still uses the existing section-aware rule.
        plain = W._panel_groups([
            {'line': i + 1, 'section': 'verse', 'lyrics': f'سطر {i + 1}'}
            for i in range(5)])
        self.assertEqual([[x['line'] for x in g] for g in plain], [[1, 2, 3], [4, 5]])

    def test_reading_no_repeat_has_no_false_opportunity_or_cues(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        reading = rep['reading']
        self.assertEqual(reading['repeat_groups'], [])
        self.assertEqual(
            [(r['line'], r['section'], r['role']) for r in reading['sections_roles']],
            [(1, 'verse', 'verse'), (2, 'verse', 'verse')])
        for cue in ('design_order', 'climax_line', 'calm_line'):
            self.assertNotIn(cue, reading)
            self.assertNotIn(cue, rep['header'])
        for panel in rep['phrase_cards']['panels']:
            self.assertEqual(panel['reuse_options'], [])
            self.assertEqual(panel['reuse_option_ids'], [])
            self.assertIsNone(panel['reuse_reason'])
        text = W._choice_summary_report(rep, self.bank)
        self.assertIn('repeat groups=-', text)
        self.assertNotIn('REUSE earlier panel cards', text)
        self.assertNotIn('choice', json.dumps(rep, ensure_ascii=False).lower())

    def test_section_return_opportunities_are_display_only_and_visible(self):
        doc = {
            'meter': '4/4', 'key': 'D', 'bpm': 80, 'scale_map': 'diatonic',
            'min_midi': 40, 'max_midi': 96, 'used': [], 'seed': 12345,
            'lines': [
                {'line': 1, 'section': 'verse', 'role': 'verse',
                 'lyrics': 'يَا أَيُّهَا الْمُغْتَابُنَا'},
                {'line': 2, 'section': 'verse', 'role': 'verse',
                 'lyrics': 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدًا'},
                {'line': 3, 'section': 'chorus', 'role': 'hook',
                 'lyrics': 'لَيْسَ الْجَمَالُ بِمِئْزَرٍ'},
                {'line': 4, 'section': 'chorus', 'role': 'hook',
                 'lyrics': 'وَإِذَا أَتَاكَ مِنَ الْجَمِيلِ مَذَمَّةٌ'},
            ],
        }
        rep = W.run_worksheet(doc, self.bank)
        reading = rep['reading']
        self.assertIn('return_policy', reading)
        ros = reading['return_opportunities']
        self.assertEqual(len(ros), 1)
        ro = ros[0]
        self.assertEqual(ro['panel'], 2)
        self.assertEqual(ro['lines'], [3, 4])
        self.assertEqual(ro['trigger'], ['chorus_or_hook'])
        self.assertEqual(ro['opportunity'], 'section return opportunity')
        self.assertIn(1, ro['source_panels'])
        self.assertTrue(ro['option_ids'])
        self.assertTrue(ro['shortlist_ids'])
        panels = rep['phrase_cards']['panels']
        self.assertEqual(panels[0]['return_options'], [])
        self.assertEqual(panels[0]['return_of_panels'], [])
        self.assertIsNone(panels[0]['return_reason'])
        p2 = panels[1]
        self.assertEqual(p2['reuse_options'], [])
        self.assertTrue(p2['return_options'])
        self.assertIn(1, p2['return_of_panels'])
        self.assertIn('optional', p2['return_reason'])
        self.assertIn('section-return', p2['return_reason'])
        self.assertEqual(p2['return_option_ids'],
                         [o['id'] for o in p2['return_options']])
        self.assertEqual(set(p2['return_shortlist_ids']),
                         set(ro['shortlist_ids']))
        for opt in p2['return_options']:
            self.assertEqual(opt['return_of_panel'], 1)
            self.assertEqual(opt['return_from_lines'], [1, 2])
            self.assertEqual(opt['return_target_lines'], [3, 4])
            self.assertEqual(opt['return_kind'], 'section_return_opportunity')
            self.assertEqual(opt['return_trigger'], ['chorus_or_hook'])
            self.assertIsNone(opt.get('reuse_of_panel'))
            self.assertEqual(opt['panel_lines'], [3, 4])
            self.assertEqual([sg['target_line'] for sg in opt['segments']], [3, 4])
            if isinstance(opt.get('answer'), dict):
                self.assertEqual(opt['answer']['placement_after_line'], 4)
                self.assertEqual(opt['answer']['instrument_block']['after_line'], 4)
        # Literal sections/roles stay unchanged and nothing is forced.
        self.assertEqual(
            [(x['line'], x['section'], x['role']) for x in rep['lines']],
            [(1, 'verse', 'verse'), (2, 'verse', 'verse'),
             (3, 'chorus', 'hook'), (4, 'chorus', 'hook')])
        summ = W._summary_report(rep)
        self.assertEqual(summ['reading']['return_opportunities'][0]['panel'], 2)
        self.assertTrue(summ['phrase_cards']['panels'][1]['return_options'])
        self.assertIn('return_reason', summ['phrase_cards']['panels'][1])
        # Normal/compact, readable fallback, and minimal summaries all show it.
        full = W._choice_summary_report(rep, self.bank)
        self.assertIn('RETURN section opportunity', full)
        self.assertIn('return_from=1', full)
        self.assertIn('# section return opportunity', W._choice_summary_report(
            rep, self.bank, max_chars=8000))
        self.assertIn('RETURN from_panels=[1]', W._choice_summary_report(
            rep, self.bank, max_chars=8000))
        minimal_txt = W._choice_summary_report(rep, self.bank, max_chars=5000)
        self.assertIn('minimal id index', minimal_txt)
        self.assertIn('# section return opportunity', minimal_txt)
        for oid in p2['return_option_ids']:
            self.assertIn(oid, minimal_txt)
        self.assertEqual(full, W._choice_summary_report(rep, self.bank))
        self.assertIn('return_option_keys',
                      W.SCHEMA['phrase_cards'])
        self.assertIn('return_opportunity_keys',
                      W.SCHEMA['reading'])

    def test_section_return_opportunities_keep_exact_reuse_and_other_triggers(self):
        l1 = 'يَا أَيُّهَا الْمُغْتَابُنَا'
        l2 = 'جَهْلًا بِنَا وَوُلِدْتَ عَبْدًا'
        exact_doc = {
            'meter': '4/4', 'key': 'D', 'bpm': 80, 'scale_map': 'diatonic',
            'min_midi': 40, 'max_midi': 96, 'used': [], 'seed': 12345,
            'lines': [
                {'line': 1, 'section': 'verse', 'role': 'verse', 'lyrics': l1},
                {'line': 2, 'section': 'verse', 'role': 'verse', 'lyrics': l2},
                {'line': 3, 'section': 'chorus', 'role': 'hook', 'lyrics': l1},
                {'line': 4, 'section': 'chorus', 'role': 'hook', 'lyrics': l2},
            ],
        }
        rep = W.run_worksheet(exact_doc, self.bank)
        self.assertEqual(rep['reading']['return_opportunities'], [])
        panel2 = rep['phrase_cards']['panels'][1]
        self.assertTrue(panel2['reuse_options'])
        self.assertEqual(panel2['return_options'], [])
        self.assertEqual(panel2['return_option_ids'], [])
        self.assertIsNone(panel2['return_reason'])
        # Returning section label and opening/intro labels are recognized literally.
        for section, role, trigger in (('verse', 'verse', 'returning_section_label'),
                                       ('intro', 'intro', 'opening_or_intro')):
            doc = {
                'meter': '4/4', 'key': 'D', 'bpm': 80, 'scale_map': 'diatonic',
                'min_midi': 40, 'max_midi': 96, 'used': [], 'seed': 12345,
                'lines': [
                    {'line': 1, 'section': 'verse', 'role': 'verse', 'lyrics': l1},
                    {'line': 2, 'section': 'verse', 'role': 'verse', 'lyrics': l2},
                    {'line': 3, 'section': 'bridge', 'role': 'bridge', 'lyrics': l1},
                    {'line': 4, 'section': 'bridge', 'role': 'bridge', 'lyrics': l2},
                    {'line': 5, 'section': section, 'role': role,
                     'lyrics': 'سَطْرٌ جَدِيدٌ هُنَا'},
                    {'line': 6, 'section': section, 'role': role,
                     'lyrics': 'وَكَلَامٌ آخَرُ أَيْضًا'},
                ],
            }
            rep2 = W.run_worksheet(doc, self.bank)
            ro2 = [x for x in rep2['reading']['return_opportunities']
                   if x['panel'] == 3]
            self.assertEqual(len(ro2), 1, (section, rep2['reading']))
            self.assertIn(trigger, ro2[0]['trigger'])
            self.assertTrue(rep2['phrase_cards']['panels'][2]['return_options'])

    def test_raw_duration_profile_hand_computed_real_cards_and_display_only(self):
        self.assertEqual(
            W._raw_duration_profile([1, 2, 2, 4, 1]),
            {'n_notes': 5, 'short16_share': 0.4, 'median_dur_16': 2})
        self.assertEqual(
            W._raw_duration_profile([1, 2, 3, 4]),
            {'n_notes': 4, 'short16_share': 0.25, 'median_dur_16': 2.5})
        self.assertEqual(
            W._raw_duration_profile([]),
            {'n_notes': 0, 'short16_share': None, 'median_dur_16': None})
        expected = {
            'ref_002:e04': {'n_notes': 71, 'short16_share': 0.6479,
                            'median_dur_16': 1},
            'ref_004:e49': {'n_notes': 58, 'short16_share': 0.569,
                            'median_dur_16': 1.0},
            'ref_005:e13': {'n_notes': 60, 'short16_share': 0.5833,
                            'median_dur_16': 1.0},
        }
        for cid, exp in expected.items():
            card = self.bank.by_id.get(cid)
            self.assertIsInstance(card, dict)
            segs = PC._phrase_segments(card)
            # recompute independently from raw durations
            durs = sorted(int(d) for seg in segs for d in (seg.get('durs_16') or []))
            n = len(durs)
            want = {
                'n_notes': n,
                'short16_share': round(sum(1 for d in durs if d <= 1) / n, 4),
                'median_dur_16': (durs[n // 2] if n % 2
                                  else (durs[n // 2 - 1] + durs[n // 2]) / 2.0),
            }
            self.assertEqual(want, exp)
            targets = [{'line': i + 1, 'syllable_count': 1}
                       for i in range(len(segs))]
            opt, reason = W._panel_card_option(
                card, targets, scale_mode='diatonic', target_key='D',
                refs_dir=ROOT / 'refs', used_set=set(), meter='4/4')
            self.assertIsNone(reason)
            self.assertEqual(opt.get('duration_profile'), exp)
            line = W._panel_option_line(opt, 0)
            self.assertIn(f"dn={exp['n_notes']}", line)
            self.assertIn(f"sn={exp['short16_share']:g}", line)
            self.assertIn(f"md={exp['median_dur_16']:g}", line)
            cline = W._panel_option_line_compact(opt, 1)
            self.assertIn(f"sn={exp['short16_share']:g}", cline)
        rep = W.run_worksheet(base_doc(), self.bank)
        panel = rep['phrase_cards']['panels'][0]
        # New display-only field did not enter signature/shortlist/order inputs.
        names = [x[0] for x in W._full_signature(panel['options'][0])]
        self.assertNotIn('duration_profile', names)
        self.assertEqual(panel['shortlist_ids'],
                         ['ref_094:e08', 'ref_051:e20', 'ref_043:e36', 'ref_157:e01'])
        self.assertIn('answer_options', W.SCHEMA['phrase_cards']['option_keys'])
        self.assertIn('answer_options_rule', W.SCHEMA['phrase_cards'])
        text = W._choice_summary_report(rep, self.bank)
        self.assertIn('# card duration raw facts: dn=notes', text)
        self.assertIn('sn=', text)
        self.assertIn('md=', text)
        self.assertIn('duration_profile', W.SCHEMA['phrase_cards']['option_keys'])
        self.assertIn('duration_profile',
                      W.SCHEMA['phrase_cards']['label_definitions'])

    def test_choice_summary_rich_panels_cap_keeps_every_id_and_is_deterministic(self):
        rep = W.run_worksheet(dict(base_doc(), scale_map='diatonic'), self.bank)
        src = rep['phrase_cards']['panels'][0]
        panels = []
        for pi in range(1, 13):
            panel = json.loads(json.dumps(src, ensure_ascii=False))
            panel['panel'] = pi
            panel['lines'] = [2 * pi - 1, 2 * pi]
            for opt in panel['options']:
                opt['id'] = f'p{pi}:{opt["id"]}'
                ans = opt.get('answer')
                if isinstance(ans, dict):
                    ans['id'] = f'p{pi}:{ans["id"]}'
                    if isinstance(ans.get('instrument_block'), dict):
                        ans['instrument_block']['card'] = ans['id']
                    if isinstance(ans.get('instrument_block'), dict):
                        ans['instrument_block']['after_line'] = 2 * pi
            panel['shortlist_ids'] = [f'p{pi}:{x}' for x in panel['shortlist_ids']]
            panel['more_ids'] = [f'p{pi}:{x}' for x in panel['more_ids']]
            if pi % 2 == 0:
                reuse_opts = []
                for idx, o in enumerate(panel['options'][:8]):
                    ro = json.loads(json.dumps(o, ensure_ascii=False))
                    ro['id'] = f'r{pi}:{idx}'
                    ro['reuse_of_panel'] = 1
                    ro['reuse_target_lines'] = [2 * pi - 1, 2 * pi]
                    ra = ro.get('answer')
                    if isinstance(ra, dict):
                        ra['id'] = f'r{pi}:a{idx}'
                        if isinstance(ra.get('instrument_block'), dict):
                            ra['instrument_block']['card'] = ra['id']
                            ra['instrument_block']['after_line'] = 2 * pi
                    reuse_opts.append(ro)
                panel['reuse_options'] = reuse_opts
                panel['reuse_option_ids'] = [o['id'] for o in reuse_opts]
                panel['reuse_shortlist_ids'] = [o['id'] for o in reuse_opts[:4]]
                panel['reuse_more_ids'] = [o['id'] for o in reuse_opts[4:]]
                panel['reuse_of_panels'] = [1]
                panel['reuse_reason'] = 'test reuse'
            panels.append(panel)
        rich = dict(rep, phrase_cards=dict(rep['phrase_cards'], panels=panels))
        all_ids = []
        for panel in panels:
            all_ids += [o['id'] for o in panel['options']]
            all_ids += [o['answer']['id'] for o in panel['options']
                        if isinstance(o.get('answer'), dict)]
            all_ids += [o['id'] for o in panel.get('reuse_options') or []]
            all_ids += [o['answer']['id'] for o in panel.get('reuse_options') or []
                        if isinstance(o.get('answer'), dict)]
        for show_more in (False, True):
            text = W._choice_summary_report(rich, self.bank, show_more=show_more)
            self.assertLessEqual(len(text), W.CHOICE_SUMMARY_MAX_CHARS)
            for oid in all_ids:
                self.assertIn(oid, text, (show_more, oid))
            self.assertEqual(
                text, W._choice_summary_report(rich, self.bank, show_more=show_more))
            # The readable intermediate fallback keeps compact facts for
            # shortlisted/reuse options and answers before the pure ID index.
            self.assertIn('shortened to stay under the cap', text)
            self.assertNotIn('minimal id index', text)
            self.assertIn('r=opening', text)
            self.assertIn('dn=37', text)
            first_ans = next(
                o['answer']['id'] for o in panels[0]['options']
                if o['id'] in panels[0]['shortlist_ids'] and isinstance(o.get('answer'), dict))
            self.assertIn(f'ans={first_ans}', text)
            self.assertIn('reuse_from=1', text)
            self.assertIn('ans=r2:a0', text)
            for panel in panels:
                for oid in panel['shortlist_ids']:
                    self.assertRegex(text, rf'(?m)^    - {re.escape(oid)} .*dn=')
            for panel in panels:
                for oid in panel.get('reuse_shortlist_ids') or []:
                    self.assertRegex(text, rf'(?m)^    - {re.escape(oid)} .*reuse_from=')
        # With a tiny cap even the compact facts cannot fit: the pure ID index
        # still keeps every ID and says explicitly why detail was dropped.
        tiny = W._choice_summary_report(rich, self.bank, max_chars=12000)
        self.assertLessEqual(len(tiny), 12000)
        self.assertIn('minimal id index', tiny)
        self.assertIn('exceeded the cap', tiny)
        for oid in all_ids:
            self.assertIn(oid, tiny)

    def test_phrase_cards_more_flag_and_schema(self):
        doc = base_doc()
        with tempfile.TemporaryDirectory(prefix='worksheet_more_', dir='/tmp/opencode') as tmp:
            td = Path(tmp)
            inp = td / 'input.json'
            inp.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = W.main(['--input', str(inp), '--allow-missing-briefs',
                             '--summary', '--brief', '--more'])
            self.assertEqual(rc, 0)
            text = buf.getvalue()
            self.assertLessEqual(len(text), W.CHOICE_SUMMARY_MAX_CHARS)
            rep = W.run_worksheet(doc, self.bank)
            panel = rep['phrase_cards']['panels'][0]
            for oid in panel['shortlist_ids'] + panel['more_ids']:
                self.assertIn(oid, text)
            # shortlist and more both carry descriptive fields in --more
            self.assertGreaterEqual(text.count('why='), len(panel['options']))
        self.assertIn('--more', W.SCHEMA['cli_flags'])
        self.assertIn('phrase_cards', W.SCHEMA['output_top_keys'])
        self.assertIn('phrase_cards', W.SCHEMA)
        self.assertIn('natural_start_midi', W.SCHEMA['phrase_cards']['segment_keys'])

    def test_choice_summary_cap_trims_previews_not_fields(self):
        rep = W.run_worksheet(base_doc(), self.bank)
        lines = []
        for i in range(22):
            for src in rep['lines']:
                line = json.loads(json.dumps(src, ensure_ascii=False))
                line['line'] = len(lines) + 1
                lines.append(line)
        big = dict(rep, lines=lines, n_lines=len(lines))
        text = W._choice_summary_report(big, self.bank)
        self.assertLessEqual(len(text), W.CHOICE_SUMMARY_MAX_CHARS)
        self.assertIn('pv=', text)
        huge = W._choice_summary_report(big, self.bank, max_chars=1)
        self.assertNotIn('pv=', huge)
        for field in ('r=', 'e=', 'k=', 'f=', 's=', 'fit=', 'len=', 'units=',
                      'st=', 'rg=', 'nr=', 'ed=', 'o=', 'cv=', 'v=', 'ir='):
            self.assertIn(field, huge)
        for line in rep['lines']:
            for kind in ('phrase', 'rhythm', 'contour', 'cadence'):
                self.assertIn(line[kind][0]['id'], huge)

    def test_bank_cache_roundtrip_invalidation_and_corruption(self):
        with tempfile.TemporaryDirectory(prefix='bank_cache_', dir='/tmp/opencode') as tmp:
            root = Path(tmp)
            bank_dir = root / 'bank'
            bank_dir.mkdir()
            cache_dir = root / 'cache'
            cards = bank_dir / 'cards.jsonl'
            card1 = {'id': 'phrase:one', 'unit_type': 'phrase', 'tier': 'A',
                     'ref': 'ref_001', 'features': {}, 'excerpt': 'X:1\nK:D\n'}
            cards.write_text(json.dumps(card1, ensure_ascii=False) + '\n', encoding='utf-8')
            env = {'LAHN_CACHE_DIR': str(cache_dir), 'LAHN_BANK_CACHE': '1'}
            with mock.patch.dict(os.environ, env, clear=False):
                b1 = R.Bank(bank_dir, split='all')
                self.assertEqual(list(b1.by_id), ['phrase:one'])
                caches = list(cache_dir.glob('*.pkl'))
                self.assertTrue(caches)
                b2 = R.Bank(bank_dir, split='all')
                self.assertEqual(list(b2.by_id), ['phrase:one'])
                for f in caches:
                    f.write_bytes(b'corrupt')
                b3 = R.Bank(bank_dir, split='all')
                self.assertEqual(list(b3.by_id), ['phrase:one'])
                card2 = dict(card1, id='phrase:two')
                cards.write_text(json.dumps(card1, ensure_ascii=False) + '\n'
                                 + json.dumps(card2, ensure_ascii=False) + '\n', encoding='utf-8')
                st = cards.stat().st_mtime_ns
                os.utime(cards, ns=(st + 1_000_000_000, st + 1_000_000_000))
                b4 = R.Bank(bank_dir, split='all')
                self.assertEqual(sorted(b4.by_id), ['phrase:one', 'phrase:two'])
            with mock.patch.dict(os.environ,
                                 {'LAHN_CACHE_DIR': str(cache_dir), 'LAHN_BANK_CACHE': '0'},
                                 clear=False):
                before = set(cache_dir.glob('*.pkl'))
                b5 = R.Bank(bank_dir, split='all')
                self.assertEqual(len(b5.by_id), 2)
                self.assertEqual(set(cache_dir.glob('*.pkl')), before)

    def test_source_key_cache_invalidates_on_file_change(self):
        with tempfile.TemporaryDirectory(prefix='source_key_', dir='/tmp/opencode') as tmp:
            refs = Path(tmp) / 'refs'
            refs.mkdir()
            ref = refs / 'ref_999.json'
            ref.write_text(json.dumps({'key': 'Dm'}), encoding='utf-8')
            card = {'unit_type': 'contour', 'ref': 'ref_999'}
            self.assertEqual(abclib.card_source_key(card, refs), 'Dm')
            ref.write_text(json.dumps({'key': 'Em'}), encoding='utf-8')
            st = ref.stat().st_mtime_ns
            os.utime(ref, ns=(st + 1_000_000_000, st + 1_000_000_000))
            self.assertEqual(abclib.card_source_key(card, refs), 'Em')

    def test_fast_scorers_match_full_scores(self):
        lib = R.Librarian(self.bank)
        needs = {
            'phrase': {'type': 'phrase', 'role': 'verse', 'energy': 0.55, 'n_syllables': 10},
            'contour': {'type': 'contour', 'role': 'verse', 'energy': 0.55, 'shape': 'arch', 'n_notes': 10},
            'rhythm_template': {'type': 'rhythm_template', 'meter': '4/4', 'n_syllables': 10,
                                'entry': 'offbeat', 'line_notes': 10},
            'cadence': {'type': 'cadence', 'role': 'verse', 'end_move': 'down', 'final_long': True},
        }
        for ut, need in needs.items():
            for card in self.bank.by_type[ut][:40]:
                full = lib._score_card(card, ut, need)
                fast = lib._score_card_fast(card, ut, need)
                self.assertEqual(full[0], fast[0], (ut, card.get('id')))
                self.assertEqual(full[3], fast[3], (ut, card.get('id')))
                self.assertTrue(fast[4])


if __name__ == '__main__':
    unittest.main()
