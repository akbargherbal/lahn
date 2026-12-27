#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lines_pilot.py — استخراج رفّ تجريبي من أسطر كاملة مغنّاة (بلا كلمات) من refs/.

اختياري وخارج دورة البنك الافتراضية: يكتب JSONL بأسطر كاملة (نغمات/مدد/دخول/نمط)
مصدرها المراجع الـ177، بلا نصوص lyrics، مع إزالة التكرار. البحث فيه تجريبي
ويعيد مرشحين بلا ترتيب درجات؛ استعمال السطر كما هو يُرفض بـcopy_guard.

الاستعمال:
  python3 scripts/lines_pilot.py extract --out lines_pilot.jsonl --limit 50
  python3 scripts/lines_pilot.py search --shelf lines_pilot.jsonl --need '{"n_syllables":10,"pattern":"LSLL"}' --top 5
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402

VERSION = 1


def _shape(midis: list[int]) -> str:
    if not midis:
        return 'flat'
    if len(midis) == 1:
        return 'flat'
    peak = max(range(len(midis)), key=lambda i: midis[i])
    first, last = midis[0], midis[-1]
    if peak > 0 and peak < len(midis) - 1:
        return 'arch'
    if first == min(midis) and last != min(midis):
        return 'rising'
    if last == min(midis) and first != min(midis):
        return 'falling'
    return 'wave'


def extract_lines(refs_dir: Path | str = ROOT / 'refs', limit: int | None = 50) -> dict:
    refs_dir = Path(refs_dir)
    seen = set()
    lines = []
    total = 0
    duplicates = 0
    for p in sorted(refs_dir.glob('ref_*.abc')):
        try:
            text = p.read_text(encoding='utf-8')
        except OSError:
            continue
        parsed = abclib.read_abc(text, strict=False)
        events = parsed.get('events') or []
        groups = parsed.get('lyric_groups') or []
        for gi, g in enumerate(groups):
            evs = events[int(g.get('event_start')):int(g.get('event_end'))]
            if not evs:
                continue
            total += 1
            midis = [int(e['midi']) for e in evs]
            durs = [max(1, int(round(float(e['dur']) / 2.0))) for e in evs]
            sig = (tuple(midis), tuple(durs))
            if sig in seen:
                duplicates += 1
                continue
            seen.add(sig)
            entry_rest = 0
            first_start = int(evs[0].get('start', 0))
            if first_start > 0:
                entry_rest = max(1, int(round(first_start / 2.0))) % 16
            tokens = [str(t) for t in (g.get('tokens') or [])]
            pattern = ''.join('L' if abclib.syllable_weight(t) == 'long' else 'S' for t in tokens)
            steps = [b - a for a, b in zip(midis, midis[1:])]
            lines.append({
                'id': f'ln:{p.stem}:{gi}',
                'kind': 'line_pilot',
                'ref': p.stem,
                'line_index': gi,
                'n_notes': len(midis),
                'n_syllables': int(g.get('n_syllables') or len(tokens)),
                'pattern': pattern,
                'steps': steps,
                'pitches': midis,
                'durs_16': durs,
                'entry_rest_16': entry_rest,
                'shape': _shape(midis),
                'entry': 'downbeat' if entry_rest == 0 else 'offbeat',
                'source_shared_with_reference': True,
            })
            if limit and len(lines) >= limit:
                break
        if limit and len(lines) >= limit:
            break
    stats = {'total_lines': total, 'duplicates_removed': duplicates,
             'unique_extracted': len(lines),
             'min_notes': min((x['n_notes'] for x in lines), default=0),
             'median_notes': sorted((x['n_notes'] for x in lines))[len(lines) // 2] if lines else 0,
             'max_notes': max((x['n_notes'] for x in lines), default=0)}
    return {'lines': lines, 'stats': stats}


def _pattern_similarity(have: str, want: str) -> float:
    if not have or not want:
        return 0.0
    m = min(len(have), len(want))
    same = sum(1 for i in range(m) if have[i] == want[i])
    return same / max(len(have), len(want))


def search_shelf(shelf: list[dict], need: dict, top: int = 5, diverse: bool = True) -> dict:
    n_syl = need.get('n_syllables')
    pat = (need.get('pattern') or '').upper()
    want_shape = need.get('shape')
    scored = []
    for c in shelf:
        score = 0.0
        if n_syl is not None:
            score += 0.45 * max(0.0, 1.0 - abs(int(c.get('n_syllables', 0)) - int(n_syl)) / max(int(n_syl), 1))
        if pat:
            score += 0.35 * _pattern_similarity(c.get('pattern') or '', pat)
        if want_shape:
            score += 0.20 * (1.0 if c.get('shape') == want_shape else 0.0)
        scored.append((score, c))
    scored.sort(key=lambda x: (-x[0], x[1]['id']))
    picked = []
    seen = set()
    for score, c in scored:
        key = (c.get('pattern'), c.get('entry'), c.get('shape'), c.get('ref'))
        if diverse and key in seen:
            continue
        seen.add(key)
        row = dict(c)
        row['reason'] = (f"نمط قريب ({c.get('pattern')})" if pat else 'قريب العدد')
        row['note'] = 'تجريبي: بدّل السطر قبل الاستعمال؛ النسخ الحرفي يرفضه copy_guard.'
        picked.append(row)
        if len(picked) >= top:
            break
    return {'version': VERSION, 'mode': 'line_pilot_diverse_unranked', 'shelf': len(shelf),
            'n_candidates': len(picked), 'candidates': picked}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='رفّ أسطر كاملة تجريبي (خارج البنك الافتراضي)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    ep = sub.add_parser('extract')
    ep.add_argument('--refs', default=str(ROOT / 'refs'))
    ep.add_argument('--out', required=True)
    ep.add_argument('--limit', type=int, default=50)
    sp = sub.add_parser('search')
    sp.add_argument('--shelf', required=True)
    sp.add_argument('--need', required=True)
    sp.add_argument('--top', type=int, default=5)
    sp.add_argument('--compact', action='store_true')
    args = ap.parse_args(argv)
    if args.cmd == 'extract':
        res = extract_lines(args.refs, limit=args.limit)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('w', encoding='utf-8') as fh:
            for row in res['lines']:
                fh.write(json.dumps(row, ensure_ascii=False) + '\n')
        print(json.dumps({'version': VERSION, 'out': str(out), **res['stats']}, ensure_ascii=False))
        return 0
    try:
        shelf = [json.loads(l) for l in Path(args.shelf).read_text(encoding='utf-8').splitlines() if l.strip()]
        need = json.loads(args.need)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({'version': VERSION, 'error': str(exc)}, ensure_ascii=False))
        return 2
    res = search_shelf(shelf, need, top=max(1, min(5, args.top)))
    print(json.dumps(res, ensure_ascii=False,
                     separators=(',', ':') if args.compact else None,
                     indent=None if args.compact else 1))
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
