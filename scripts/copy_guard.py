#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""copy_guard.py — حارس النسخ الحرفي/شبه الحرفي مقابل مراجع refs/.

يقارن كل سطر مغنّى في ملف عمل أو سكور بأسطر المراجع الـ177:
- exact: نفس النغمات والمدد (عدد النوتات >= 4).
- near: نفس فترات (فاصل، مدة) في >= 90% من نوافذ 5 نوتات، لسطر >= 10 نوتات.
- scale_robust (استشاري فقط): نفس درجات السلّم المتغيّرة من أول نوتة + نفس المدد
  (بوحدات 1/16) لسطر >= 10 نوتات، مع قراءة مفتاح كل سطر/مرجع؛ يكشف النسخ بعد
  التحويل الدياتوني ولا يغيّر `ok` ولا رمز الخروج.
لا يغيّر الملف؛ يعيد تقريرًا ورمز خروج 1 عند وجود تطابق exact/near.

الاستعمال:
  python3 scripts/copy_guard.py --work work.abc --compact
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402

VERSION = 1
MIN_EXACT_NOTES = 4
MIN_NEAR_NOTES = 10
MIN_SCALE_NOTES = 10
NGRAM = 5
NEAR_SHARE = 0.90
SCALE_MATCH_MODE = 'scale_degree_plus_duration'


def _key_at(key_events: list, initial_key: str | None, tick: int) -> str:
    key = initial_key or 'C'
    for ktick, kval in key_events or []:
        if int(ktick) <= int(tick):
            key = kval
        else:
            break
    return key


def _relative_scale_degrees(midis: list[int], key: str | None) -> tuple[int, ...] | None:
    """Scale-degree indices relative to the first note, using the same nearest-degree
    tie-break as abclib.map_pitches_to_scale so diatonic mapping preserves them."""
    info = abclib.parse_key_scale(key)
    if not info:
        return None
    intervals = info['intervals']
    tonic = info['tonic_pc']
    n_deg = len(intervals)
    degrees = []
    for p in midis:
        best = None
        for di, iv in enumerate(intervals):
            k = round((p - (tonic + iv)) / 12.0)
            src_pitch = tonic + 12 * int(k) + iv
            diff = abs(src_pitch - p)
            cand = (diff, src_pitch, di)
            if best is None or cand < best[0]:
                best = (cand, di, int(k))
        _, di, k = best
        degrees.append(k * n_deg + di)
    first = degrees[0]
    return tuple(d - first for d in degrees)


def _line_signatures(text: str) -> list[dict]:
    # On dual-voice files (V: Vocal + V: Ins), read only the vocal voice so
    # instrument events cannot shift lyric-group slices.
    voice = 'Vocal' if re.search(r'(?m)^V:\s*Vocal\b', text) else None
    parsed = abclib.read_abc(text, voice=voice, strict=False)
    events = parsed.get('events') or []
    groups = parsed.get('lyric_groups') or []
    key_events = parsed.get('key_events') or []
    initial_key = parsed.get('initial_key')
    out = []
    for gi, g in enumerate(groups):
        evs = events[int(g.get('event_start')):int(g.get('event_end'))]
        if not evs:
            continue
        midis = [int(e['midi']) for e in evs]
        durs = [max(1, int(round(float(e['dur']) / 2.0))) for e in evs]
        intervals = [b - a for a, b in zip(midis, midis[1:])]
        grams = [(intervals[i], durs[i + 1]) for i in range(len(intervals) - NGRAM + 1)]
        key = _key_at(key_events, initial_key, evs[0].get('start', 0))
        out.append({'index': gi, 'n_notes': len(evs), 'pitches': tuple(midis),
                    'durs': tuple(durs), 'key': key,
                    'degrees': _relative_scale_degrees(midis, key),
                    'grams': set(grams[:max(0, len(intervals) - NGRAM + 1)])})
    return out


def build_reference_index(refs_dir: Path | str = ROOT / 'refs') -> list[dict]:
    index = []
    with abclib.RefReader(Path(refs_dir)) as refs:
        for name in refs.names('ref_*.abc'):
            try:
                text = refs.read_text(name, encoding='utf-8')
            except OSError:
                continue
            ref_id = Path(name).stem
            for sig in _line_signatures(text):
                sig['ref'] = ref_id
                index.append(sig)
    return index


