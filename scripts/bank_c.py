#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bank_c.py — بناء بطاقات الطبقة C (YT500) من مصدر البنية المطبع.

المدخل: data/yt500/tracks.jsonl (من scripts/intake_c.py).
المخرج (في bank/، منفصل عن ملفات A ولا يمسّها):
  motifs_c.jsonl, cadences_c.jsonl, rhythm_templates_c.jsonl, cards_c.jsonl
  bank_report_c.json

الأنواع المسموحة لـC: motif, cadence, melisma (عند توفر مقاطع), rhythm_template,
وphrase (في scripts/yt500_lyrics.py فقط وبكلمات موثوقة). لا blueprint/contour/breath.

الاستعمال:
  python3 scripts/bank_c.py --source data/yt500/tracks.jsonl --bank bank
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import bank as bank_a  # noqa: E402

BANK_C_VERSION = 1
TIER = 'C'
MAX_EXAMPLES = 6
MOTIF_MIN_COUNT = 2

SECTION_ROLE = {
    'intro': 'opening', 'verse': 'verse', 'pre-chorus': 'build', 'chorus': 'hook',
    'bridge': 'bridge', 'interlude': 'interlude', 'outro': 'closing', 'silence': 'calm',
}


def _r(x, n=4):
    if x is None:
        return None
    return round(float(x), n)


def ref_of(track_id: str, video_id: str | None) -> str:
    return 'yt_' + (video_id or str(track_id).replace('/', '_'))


def q16(dur16: float) -> int:
    return max(1, int(round(float(dur16))))


def _shape_from_steps(steps) -> str:
    prefix = [0]
    for s in steps:
        prefix.append(prefix[-1] + s)
    return bank_a.classify_shape(prefix)


