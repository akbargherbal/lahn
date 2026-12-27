#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""copy_guard.py — حارس النسخ الحرفي/شبه الحرفي مقابل مراجع refs/.

يقارن كل سطر مغنّى في ملف عمل أو سكور بأسطر المراجع الـ177:
- exact: نفس النغمات والمدد (عدد النوتات >= 4).
- near: نفس فترات (فاصل، مدة) في >= 90% من نوافذ 5 نوتات، لسطر >= 10 نوتات.
لا يغيّر الملف؛ يعيد تقريرًا ورمز خروج 1 عند وجود تطابق.

الاستعمال:
  python3 scripts/copy_guard.py --work work.abc --compact
"""
from __future__ import annotations

import argparse
import json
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
NGRAM = 5
NEAR_SHARE = 0.90


def _line_signatures(text: str) -> list[dict]:
    parsed = abclib.read_abc(text, strict=False)
    events = parsed.get('events') or []
    groups = parsed.get('lyric_groups') or []
    out = []
    for gi, g in enumerate(groups):
        evs = events[int(g.get('event_start')):int(g.get('event_end'))]
        if not evs:
            continue
        midis = [int(e['midi']) for e in evs]
        durs = [max(1, int(round(float(e['dur']) / 2.0))) for e in evs]
        intervals = [b - a for a, b in zip(midis, midis[1:])]
        grams = [(intervals[i], durs[i + 1]) for i in range(len(intervals) - NGRAM + 1)]
        out.append({'index': gi, 'n_notes': len(evs), 'pitches': tuple(midis),
                    'durs': tuple(durs), 'grams': set(grams[:max(0, len(intervals) - NGRAM + 1)])})
    return out


def build_reference_index(refs_dir: Path | str = ROOT / 'refs') -> list[dict]:
    refs_dir = Path(refs_dir)
    index = []
    for p in sorted(refs_dir.glob('ref_*.abc')):
        try:
            text = p.read_text(encoding='utf-8')
        except OSError:
            continue
        for sig in _line_signatures(text):
            sig['ref'] = p.stem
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
    return {
        'version': VERSION,
        'n_lines_checked': len(cands),
        'ok': not matches,
        'matches': matches,
        'thresholds': {'min_exact_notes': MIN_EXACT_NOTES, 'min_near_notes': MIN_NEAR_NOTES,
                       'ngram': NGRAM, 'near_share': NEAR_SHARE},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='حارس النسخ الحرفي مقابل المراجع')
    ap.add_argument('--work', required=True, help='ملف ABC (عمل أو سكور)')
    ap.add_argument('--refs', default=str(ROOT / 'refs'), help='مجلد refs')
    ap.add_argument('--compact', action='store_true')
    args = ap.parse_args(argv)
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