def guard_text(text: str, refs_dir: Path | str = ROOT / 'refs',
               index: list[dict] | None = None) -> dict:
    idx = index if index is not None else build_reference_index(refs_dir)
    cands = _line_signatures(text)
    matches = []
    for ci, c in enumerate(cands):
        for r in idx:
            if c['n_notes'] < MIN_EXACT_NOTES:
                continue
            if c['pitches'] == r['pitches'] and c['durs'] == r['durs']:
                matches.append({'line': ci + 1, 'line_index': ci, 'ref': r['ref'],
                                'type': 'exact', 'n_notes': c['n_notes']})
                break
            if c['n_notes'] >= MIN_NEAR_NOTES and r['n_notes'] == c['n_notes'] and c['grams']:
                shared = len(c['grams'] & r['grams']) / len(c['grams'])
                if shared >= NEAR_SHARE:
                    matches.append({'line': ci + 1, 'line_index': ci, 'ref': r['ref'],
                                    'type': 'near', 'n_notes': c['n_notes'],
                                    'shared_ngrams': round(shared, 3)})
                    break
    scale_matches = []
    for ci, c in enumerate(cands):
        if c['n_notes'] < MIN_SCALE_NOTES or c.get('degrees') is None:
            continue
        for r in idx:
            if r['n_notes'] != c['n_notes'] or r.get('degrees') is None:
                continue
            if c['durs'] == r['durs'] and c['degrees'] == r['degrees']:
                scale_matches.append({
                    'line': ci + 1, 'line_index': ci, 'ref': r['ref'],
                    'type': SCALE_MATCH_MODE, 'n_notes': c['n_notes'],
                    'candidate_key': c.get('key'), 'ref_key': r.get('key'),
                })
                break
    return {
        'version': VERSION,
        'n_lines_checked': len(cands),
        'ok': not matches,
        'matches': matches,
        'scale_robust_count': len(scale_matches),
        'scale_robust_matches': scale_matches,
        'thresholds': {'min_exact_notes': MIN_EXACT_NOTES, 'min_near_notes': MIN_NEAR_NOTES,
                       'ngram': NGRAM, 'near_share': NEAR_SHARE,
                       'min_scale_notes': MIN_SCALE_NOTES,
                       'scale_match_mode': SCALE_MATCH_MODE},
    }


SCHEMA = {
    'tool': 'scripts/copy_guard.py', 'version': VERSION,
    'description': 'Post-write copy guard: exact/near (controls ok and exit) plus advisory scale-degree+duration comparison.',
    'cli_flags': ['--work', '--refs', '--compact', '--schema'],
    'output_top_keys': ['version', 'n_lines_checked', 'ok', 'matches',
                        'scale_robust_count', 'scale_robust_matches', 'thresholds'],
    'exit_codes': {'0': 'no exact/near match', '1': 'exact/near match', '2': 'unreadable work'},
    'advisory_note': 'scale_robust_matches never changes ok, exit code, check.py --gate, or review.py --fail-on-copy.',
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='حارس النسخ الحرفي مقابل المراجع')
    ap.add_argument('--work', default=None, help='ملف ABC (عمل أو سكور)')
    ap.add_argument('--refs', default=str(ROOT / 'refs'), help='مجلد refs')
    ap.add_argument('--compact', action='store_true')
    ap.add_argument('--schema', action='store_true', help='اطبع مخططًا مختصرًا للمخرجات')
    args = ap.parse_args(argv)
    if args.schema:
        print(json.dumps(SCHEMA, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
        return 0
    if not args.work:
        ap.error('the following arguments are required: --work')
    try:
        text = Path(args.work).read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        print(json.dumps({'version': VERSION, 'ok': False, 'error': str(exc)}, ensure_ascii=False))
        return 2
    rep = guard_text(text, refs_dir=args.refs)
    print(json.dumps(rep, ensure_ascii=False,
                     separators=(',', ':') if args.compact else None,
                     indent=None if args.compact else 1))
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