def build_units(tracks: list[dict]) -> dict:
    rhythm_groups: dict = {}
    motif_groups: dict = {}
    cadence_groups: dict = {}

    def src(track, line, line_index=None):
        return track, line, line_index

    for tr in tracks:
        ref = ref_of(tr['track_id'], tr.get('video_id'))
        tid = tr['track_id']
        lg = ref
        bpm = tr.get('bpm')
        for li, ln in enumerate(tr.get('lines') or []):
            role = SECTION_ROLE.get(str(ln.get('section') or '').lower())
            # ---- rhythm templates per bar ----
            for bar in ln.get('bars') or []:
                notes = bar.get('notes') or []
                if not notes:
                    continue
                length = float(bar.get('length16') or 0)
                meter = bar.get('meter')
                tmpl = []
                rests = []
                off = 0.0
                onsets = []
                offbeat = 0
                for n in notes:
                    off16 = float(n['off16'])
                    gap = off16 - off
                    if gap > 1e-6:
                        rests.append((q16x(off), q16(gap)))
                    onsets.append(q16(off16))
                    if abs(off16 % 4.0) > 1e-6:  # not on a quarter-note beat (4 units of 1/16)
                        offbeat += 1
                    d16 = q16(n['dur16'])
                    tmpl.append(d16)
                    off = off16 + float(n['dur16'])
                if length - off > 1e-6:
                    rests.append((q16x(off), q16(length - off)))
                if not tmpl:
                    continue
                key = (tuple(tmpl), meter)
                g = rhythm_groups.setdefault(key, {
                    'count': 0, 'refs': set(), 'examples': [], 'per_ref': {},
                    'rests': Counter(), 'off_num': 0, 'off_den': 0, 'first_rest': Counter()})
                g['count'] += 1
                g['refs'].add(ref)
                g['rests'][tuple(rests)] += 1
                g['off_num'] += offbeat
                g['off_den'] += len(onsets)
                first_rest = rests[0] if rests and rests[0][0] == 0 else None
                g['first_rest'][first_rest] += 1
                if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref, 0) < 2:
                    ex = {
                        'ref': ref, 'bar': bar.get('bar'), 'lines': [li],
                        'meter': meter, 'template': list(tmpl),
                        'rest_pattern': [list(x) for x in rests], 'onsets_16': onsets,
                        'first_rest_16': first_rest[1] if first_rest else 0,
                        'midi': [n['midi'] for n in notes],
                        'lyrics': [], 'syllables': 0, 'melisma': 0,
                        'bar_start_tick': None, 'n_events_started': len(notes),
                    }
                    g['examples'].append(ex)
                    g['per_ref'][ref] = g['per_ref'].get(ref, 0) + 1
            # ---- motifs / cadences from line notes ----
            notes = ln.get('notes') or []
            if not notes:
                continue
            pitches = [int(n['midi']) for n in notes]
            durs = [float(n['dur16']) for n in notes]
            n_notes = len(pitches)
            for m in (2, 3, 4, 5):
                if n_notes < m:
                    continue
                for i in range(n_notes - m + 1):
                    st = tuple(pitches[i + j + 1] - pitches[i + j] for j in range(m - 1))
                    du = tuple(q16(durs[i + j]) for j in range(m))
                    key = (m, st, du)
                    g = motif_groups.setdefault(key, {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}})
                    g['count'] += 1
                    g['refs'].add(ref)
                    if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref, 0) < 2:
                        ex = {
                            'ref': ref, 'line': li, 'pos': i, 'line_notes': n_notes,
                            'midi': pitches[i:i + m], 'lyrics': [], 'prev': pitches[i - 1] if i > 0 else None,
                            'next': pitches[i + m] if i + m < n_notes else None,
                            'role': role, 'starts_at_line_start': i == 0,
                            'ends_at_line_end': i + m == n_notes,
                        }
                        g['examples'].append(ex)
                        g['per_ref'][ref] = g['per_ref'].get(ref, 0) + 1
            if n_notes >= 3:
                w = pitches[-3:]
                wd = durs[-3:]
                st = tuple(w[j + 1] - w[j] for j in range(len(w) - 1))
                du = tuple(q16(x) for x in wd)
                key = (len(w), st, du)
                g = cadence_groups.setdefault(key, {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}})
                g['count'] += 1
                g['refs'].add(ref)
                if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref, 0) < 2:
                    ex = {
                        'ref': ref, 'line': li, 'midi': w, 'steps': list(st),
                        'durs16': list(du), 'lyrics': [],
                        'final_dur_ratio': (wd[-1] / (statistics.median(wd) or 1.0)) if wd else None,
                        'melisma_end': False, 'role': role, 'line_notes': n_notes,
                    }
                    g['examples'].append(ex)
                    g['per_ref'][ref] = g['per_ref'].get(ref, 0) + 1

    return {'rhythm': rhythm_groups, 'motif': motif_groups, 'cadence': cadence_groups}


def q16x(off16: float) -> int:
    return max(0, int(round(float(off16))))


def finalize_rhythm(groups: dict, track_of: dict | None = None) -> list[dict]:
    items = sorted(groups.items(), key=lambda kv: (-kv[1]['count'], kv[0][1] or '', kv[0][0]))
    recs = []
    for idx, (key, g) in enumerate(items, 1):
        tmpl, meter = key
        exs = g['examples']
        ref0 = exs[0]['ref'] if exs else None
        rests = [{'rest_pattern': [list(x) for x in k], 'count': v} for k, v in g['rests'].most_common(4)]
        fr = g['first_rest'].most_common(1)
        feat = {
            'meter': meter, 'template': list(tmpl), 'n_notes': len(tmpl),
            'total_note_units_16': sum(tmpl), 'count': g['count'], 'n_refs': len(g['refs']),
            'offbeat_onset_share': _r(g['off_num'] / g['off_den']) if g['off_den'] else None,
            'typical_rest_patterns': rests,
            'first_rest_mode_16': (fr[0][0][1] if fr and fr[0][0] else 0),
            'example_syllables': None, 'example_melisma': None,
        }
        recs.append({
            'id': f'yt_rt:{idx:05d}', 'unit_type': 'rhythm_template', 'tier': TIER,
            'style': 'pop', 'ref': ref0, 'source_track_id': (track_of or {}).get(ref0), 'pkl_row': None,
            'lyric_group_id': ref0, 'lines': exs[0]['lines'] if exs else [],
            'occurrences': g['count'], 'n_refs': len(g['refs']), 'examples': exs,
            'features': feat, 'adaptation_handles': bank_a.ADAPT['rhythm_template'],
            'origin': f"C corpus (YT500): {g['count']} bars in {len(g['refs'])} tracks; e.g. {ref0}",
        })
    return recs


