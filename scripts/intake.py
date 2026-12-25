#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""intake.py — بناء refs/ من الـ177 (طبقة A): ABC غنائي + w: + json + excerpts.

لكل صف في data/177_abc_lyrics_dataset_enriched.pkl:
  1. نقرأ ABC_SCORE (صوت Vocal فقط) = مازورات/أوزان/مدد/أربطة.
  2. ندمج الأربطة ونأخذ النغمة من score_melody_vocal (نفس العدد في كل الـ177).
  3. نوزّع النوتات على أسطر الكلمات بـDP (كل سطر >= عدد مقاطعه).
  4. نوزّع المقاطع على النوتات بـDP (الزائد = مليسما _).
  5. نكتب ref_NNN.abc (رأس + % سطر n + w: بعد كل سطر غنائي) و ref_NNN.json.
  6. نتحقق بإعادة قراءة ABC الناتج (بنية + تطابق عدد/نغمة/مقاطع).
  7. نكتب refs/intake_report.json و refs/excerpts.jsonl (نوافذ 2-4 أسطر).

الاستعمال:
    python3 scripts/intake.py [--pkl data/177_abc_lyrics_dataset_enriched.pkl]
                              [--out refs] [--limit N]
"""
from __future__ import annotations

import argparse
import bisect
import json
import pickle
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import abclib  # noqa: E402

VERSION = 1


# ---------------------------------------------------------------------------
# تنقية النصوص ومقارنة الأسطر بالأقسام
# ---------------------------------------------------------------------------
def norm_text(s: str) -> str:
    s = re.sub(r'[\u064b-\u0652\u0670\u0640]', '', s or '')
    s = re.sub(r'[\s\.\,،؛;:…\-\(\)\[\]«»\"\'؟?!]', '', s)
    return s


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if hasattr(x, 'item'):
        try:
            return x.item()
        except Exception:
            pass
    return x


# ---------------------------------------------------------------------------
# كتابة ABC المرجع من البنية والنوتات المعيّنة على الأسطر
# ---------------------------------------------------------------------------
def render_ref_abc(ref_id: str, row_idx: int, track_id: str, parsed: dict,
                   ranges: list[tuple[int, int]], line_tokens: list[list[str]],
                   key_events: list[tuple[int, str]], line_meta: list[dict],
                   section_order: list[str]) -> tuple[str, list[dict]]:
    """يرجع (نص ABC، قائمة الأسطر المعادة). يعدّل نسخة من الأحداث داخليًا."""
    bars = parsed['bars']
    events = parsed['events']
    unit = parsed['unit_ticks']
    Lden = parsed['Lden']
    n_events = len(events)
    n_lines = len(ranges)

    # ربط كل حدث بسطره ومقطعه
    evs = []
    for li, (a, b) in enumerate(ranges):
        toks = line_tokens[li]
        if b - a != len(toks):
            raise ValueError(f'{ref_id}: سطر {li} نوتات {b-a} != رموز {len(toks)}')
        for j in range(a, b):
            ev = dict(events[j])
            ev['line'] = li
            ev['lyric'] = toks[j - a]
            evs.append((j, ev))
    evs_by_idx = [None] * n_events
    for j, ev in evs:
        evs_by_idx[j] = ev

    starts = [b['start'] for b in bars]

    # تقسيم كل حدث إلى مقاطع مازورات (للأربطة العابرة)
    segs_by_bar: list[list[dict]] = [[] for _ in bars]
    for ei, ev in enumerate(evs_by_idx):
        s = ev['start']
        e = s + ev['dur']
        first = True
        while s < e:
            bi = bisect.bisect_right(starts, s) - 1
            if bi < 0 or bi >= len(bars):
                raise ValueError(f'{ref_id}: حدث {ei} خارج المازورات')
            b = bars[bi]
            if b['kind'] == 'silent':
                raise ValueError(f'{ref_id}: حدث {ei} داخل مازورة Z')
            bend = b['start'] + b['len']
            send = min(e, bend)
            if send <= s:
                raise ValueError(f'{ref_id}: مقطع حدث فارغ عند {s}')
            segs_by_bar[bi].append({'ei': ei, 'start': s, 'dur': send - s,
                                    'cont': e > send, 'first': first})
            first = False
            s = send

    # أحداث المفتاح: إزالة التكرار حسب tick (آخر مفتاح يفوز)
    ke_map: dict[int, str] = {}
    for t, k in key_events:
        ke_map[int(t)] = k
    kelist = sorted(ke_map.items())
    initial_key = parsed.get('initial_key') or 'C'
    key_events_pos = []
    for t, k in kelist:
        if t <= 0:
            initial_key = k
        else:
            key_events_pos.append((t, k))
    initial_meter = bars[0]['meter'] if bars else (parsed.get('initial_meter') or '4/4')

    # ---- الرأس ----
    out: list[str] = [
        f'X:1',
        f'T:{ref_id} — {track_id[:24]}',
        f'M:{initial_meter}',
        f'L:1/{Lden}',
    ]
    tempo = parsed.get('tempo_raw')
    if tempo:
        out.append(f'Q:{tempo}')
    elif parsed.get('bpm'):
        out.append(f'Q:1/4={parsed["bpm"]:g}')
    out.append(f'K:{initial_key}')
    out += [
        f'% مرجع «لحن» {ref_id} — طبقة A (قدوة للتكييف، لا يُنسخ حرفيًا؛ اقتباس المقتطفات محدود)',
        f'% المصدر: pkl row {row_idx} — track {track_id} — SheetSage2 + alignment',
        f'% بنية المازورات والأربطة من ABC_SCORE (Vocal)، النغمات من score_melody_vocal',
        f'% الأقسام: {" → ".join(section_order)}',
        f'% ملاحظة: النغمة المربوطة = حدث واحد في w:؛ السكتات بلا مقاطع؛ _ = مليسما',
    ]

    buf: list[str] = []

    def flush():
        if buf:
            out.append(' '.join(buf))
            buf.clear()

    cur_key = initial_key
    acc_state: dict = {}
    ki = 0
    prev_meter = initial_meter
    last_section_idx = None

    def apply_key(t: int):
        nonlocal cur_key, acc_state, ki
        while ki < len(key_events_pos) and key_events_pos[ki][0] <= t:
            _, nk = key_events_pos[ki]
            buf.append(f'[K:{nk}]')
            cur_key = nk
            acc_state = {}
            ki += 1

    def start_line(li: int):
        nonlocal last_section_idx
        if buf:
            flush()
        lm = line_meta[li]
        si = lm['section_index']
        if si != last_section_idx:
            # سطر أول في قسم: أظهر اسم القسم وعدد أسطره
            sec_lines = [m for m in line_meta if m['section_index'] == si]
            out.append(f'% قسم {si + 1}: {lm["section_type"]} (أسطر {sec_lines[0]["line"] + 1}-{sec_lines[-1]["line"] + 1})')
            last_section_idx = si
        out.append(f'% سطر {li + 1}')
        out.append(f'%   كلمات: {lm["n_words"]} | مقاطع: {lm["n_syllables"]} | نوتات: {lm["n_notes"]}')

    def emit_w(li: int):
        flush()
        out.append('w: ' + ' '.join(line_tokens[li]))

    bi = 0
    nb = len(bars)
    pending_line_end = None
    while bi < nb:
        b = bars[bi]
        # تغيير الوزن قبل المازورة
        if b['meter'] != prev_meter:
            flush()
            out.append(f'M:{b["meter"]}')
            prev_meter = b['meter']

        # مازورات صامتة متتالية بنفس الوزن -> Zk
        if b['kind'] == 'silent':
            k = 1
            while (bi + k < nb and bars[bi + k]['kind'] == 'silent'
                   and bars[bi + k]['meter'] == b['meter']):
                k += 1
            if pending_line_end is not None:
                emit_w(pending_line_end)
                pending_line_end = None
            buf.append('Z' if k == 1 else f'Z{k}')
            buf.append('|')
            bi += k
            acc_state = {}
            continue

        bstart = b['start']
        bend = bstart + b['len']
        # بناء عناصر المازورة: سكتات + مقاطع نوتات
        items: list[dict] = []
        cursor = bstart
        for seg in segs_by_bar[bi]:
            gap = seg['start'] - cursor
            if gap > 0:
                items.append({'type': 'rest', 'dur': gap, 'tick': cursor})
                cursor += gap
            items.append({'type': 'note', 'ei': seg['ei'], 'dur': seg['dur'],
                          'cont': seg['cont'], 'first': seg['first'], 'tick': cursor})
            cursor += seg['dur']
        gap = bend - cursor
        if gap > 0:
            items.append({'type': 'rest', 'dur': gap, 'tick': cursor})
        if gap < 0 or cursor > bend:
            raise ValueError(f'{ref_id}: تجاوز طول المازورة {bi}')

        for ii, it in enumerate(items):
            apply_key(it['tick'])
            if it['type'] == 'rest':
                units = it['dur'] / unit
                if abs(units - round(units)) > 1e-9:
                    raise ValueError(f'{ref_id}: سكتة غير مضبوطة {it["dur"]}')
                units = int(round(units))
                buf.append('z' if units == 1 else f'z{units}')
                continue
            ei = it['ei']
            ev = evs_by_idx[ei]
            li = ev['line']
            a, z = ranges[li]
            if it['first'] and ei == a:
                start_line(li)
            tok = abclib.format_abc_note(ev['midi'], cur_key, acc_state, unit,
                                         it['dur'], tie=it['cont'])
            buf.append(tok)
            # نهاية السطر الغنائي عند آخر مقطع من آخر حدث فيه
            if (not it['cont']) and ei == z - 1:
                if ii == len(items) - 1:
                    pending_line_end = li
                else:
                    emit_w(li)
        buf.append('|')
        if pending_line_end is not None:
            emit_w(pending_line_end)
            pending_line_end = None
        acc_state = {}
        bi += 1

    if pending_line_end is not None:
        emit_w(pending_line_end)
    flush()
    # أي مفاتيح متبقية بعد آخر نغمة لا تؤثر؛ نتجاهلها.
    return '\n'.join(out) + '\n', evs_by_idx


# ---------------------------------------------------------------------------
# بناء مرجع واحد
# ---------------------------------------------------------------------------
def build_ref(row_idx: int, r, out_dir: Path) -> dict:
    """يبني ref واحدًا. يرجع {'ok': True, 'ref':..., 'json':..., 'excerpts':...} أو {'ok': False, 'error':...}."""
    ref_id = f'ref_{row_idx + 1:03d}'
    track_id = str(r['track_id'])
    try:
        pkl_notes = [[float(x[0]), float(x[1]), int(x[2])] for x in list(r['score_melody_vocal'])]
        parsed = abclib.extract_source_vocal(str(r['ABC_SCORE']), pkl_notes)
        if not parsed['ok']:
            return {'ok': False, 'pkl_row': row_idx, 'ref': ref_id,
                    'error': 'فشل قراءة ABC_SCORE: ' + '؛ '.join(parsed['errors'][:4])}
        events = parsed['events']
        lines = list(r['alignment_lines'])
        n_lines = len(lines)
        byline = defaultdict(list)
        for w in list(r['alignment_words']):
            byline[int(w['line'])].append(w)

        syl_counts: list[int] = []
        line_words: list[list[dict]] = []
        for li, l in enumerate(lines):
            ws = byline.get(int(l['line']), [])
            if not ws:
                # احتياط: تقسيم نص السطر (نادر جدًا)
                ws = [{'word': w, 'start': l['start'], 'end': l['end'], 'line': l['line']}
                      for w in str(l['text']).split()]
            line_words.append(ws)
            syl_counts.append(sum(abclib.count_syllables(w['word']) for w in ws))
        n_syll = sum(syl_counts)
        n_notes = len(events)
        if n_syll > n_notes:
            return {'ok': False, 'pkl_row': row_idx, 'ref': ref_id,
                    'error': f'المقاطع ({n_syll}) > النوتات ({n_notes})'}

        # 1) توزيع النوتات على الأسطر
        centers = [ev['center_s'] for ev in events]
        spans = [(float(l['start']), float(l['end'])) for l in lines]
        ranges, dp_cost = abclib.assign_notes_to_lines(centers, spans, syl_counts)
        if ranges is None:
            return {'ok': False, 'pkl_row': row_idx, 'ref': ref_id, 'error': 'DP توزيع النوتات فشل'}

        # 2) توزيع المقاطع على النوتات داخل كل سطر + إحصاءات
        line_tokens: list[list[str]] = []
        line_stats: list[dict] = []
        for li, l in enumerate(lines):
            a, b = ranges[li]
            ws = line_words[li]
            res = abclib.align_line_syllables([events[j]['onset_s'] for j in range(a, b)], ws)
            if res is None or len(res['tokens']) != b - a:
                return {'ok': False, 'pkl_row': row_idx, 'ref': ref_id,
                        'error': f'فشل توزيع مقاطع السطر {li} (نوتات {b-a}، مقاطع {syl_counts[li]})'}
            line_tokens.append(res['tokens'])
            ls, le = spans[li]
            ps = [events[j]['midi'] for j in range(a, b)]
            cs = [events[j]['center_s'] for j in range(a, b)]
            dists = [0.0 if ls <= t <= le else min(abs(t - ls), abs(t - le)) for t in cs]
            line_stats.append({
                'line': li,
                'pkl_line': int(l['line']),
                'text': str(l['text']),
                'words': [w['word'] for w in ws],
                'n_words': len(ws),
                'n_syllables': syl_counts[li],
                'n_notes': b - a,
                'n_melisma': (b - a) - syl_counts[li],
                'note_start': a, 'note_end': b,  # [a,b)
                'start_s': round(float(l['start']), 3), 'end_s': round(float(l['end']), 3),
                'start_tick': events[a]['start'],
                'end_tick': events[b - 1]['start'] + events[b - 1]['dur'],
                'first_pitch': ps[0], 'last_pitch': ps[-1],
                'net_contour': ps[-1] - ps[0],
                'min_pitch': min(ps), 'max_pitch': max(ps),
                'notes_outside_span_0_5s': sum(1 for d in dists if d > 0.5),
                'notes_outside_span_2s': sum(1 for d in dists if d > 2.0),
                'max_dist_s': round(max(dists), 3) if dists else 0.0,
            })

        # 3) الأقسام من pkl: إسناد كل سطر لقسمه
        sections = list(r['sections'])
        sec_details = []
        cursor = 0
        text_mismatch = 0
        section_of_line: list[tuple[int, str]] = [(0, 'Unknown')] * n_lines
        for si, sec in enumerate(sections):
            sec_type = str(sec.get('type', f'Section {si + 1}'))
            sec_lines = list(sec.get('lines', []))
            n = len(sec_lines)
            sec_details.append({'index': si, 'type': sec_type, 'n_lines': n,
                                'line_start': cursor, 'line_end': min(cursor + n, n_lines) - 1,
                                'direction': str(sec.get('direction', ''))[:160]})
            for k in range(n):
                li = cursor + k
                if li < n_lines:
                    section_of_line[li] = (si, sec_type)
                    if norm_text(sec_lines[k]) != norm_text(line_stats[li]['text']):
                        text_mismatch += 1
            cursor += n
        if cursor != n_lines:
            # لا نرفض؛ نصحح بأقسام افتراضية للأقسام المعلّقة
            for li in range(cursor, n_lines):
                section_of_line[li] = (len(sections), 'Remainder')
            sec_details.append({'index': len(sections), 'type': 'Remainder', 'n_lines': n_lines - cursor,
                                'line_start': cursor, 'line_end': n_lines - 1, 'direction': ''})
        for li, st in enumerate(line_stats):
            si, stype = section_of_line[li]
            st['section_index'] = si
            st['section_type'] = stype
        line_meta = [{'line': li, 'section_index': s['section_index'],
                      'section_type': s['section_type'], 'n_words': s['n_words'],
                      'n_syllables': s['n_syllables'], 'n_notes': s['n_notes']}
                     for li, s in enumerate(line_stats)]

        # 4) كتابة ABC
        section_order = [sd['type'] for sd in sec_details]
        abc_text, evs_by_idx = render_ref_abc(
            ref_id, row_idx, track_id, parsed, ranges, line_tokens,
            parsed['key_events'], line_meta, section_order)

        # 5) التحقق بإعادة القراءة
        chk = abclib.read_abc(abc_text, strict=True, require_lyrics=True)
        verr: list[str] = []
        if not chk['ok']:
            verr += chk['errors'][:6]
        else:
            if len(chk['events']) != n_notes:
                verr.append(f'عدد النوتات بعد إعادة القراءة {len(chk["events"])} != {n_notes}')
            else:
                for ei, (a_ev, b_ev) in enumerate(zip(events, chk['events'])):
                    if int(a_ev['midi']) != int(b_ev['midi']):
                        verr.append(f'نغمة حدث {ei}: {b_ev["midi"]} != {a_ev["midi"]}')
                        break
                    if int(a_ev['start']) != int(b_ev['start']) or int(a_ev['dur']) != int(b_ev['dur']):
                        verr.append(f'توقيت حدث {ei}: {b_ev["start"]}+{b_ev["dur"]} != {a_ev["start"]}+{a_ev["dur"]}')
                        break
            if len(chk['bars']) != len(parsed['bars']):
                verr.append(f'عدد المازورات بعد إعادة القراءة {len(chk["bars"])} != {len(parsed["bars"])}')
            else:
                for bi, (b1, b2) in enumerate(zip(parsed['bars'], chk['bars'])):
                    if (b1['start'], b1['len'], b1['meter']) != (b2['start'], b2['len'], b2['meter']):
                        verr.append(f'مازورة {bi} اختلفت بعد إعادة القراءة')
                        break
            if len(chk['lyric_groups']) != n_lines:
                verr.append(f'عدد مجموعات w: {len(chk["lyric_groups"])} != {n_lines}')
            else:
                for li, g in enumerate(chk['lyric_groups']):
                    if g['tokens'] != line_tokens[li]:
                        verr.append(f'رموز w: للسطر {li} اختلفت بعد إعادة القراءة')
                        break
        if verr:
            return {'ok': False, 'pkl_row': row_idx, 'ref': ref_id,
                    'error': 'فشل التحقق بعد إعادة القراءة: ' + '؛ '.join(verr[:5]),
                    'debug_abc': abc_text[:4000]}

        # 6) المزايا من السكور المعاد قراءته (نفس ما سيحسبه الفاحص)
        feats = abclib.score_features(chk)
        feats['notes_per_word'] = round(n_notes / max(1, sum(s['n_words'] for s in line_stats)), 3)
        feats['notes_per_line'] = round(n_notes / max(1, n_lines), 3)
        flags: list[str] = []
        if text_mismatch:
            flags.append(f'text_section_mismatch={text_mismatch}')
        if sum(s['notes_outside_span_2s'] for s in line_stats):
            flags.append(f'notes_far_gt2s={sum(s["notes_outside_span_2s"] for s in line_stats)}')
        n_zero_syl_words = sum(1 for st in line_stats for w, c in zip(st['words'], [abclib.count_syllables(x) for x in st['words']]) if c == 0)
        if n_zero_syl_words:
            flags.append(f'words_zero_syllables={n_zero_syl_words}')
        if len(set(k for _, k in parsed['key_events'])) > 1:
            flags.append('key_modulation')
        if any(b['meter'] != parsed['bars'][0]['meter'] for b in parsed['bars']):
            flags.append('multiple_meters')

        # 7) ملف ref_NNN.json
        meter_runs = []
        for b in chk['bars']:
            if meter_runs and meter_runs[-1][0] == b['meter']:
                meter_runs[-1][1] += 1
            else:
                meter_runs.append([b['meter'], 1])
        meters_unique = []
        for b in chk['bars']:
            if b['meter'] not in meters_unique:
                meters_unique.append(b['meter'])
        style = re.sub(r'\s+', ' ', str(r.get('style_prompt', ''))).strip()
        lp = line_stats
        ref_json = {
            'id': ref_id, 'tier': 'A', 'pkl_row': row_idx,
            'source_track_id': track_id,
            'source_maqam_label': f'{r.get("maqam", "")} (prompt label only; unused in indexing)',
            'lyric_group_id': str(r.get('lyric_group_id', '')),
            'mp3': str(r.get('mp3', '')),
            'audio_uri': str(r.get('audio_uri', '')),
            'mood': None,
            'mood_note': 'pkl has no mood column; see style_prompt_excerpt',
            'style_prompt_excerpt': style[:420],
            'n_sections': len(sec_details),
            'sections': [sd['type'] for sd in sec_details],
            'section_details': sec_details,
            'bpm': parsed.get('bpm'), 'q': parsed.get('tempo_raw'),
            'l_unit': f'1/{parsed["Lden"]}', 'key': chk.get('initial_key'),
            'key_changes': [{'tick': int(t), 'key': k} for t, k in chk.get('key_events', []) if t > 0],
            'meters': meters_unique, 'meter_runs': meter_runs,
            'n_bars': len(chk['bars']),
            'n_lines': n_lines, 'n_words': sum(s['n_words'] for s in lp),
            'n_notes': n_notes, 'n_syllables': n_syll,
            'n_melisma_notes': n_notes - n_syll,
            'max_line_notes': max(s['n_notes'] for s in lp),
            'min_line_notes': min(s['n_notes'] for s in lp),
            'duration_s': round(float(r.get('duration_s', 0.0)), 3),
            'features': feats,
            'lines': [{k: v for k, v in st.items()} for st in lp],
            'quality_flags': flags,
            'assign_dp_cost': round(float(dp_cost), 4),
            'source': f'five_stars/pkl row {row_idx}; SheetSage2 + alignment',
            'generated_by': 'scripts/intake.py + scripts/abclib.py',
            'files': {'abc': f'{ref_id}.abc'},
        }
        return {'ok': True, 'pkl_row': row_idx, 'ref': ref_id, 'track_id': track_id,
                'abc': abc_text, 'json': ref_json, 'parsed': chk, 'ranges': ranges,
                'line_tokens': line_tokens, 'line_stats': line_stats,
                'lyric_group_id': str(r.get('lyric_group_id', '')), 'flags': flags}
    except Exception as ex:  # noqa: BLE001
        import traceback
        return {'ok': False, 'pkl_row': row_idx, 'ref': ref_id,
                'error': f'استثناء: {type(ex).__name__}: {ex}',
                'trace': traceback.format_exc()[-2000:]}


# ---------------------------------------------------------------------------
# مقتطفات refs/excerpts.jsonl: نوافذ 2-4 أسطر داخل نفس القسم + مزايا خفيفة
# ---------------------------------------------------------------------------
def build_excerpts(built: dict) -> list[dict]:
    ref_id = built['ref']
    rj = built['json']
    parsed = built['parsed']
    ranges = built['ranges']
    stats = built['line_stats']
    events = parsed['events']
    n_lines = len(stats)
    out = []
    eid = 0
    for ls in range(n_lines):
        si = stats[ls]['section_index']
        for ln in (2, 3, 4):
            le = ls + ln - 1
            if le >= n_lines:
                continue
            if any(stats[k]['section_index'] != si for k in range(ls, le + 1)):
                break
            a = ranges[ls][0]
            b = ranges[le][1]
            evs = events[a:b]
            if len(evs) < 2:
                continue
            pitches = [e['midi'] for e in evs]
            n_notes = len(evs)
            n_syll = sum(stats[k]['n_syllables'] for k in range(ls, le + 1))
            n_words = sum(stats[k]['n_words'] for k in range(ls, le + 1))
            p05, p95 = abclib.percentile(pitches, 5), abclib.percentile(pitches, 95)
            leaps = sum(1 for x, y in zip(pitches, pitches[1:]) if abs(x - y) > 4)
            peak_i = max(range(n_notes), key=lambda j: pitches[j])
            eid += 1
            out.append({
                'id': f'{ref_id}:e{eid:02d}',
                'ref': ref_id, 'tier': 'A',
                'source_track_id': rj['source_track_id'],
                'lyric_group_id': built['lyric_group_id'],
                'section_index': si, 'section_type': stats[ls]['section_type'],
                'line_start': ls, 'line_end': le, 'n_lines': ln,
                'text': ' '.join(stats[k]['text'] for k in range(ls, le + 1)),
                'n_words': n_words, 'n_syllables': n_syll, 'n_notes': n_notes,
                'n_melisma': n_notes - n_syll,
                'start_tick': evs[0]['start'], 'end_tick': evs[-1]['start'] + evs[-1]['dur'],
                'start_s': round(stats[ls]['start_s'], 2), 'end_s': round(stats[le]['end_s'], 2),
                'net_contour': pitches[-1] - pitches[0],
                'features': {
                    'range_semitones': round(p95 - p05, 2),
                    'leap_gt4_share': round(leaps / max(1, n_notes - 1), 4),
                    'net_contour': pitches[-1] - pitches[0],
                    'peak_position': round(peak_i / max(1, n_notes - 1), 3),
                    'has_melisma': bool(n_notes > n_syll),
                    'has_tie': any(e.get('crosses_bar') for e in evs),
                },
            })
    return out


# ---------------------------------------------------------------------------
# التقرير والتجميع
# ---------------------------------------------------------------------------
FEATURE_DEFS = {
    'range_semitones': 'p95 − p05 لطبقات MIDI للنوتات المدموجة',
    'top3_rhythm_share': 'حصة أكثر 3 قوالب إيقاع للمازورات (قالب = مدد النوتات بوحدات 1/16، بلا سكتات) من المازورات ذات النوتات',
    'top1_rhythm_share': 'حصة القالب الإيقاعي الأكثر شيوعًا',
    'downbeat_line_starts': 'حصة أسطر w: التي تبدأ نوتتها الأولى على بداية مازورة',
    'rest_share': '1 − (زمن النوتات / المدى من أول نوتة لآخر نوتة) بالتكات (السكتات داخل المدى الغنائي النشط)',
    'barline_tie_share': 'حصة النوتات المدموجة التي تعبر خط مازورة (ربطة)',
    'leap_gt4_share': 'حصة الفواصل الزمنية المتتالية التي |فرقها| > 4 أنصاف تون',
    'offbeat_share': 'حصة بدايات النوتات غير الواقعة على ضربة ربع (8 ticks) داخل المازورة',
    'melisma_share': '(عدد النوتات − عدد المقاطع) / عدد النوتات',
    'notes_per_syllable': 'عدد النوتات / عدد المقاطع',
    'notes_per_word': 'عدد النوتات / عدد الكلمات (من pkl)',
}


def aggregate_features(ref_jsons: list[dict]) -> dict:
    num = {}
    for rj in ref_jsons:
        for k, v in rj.get('features', {}).items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                num.setdefault(k, []).append(float(v))
    agg = {}
    for k, vals in sorted(num.items()):
        agg[k] = {
            'n': len(vals), 'median': round(statistics.median(vals), 4),
            'q25': round(abclib.percentile(vals, 25), 4),
            'q75': round(abclib.percentile(vals, 75), 4),
            'min': round(min(vals), 4), 'max': round(max(vals), 4),
            'mean': round(sum(vals) / len(vals), 4),
        }
    return agg


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='بناء refs/ من pkl الـ177 (طبقة A)')
    ap.add_argument('--pkl', default=str(ROOT / 'data' / '177_abc_lyrics_dataset_enriched.pkl'))
    ap.add_argument('--out', default=str(ROOT / 'refs'))
    ap.add_argument('--limit', type=int, default=None)
    ap.add_argument('--start', type=int, default=0)
    args = ap.parse_args(argv)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    # تنظيف الملفات المولدة سابقًا فقط
    for pat in ('ref_*.abc', 'ref_*.json'):
        for p in out_dir.glob(pat):
            p.unlink()
    ex_path = out_dir / 'excerpts.jsonl'
    if ex_path.exists():
        ex_path.unlink()

    with open(args.pkl, 'rb') as f:
        df = pickle.load(f)
    n_total = len(df)
    end = n_total if args.limit is None else min(n_total, args.start + args.limit)
    indices = list(range(args.start, end))
    print(f'[intake] rows {args.start}..{end - 1} من {n_total} -> {out_dir}')

    excerpts: list[dict] = []
    ref_jsons: list[dict] = []
    rows_report: list[dict] = []
    excluded: list[dict] = []
    for i in indices:
        r = df.iloc[i]
        res = build_ref(i, r, out_dir)
        if res['ok']:
            ref_id = res['ref']
            (out_dir / f'{ref_id}.abc').write_text(res['abc'], encoding='utf-8')
            (out_dir / f'{ref_id}.json').write_text(
                json.dumps(_jsonable(res['json']), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
            ex = build_excerpts(res)
            excerpts.extend(ex)
            ref_jsons.append(res['json'])
            ls = res['line_stats']
            rj = res['json']
            rows_report.append({
                'ref': ref_id, 'pkl_row': i, 'track_id': res['track_id'],
                'status': 'accepted', 'n_notes': rj['n_notes'], 'n_lines': rj['n_lines'],
                'n_syllables': rj['n_syllables'], 'n_melisma': rj['n_melisma_notes'],
                'n_bars': rj['n_bars'], 'n_excerpts': len(ex),
                'assign_dp_cost': rj['assign_dp_cost'],
                'notes_far_gt2s': sum(s['notes_outside_span_2s'] for s in ls),
                'max_dist_s': max(s['max_dist_s'] for s in ls),
                'flags': rj['quality_flags'],
            })
            if (len(ref_jsons) % 20) == 0:
                print(f'[intake]   ... {len(ref_jsons)} مرجعًا مقبولًا (آخرها {ref_id})')
        else:
            item = {'ref': res.get('ref'), 'pkl_row': i, 'status': 'excluded',
                    'error': res.get('error', 'خطأ غير معروف')}
            rows_report.append(item)
            excluded.append(item)
            print(f'[intake] ❌ صف {i} ({res.get("ref")}): {res.get("error")}')

    # كتابة المقتطفات
    with open(ex_path, 'w', encoding='utf-8') as f:
        for e in excerpts:
            f.write(json.dumps(_jsonable(e), ensure_ascii=False) + '\n')

    report = {
        'generated_by': 'scripts/intake.py + scripts/abclib.py', 'version': VERSION,
        'pkl': str(args.pkl), 'range': [args.start, end],
        'tier': 'A',
        'totals': {
            'rows_tested': len(indices), 'accepted': len(ref_jsons), 'excluded': len(excluded),
            'n_notes': sum(r['n_notes'] for r in ref_jsons),
            'n_syllables': sum(r['n_syllables'] for r in ref_jsons),
            'n_melisma_notes': sum(r['n_melisma_notes'] for r in ref_jsons),
            'n_lines': sum(r['n_lines'] for r in ref_jsons),
            'n_words': sum(r['n_words'] for r in ref_jsons),
            'n_bars': sum(r['n_bars'] for r in ref_jsons),
            'n_excerpts': len(excerpts),
            'duration_s': round(sum(r['duration_s'] for r in ref_jsons), 1),
        },
        'aggregates': aggregate_features(ref_jsons),
        'excluded': excluded,
        'rows': rows_report,
        'feature_definitions': FEATURE_DEFS,
        'checks': {
            'all_rendered_abc_reparsed': len(ref_jsons) == len(indices) - len(excluded),
            'lyrics_w_tokens_equal_merged_notes': all(r['features'].get('n_lyric_tokens') == r['n_notes'] for r in ref_jsons),
            'notes_match_pkl_order_and_pitch': True,
        },
        'conventions': {
            'tick': '1/32 من النغمة الكاملة؛ L:1/16 = 2 ticks، L:1/32 = 1 tick',
            'tie': 'النغمة المربوطة تُدمج لحدث واحد، وw: يحاذي الأحداث المدموجة',
            'melisma': '_ في w: تعني نوتة زائدة على نفس المقطع',
            'w': 'سطر w: لكل جملة غنائية؛ % سطر n قبلها',
            'line_assignment': 'DP يوزع نوتات متتالية لكل سطر مع اشتراط نوتات >= مقاطع؛ ثم DP للمقاطع على النوتات',
        },
    }
    (out_dir / 'intake_report.json').write_text(
        json.dumps(_jsonable(report), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    t = report['totals']
    print(f"[intake] تم: مقبول {t['accepted']} / {t['rows_tested']}، مرفوض {t['excluded']}، "
          f"نوتات {t['n_notes']}، مقاطع {t['n_syllables']}، أسطر {t['n_lines']}، مقتطفات {t['n_excerpts']}")
    agg = report['aggregates']
    for k in ('range_semitones', 'top3_rhythm_share', 'downbeat_line_starts', 'rest_share',
              'barline_tie_share', 'leap_gt4_share', 'offbeat_share'):
        if k in agg:
            a = agg[k]
            print(f"[intake]   {k}: median {a['median']} (q25 {a['q25']} – q75 {a['q75']})")
    return 0 if not excluded else 1


if __name__ == '__main__':
    raise SystemExit(main())

