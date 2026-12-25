#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""intake_c.py — قراءة YT500 (طبقة C) وتطبيع قناة الغناء إلى مصدر JSONL.

المدخل: مجلد ملفات shard-*.json من TRANSCRIPTS/YT500/YT500/abc/.
المخرج: tracks.jsonl (تراك لكل سطر) + intake_c_report.json
  كل تراك: track_id, title, artist, video_id, duration_s, bpm, key, meter, sections,
           lines[{line, section, start_bar, n_bars, notes:[{start16, dur16, midi}]}]
  يبقى صوت Vocal فقط؛ تُسقط Ins والكوردات. لا يُعدّل أي ملف في refs/ أو bank/.

الاستعمال:
  python3 scripts/intake_c.py --in-shards data/yt_abc --out data/yt500
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import yue2_abc  # noqa: E402

VERSION = 1


def _vocal_lines(abc_text: str, bars: list) -> tuple[list[dict], list[str]]:
    """اقطَع صوت Vocal إلى أسطر كما كُتبت في ABC، مع ربط كل سطر بمازوراته."""
    sections: list[str] = []
    section = 'unknown'
    voice = None
    lines: list[dict] = []
    bar_i = 0
    errors: list[str] = []
    for raw in abc_text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith('%'):
            label = s[1:].strip()
            if label:
                section = label
                sections.append(label)
            continue
        if s.startswith('V:'):
            voice = s[2:].split()[0] if s[2:].split() else None
            continue
        if voice != 'Vocal':
            continue
        if '|' not in s:
            continue
        segs = [seg for seg in s.split('|') if seg.strip()]
        if not segs:
            continue
        n = len(segs)
        lines.append({'line': len(lines), 'section': section, 'start_bar': bar_i, 'n_bars': n})
        bar_i += n
    if bar_i != len(bars):
        errors.append(f'line bar count {bar_i} != parsed bars {len(bars)}')
        # fallback: group parsed bars in chunks of 4
        lines = []
        for i in range(0, len(bars), 4):
            lines.append({'line': len(lines), 'section': 'unknown',
                          'start_bar': i, 'n_bars': min(4, len(bars) - i)})
    return lines, errors


def _attach_notes(lines: list[dict], bars: list, notes: list) -> list[dict]:
    """وزّع نوتات Vocal على الأسطر حسب وقت بداية المازورة (بالأرباع)."""
    # bar index per note via start time
    bar_starts = [Fraction(b[0]) for b in bars]
    bar_ends = [Fraction(b[0]) + Fraction(b[1]) for b in bars]
    import bisect
    by_bar: dict[int, list] = {}
    for t, pitch, dur in notes:
        t = Fraction(t)
        i = bisect.bisect_right(bar_starts, t) - 1
        if i < 0:
            i = 0
        # skip if beyond last bar end
        if i >= len(bars):
            continue
        if t >= bar_ends[i]:
            # find bar containing t
            j = i
            while j < len(bars) and bar_ends[j] <= t:
                j += 1
            if j >= len(bars):
                continue
            i = j
        by_bar.setdefault(i, []).append((t, pitch, dur))
    out = []
    for ln in lines:
        sb = int(ln['start_bar'])
        eb = sb + int(ln['n_bars'])
        evs = []
        bar_recs = []
        for bi in range(sb, eb):
            bstart = Fraction(bars[bi][0]) if bi < len(bars) else Fraction(0)
            blen = Fraction(bars[bi][1]) if bi < len(bars) else Fraction(0)
            meter_tuple = bars[bi][2] if bi < len(bars) else (4, 4)
            bar_notes = []
            for t, pitch, dur in by_bar.get(bi, []):
                off16 = float((Fraction(t) - bstart) * 4)
                dur16 = float(Fraction(dur) * 4)
                evs.append({
                    'start16': float(Fraction(t) * 4),
                    'dur16': dur16,
                    'midi': int(pitch),
                })
                bar_notes.append({'off16': round(off16, 4), 'dur16': round(dur16, 4),
                                  'midi': int(pitch)})
            bar_notes.sort(key=lambda e: (e['off16'], e['midi']))
            bar_recs.append({
                'bar': bi,
                'meter': f'{meter_tuple[0]}/{meter_tuple[1]}',
                'length16': round(float(blen * 4), 4),
                'notes': bar_notes,
            })
        evs.sort(key=lambda e: (e['start16'], e['midi']))
        base = float(Fraction(bars[sb][0]) * 4) if sb < len(bars) else 0.0
        for e in evs:
            e['start16'] = round(e['start16'] - base, 4)
            e['dur16'] = round(e['dur16'], 4)
        out.append({**ln, 'start16': round(base, 4), 'notes': evs, 'bars': bar_recs})
    return out