def finalize_motifs(groups: dict, track_of: dict) -> list[dict]:
    items = [(k, g) for k, g in groups.items() if g['count'] >= MOTIF_MIN_COUNT]
    items.sort(key=lambda kv: (-kv[1]['count'], kv[0]))
    recs = []
    for idx, (key, g) in enumerate(items, 1):
        n, steps, durs = key
        exs = g['examples']
        ref0 = exs[0]['ref'] if exs else None
        prefix = [0]
        for s in steps:
            prefix.append(prefix[-1] + s)
        feat = {
            'n_notes': n, 'steps': list(steps), 'durs16': list(durs),
            'count': g['count'], 'n_refs': len(g['refs']),
            'range_semitones': max(prefix) - min(prefix), 'net_contour': sum(steps),
            'shape': bank_a.classify_shape(prefix),
            'has_leap_gt4': any(abs(s) > 4 for s in steps),
            'has_repeated_note': any(s == 0 for s in steps),
            'example_starts_at_line_start_share': _r(sum(1 for e in exs if e['starts_at_line_start']) / len(exs)) if exs else None,
            'example_ends_at_line_end_share': _r(sum(1 for e in exs if e['ends_at_line_end']) / len(exs)) if exs else None,
            'example_roles': sorted(set(e['role'] for e in exs if e.get('role'))),
        }
        recs.append({
            'id': f'yt_mt:{idx:05d}', 'unit_type': 'motif', 'tier': TIER, 'style': 'pop',
            'ref': ref0, 'source_track_id': track_of.get(ref0), 'pkl_row': None,
            'lyric_group_id': ref0, 'lines': [exs[0]['line']] if exs else [],
            'occurrences': g['count'], 'n_refs': len(g['refs']), 'examples': exs,
            'features': feat, 'adaptation_handles': bank_a.ADAPT['motif'],
            'origin': f"C corpus (YT500): {g['count']} occurrences in {len(g['refs'])} tracks; e.g. {ref0}",
        })
    return recs


def finalize_cadences(groups: dict, track_of: dict) -> list[dict]:
    items = sorted(groups.items(), key=lambda kv: (-kv[1]['count'], kv[0]))
    recs = []
    for idx, (key, g) in enumerate(items, 1):
        n, steps, durs = key
        exs = g['examples']
        ref0 = exs[0]['ref'] if exs else None
        prefix = [0]
        for s in steps:
            prefix.append(prefix[-1] + s)
        feat = {
            'n_notes': n, 'steps': list(steps), 'durs16': list(durs),
            'count': g['count'], 'n_refs': len(g['refs']),
            'final_dur16': durs[-1], 'end_move': bank_a.move_name(steps[-1] if steps else None),
            'shape': bank_a.classify_shape(prefix),
            'example_final_long_share': _r(sum(1 for e in exs if (e['final_dur_ratio'] or 0) >= 1.5) / len(exs)) if exs else None,
            'example_melisma_end_share': _r(sum(1 for e in exs if e['melisma_end']) / len(exs)) if exs else None,
            'example_roles': sorted(set(e['role'] for e in exs if e.get('role'))),
        }
        recs.append({
            'id': f'yt_cd:{idx:05d}', 'unit_type': 'cadence', 'tier': TIER, 'style': 'pop',
            'ref': ref0, 'source_track_id': track_of.get(ref0), 'pkl_row': None,
            'lyric_group_id': ref0, 'lines': [exs[0]['line']] if exs else [],
            'occurrences': g['count'], 'n_refs': len(g['refs']), 'examples': exs,
            'features': feat, 'adaptation_handles': bank_a.ADAPT['cadence'],
            'origin': f"C corpus (YT500): {g['count']} line endings in {len(g['refs'])} tracks; e.g. {ref0}",
        })
    return recs


def make_cards(units: list[dict]) -> list[dict]:
    cards = []
    for rec in units:
        c = bank_a.make_card(rec)
        c['tier'] = TIER
        c['lyric_group_id'] = rec.get('lyric_group_id')
        if rec.get('style'):
            c['style'] = rec['style']
        cards.append(c)
    return cards


