#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deterministic artifact measurements for the v0.8.0 hypothesis investigation.

No model, no network, no session text. Reads one or more session workspaces
(plan/choices/worksheet/manifest/work.abc/score.abc/.lahn trace) and writes
per-session numbers for H1-H9 and R1-R4.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import statistics
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NOTE_RE = re.compile(r"(\^\^|__|\^|_|=)?([A-Ga-gzZ])([,']*)(\d*)(-?)")
LINE_PROV_RE = re.compile(r"^% provenance: line (\d+):")
REFRAIN_LINES = [5, 6, 7, 8, 29, 30, 31, 32]


def _money_stats(vals):
    vals = sorted(vals)
    if not vals:
        return None
    return {
        "n": len(vals),
        "mean": round(sum(vals) / len(vals), 2),
        "min": vals[0],
        "max": vals[-1],
        "median": vals[len(vals) // 2] if len(vals) % 2 else round((vals[len(vals) // 2 - 1] + vals[len(vals) // 2]) / 2, 2),
    }


def _load(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def session_paths(session_dir: Path):
    work = session_dir / 'work' if (session_dir / 'work' / 'plan.json').exists() else session_dir
    score = session_dir / 'score.abc'
    if not score.exists():
        score = work / 'score.abc'
    sidecar = session_dir / 'score.sidecar.json'
    if not sidecar.exists():
        sidecar = work / 'score.sidecar.json'
    return {
        'root': session_dir,
        'work': work,
        'plan': work / 'plan.json',
        'plan_assembled': work / 'plan_002.json',
        'choices': work / 'choices.json',
        'worksheet': work / 'worksheet.json',
        'manifest': work / 'manifest.json',
        'work_abc': work / 'work.abc',
        'score_abc': score,
        'sidecar': sidecar,
        'tool_trace_jsonl': work / '.lahn' / 'tool_trace.jsonl',
        'input': session_dir / 'ajam_f9cb7bf5.txt',
    }


def parse_work_lines(path: Path):
    """Return [{line, bars: [[(is_rest, dur_ticks_32, letter, text)]]}] from work.abc."""
    blocks = []
    cur = None
    for raw in path.read_text(encoding='utf-8').splitlines():
        m = LINE_PROV_RE.match(raw)
        if m:
            cur = {'line': int(m.group(1)), 'music': []}
            blocks.append(cur)
            continue
        if cur is not None:
            if raw.startswith('w:'):
                cur = None
                continue
            if raw.startswith('%') or not raw.strip():
                continue
            if '|' in raw and not raw.startswith(('V:', 'X:', 'T:', 'M:', 'L:', 'Q:', 'K:')):
                cur['music'].append(raw)
    out = []
    for b in blocks:
        bars = []
        for ml in b['music']:
            for bar in ml.split('|'):
                if not bar.strip():
                    continue
                ev = []
                for m in NOTE_RE.finditer(bar):
                    acc, letter, octs, dur, tie = m.groups()
                    d = int(dur) if dur else 1
                    if letter == 'Z' and not dur:
                        d = 32
                    ev.append({'rest': letter in ('z', 'Z'), 'dur': d, 'letter': letter, 'text': m.group(0)})
                if ev:
                    bars.append(ev)
        out.append({'line': b['line'], 'bars': bars})
    return out


def orphan_bars(blocks):
    """Bars with 1-2 notes followed by a rest of half a bar (>=16 ticks_32) or more."""
    orphan = []
    for b in blocks:
        for i, ev in enumerate(b['bars']):
            notes = [e for e in ev if not e['rest']]
            if not notes:
                continue
            trail = 0
            for e in reversed(ev):
                if e['rest']:
                    trail += e['dur']
                else:
                    break
            if 1 <= len(notes) <= 2 and trail >= 16:
                orphan.append({
                    'line': b['line'], 'bar_index': i, 'is_last_bar': i == len(b['bars']) - 1,
                    'notes': len(notes), 'trailing_rest_ticks_32': trail,
                })
    return orphan


def interval_runs(pitches, length):
    iv = [b - a for a, b in zip(pitches, pitches[1:])]
    wins = [tuple(iv[i:i + length]) for i in range(max(0, len(iv) - length + 1))]
    seen = set()
    repeated = 0
    for w in wins:
        if w in seen:
            repeated += 1
        else:
            seen.add(w)
    return {'window_len': length, 'windows': len(wins), 'repeated': repeated}


def find_pattern(pitches, pat):
    iv = [b - a for a, b in zip(pitches, pitches[1:])]
    for i in range(max(0, len(iv) - len(pat) + 1)):
        if iv[i:i + len(pat)] == pat:
            return i
    return None


def parse_ins(path: Path):
    """Count notes and bars in V: Ins voice of a YuE2 score."""
    text = path.read_text(encoding='utf-8')
    in_ins = False
    notes = 0
    bars = 0
    rest_bars = 0
    for raw in text.splitlines():
        if raw.startswith('V:'):
            in_ins = raw.split()[1] == 'Ins' if len(raw.split()) > 1 else False
            continue
        if not in_ins or raw.startswith('%') or not raw.strip():
            continue
        if '|' in raw:
            for bar in raw.split('|'):
                if not bar.strip():
                    continue
                bars += 1
                tokens = [t for t in NOTE_RE.finditer(bar) if t.group(2) not in ('z', 'Z')]
                if not tokens:
                    rest_bars += 1
                notes += len(tokens)
    return {'bars': bars, 'rest_bars': rest_bars, 'notes': notes}


def count_refs_with_ins(skill_root: Path):
    refs = skill_root / 'refs'
    if not refs.is_dir():
        return None
    n = 0
    total = 0
    for f in sorted(refs.glob('*.abc')):
        total += 1
        in_ins = False
        has = False
        for raw in f.read_text(encoding='utf-8', errors='replace').splitlines():
            if raw.startswith('V:'):
                in_ins = len(raw.split()) > 1 and raw.split()[1] == 'Ins'
                continue
            if in_ins and '|' in raw and re.search(r'[A-Ga-g]', raw):
                has = True
                break
        if has:
            n += 1
    return {'refs_total': total, 'refs_with_ins_notes': n}


def review_summary(skill_root: Path, paths: dict):
    review = skill_root / 'scripts' / 'review.py'
    if not review.exists() or not paths['work_abc'].exists() or not paths['score_abc'].exists():
        return None
    with tempfile.TemporaryDirectory(prefix='artrev_', dir='/tmp/opencode') as tmp:
        out = Path(tmp) / 'review.json'
        cmd = [
            'python3', str(review), '--work', str(paths['work_abc']), '--score', str(paths['score_abc']),
            '--plan', str(paths['plan_assembled']), '--out', str(out), '--compact',
        ]
        if paths['sidecar'].exists():
            cmd.extend(['--sidecar', str(paths['sidecar'])])
        env = dict(os.environ)
        env['LAHN_TRACE_LOG'] = 'off'
        cp = subprocess.run(cmd, capture_output=True, text=True, timeout=180, env=env)
        if cp.returncode not in (0, 1) or not out.exists():
            return {'error': (cp.stderr or cp.stdout)[:500], 'exit': cp.returncode}
        d = _load(out)
        wr = d.get('work_report') or {}
        cg = d.get('copy_guard') or {}
        return {
            'advisory_codes': d.get('advisory_codes'),
            'work_status': wr.get('status'),
            'work_exit': wr.get('exit_code'),
            'work_warning_codes': [w.get('code') for w in (wr.get('warnings') or [])],
            'work_metrics': {k: wr.get('metrics', {}).get(k) for k in (
                'n_notes', 'n_bars', 'n_lines', 'midi_min', 'midi_max', 'range_semitones',
                'downbeat_line_starts', 'melisma_end_line_share')},
            'copy_guard_matches': len(cg.get('matches') or []),
            'plan_review_warning_codes': [w.get('code') for w in ((d.get('plan_review') or {}).get('warnings') or [])],
        }


def load_used_cards(card_ids):
    out = {}
    for bankfile in [REPO / 'bank' / 'cards.jsonl', REPO / 'bank' / 'cards_c.jsonl']:
        if not bankfile.exists():
            continue
        with bankfile.open(encoding='utf-8') as f:
            for line in f:
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if rec.get('id') in card_ids:
                    out[rec['id']] = {
                        'id': rec.get('id'), 'unit_type': rec.get('unit_type'), 'tier': rec.get('tier'),
                        'ref': rec.get('ref'), 'section_type': rec.get('section_type'), 'role': rec.get('role'),
                        'n_lines': rec.get('n_lines'), 'features': rec.get('features'),
                        'excerpt': rec.get('excerpt'),
                    }
    return out


def measure_session(label: str, session_dir: Path, skill_root: Path, used_cards_dir=None, run_review=True):
    paths = session_paths(session_dir)
    plan = _load(paths['plan'])
    plan2 = _load(paths['plan_assembled'])
    choices = _load(paths['choices'])
    manifest = _load(paths['manifest'])
    lines = plan2['lines']
    ml = {x['line']: x for x in manifest['lines']}
    summary = manifest.get('summary', {})
    design = plan2.get('plan') or plan.get('plan') or {}

    # H1 — phrase card use/reuse
    blocks = []
    cur = None
    for l in lines:
        if 'phrase' in l:
            cid = l['phrase'].get('card')
            seg = int(l['phrase'].get('segment', 0))
            if cur and cur['card'] == cid and seg == cur['segments'][-1] + 1:
                cur['segments'].append(seg)
                cur['lines'].append(l['line'])
            else:
                cur = {'card': cid, 'segments': [seg], 'lines': [l['line']]}
                blocks.append(cur)
        else:
            cur = None
    card_counts = Counter(b['card'] for b in blocks)
    repeated_cards = {k: v for k, v in card_counts.items() if v > 1}
    # chorus pairs (refrain lines 5-8 and 29-32)
    chorus_pairs = []
    for a, b in zip(REFRAIN_LINES[:4], REFRAIN_LINES[4:]):
        pa, pb = ml[a]['pitches'], ml[b]['pitches']
        chorus_pairs.append({
            'lines': [a, b], 'notes': [len(pa), len(pb)], 'identical_pitches': pa == pb,
            'identical_rhythm': ml[a]['durs_16'] == ml[b]['durs_16'],
        })
    h1 = {
        'phrase_lines': sum(len(b['lines']) for b in blocks),
        'non_phrase_lines': [l['line'] for l in lines if 'phrase' not in l],
        'free_lines': sum(1 for l in lines if 'free' in l),
        'phrase_blocks': len(blocks),
        'unique_phrase_cards': len(card_counts),
        'reused_cards': repeated_cards,
        'all_blocks': [{'card': b['card'], 'lines': b['lines'], 'segments': b['segments']} for b in blocks],
        'chorus_pairs': chorus_pairs,
        'chorus_sections_identical': all(p['identical_pitches'] and p['identical_rhythm'] for p in chorus_pairs),
    }

    # H2 — song-level intent vs notes
    motif_card = design.get('motif_card')
    return_lines = design.get('motif_return_lines') or []
    if label == 'A':
        pat = [0, -2, -1, -2]  # E-E-D-C#-B intervals from declared motif
    elif label == 'B':
        pat = [2, 2, 0]  # mt:00727 steps +2,+2,0
    else:
        pat = None
    motif_matches = []
    all_match_lines = []
    if pat is not None:
        for x in manifest['lines']:
            if find_pattern(x['pitches'], pat) is not None:
                all_match_lines.append(x['line'])
        for ln in return_lines:
            motif_matches.append({'line': ln, 'match': find_pattern(ml[ln]['pitches'], pat) is not None})
    explicit_phrase_edits = []
    for l in lines:
        if 'phrase' in l:
            extra = {k: v for k, v in l['phrase'].items() if k not in ('card', 'segment', 'start_midi')}
            if extra:
                explicit_phrase_edits.append({'line': l['line'], 'keys': sorted(extra)})
    h2 = {
        'blueprint_declared': bool(plan2.get('provenance') or design),
        'motif_card': motif_card,
        'declared_return_lines': return_lines,
        'manifest_motif_returns_entries': len((manifest.get('plan') or {}).get('motif_returns') or []),
        'motif_matches': motif_matches,
        'all_lines_matching_motif_pattern': all_match_lines,
        'return_lines_all_match': bool(motif_matches) and all(m['match'] for m in motif_matches),
        'explicit_phrase_edit_lines': explicit_phrase_edits,
    }

    # H3 — scaffold vs final sources
    scaffold_slots = Counter()
    for l in plan['lines']:
        if 'phrase' in l:
            scaffold_slots['phrase'] += 1
        else:
            scaffold_slots['rhythm'] += 1
            scaffold_slots['contour'] += 1
            if l.get('melisma') is not None:
                scaffold_slots['melisma_slot'] += 1
    final_sources = Counter()
    for l in lines:
        if 'phrase' in l:
            final_sources['phrase'] += 1
        elif 'free' in l:
            final_sources['free'] += 1
        else:
            final_sources['parts'] += 1
    h3 = {
        'scaffold_line_keys': sorted(plan['lines'][0].keys()),
        'scaffold_slots': dict(scaffold_slots),
        'scaffold_has_phrase_slot': any('phrase' in l for l in plan['lines']),
        'final_line_sources': dict(final_sources),
        'phrase_line_share': summary.get('phrase_line_share'),
        'phrase_lines': summary.get('phrase_lines'),
    }

    # H4 — variation pressure / repeated runs / warnings
    pitches = [p for x in manifest['lines'] for p in x['pitches']]
    h4 = {
        'repeated_interval_runs': [interval_runs(pitches, 8), interval_runs(pitches, 12)],
        'manifest_warnings': manifest.get('warnings'),
        'motif_returns_durations_note': None,
    }
    # do motif matches have different duration sequences? compare matched windows
    if pat is not None:
        dur_sets = []
        for ln in return_lines:
            x = ml[ln]
            iv = [b - a for a, b in zip(x['pitches'], x['pitches'][1:])]
            for i in range(max(0, len(iv) - len(pat) + 1)):
                if iv[i:i + len(pat)] == pat:
                    dur_sets.append(tuple(x['durs_16'][i:i + len(pat) + 1]))
                    break
        h4['motif_returns_durations_note'] = {
            'matched': len(dur_sets), 'distinct_duration_patterns': len(set(dur_sets)),
            'same_as_first': sum(1 for d in dur_sets if d == dur_sets[0]) if dur_sets else 0,
        }
    rev = review_summary(skill_root, paths) if run_review else None
    h4['review'] = rev

    # H5 — closed bars / padding
    pad_rows = []
    for x in manifest['lines']:
        ent = (x.get('transforms') or {}).get('entry_rest_16') or 0
        total = ent + sum(x['durs_16'])
        pad = (-total) % 16
        pad_rows.append({'line': x['line'], 'units': total, 'padding_units': pad})
    blocks_abc = parse_work_lines(paths['work_abc'])
    total_bars = sum(len(b['bars']) for b in blocks_abc)
    orphan = orphan_bars(blocks_abc)
    h5 = {
        'trailing_padding_share': summary.get('trailing_padding_share'),
        'trailing_padding_ticks_32': summary.get('trailing_padding_ticks_32'),
        'sum_line_padding_units_16': sum(r['padding_units'] for r in pad_rows),
        'lines_with_padding': sum(1 for r in pad_rows if r['padding_units'] > 0),
        'total_bars': total_bars,
        'orphan_tail_bars': len(orphan),
        'orphan_at_line_end': sum(1 for o in orphan if o['is_last_bar']),
        'orphan_mid_line': sum(1 for o in orphan if not o['is_last_bar']),
        'orphan_lines': [o['line'] for o in orphan],
        'orphan_detail': orphan,
        'cross_line_ties': 0,  # lines are rendered independently; parser blocks never share a bar
    }

    # H6 — melisma placement
    total_mel = 0
    lines_with_mel = 0
    last1 = last2 = 0
    rels = []
    for l in lines:
        pos = (l.get('melisma') or {}).get('positions') or []
        if pos:
            lines_with_mel += 1
        total_mel += len(pos)
        n = ml[l['line']]['n_notes']
        for p in pos:
            rel = (p - 1) / (n - 1) if n > 1 else 0.0
            rels.append(rel)
            if p == n:
                last1 += 1
            if p >= n - 1:
                last2 += 1
    rs = sorted(rels)
    def _pct(q):
        if not rs:
            return None
        return round(rs[min(len(rs) - 1, int(round(q * (len(rs) - 1))))], 3)
    h6 = {
        'melisma_total': total_mel,
        'lines_with_melisma': lines_with_mel,
        'last_note_share': round(last1 / total_mel, 4) if total_mel else None,
        'last_two_notes_share': round(last2 / total_mel, 4) if total_mel else None,
        'mean_relative_position': round(sum(rels) / len(rels), 3) if rels else None,
        'relative_quartiles': [_pct(0.25), _pct(0.5), _pct(0.75)],
        'bins': {name: sum(1 for r in rels if lo <= r < hi) for name, lo, hi in [
            ('0.0-0.2', 0.0, 0.2), ('0.2-0.4', 0.2, 0.4), ('0.4-0.6', 0.4, 0.6),
            ('0.6-0.8', 0.6, 0.8), ('0.8-1.0', 0.8, 1.0001)]},
    }

    # H7 — tool trace / review usage
    trace = []
    if paths['tool_trace_jsonl'].exists():
        for raw in paths['tool_trace_jsonl'].read_text(encoding='utf-8').splitlines():
            if raw.strip():
                trace.append(json.loads(raw))
    trace_summary = {
        'n_calls': len(trace),
        'by_script': dict(Counter(t.get('script') for t in trace)),
        'nonzero_exits': [{'script': t.get('script'), 'exit': t.get('exit'), 'args': (t.get('args') or '')[:200]}
                          for t in trace if t.get('exit') not in (0, None)],
        'review_py_calls': sum(1 for t in trace if t.get('script') == 'review.py'),
        'full_check_calls': sum(1 for t in trace if t.get('script') == 'check.py' and '--gate' not in (t.get('args') or '')),
    }
    h7 = {
        'tool_trace': trace_summary,
        'review_run_by_agent': trace_summary['review_py_calls'] > 0,
        'full_check_run_by_agent': trace_summary['full_check_calls'] > 0,
        'post_join_review': plan2.get('post_join_review') or plan.get('post_join_review'),
    }

    # H8 — instrument voice silence
    ins = parse_ins(paths['score_abc'])
    refs_ins = count_refs_with_ins(skill_root)
    h8 = {
        'score_ins': ins,
        'refs_ins': refs_ins,
        'skill_root_has_refs': refs_ins is not None,
    }

    # H9 — section registers
    secblocks = []
    for l in lines:
        sec = l.get('section')
        if not secblocks or secblocks[-1][0] != sec:
            secblocks.append([sec, []])
        secblocks[-1][1].append(l['line'])
    sections = []
    verse_max = chorus_max = intro_mean = outro_mean = None
    verse_maxes, chorus_maxes = [], []
    for sec, ls in secblocks:
        ps = [p for ln in ls for p in ml[ln]['pitches']]
        st = _money_stats(ps)
        st.update({'section': sec, 'first_line': ls[0], 'last_line': ls[-1]})
        sections.append(st)
        if sec == 'verse':
            verse_maxes.append(st['max'])
        if sec == 'chorus':
            chorus_maxes.append(st['max'])
        if sec == 'intro':
            intro_mean = st['mean']
        if sec == 'outro':
            outro_mean = st['mean']
    all_notes = [(x['line'], x.get('section'), p) for x in manifest['lines'] for p in x['pitches']]
    gmax = max(p for _, _, p in all_notes)
    max_lines = sorted({ln for ln, _, p in all_notes if p == gmax})
    h9 = {
        'sections': sections,
        'declared_climax_line': design.get('climax_line'),
        'declared_calm_line': design.get('calm_line'),
        'global_max_midi': gmax,
        'global_max_lines': max_lines,
        'global_max_sections': sorted({s for _, s, p in all_notes if p == gmax}),
        'chorus_max': max(chorus_maxes) if chorus_maxes else None,
        'verse_max': max(verse_maxes) if verse_maxes else None,
        'intro_mean': intro_mean,
        'outro_mean': outro_mean,
        'climax_line_contains_global_max': (design.get('climax_line') in max_lines) if design.get('climax_line') else None,
    }

    # R2 — intro/style prompt
    style_prompt = ''
    tags = []
    if paths['input'].exists():
        text_in = paths['input'].read_text(encoding='utf-8')
        style_prompt = text_in.split('Lyrics:')[0].strip()
        tags = re.findall(r'\[([^\]]+)\]', text_in)
    intro_lines = [l['line'] for l in lines if l.get('section') == 'intro']
    intro_bars = 0
    for ln in intro_lines:
        x = ml[ln]
        ent = (x.get('transforms') or {}).get('entry_rest_16') or 0
        total = ent + sum(x['durs_16'])
        intro_bars += math.ceil(total / 16) if total else 0
    first_ent = (ml[1].get('transforms') or {}).get('entry_rest_16') or 0
    bpm = summary.get('bpm') or design.get('bpm') or 0
    r2 = {
        'style_prompt_instrument_words': [w for w in ('guitar', 'oud', 'bass', 'rhythm', 'orchestral', 'choir', 'backing vocals', 'drums')
                                          if w in style_prompt.lower()],
        'poem_sections': tags,
        'intro_lines': intro_lines,
        'intro_bars': intro_bars,
        'first_line_entry_rest_16': first_ent,
        'first_vocal_onset_seconds': round(first_ent * (60.0 / bpm) / 4.0, 2) if bpm else None,
    }

    # R3 — card factors (chosen; no listening)
    card_ids = {b['card'] for b in blocks}
    used = load_used_cards(card_ids)
    feats = [v.get('features') or {} for v in used.values()]
    def _avg(key):
        xs = [f.get(key) for f in feats if isinstance(f.get(key), (int, float))]
        return round(sum(xs) / len(xs), 3) if xs else None
    r3 = {
        'chosen_card_count': len(card_ids),
        'used_cards_resolved': len(used),
        'mean_n_lines': _avg('n_lines'), 'mean_n_notes': _avg('n_notes'),
        'mean_n_melisma': _avg('n_melisma'), 'mean_range_semitones': _avg('range_semitones'),
        'mean_leap_gt4_share': _avg('leap_gt4_share'),
        'worksheet_phrase_candidates_refrain': None,
        'memorable_requires_listening': True,
    }
    if paths['worksheet'].exists():
        ws = _load(paths['worksheet'])
        ws_lines = {x['line']: x for x in ws.get('lines', [])}
        offer = []
        for ln in REFRAIN_LINES:
            wl = ws_lines.get(ln) or {}
            phr = wl.get('phrase') or []
            offer.append({'line': ln, 'phrase_candidates': len(phr) if isinstance(phr, list) else None})
        r3['worksheet_phrase_candidates_refrain'] = offer
    if used_cards_dir is not None:
        outdir = Path(used_cards_dir)
        outdir.mkdir(parents=True, exist_ok=True)
        (outdir / f'used_cards_{label}.json').write_text(
            json.dumps({'session': label, 'cards': used}, ensure_ascii=False, indent=1), encoding='utf-8')

    # R4 — phrase vs explicit
    r4 = {
        'phrase_line_share': summary.get('phrase_line_share'),
        'phrase_lines': summary.get('phrase_lines'),
        'full_bank_lines': summary.get('full_bank_lines'),
        'partial_bank_lines': summary.get('partial_bank_lines'),
        'free_lines': summary.get('free_lines'),
        'bank_note_share': summary.get('bank_note_share'),
    }

    meta = {
        'session': label,
        'session_dir': str(session_dir),
        'work_dir': str(paths['work']),
        'input_sha256': None,
        'score_exists': paths['score_abc'].exists(),
        'source_files': ['plan.json', 'plan_002.json', 'choices.json', 'manifest.json', 'work.abc', 'score.abc', 'sidecar'],
    }
    import hashlib
    if paths['input'].exists():
        meta['input_sha256'] = hashlib.sha256(paths['input'].read_bytes()).hexdigest()
    summary_meta = {
        'bpm': summary.get('bpm'), 'key': manifest.get('key') or plan2.get('key'),
        'meter': manifest.get('meter') or plan2.get('meter'),
        'n_lines': summary.get('n_lines'),
        'nominal_duration_s': summary.get('nominal_duration_s'),
        'total_ticks_32': summary.get('total_ticks_32'),
        'rest_share_estimate': summary.get('rest_share_estimate'),
        'manifest_warnings': manifest.get('warnings'),
        'phrase_line_share': summary.get('phrase_line_share'),
        'trailing_padding_share': summary.get('trailing_padding_share'),
        'fit_cycle_counts': summary.get('fit_cycle_counts'),
    }
    return {
        'meta': meta, 'summary': summary_meta,
        'H1': h1, 'H2': h2, 'H3': h3, 'H4': h4, 'H5': h5, 'H6': h6,
        'H7': h7, 'H8': h8, 'H9': h9, 'R2': r2, 'R3': r3, 'R4': r4,
    }


def render_markdown(results):
    labels = list(results.keys())
    if len(labels) == 1:
        title = '# فحص المخرجات — جلسة v0.8.0 (بلا قراءة جلسة)'
        source = '**مصدر الأرقام:** `tools/artifact_checks.py` على مخرجات هذه الجلسة فقط؛ `artifact_metrics.json` هو الأصل الرقمي. لم يُقرأ نص الجلسة ولا التفكير.'
    else:
        title = '# فحص المخرجات — جلستا v0.8.0 (بلا قراءة جلسة)'
        source = '**مصدر الأرقام:** `tools/artifact_checks.py` على مخرجات `dsl_01` (A) و`dsl_02` (B)؛ `artifact_metrics.json` هو الأصل الرقمي. لم يُقرأ نص الجلسة ولا التفكير.'
    lines = [
        title,
        '',
        source,
        '',
        '## جدول موجز',
        '',
        '| المقياس | ' + ' | '.join(labels) + ' |',
        '|---|' + '|'.join('---:' for _ in labels) + '|',
    ]
    def g(r, *keys):
        cur = r
        for k in keys:
            if not isinstance(cur, dict):
                return None
            cur = cur.get(k)
        return cur
    rows = [
        ('BPM / key', lambda r: f"{r['summary']['bpm']} / {r['summary']['key']}"),
        ('lines / nominal duration (s)', lambda r: f"{r['summary']['n_lines']} / {r['summary']['nominal_duration_s']}"),
        ('phrase lines / share', lambda r: f"{r['H3']['phrase_lines']} / {r['summary']['phrase_line_share']}"),
        ('final line sources', lambda r: json.dumps(r['H3']['final_line_sources'], ensure_ascii=False)),
        ('phrase blocks / unique cards / reused', lambda r: f"{r['H1']['phrase_blocks']} / {r['H1']['unique_phrase_cards']} / {r['H1']['reused_cards']}"),
        ('chorus sections identical', lambda r: r['H1']['chorus_sections_identical']),
        ('motif declared / match / all matching', lambda r: f"{len(r['H2']['declared_return_lines'])} / {r['H2']['return_lines_all_match']} / {r['H2']['all_lines_matching_motif_pattern']}"),
        ('manifest motif_returns entries', lambda r: r['H2']['manifest_motif_returns_entries']),
        ('explicit phrase edits lines', lambda r: len(r['H2']['explicit_phrase_edit_lines'])),
        ('repeated runs 8 / 12 (windows, repeated)', lambda r: '; '.join(f"{x['windows']},{x['repeated']}" for x in r['H4']['repeated_interval_runs'])),
        ('review warning codes', lambda r: json.dumps((r['H4'].get('review') or {}).get('work_warning_codes'), ensure_ascii=False)),
        ('copy guard matches', lambda r: (r['H4'].get('review') or {}).get('copy_guard_matches')),
        ('trailing padding share / ticks', lambda r: f"{r['H5']['trailing_padding_share']} / {r['H5']['trailing_padding_ticks_32']}"),
        ('orphan tail bars total / line-end / mid', lambda r: f"{r['H5']['orphan_tail_bars']} / {r['H5']['orphan_at_line_end']} / {r['H5']['orphan_mid_line']}"),
        ('melisma total / lines / last-note / last-two', lambda r: f"{r['H6']['melisma_total']} / {r['H6']['lines_with_melisma']} / {r['H6']['last_note_share']} / {r['H6']['last_two_notes_share']}"),
        ('melisma relative quartiles', lambda r: r['H6']['relative_quartiles']),
        ('tool trace calls / review.py calls', lambda r: f"{r['H7']['tool_trace']['n_calls']} / {r['H7']['tool_trace']['review_py_calls']}"),
        ('score Ins notes / bars / rest bars', lambda r: f"{r['H8']['score_ins']['notes']} / {r['H8']['score_ins']['bars']} / {r['H8']['score_ins']['rest_bars']}"),
        ('refs with Ins notes', lambda r: r['H8']['refs_ins']),
        ('sections mean/min/max', lambda r: '; '.join(f"{s['section']} {s['first_line']}-{s['last_line']}: {s['mean']}/{s['min']}/{s['max']}" for s in r['H9']['sections'])),
        ('global max / lines / declared climax', lambda r: f"{r['H9']['global_max_midi']} / {r['H9']['global_max_lines']} / {r['H9']['declared_climax_line']}"),
        ('chorus max vs verse max', lambda r: f"{r['H9']['chorus_max']} vs {r['H9']['verse_max']}"),
        ('intro bars / first vocal onset s', lambda r: f"{r['R2']['intro_bars']} / {r['R2']['first_vocal_onset_seconds']}"),
        ('style prompt instrument words', lambda r: r['R2']['style_prompt_instrument_words']),
        ('chosen cards / mean lines / mean notes', lambda r: f"{r['R3']['chosen_card_count']} / {r['R3']['mean_n_lines']} / {r['R3']['mean_n_notes']}"),
    ]
    for label, fn in rows:
        vals = []
        for r in results.values():
            try:
                vals.append(str(fn(r)))
            except Exception as exc:  # noqa: BLE001
                vals.append(f'ERR {exc}')
        lines.append('| ' + label + ' | ' + ' | '.join(vals) + ' |')
    lines.append('')
    lines.append('## قراءة حتمية مختصرة')
    lines.append('')
    for lbl, r in results.items():
        lines.append(f"### {lbl}")
        lines.append(f"- H1: {r['H1']['phrase_blocks']} blocks / {r['H1']['unique_phrase_cards']} unique cards / reused={r['H1']['reused_cards']}; chorus pairs identical={[p['identical_pitches'] for p in r['H1']['chorus_pairs']]}.")
        lines.append(f"- H2: motif declared on {len(r['H2']['declared_return_lines'])} lines; all match in notes={r['H2']['return_lines_all_match']}; other lines matching={sorted(set(r['H2']['all_lines_matching_motif_pattern']) - set(r['H2']['declared_return_lines']))}; explicit phrase edits={len(r['H2']['explicit_phrase_edit_lines'])}; manifest motif_returns={r['H2']['manifest_motif_returns_entries']}.")
        lines.append(f"- H3: scaffold has phrase slot={r['H3']['scaffold_has_phrase_slot']}; final sources={r['H3']['final_line_sources']}; phrase_line_share={r['H3']['phrase_line_share']}.")
        lines.append(f"- H4: repeated runs={r['H4']['repeated_interval_runs']}; review warnings={(r['H4'].get('review') or {}).get('work_warning_codes')}.")
        lines.append(f"- H5: trailing_padding_share={r['H5']['trailing_padding_share']}; orphan bars={r['H5']['orphan_tail_bars']} all at line end={r['H5']['orphan_at_line_end']}, mid={r['H5']['orphan_mid_line']}.")
        lines.append(f"- H6: melisma last note {r['H6']['last_note_share']}, last two {r['H6']['last_two_notes_share']}, mean rel {r['H6']['mean_relative_position']}, quartiles {r['H6']['relative_quartiles']}.")
        lines.append(f"- H7: review.py calls={r['H7']['tool_trace']['review_py_calls']}, full check calls={r['H7']['tool_trace']['full_check_calls']}, compile calls={r['H7']['tool_trace']['by_script'].get('plan_compile.py')}, assemble nonzero={[x for x in r['H7']['tool_trace']['nonzero_exits']]}.")
        lines.append(f"- H8: Ins notes={r['H8']['score_ins']['notes']} of {r['H8']['score_ins']['bars']} bars; refs with Ins notes={r['H8']['refs_ins']}.")
        lines.append(f"- H9: global max MIDI {r['H9']['global_max_midi']} at lines {r['H9']['global_max_lines']} sections {r['H9']['global_max_sections']}; declared climax {r['H9']['declared_climax_line']} at global max={r['H9']['climax_line_contains_global_max']}; chorus max {r['H9']['chorus_max']} vs verse max {r['H9']['verse_max']}.")
        lines.append(f"- R2: intro lines {r['R2']['intro_lines']} = {r['R2']['intro_bars']} bars; first vocal onset {r['R2']['first_vocal_onset_seconds']} s; style instrument words {r['R2']['style_prompt_instrument_words']}.")
        lines.append(f"- R3: chosen cards {r['R3']['chosen_card_count']}, worksheet refrain phrase candidates {r['R3']['worksheet_phrase_candidates_refrain']}; memorable requires listening={r['R3']['memorable_requires_listening']}.")
        lines.append(f"- R4: phrase_line_share={r['R4']['phrase_line_share']}, full/partial/free={r['R4']['full_bank_lines']}/{r['R4']['partial_bank_lines']}/{r['R4']['free_lines']}.")
        lines.append('')
    lines.append('## حدود')
    lines.append('')
    lines.append('- لا حكم على الجمال أو «هل يعلق اللحن»؛ R3 يترك السماع مفتوحًا. القرارات والنوايا والسببية تُقرأ من الجلسة فقط في W5.')
    lines.append('- أرقام Claude في `skill_critique.md` (مثل 99 و50 للتكرار) استعملت تعريفًا مختلفًا للتكرار؛ نعتمد هنا تعريف `interval_runs` أعلاه ونذكر الفرق.')
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--session', action='append', required=True, help='label=session_dir')
    ap.add_argument('--out', required=True)
    ap.add_argument('--markdown')
    ap.add_argument('--skill-root', default=str(REPO))
    ap.add_argument('--used-cards-dir')
    ap.add_argument('--no-review', action='store_true')
    args = ap.parse_args()
    results = {}
    for spec in args.session:
        label, path = spec.split('=', 1)
        results[label] = measure_session(label, Path(path), Path(args.skill_root), used_cards_dir=args.used_cards_dir,
                                         run_review=not args.no_review)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    if args.markdown:
        Path(args.markdown).write_text(render_markdown(results), encoding='utf-8')
    print(json.dumps({k: {'lines': v['summary']['n_lines'], 'phrase_share': v['summary']['phrase_line_share']} for k, v in results.items()}, ensure_ascii=False))


if __name__ == '__main__':
    main()