def normalize_track(t: dict) -> tuple[dict | None, dict | None]:
    """يرجع (تراك مطبع، سبب الرفض)."""
    tid = t.get('track_id') or t.get('stem')
    if t.get('transcribe_status') != 'ok' or not t.get('abc'):
        return None, {'track_id': tid, 'reason': 'no_abc', 'detail': t.get('transcribe_status')}
    try:
        score = yue2_abc.parse(t['abc'])
    except Exception as exc:  # noqa: BLE001
        return None, {'track_id': tid, 'reason': 'parse_error', 'detail': f'{type(exc).__name__}: {exc}'}
    v = score.voices['Vocal']
    if not v.notes:
        return None, {'track_id': tid, 'reason': 'no_vocal_notes'}
    raw_lines, errs = _vocal_lines(t['abc'], v.bars)
    lines = _attach_notes(raw_lines, v.bars, v.notes)
    meters = []
    for b in v.bars:
        m = f'{b[2][0]}/{b[2][1]}'
        if not meters or meters[-1] != m:
            meters.append(m)
    out = {
        'track_id': tid,
        'title': t.get('title'),
        'artist': t.get('artist') or t.get('source_artist'),
        'video_id': t.get('video_id'),
        'duration_s': t.get('duration_s'),
        'bpm': score.bpm,
        'key': t.get('key') or v.key,
        'meter': f'{v.meter[0]}/{v.meter[1]}',
        'meters': meters,
        'n_bars': len(v.bars),
        'n_notes': len(v.notes),
        'sections': [],
        'lines': lines,
        'parse_warnings': errs,
    }
    for ln in lines:
        if ln['section'] and ln['section'] != 'unknown' and ln['section'] not in out['sections']:
            out['sections'].append(ln['section'])
    return out, None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='تطبيع صوت YT500 (طبقة C) إلى JSONL')
    ap.add_argument('--in-shards', default=str(ROOT / 'data' / 'yt_abc'))
    ap.add_argument('--out', default=str(ROOT / 'data' / 'yt500'))
    ap.add_argument('--report', default=None)
    args = ap.parse_args(argv)
    in_dir = Path(args.in_shards)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(in_dir.glob('shard-*.json'))
    if not files:
        print(f'[intake_c] لا ملفات shard-*.json في {in_dir}', file=sys.stderr)
        return 2
    tracks_out = []
    flagged = []
    seen = set()
    n_total = 0
    for fp in files:
        data = json.loads(fp.read_text(encoding='utf-8'))
        for t in data.get('tracks', []):
            n_total += 1
            if t.get('track_id') in seen:
                continue
            seen.add(t.get('track_id'))
            rec, why = normalize_track(t)
            if rec is None:
                flagged.append(why)
            else:
                tracks_out.append(rec)
    tracks_out.sort(key=lambda r: r['track_id'])
    out_file = out_dir / 'tracks.jsonl'
    with out_file.open('w', encoding='utf-8') as fh:
        for r in tracks_out:
            fh.write(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n')
    n_notes = sum(r['n_notes'] for r in tracks_out)
    n_lines = sum(len(r['lines']) for r in tracks_out)
    by_reason = Counter(x['reason'] for x in flagged)
    rep = {
        'version': VERSION, 'generator': 'scripts/intake_c.py',
        'in_shards': str(in_dir), 'shard_files': len(files),
        'tracks_seen': n_total, 'tracks_ok': len(tracks_out),
        'flagged': len(flagged), 'flagged_by_reason': dict(by_reason),
        'notes_vocal': n_notes, 'lines': n_lines,
        'flagged_tracks': flagged[:50],
        'out_file': str(out_file),
    }
    rp = Path(args.report) if args.report else out_dir / 'intake_c_report.json'
    rp.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f"[intake_c] {len(tracks_out)}/{n_total} تراكًا · {n_notes} نوتة غناء · {n_lines} سطرًا · "
          f"مرفوض/معلّم {len(flagged)} {dict(by_reason)}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