def _write_jsonl(path: Path, records: list[dict]) -> int:
    with open(path, 'w', encoding='utf-8') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return len(records)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='بناء bank/*_c.jsonl من مصدر YT500 المطبع')
    ap.add_argument('--source', default=str(ROOT / 'data' / 'yt500' / 'tracks.jsonl'))
    ap.add_argument('--bank', default=str(ROOT / 'bank'))
    ap.add_argument('--limit', type=int, default=None)
    args = ap.parse_args(argv)
    src = Path(args.source)
    if not src.exists():
        print(f'[bank_c] مصدر غير موجود: {src}', file=sys.stderr)
        return 2
    tracks = []
    with src.open(encoding='utf-8') as fh:
        for line in fh:
            if line.strip():
                tracks.append(json.loads(line))
    if args.limit:
        tracks = tracks[:args.limit]
    tracks.sort(key=lambda t: t['track_id'])
    bank_dir = Path(args.bank)
    bank_dir.mkdir(parents=True, exist_ok=True)
    groups = build_units(tracks)
    track_of = {}
    for tr in tracks:
        track_of[ref_of(tr['track_id'], tr.get('video_id'))] = tr['track_id']
    rhythm = finalize_rhythm(groups['rhythm'], track_of)
    motifs = finalize_motifs(groups['motif'], track_of)
    cadences = finalize_cadences(groups['cadence'], track_of)
    all_units = rhythm + motifs + cadences
    cards = make_cards(all_units)
    cards.sort(key=lambda c: c['id'])
    counts = {
        'rhythm_templates_c.jsonl': _write_jsonl(bank_dir / 'rhythm_templates_c.jsonl', rhythm),
        'motifs_c.jsonl': _write_jsonl(bank_dir / 'motifs_c.jsonl', motifs),
        'cadences_c.jsonl': _write_jsonl(bank_dir / 'cadences_c.jsonl', cadences),
        'cards_c.jsonl': _write_jsonl(bank_dir / 'cards_c.jsonl', cards),
    }
    # schema parity against A cards (same feature keys per type)
    a_keys: dict[str, set] = {}
    a_cards = bank_dir / 'cards.jsonl'
    if a_cards.exists():
        with a_cards.open(encoding='utf-8') as fh:
            for line in fh:
                if not line.strip():
                    continue
                c = json.loads(line)
                a_keys.setdefault(c['unit_type'], set()).update((c.get('features') or {}).keys())
    parity = {}
    for t in ('rhythm_template', 'motif', 'cadence'):
        c_keys = set()
        for c in cards:
            if c['unit_type'] == t:
                c_keys.update((c.get('features') or {}).keys())
        missing = sorted((a_keys.get(t, set()) - c_keys))
        extra = sorted(c_keys - a_keys.get(t, set()))
        parity[t] = {'n_feature_keys_c': len(c_keys), 'missing_vs_a': missing, 'extra_vs_a': extra,
                     'ok': not missing}
    rep = {
        'version': BANK_C_VERSION, 'generator': 'scripts/bank_c.py', 'tier': TIER,
        'source': str(src), 'tracks_loaded': len(tracks),
        'tracks_with_notes': sum(1 for t in tracks if any(ln.get('notes') for ln in t.get('lines') or [])),
        'counts': counts,
        'unit_counts': {'rhythm_template': len(rhythm), 'motif': len(motifs),
                        'cadence': len(cadences), 'cards': len(cards)},
        'motif_min_count': MOTIF_MIN_COUNT,
        'schema_parity': parity,
        'style': 'pop',
        'allowed_types': ['rhythm_template', 'motif', 'cadence', 'melisma', 'phrase'],
    }
    (bank_dir / 'bank_report_c.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f"[bank_c] {len(tracks)} تراكًا · قوالب {len(rhythm)} · موتيفات {len(motifs)} · قفلات {len(cadences)} · بطاقات {len(cards)}")
    bad = [k for k, v in parity.items() if not v['ok']]
    if bad:
        print(f'[bank_c] تحذير: فروق مفاتيح مزايا عن A في {bad}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
