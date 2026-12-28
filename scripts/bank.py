#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bank.py — تفكيك refs/ (طبقة A) إلى وحدات مفهرسة ببطاقات ومقابض تكييف.

المخرجات في bank/ (كل ملف JSONL، سطر لكل وحدة):
  blueprints.jsonl      سك يتكرر ~177: أقسام، أدوار الأسطر، الذروة/الهدوء، النَّفَس
  rhythm_templates.jsonl قوالب إيقاع المازورات مكمّمة على 1/16 (+مدخل/سكتات/مزامنة)
  contours.jsonl        كنتور كل سطر غنائي: خطوات، شكل، مدخل، قفلة، طاقة/دور
  phrases.jsonl         مقتطفات 2–4 أسطر مع ABC صالح وw: (وحدة كاملة بلا حد لكل سكور، لا يُنسخ)
  motifs.jsonl          موتيفات 2–5 نوتات مجمّعة (خطوات+مدد) مع سياقها
  cadences.jsonl        قفلات ومليسما وأنماط نَفَس (kind = cadence|melisma|breath)
  cards.jsonl           بطاقة مختصرة لكل وحدة (نوع، مصدر/طبقة، مزايا، مقابض، مقتطف)
  bank_report.json      إحصاءات البناء وقواعد التجميع

القواعد:
  • الفهرس بالمزايا اللحنية/الإيقاعية لا بوسم المقام؛ لا يُستعمل الوسم إطلاقًا.
  • الطبقة A فقط (177) هي القدوة الآن؛ B/C يُضافان لاحقًا بوسم tier مختلف من نفس المخطط.
  • كل وحدة لها سجل أصل (ref/pkl_row/تراك/أسطر/مازورات) + adaptation_handles.
  • موتيفات/قفلات/مليسما تُجمع حسب النمط (خطوات + مدد 1/16)؛ الموتيفات تُبقى إذا تكررت ≥2.

الاستعمال:
    python3 scripts/bank.py [--refs refs] [--out bank] [--limit N]
"""
from __future__ import annotations

import argparse
import bisect
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import abclib  # noqa: E402

BANK_VERSION = 1
TIER = 'A'
MAX_EXAMPLES = 6
MOTIF_MIN_COUNT = 2


# ---------------------------------------------------------------------------
# 1) أدوات صغيرة
# ---------------------------------------------------------------------------
def _r(x, n=4):
    if x is None:
        return None
    return round(float(x), n)


def q16(dur_ticks: float) -> int:
    """تكميم مدة إلى وحدات 1/16 (tick=1/32 => 2 ticks لكل 1/16)، بحد أدنى 1."""
    return max(1, int(round(float(dur_ticks) / 2.0)))


def steps_of(evs) -> list[int]:
    ps = [int(e['midi']) for e in evs]
    return [b - a for a, b in zip(ps, ps[1:])]


def median_int(xs, default=0):
    return statistics.median(xs) if xs else default


def classify_shape(pitches: list[int]) -> str:
    """شكل الكنتور: flat/arch/valley/rising/falling/wave."""
    k = len(pitches)
    if k < 2:
        return 'flat'
    rng = max(pitches) - min(pitches)
    if rng <= 2:
        return 'flat'
    net = pitches[-1] - pitches[0]
    peak_i = max(range(k), key=lambda i: pitches[i])
    trough_i = min(range(k), key=lambda i: pitches[i])
    interior_hi = 0.15 * (k - 1) <= peak_i <= 0.85 * (k - 1)
    interior_lo = 0.15 * (k - 1) <= trough_i <= 0.85 * (k - 1)
    if interior_hi and pitches[peak_i] - max(pitches[0], pitches[-1]) >= 2:
        return 'arch'
    if interior_lo and min(pitches[0], pitches[-1]) - pitches[trough_i] >= 2:
        return 'valley'
    if net >= 3 and net >= 0.4 * rng:
        return 'rising'
    if net <= -3 and -net >= 0.4 * rng:
        return 'falling'
    return 'wave'


def move_name(step: int | None) -> str:
    if step is None:
        return 'none'
    if step == 0:
        return 'same'
    if 0 < step <= 2:
        return 'step_up'
    if -2 <= step < 0:
        return 'step_down'
    return 'leap_up' if step > 0 else 'leap_down'


def shape_name_ar(shape: str) -> str:
    return {'flat': 'مسطّح', 'arch': 'قوس صاعد ثم نازل', 'valley': 'وادٍ هابط ثم صاعد',
            'rising': 'صاعد', 'falling': 'هابط', 'wave': 'متموج'}.get(shape, shape)


def _add_example(group: dict, ref: str, ex, max_per_ref: int = 2) -> None:
    """يضيف مثالًا للمجموعة مع تنويع: لا أكثر من max_per_ref لكل مرجع."""
    if len(group['examples']) >= MAX_EXAMPLES:
        return
    if group['per_ref'].get(ref, 0) >= max_per_ref:
        return
    group['examples'].append(ex)
    group['per_ref'][ref] = group['per_ref'].get(ref, 0) + 1


def _new_group() -> dict:
    return {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}}


def _load_key_at_tick(parsed: dict):
    ke = sorted((int(t), k) for t, k in parsed.get('key_events', []))
    ticks = [t for t, _ in ke]

    def key_at(tick: int) -> str:
        i = bisect.bisect_right(ticks, int(tick)) - 1
        if i >= 0:
            return ke[i][1]
        return parsed.get('initial_key') or 'C'
    return key_at


ADAPT = {
    'blueprint': [
        'أعد توزيع الأسطر على الأقسام (حذف/تكرار قسم بحسب القصيدة)',
        'أزح الذروة والهدوء حسب المعنى والوزن',
        'عدّل عدد أسطر كل قسم وسكتاته بين الأقسام',
        'حافظ على قوس صاعد ثم خاتمة، وغيّر نوع الأقسام (مقطع/لازمة)',
    ],
    'rhythm_template': [
        'غيّر موضع الدخول بإزاحة السكتة الافتتاحية',
        'ادمج نوتتين أو قسّم نوتة طويلة بربطة',
        'اربط عبر خط المازورة أو أزل الربط',
        'وسّع/قلّص القالب لعدد مقاطع مختلف مع إبقاء شكل الإيقاع',
        'أعد ترتيب النوتات داخل القالب نفسه',
    ],
    'contour': [
        'انقل الطبقة ±أوكتاف أو ±2–5 أنصاف تون',
        'اعكس الاتجاه أو اقلب القفزات مع الحفاظ على الذروة',
        'بدّل القفلة (الدرجة الأخيرة) وموضع النوتة الأطول',
        'أزح الدخول (على الضربة/خارجها) وأضف سكتة أو ربطا',
        'أعد توزيع المقاطع على نفس الكنتور (مليسما أكثر أو أقل)',
    ],
    'phrase': [
        'غيّر الطبقة/المفتاح وأعد توزيع المقاطع على النغمات',
        'عدّل أول وآخر نوتة وأضف/أزل ربطات وسكتات',
        'أدخل أو أخرج مليسما على مقطع مناسب',
        'اقتبس المقتطف وحدةً كاملة بلا حد عددي للسكور وكيّفه وأعد كتابة كلماته بأمانة، والنسخ يُفحص بعد الكتابة',
        'بدّل القفلة وبعض خطوات الوسط مع حفظ الكلمات والأسطر',
    ],
    'motif': [
        'انقل الطبقة/الأوكتاف',
        'غيّر الإيقاع أو مدد النوتات (تكرار، تسريع، إطالة الخاتمة)',
        'بدّل نغمة الخاتمة أو اتجاه خطوة واحدة',
        'أعد إدخاله في قسم آخر بدخول أو طبقة أو نهاية مختلفة',
        'أضف/احذف خطوة أو اربط النغمة الأخيرة بما بعدها',
    ],
    'cadence': [
        'بدّل الدرجة الأخيرة (قفلة على غير القرار)',
        'أطل أو قصّر النوتة الأخيرة',
        'حوّل القفلة إلى مليسما أو العكس',
        'أضف ربطا قبل النوتة الأخيرة أو أزله',
    ],
    'melisma': [
        'بدّل موضع المليسما إلى مقطع آخر',
        'قصّر أو مدّد التصعيد أو النزول',
        'غيّر اتجاه الزخرفة (صعود/هبوط/تعرج)',
        'حوّلها إلى نوتات مقسّمة أو اربطها بالنوتة السابقة',
    ],
    'breath': [
        'أطل أو قصّر السكتة بين الجملتين',
        'أزح النَّفَس ليكون بيكأب أو داخل المازورة',
        'أضف ربطا عابرًا للمازورة بدل السكتة',
        'بدّل نمط النَّفَس في جملة أخرى من السكور',
    ],
}

HANDLE_BY_TYPE = {
    'blueprint': ADAPT['blueprint'], 'rhythm_template': ADAPT['rhythm_template'],
    'contour': ADAPT['contour'], 'phrase': ADAPT['phrase'], 'motif': ADAPT['motif'],
    'cadence': ADAPT['cadence'], 'melisma': ADAPT['melisma'], 'breath': ADAPT['breath'],
}


# ---------------------------------------------------------------------------
# 2) كتلة مقتطف ABC صالح (2–4 أسطر) من أحداث مرجع
# ---------------------------------------------------------------------------
def render_phrase_abc(unit_id: str, ref_id: str, evs: list[dict],
                      line_token_groups: list[list[str]], line_breaks: list[int],
                      meter: str, key: str, unit_ticks: int, Lden: int,
                      tempo_raw: str | None, bpm: float | None,
                      origin_note: str) -> tuple[str, int]:
    """يبني ABC مستقلًا لمقتطف: يعيد ترقيم المازورات من أول نوتة، والأربطة تُقسّم عند الخطوط.

    line_breaks: عدد الأحداث التراكمي عند نهاية كل سطر غنائي (حصرية).
    السكتات الداخلية تُقصّ إلى مازورة واحدة كحد أقصى (gaps_capped).
    """
    blen = abclib.meter_ticks(meter)
    out: list[str] = ['X:1', f'T:{unit_id} — مقتطف {ref_id}', f'M:{meter}', f'L:1/{Lden}']
    if tempo_raw:
        out.append(f'Q:{tempo_raw}')
    elif bpm:
        out.append(f'Q:1/4={bpm:g}')
    out.append(f'K:{key}')
    out.append(f'% {origin_note}')
    out.append('% مقتطف لحني من طبقة A للتكييف (وحدة كاملة بلا حد لكل سكور، لا نسخ حرفي طويل)')

    buf: list[str] = []
    pos = 0
    acc: dict = {}
    gaps_capped = 0

    def flush():
        nonlocal buf
        if buf:
            out.append(' '.join(buf))
            buf = []

    def close_bar():
        nonlocal pos, acc
        buf.append('|')
        flush()
        pos = 0
        acc = {}

    def emit_rest(dur: int):
        nonlocal pos
        while dur > 0:
            space = blen - pos
            take = min(dur, space)
            units = take / unit_ticks
            if abs(units - round(units)) > 1e-9:
                raise ValueError(f'سكتة غير مضبوطة على الشبكة: {take} tick')
            units = int(round(units))
            buf.append('z' if units == 1 else f'z{units}')
            pos += take
            dur -= take
            if pos == blen:
                close_bar()

    def emit_note(midi: int, dur: int):
        nonlocal pos
        while dur > 0:
            space = blen - pos
            take = min(dur, space)
            tie = dur > take
            buf.append(abclib.format_abc_note(midi, key, acc, unit_ticks, take, tie=tie))
            pos += take
            dur -= take
            if pos == blen:
                close_bar()

    li = 0
    prev_end = None
    for j, ev in enumerate(evs):
        if j > 0:
            gap = max(0, int(ev['start']) - int(prev_end))
            if gap > blen:
                gaps_capped += 1
                gap = blen
            if gap > 0:
                emit_rest(gap)
        emit_note(int(ev['midi']), int(ev['dur']))
        prev_end = int(ev['start']) + int(ev['dur'])
        if li < len(line_breaks) and j + 1 == line_breaks[li]:
            flush()
            out.append('w: ' + ' '.join(line_token_groups[li]))
            li += 1
    if pos > 0:
        emit_rest(blen - pos)
    flush()
    return '\n'.join(out) + '\n', gaps_capped


def u16(x) -> int:
    """إزاحة/فراغ بوحدات 1/16 (تسمح بالصفر)."""
    return int(round(float(x) / 2.0))


def shorten(s: str, n: int = 300) -> str:
    s = str(s)
    return s if len(s) <= n else s[:n - 1] + '…'


# ---------------------------------------------------------------------------
# 3) تحليل الأسطر والأقسام والأدوار
# ---------------------------------------------------------------------------
def compute_lines(ref_json: dict, parsed: dict) -> tuple[list[dict], list[dict], dict]:
    """يرجع (line_infos, section_details, roles_info)."""
    events = parsed['events']
    bars = parsed['bars']
    groups = parsed['lyric_groups']
    bar_starts = [b['start'] for b in bars]
    lj = ref_json['lines']
    infos: list[dict] = []
    prev_end = None
    for li, g in enumerate(groups):
        a, b = g['event_start'], g['event_end']
        es = events[a:b]
        pitches = [int(e['midi']) for e in es]
        durs = [int(e['dur']) for e in es]
        n = len(es)
        st = steps_of(es)
        bi = bisect.bisect_right(bar_starts, int(es[0]['start'])) - 1
        bi = max(0, min(bi, len(bars) - 1))
        bar = bars[bi]
        local = int(es[0]['start']) - int(bar['start'])
        gap_before = (int(es[0]['start']) - int(prev_end)) if prev_end is not None else 0
        prev_end = int(es[-1]['start']) + int(es[-1]['dur'])
        med_d = median_int(durs, 0)
        leaps = sum(1 for x in st if abs(x) > 4)
        ljli = lj[li]
        info = {
            'line': li, 'a': a, 'b': b, 'text': ljli['text'],
            'n_notes': n, 'n_words': ljli['n_words'], 'n_syllables': ljli['n_syllables'],
            'n_melisma': ljli['n_melisma'],
            'section_index': int(ljli['section_index']), 'section_type': ljli['section_type'],
            'midi': pitches, 'durs': durs, 'steps': st,
            'tokens': g['tokens'],
            'first_pitch': pitches[0], 'last_pitch': pitches[-1],
            'mean_pitch': _r(statistics.mean(pitches), 2),
            'min_pitch': min(pitches), 'max_pitch': max(pitches),
            'range_semitones': max(pitches) - min(pitches),
            'shape': classify_shape(pitches), 'net_contour': pitches[-1] - pitches[0],
            'peak_position': _r(max(range(n), key=lambda i: pitches[i]) / (n - 1), 3) if n > 1 else 0.0,
            'leaps_gt4': leaps,
            'leap_gt4_share': _r(leaps / (n - 1)) if n > 1 else 0.0,
            'largest_leap': max((abs(x) for x in st), default=0),
            'entry_offset_ticks': local, 'entry_offset_16': u16(local) if local > 0 else 0,
            'starts_downbeat': local == 0, 'first_bar': bi,
            'gap_before_ticks': max(0, gap_before), 'gap_before_16': u16(max(0, gap_before)),
            'dur_median_16': q16(med_d), 'first_dur_16': q16(durs[0]), 'last_dur_16': q16(durs[-1]),
            'last_dur_ratio': _r(durs[-1] / med_d, 2) if med_d else None,
            'melisma_rate': _r((n - int(ljli['n_syllables'])) / n) if n else 0.0,
            'start_tick': int(es[0]['start']), 'end_tick': int(es[-1]['start']) + int(es[-1]['dur']),
            'start_s': ljli.get('start_s'), 'end_s': ljli.get('end_s'),
            'role': 'verse', 'is_track_peak': False,
        }
        infos.append(info)

    # تطبيع الطاقة حسب متوسط طبقة السطر داخل التراك
    means = [x['mean_pitch'] for x in infos]
    lo, hi = min(means), max(means)
    for x in infos:
        x['energy'] = _r((x['mean_pitch'] - lo) / (hi - lo), 3) if hi - lo > 0.5 else 0.5

    # ---- الأقسام ----
    sections: list[dict] = []
    for sd in ref_json.get('section_details', []):
        ls, le = int(sd['line_start']), int(sd['line_end'])
        if ls < 0 or ls >= len(infos) or le < ls:
            continue
        le = min(le, len(infos) - 1)
        a, b = infos[ls]['a'], infos[le]['b']
        es = events[a:b]
        ps = [int(e['midi']) for e in es]
        ds = [int(e['dur']) for e in es]
        span = max(1, int(es[-1]['start']) + int(es[-1]['dur']) - int(es[0]['start']))
        n_syl = sum(infos[k]['n_syllables'] for k in range(ls, le + 1))
        sec = {
            'index': int(sd['index']), 'type': sd['type'], 'line_start': ls, 'line_end': le,
            'n_lines': le - ls + 1,
            'n_words': sum(infos[k]['n_words'] for k in range(ls, le + 1)),
            'n_syllables': n_syl, 'n_notes': len(es),
            'n_melisma': len(es) - n_syl,
            'melisma_rate': _r((len(es) - n_syl) / max(1, len(es))),
            'mean_pitch': _r(statistics.mean(ps), 2), 'min_pitch': min(ps), 'max_pitch': max(ps),
            'range_semitones': max(ps) - min(ps),
            'shape': classify_shape(ps), 'net_contour': ps[-1] - ps[0],
            'rest_share': _r(max(0.0, 1.0 - sum(ds) / span)),
            'start_tick': int(es[0]['start']), 'end_tick': int(es[-1]['start']) + int(es[-1]['dur']),
            'energy': _r(statistics.mean([infos[k]['energy'] for k in range(ls, le + 1)]), 3),
            'role': 'verse',
        }
        sections.append(sec)

    # ---- أدوار الأقسام (طاقة: ذروة/هدوء + نوع القسم) ----
    nsec = len(sections)
    roles = ['verse'] * nsec
    if nsec >= 2:
        middle = list(range(1, nsec - 1))
        if middle:
            peak_sec = max(middle, key=lambda i: sections[i]['mean_pitch'])
            roles[peak_sec] = 'peak'
            others = [i for i in middle if i != peak_sec]
            if others:
                calm_sec = min(others, key=lambda i: sections[i]['mean_pitch'])
                if sections[peak_sec]['mean_pitch'] - sections[calm_sec]['mean_pitch'] >= 1.5:
                    roles[calm_sec] = 'calm'
            for i in middle:
                if roles[i] != 'verse':
                    continue
                typ = str(sections[i]['type']).lower()
                if any(k in typ for k in ('chorus', 'hook', 'refrain')):
                    roles[i] = 'hook'
                elif 'bridge' in typ:
                    roles[i] = 'bridge'
                elif any(k in typ for k in ('interlude', 'instrumental', 'solo', 'break', 'distorted')):
                    roles[i] = 'interlude'
                elif 'verse' in typ:
                    roles[i] = 'verse'
                else:
                    roles[i] = 'build'
        roles[0] = 'opening'
        roles[-1] = 'closing'
    for i, sec in enumerate(sections):
        sec['role'] = roles[i]

    peak_line = max(range(len(infos)), key=lambda i: infos[i]['max_pitch'])
    calm_line = min(range(len(infos)), key=lambda i: (infos[i]['mean_pitch'], i))
    sec_by_index = {s['index']: s for s in sections}
    for x in infos:
        base = sec_by_index.get(x['section_index'], {}).get('role', 'verse')
        if x['line'] == peak_line:
            role = 'peak'
        elif base == 'peak':
            role = 'build' if x['line'] < peak_line else 'release'
        else:
            role = base
        x['role'] = role
        x['is_track_peak'] = (x['line'] == peak_line)

    roles_info = {'section_roles': roles, 'peak_line': peak_line, 'calm_line': calm_line}
    return infos, sections, roles_info


def build_blueprint(ref_id: str, ref_json: dict, parsed: dict, infos: list[dict],
                    sections: list[dict], roles_info: dict) -> dict:
    n = len(infos)
    base_feats = dict(ref_json.get('features', {}))
    peak_line = roles_info['peak_line']
    calm_line = roles_info['calm_line']
    gaps = [infos[i]['gap_before_ticks'] for i in range(1, n)]
    within = [infos[i]['gap_before_ticks'] for i in range(1, n)
              if infos[i]['section_index'] == infos[i - 1]['section_index']]
    across = [infos[i]['gap_before_ticks'] for i in range(1, n)
              if infos[i]['section_index'] != infos[i - 1]['section_index']]
    legato = sum(1 for g in gaps if g <= 0)
    breath = {
        'n_interline_gaps': len(gaps),
        'legato_share': _r(legato / len(gaps)) if gaps else None,
        'median_gap16_within_section': _r(median_int([u16(g) for g in within]), 2) if within else None,
        'median_gap16_across_sections': _r(median_int([u16(g) for g in across]), 2) if across else None,
        'longest_gap16': max((u16(g) for g in gaps), default=0),
    }
    feats = dict(base_feats)
    feats.update({
        'n_sections': len(sections), 'n_lines': n,
        'n_words': base_feats.get('n_words') or ref_json.get('n_words'),
        'n_syllables': base_feats.get('n_syllables') or ref_json.get('n_syllables'),
        'n_bars': len(parsed['bars']), 'bpm': parsed.get('bpm'),
        'meters': ref_json.get('meters', []),
        'peak_position_frac': _r(peak_line / (n - 1), 3) if n > 1 else 0.0,
        'calm_position_frac': _r(calm_line / (n - 1), 3) if n > 1 else 0.0,
        'peak_pitch': infos[peak_line]['max_pitch'],
        'calm_mean_pitch': infos[calm_line]['mean_pitch'],
        'section_roles': [s['role'] for s in sections],
        'line_roles': [x['role'] for x in infos],
        'median_interline_gap16': _r(median_int([u16(g) for g in gaps]), 2) if gaps else None,
        'breath_legato_share': breath['legato_share'],
    })
    return {
        'id': f'bp:{ref_id}', 'unit_type': 'blueprint', 'tier': TIER, 'ref': ref_id,
        'source_track_id': ref_json['source_track_id'], 'pkl_row': ref_json['pkl_row'],
        'lyric_group_id': ref_json.get('lyric_group_id'),
        'n_sections': len(sections), 'n_lines': n,
        'sections': sections,
        'peak_line': peak_line, 'peak_pitch': infos[peak_line]['max_pitch'],
        'peak_position_frac': feats['peak_position_frac'],
        'calm_line': calm_line, 'calm_mean_pitch': infos[calm_line]['mean_pitch'],
        'breath': breath,
        'bpm': parsed.get('bpm'), 'meters': ref_json.get('meters', []),
        'key': ref_json.get('key'), 'l_unit': ref_json.get('l_unit'),
        'features': feats,
        'adaptation_handles': ADAPT['blueprint'],
        'origin': f"{ref_id}; five_stars pkl row {ref_json['pkl_row']}; sections=" +
                  ' > '.join(f"{s['type']}({s['n_lines']})" for s in sections),
    }


# ---------------------------------------------------------------------------
# 4) بناء البنك من المراجع
# ---------------------------------------------------------------------------
class BankBuilder:
    def __init__(self):
        self.ref_meta: dict[str, dict] = {}
        self.blueprints: list[dict] = []
        self.contours: list[dict] = []
        self.phrases: list[dict] = []
        self.rhythm_groups: dict = {}
        self.motif_groups: dict = {}
        self.cadence_groups: dict = {}
        self.melisma_groups: dict = {}
        self.breath_groups: dict = {}
        self.phrase_errors: list[dict] = []
        self.line_role_counts: Counter = Counter()
        self.n_lines_total = 0
        self.n_phrase_checks = 0

    def _src(self, ref):
        m = self.ref_meta.get(ref, {})
        return m.get('source_track_id'), m.get('pkl_row'), m.get('lyric_group_id')

    # ---------------- مرجع واحد ----------------
    def process_ref(self, ref_id: str, ref_json: dict, parsed: dict, excerpts: list[dict]) -> None:
        self.ref_meta[ref_id] = {
            'source_track_id': ref_json['source_track_id'], 'pkl_row': ref_json['pkl_row'],
            'lyric_group_id': ref_json.get('lyric_group_id'),
        }
        infos, sections, roles_info = compute_lines(ref_json, parsed)
        events = parsed['events']
        bp = build_blueprint(ref_id, ref_json, parsed, infos, sections, roles_info)
        self.blueprints.append(bp)
        self.n_lines_total += len(infos)
        for inf in infos:
            self.line_role_counts[inf['role']] += 1
        ev_line: list = [None] * len(events)
        for inf in infos:
            for ei in range(inf['a'], inf['b']):
                ev_line[ei] = inf['line']

        for inf in infos:
            self.contours.append(self._contour_record(ref_id, ref_json, inf))
        self._collect_rhythm(ref_id, parsed, ev_line)
        for inf in infos:
            self._collect_line_units(ref_id, inf)
        for li in range(1, len(infos)):
            self._collect_breath(ref_id, infos[li - 1], infos[li])
        for ex in excerpts:
            self._build_phrase(ref_id, ref_json, parsed, ex, infos)

    def _contour_record(self, ref_id: str, ref_json: dict, inf: dict) -> dict:
        tid, row, lg = self._src(ref_id)
        st = inf['steps']
        feats = {
            'n_notes': inf['n_notes'], 'n_words': inf['n_words'], 'n_syllables': inf['n_syllables'],
            'n_melisma': inf['n_melisma'], 'steps': st, 'shape': inf['shape'],
            'net_contour': inf['net_contour'], 'range_semitones': inf['range_semitones'],
            'first_pitch': inf['first_pitch'], 'last_pitch': inf['last_pitch'],
            'mean_pitch': inf['mean_pitch'], 'min_pitch': inf['min_pitch'], 'max_pitch': inf['max_pitch'],
            'peak_position': inf['peak_position'], 'leaps_gt4': inf['leaps_gt4'],
            'leap_gt4_share': inf['leap_gt4_share'], 'largest_leap': inf['largest_leap'],
            'entry': 'downbeat' if inf['starts_downbeat'] else 'offbeat',
            'entry_offset_16': inf['entry_offset_16'], 'gap_before_16': inf['gap_before_16'],
            'dur_median_16': inf['dur_median_16'], 'first_dur_16': inf['first_dur_16'],
            'last_dur_16': inf['last_dur_16'], 'last_dur_ratio': inf['last_dur_ratio'],
            'melisma_rate': inf['melisma_rate'], 'energy': inf['energy'],
            'role': inf['role'], 'section_type': inf['section_type'],
            'cadence_steps': st[-3:] if st else [],
            'end_move': move_name(st[-1] if st else None),
            'start_move': move_name(st[0] if st else None),
        }
        return {
            'id': f"ct:{ref_id}:L{inf['line'] + 1:02d}", 'unit_type': 'contour', 'tier': TIER,
            'ref': ref_id, 'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
            'line': inf['line'], 'lines': [inf['line']],
            'section_index': inf['section_index'], 'section_type': inf['section_type'],
            'role': inf['role'], 'text': inf['text'],
            'features': feats, 'adaptation_handles': ADAPT['contour'],
            'origin': f"{ref_id} line {inf['line'] + 1}; five_stars pkl row {row}",
        }

    def _collect_rhythm(self, ref_id: str, parsed: dict, ev_line: list) -> None:
        events = parsed['events']
        bars = parsed['bars']
        bar_starts = [b['start'] for b in bars]
        ev_by_bar: dict[int, list[int]] = defaultdict(list)
        for ei, e in enumerate(events):
            bi = bisect.bisect_right(bar_starts, int(e['start'])) - 1
            if bi >= 0:
                ev_by_bar[bi].append(ei)
        for bi, bar in enumerate(bars):
            if bar['kind'] != 'notes':
                continue
            tmpl = tuple(abclib.bar_rhythm_template(bar))
            if not tmpl:
                continue
            meter = bar['meter']
            key = (tmpl, meter)
            off = 0
            rests: list[tuple[int, int]] = []
            onsets: list[int] = []
            offbeat = 0
            for t in bar['tokens']:
                if t['kind'] == 'rest':
                    rests.append((u16(off), q16(t['dur'])))
                else:
                    onsets.append(u16(off))
                    if int(off) % 8 != 0:
                        offbeat += 1
                off += int(t['dur'])
            eis = ev_by_bar.get(bi, [])
            es = [events[ei] for ei in eis]
            syl = sum(1 for e in es if e.get('lyric') not in ('_', '*', None))
            mel = sum(1 for e in es if e.get('lyric') in ('_', '*'))
            first_rest = rests[0] if rests and rests[0][0] == 0 else None
            g = self.rhythm_groups.setdefault(key, {
                'count': 0, 'refs': set(), 'examples': [], 'per_ref': {},
                'rests': Counter(), 'off_num': 0, 'off_den': 0, 'first_rest': Counter(),
            })
            g['count'] += 1
            g['refs'].add(ref_id)
            g['rests'][tuple(rests)] += 1
            g['off_num'] += offbeat
            g['off_den'] += len(onsets)
            g['first_rest'][first_rest] += 1
            if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref_id, 0) < 2:
                ex = {
                    'ref': ref_id, 'bar': bi,
                    'lines': sorted(set(ev_line[ei] for ei in eis if ev_line[ei] is not None)),
                    'meter': meter, 'template': list(tmpl),
                    'rest_pattern': [list(x) for x in rests], 'onsets_16': onsets,
                    'first_rest_16': first_rest[1] if first_rest else 0,
                    'midi': [e['midi'] for e in es] if es else
                            [t['midi'] for t in bar['tokens'] if t['kind'] == 'note'],
                    'lyrics': [e.get('lyric') for e in es if e.get('lyric') is not None],
                    'syllables': syl, 'melisma': mel,
                    'bar_start_tick': int(bar['start']), 'n_events_started': len(es),
                }
                g['examples'].append(ex)
                g['per_ref'][ref_id] = g['per_ref'].get(ref_id, 0) + 1

    def _collect_line_units(self, ref_id: str, inf: dict) -> None:
        pitches = inf['midi']
        durs = inf['durs']
        tokens = inf['tokens']
        n = len(pitches)
        line = inf['line']
        role = inf['role']
        # ---- موتيفات 2–5 نوتات ----
        for m in (2, 3, 4, 5):
            if n < m:
                continue
            for i in range(n - m + 1):
                st = tuple(pitches[i + j + 1] - pitches[i + j] for j in range(m - 1))
                du = tuple(q16(durs[i + j]) for j in range(m))
                key = (m, st, du)
                g = self.motif_groups.setdefault(key, {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}})
                g['count'] += 1
                g['refs'].add(ref_id)
                if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref_id, 0) < 2:
                    ex = (ref_id, line, i, n, tuple(pitches[i:i + m]), st, du,
                          tuple(tokens[i:i + m]), pitches[i - 1] if i > 0 else None,
                          pitches[i + m] if i + m < n else None, role, i == 0, i + m == n)
                    g['examples'].append(ex)
                    g['per_ref'][ref_id] = g['per_ref'].get(ref_id, 0) + 1
        # ---- قفلات: آخر 3 نوتات للسطر ----
        w = pitches[-3:]
        wd = durs[-3:]
        wl = tokens[-3:]
        st = tuple(w[j + 1] - w[j] for j in range(len(w) - 1))
        du = tuple(q16(x) for x in wd)
        key = (len(w), st, du)
        g = self.cadence_groups.setdefault(key, {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}})
        g['count'] += 1
        g['refs'].add(ref_id)
        if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref_id, 0) < 2:
            ex = (ref_id, line, tuple(w), st, du, tuple(wl), inf['last_dur_ratio'],
                  wl[-1] in ('_', '*'), role, n)
            g['examples'].append(ex)
            g['per_ref'][ref_id] = g['per_ref'].get(ref_id, 0) + 1
        # ---- مليسما: مقطع + نوتاته الزائدة ----
        i = 0
        while i < n:
            if tokens[i] not in ('_', '*', None):
                j = i + 1
                while j < n and tokens[j] in ('_', '*'):
                    j += 1
                if j - i >= 2:
                    m = j - i
                    rp = pitches[i:j]
                    rd = durs[i:j]
                    rst = tuple(rp[k + 1] - rp[k] for k in range(m - 1))
                    rdu = tuple(q16(x) for x in rd)
                    pos = 'final' if j == n else ('initial' if i == 0 else 'internal')
                    key = (m, rst, rdu, pos)
                    g = self.melisma_groups.setdefault(key, {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}})
                    g['count'] += 1
                    g['refs'].add(ref_id)
                    if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref_id, 0) < 2:
                        ex = (ref_id, line, i, tuple(rp), rst, rdu, tokens[i], tuple(tokens[i:j]),
                              pitches[i - 1] if i > 0 else None, pitches[j] if j < n else None,
                              pos, role, n)
                        g['examples'].append(ex)
                        g['per_ref'][ref_id] = g['per_ref'].get(ref_id, 0) + 1
                i = j
            else:
                i += 1

    def _collect_breath(self, ref_id: str, prev: dict, cur: dict) -> None:
        gap = int(cur['gap_before_ticks'])
        beats = gap / 8.0  # 8 ticks = ضربة ربع
        if gap <= 0:
            cat = 'legato'
        elif beats <= 0.5:
            cat = 'short_breath'
        elif beats <= 1.5:
            cat = 'breath'
        elif beats <= 4.0:
            cat = 'pause'
        else:
            cat = 'break'
        entry = 'downbeat' if cur['starts_downbeat'] else 'offbeat'
        key = (cat, entry)
        g = self.breath_groups.setdefault(key, {'count': 0, 'refs': set(), 'examples': [], 'per_ref': {}, 'gaps': []})
        g['count'] += 1
        g['refs'].add(ref_id)
        g['gaps'].append(round(beats, 3))
        if len(g['examples']) < MAX_EXAMPLES and g['per_ref'].get(ref_id, 0) < 2:
            ex = (ref_id, prev['line'], cur['line'], gap, round(beats, 3), entry,
                  cur['entry_offset_ticks'], prev['last_dur_16'], cur['first_dur_16'],
                  cur['section_index'] == prev['section_index'], prev['section_index'],
                  cur['section_index'], cur['role'])
            g['examples'].append(ex)
            g['per_ref'][ref_id] = g['per_ref'].get(ref_id, 0) + 1

    def _build_phrase(self, ref_id: str, ref_json: dict, parsed: dict, ex: dict, infos: list[dict]) -> None:
        groups = parsed['lyric_groups']
        events = parsed['events']
        ls, le = int(ex['line_start']), int(ex['line_end'])
        if ls < 0 or le >= len(groups):
            return
        a = groups[ls]['event_start']
        b = groups[le]['event_end']
        evs = events[a:b]
        tok_groups = [groups[li]['tokens'] for li in range(ls, le + 1)]
        breaks: list[int] = []
        acc = 0
        for li in range(ls, le + 1):
            acc += len(groups[li]['tokens'])
            breaks.append(acc)
        bar_starts = [br['start'] for br in parsed['bars']]
        bi = bisect.bisect_right(bar_starts, int(evs[0]['start'])) - 1
        bi = max(0, min(bi, len(parsed['bars']) - 1))
        meter = parsed['bars'][bi]['meter']
        key_at = _load_key_at_tick(parsed)
        key = key_at(evs[0]['start'])
        unit_id = ex['id']
        try:
            abc_text, capped = render_phrase_abc(
                unit_id, ref_id, evs, tok_groups, breaks, meter, key,
                parsed['unit_ticks'], parsed['Lden'], parsed.get('tempo_raw'), parsed.get('bpm'),
                f"{ref_id} أسطر {ls + 1}-{le + 1} (pkl صف {ref_json['pkl_row']})")
        except Exception as exc:  # noqa: BLE001
            self.phrase_errors.append({'id': unit_id, 'error': f'{type(exc).__name__}: {exc}'})
            return
        chk = abclib.read_abc(abc_text, strict=True, require_lyrics=True)
        flat_chk = [t for g in chk['lyric_groups'] for t in g['tokens']]
        flat_src = [t for g in tok_groups for t in g]
        ok = (chk['ok'] and len(chk['events']) == len(evs)
              and all(int(x['midi']) == int(y['midi']) for x, y in zip(chk['events'], evs))
              and len(chk['lyric_groups']) == len(tok_groups) and flat_chk == flat_src)
        self.n_phrase_checks += 1
        if not ok:
            self.phrase_errors.append({'id': unit_id, 'errors': chk['errors'][:4],
                                       'counts': [len(chk['events']), len(evs)]})
            return
        exf = dict(ex.get('features', {}))
        n_notes = len(evs)
        n_syl = int(ex['n_syllables'])
        pitches = [int(e['midi']) for e in evs]
        feats = {
            'n_lines': int(ex['n_lines']), 'n_notes': n_notes, 'n_syllables': n_syl,
            'n_words': int(ex['n_words']), 'n_melisma': n_notes - n_syl,
            'range_semitones': exf.get('range_semitones'),
            'leap_gt4_share': exf.get('leap_gt4_share'),
            'net_contour': exf.get('net_contour'),
            'peak_position': exf.get('peak_position'),
            'shape': classify_shape(pitches),
            'n_unique_dur16': len(set(q16(e['dur']) for e in evs)),
            'n_barline_ties': sum(1 for e in evs if e.get('crosses_bar')),
            'entry': 'downbeat' if infos[ls]['starts_downbeat'] else 'offbeat',
            'entry_offset_16': infos[ls]['entry_offset_16'],
            'gap_before_16': infos[ls]['gap_before_16'],
            'role': infos[ls]['role'], 'end_role': infos[le]['role'],
            'energy': _r(statistics.mean([infos[k]['energy'] for k in range(ls, le + 1)]), 3),
            'melisma_rate': _r((n_notes - n_syl) / max(1, n_notes)),
            'gaps_capped': capped,
        }
        tid, row, lg = self._src(ref_id)
        rec = {
            'id': unit_id, 'unit_type': 'phrase', 'tier': TIER, 'ref': ref_id,
            'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
            'lines': list(range(ls, le + 1)), 'line_start': ls, 'line_end': le,
            'n_lines': int(ex['n_lines']), 'section_index': ex['section_index'],
            'section_type': ex['section_type'], 'role': infos[ls]['role'],
            'end_role': infos[le]['role'], 'text': ex['text'],
            'n_words': int(ex['n_words']), 'n_syllables': n_syl, 'n_notes': n_notes,
            'n_melisma': n_notes - n_syl,
            'start_tick': int(evs[0]['start']),
            'end_tick': int(evs[-1]['start']) + int(evs[-1]['dur']),
            'key': key, 'meter': meter, 'bpm': parsed.get('bpm'),
            'l_unit': f"1/{parsed['Lden']}", 'gaps_capped': capped,
            'abc': abc_text, 'features': feats, 'usage_limit_per_score': 3,
            'adaptation_handles': ADAPT['phrase'],
            'origin': f"{ref_id} lines {ls + 1}-{le + 1}; five_stars pkl row {row}",
        }
        self.phrases.append(rec)

    # ---------------- تجميع الوحدات ----------------
    def finalize_rhythm(self) -> list[dict]:
        items = sorted(self.rhythm_groups.items(), key=lambda kv: (-kv[1]['count'], kv[0][1], kv[0][0]))
        recs = []
        for idx, (key, g) in enumerate(items, 1):
            tmpl, meter = key
            exs = g['examples']
            ref0 = exs[0]['ref'] if exs else None
            tid, row, lg = self._src(ref0)
            rests = [{'rest_pattern': [list(x) for x in k], 'count': v}
                     for k, v in g['rests'].most_common(4)]
            fr = g['first_rest'].most_common(1)
            feat = {
                'meter': meter, 'template': list(tmpl), 'n_notes': len(tmpl),
                'total_note_units_16': sum(tmpl), 'count': g['count'], 'n_refs': len(g['refs']),
                'n_distinct_rest_patterns': len(g['rests']), 'typical_rest_patterns': rests,
                'offbeat_onset_share': _r(g['off_num'] / g['off_den']) if g['off_den'] else None,
                'first_rest_mode_16': (fr[0][0][1] if fr and fr[0][0] else 0),
                'example_syllables': exs[0]['syllables'] if exs else None,
                'example_melisma': exs[0]['melisma'] if exs else None,
            }
            recs.append({
                'id': f'rt:{idx:05d}', 'unit_type': 'rhythm_template', 'tier': TIER,
                'ref': ref0, 'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
                'lines': list(exs[0]['lines']) if exs else [],
                'bars': [exs[0]['bar']] if exs else [], 'occurrences': g['count'],
                'n_refs': len(g['refs']), 'examples': exs, 'features': feat,
                'adaptation_handles': ADAPT['rhythm_template'],
                'origin': f"A corpus: {g['count']} bars in {len(g['refs'])} refs; e.g. {ref0} bar {exs[0]['bar'] if exs else '?'}",
            })
        return recs

    def finalize_motifs(self) -> list[dict]:
        items = [(k, g) for k, g in self.motif_groups.items() if g['count'] >= MOTIF_MIN_COUNT]
        items.sort(key=lambda kv: (-kv[1]['count'], kv[0]))
        recs = []
        for idx, (key, g) in enumerate(items, 1):
            n, steps, durs = key
            exs = []
            for t in g['examples']:
                ref, line, pos, line_notes, midi, st, du, lyrics, prev, nxt, role, at_start, at_end = t
                exs.append({'ref': ref, 'line': line, 'pos': pos, 'line_notes': line_notes,
                            'midi': list(midi), 'lyrics': list(lyrics), 'prev': prev, 'next': nxt,
                            'role': role, 'starts_at_line_start': at_start,
                            'ends_at_line_end': at_end})
            ref0 = exs[0]['ref'] if exs else None
            tid, row, lg = self._src(ref0)
            prefix = [0]
            for s in steps:
                prefix.append(prefix[-1] + s)
            feat = {
                'n_notes': n, 'steps': list(steps), 'durs16': list(durs),
                'count': g['count'], 'n_refs': len(g['refs']),
                'range_semitones': max(prefix) - min(prefix), 'net_contour': sum(steps),
                'shape': classify_shape(prefix), 'has_leap_gt4': any(abs(s) > 4 for s in steps),
                'has_repeated_note': any(s == 0 for s in steps),
                'example_starts_at_line_start_share': _r(sum(1 for e in exs if e['starts_at_line_start']) / len(exs)) if exs else None,
                'example_ends_at_line_end_share': _r(sum(1 for e in exs if e['ends_at_line_end']) / len(exs)) if exs else None,
                'example_roles': sorted(set(e['role'] for e in exs)),
            }
            recs.append({
                'id': f'mt:{idx:05d}', 'unit_type': 'motif', 'tier': TIER,
                'ref': ref0, 'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
                'lines': [exs[0]['line']] if exs else [], 'occurrences': g['count'],
                'n_refs': len(g['refs']), 'examples': exs, 'features': feat,
                'adaptation_handles': ADAPT['motif'],
                'origin': (f"A corpus: {g['count']} occurrences in {len(g['refs'])} refs; e.g. {ref0} line {exs[0]['line'] + 1}"
                           if exs else f"A corpus: {g['count']} occurrences"),
            })
        return recs

    def finalize_cadences(self) -> list[dict]:
        items = sorted(self.cadence_groups.items(), key=lambda kv: (-kv[1]['count'], kv[0]))
        recs = []
        for idx, (key, g) in enumerate(items, 1):
            n, steps, durs = key
            exs = []
            for t in g['examples']:
                ref, line, midi, st, du, lyrics, ratio, mel_end, role, line_notes = t
                exs.append({'ref': ref, 'line': line, 'midi': list(midi), 'steps': list(st),
                            'durs16': list(du), 'lyrics': list(lyrics),
                            'final_dur_ratio': ratio, 'melisma_end': mel_end,
                            'role': role, 'line_notes': line_notes})
            ref0 = exs[0]['ref'] if exs else None
            tid, row, lg = self._src(ref0)
            prefix = [0]
            for s in steps:
                prefix.append(prefix[-1] + s)
            feat = {
                'n_notes': n, 'steps': list(steps), 'durs16': list(durs),
                'count': g['count'], 'n_refs': len(g['refs']),
                'final_dur16': durs[-1], 'end_move': move_name(steps[-1] if steps else None),
                'shape': classify_shape(prefix),
                'example_final_long_share': _r(sum(1 for e in exs if (e['final_dur_ratio'] or 0) >= 1.5) / len(exs)) if exs else None,
                'example_melisma_end_share': _r(sum(1 for e in exs if e['melisma_end']) / len(exs)) if exs else None,
                'example_roles': sorted(set(e['role'] for e in exs)),
            }
            recs.append({
                'id': f'cd:{idx:05d}', 'unit_type': 'cadence', 'tier': TIER,
                'ref': ref0, 'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
                'lines': [exs[0]['line']] if exs else [], 'occurrences': g['count'],
                'n_refs': len(g['refs']), 'examples': exs, 'features': feat,
                'adaptation_handles': ADAPT['cadence'],
                'origin': (f"A corpus: {g['count']} line endings in {len(g['refs'])} refs; e.g. {ref0} line {exs[0]['line'] + 1}"
                           if exs else f"A corpus: {g['count']} line endings"),
            })
        return recs

    def finalize_melisma(self) -> list[dict]:
        items = sorted(self.melisma_groups.items(), key=lambda kv: (-kv[1]['count'], kv[0]))
        recs = []
        for idx, (key, g) in enumerate(items, 1):
            n, steps, durs, pos = key
            exs = []
            for t in g['examples']:
                ref, line, pos_in_line, midi, st, du, syl, lyrics, prev, nxt, position, role, line_notes = t
                exs.append({'ref': ref, 'line': line, 'pos': pos_in_line, 'midi': list(midi),
                            'steps': list(st), 'durs16': list(du), 'syllable': syl,
                            'lyrics': list(lyrics), 'prev': prev, 'next': nxt,
                            'position': position, 'role': role, 'line_notes': line_notes})
            ref0 = exs[0]['ref'] if exs else None
            tid, row, lg = self._src(ref0)
            prefix = [0]
            for s in steps:
                prefix.append(prefix[-1] + s)
            feat = {
                'n_notes': n, 'steps': list(steps), 'durs16': list(durs), 'position': pos,
                'count': g['count'], 'n_refs': len(g['refs']),
                'range_semitones': max(prefix) - min(prefix), 'net_contour': sum(steps),
                'shape': classify_shape(prefix),
                'example_syllables': sorted(set(e['syllable'] for e in exs)),
                'example_roles': sorted(set(e['role'] for e in exs)),
            }
            recs.append({
                'id': f'ml:{idx:05d}', 'unit_type': 'melisma', 'tier': TIER,
                'ref': ref0, 'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
                'lines': [exs[0]['line']] if exs else [], 'occurrences': g['count'],
                'n_refs': len(g['refs']), 'examples': exs, 'features': feat,
                'adaptation_handles': ADAPT['melisma'],
                'origin': (f"A corpus: {g['count']} melisma runs in {len(g['refs'])} refs; e.g. {ref0} line {exs[0]['line'] + 1}"
                           if exs else f"A corpus: {g['count']} melisma runs"),
            })
        return recs

    def finalize_breath(self) -> list[dict]:
        order = {'legato': 0, 'short_breath': 1, 'breath': 2, 'pause': 3, 'break': 4}
        items = sorted(self.breath_groups.items(),
                       key=lambda kv: (order.get(kv[0][0], 9), kv[0][1], -kv[1]['count']))
        recs = []
        for idx, (key, g) in enumerate(items, 1):
            cat, entry = key
            gaps = g['gaps']
            exs = []
            for t in g['examples']:
                (ref, prev_line, next_line, gap_ticks, gap_beats, next_entry,
                 next_off, prev_last_dur16, next_first_dur16, same_sec, prev_sec,
                 next_sec, next_role) = t
                exs.append({'ref': ref, 'prev_line': prev_line, 'next_line': next_line,
                            'gap_ticks': gap_ticks, 'gap_beats': gap_beats,
                            'next_entry': next_entry, 'next_entry_offset_ticks': next_off,
                            'prev_last_dur16': prev_last_dur16, 'next_first_dur16': next_first_dur16,
                            'same_section': same_sec, 'prev_section': prev_sec,
                            'next_section': next_sec, 'next_role': next_role})
            ref0 = exs[0]['ref'] if exs else None
            tid, row, lg = self._src(ref0)
            feat = {
                'category': cat, 'next_entry': entry, 'count': g['count'],
                'n_refs': len(g['refs']),
                'gap_beats_median': _r(statistics.median(gaps), 3) if gaps else None,
                'gap_beats_q25': _r(abclib.percentile(gaps, 25), 3) if gaps else None,
                'gap_beats_q75': _r(abclib.percentile(gaps, 75), 3) if gaps else None,
                'gap_beats_min': min(gaps) if gaps else None,
                'gap_beats_max': max(gaps) if gaps else None,
            }
            recs.append({
                'id': f'br:{idx:02d}', 'unit_type': 'breath', 'tier': TIER,
                'ref': ref0, 'source_track_id': tid, 'pkl_row': row, 'lyric_group_id': lg,
                'lines': ([exs[0]['prev_line'], exs[0]['next_line']] if exs else []),
                'occurrences': g['count'], 'n_refs': len(g['refs']), 'examples': exs,
                'features': feat, 'adaptation_handles': ADAPT['breath'],
                'origin': f"A corpus: {g['count']} inter-line gaps in {len(g['refs'])} refs (category={cat}, entry={entry})",
            })
        return recs


# ---------------------------------------------------------------------------
# 5) البطاقات والتقرير
# ---------------------------------------------------------------------------
CARD_KEYS = ('occurrences', 'n_refs', 'section_index', 'section_type', 'role', 'end_role',
             'usage_limit_per_score', 'n_lines')


def make_card(rec: dict) -> dict:
    t = rec['unit_type']
    f = rec['features']
    card = {
        'id': rec['id'], 'unit_type': t, 'tier': rec.get('tier', TIER),
        'ref': rec.get('ref'), 'source_track_id': rec.get('source_track_id'),
        'pkl_row': rec.get('pkl_row'), 'lines': rec.get('lines'),
        'adaptation_handles': rec.get('adaptation_handles', []),
    }
    for k in CARD_KEYS:
        if k in rec:
            card[k] = rec[k]
    if t == 'blueprint':
        secs = rec['sections']
        excerpt = ('أقسام: ' + ' ← '.join(f"{s['type']}({s['n_lines']})" for s in secs)
                   + f" | ذروة: سطر {rec['peak_line'] + 1} (MIDI {rec['peak_pitch']})"
                   + f" | هدوء: سطر {rec['calm_line'] + 1} (متوسط {rec['calm_mean_pitch']})")
        feats = {k: f.get(k) for k in (
            'n_sections', 'n_lines', 'n_notes', 'n_syllables', 'n_words', 'bpm', 'meters',
            'range_semitones', 'top3_rhythm_share', 'downbeat_line_starts', 'rest_share',
            'barline_tie_share', 'leap_gt4_share', 'offbeat_share', 'melisma_share',
            'notes_per_syllable', 'peak_position_frac', 'calm_position_frac', 'section_roles',
            'line_roles', 'median_interline_gap16', 'n_unique_rhythm_templates')}
        excerpt = shorten(excerpt, 320)
    elif t == 'rhythm_template':
        ex = rec['examples'][0] if rec['examples'] else None
        excerpt = f"M:{f['meter']} قالب {f['template']} (نوتات {f['n_notes']})"
        if ex:
            excerpt += f" | مثال MIDI {ex['midi']} | سكتات {ex['rest_pattern']} | مقاطع {ex['lyrics']}"
        feats = {'meter': f['meter'], 'template': f['template'], 'n_notes': f['n_notes'],
                 'total_note_units_16': f['total_note_units_16'], 'count': f['count'],
                 'n_refs': f['n_refs'], 'offbeat_onset_share': f['offbeat_onset_share'],
                 'typical_rest_patterns': f['typical_rest_patterns'][:2],
                 'first_rest_mode_16': f['first_rest_mode_16'],
                 'example_syllables': f['example_syllables'], 'example_melisma': f['example_melisma']}
        excerpt = shorten(excerpt, 300)
    elif t == 'contour':
        steps = f['steps']
        stxt = 'خطوات: ' + ' '.join(f'{s:+d}' for s in steps[:20]) + (' …' if len(steps) > 20 else '')
        excerpt = f"MIDI {f['first_pitch']}→{f['last_pitch']}، {f['n_notes']} نوتة، شكل {f['shape']}، {stxt}"
        feats = dict(f)
        card['section_index'] = rec.get('section_index')
        card['section_type'] = rec.get('section_type')
        excerpt = shorten(excerpt, 300)
    elif t == 'phrase':
        excerpt = rec['abc']
        feats = dict(f)
        card['n_lines'] = rec.get('n_lines')
    elif t == 'motif':
        ex = rec['examples'][0]
        excerpt = (f"MIDI {ex['midi']} | خطوات {' '.join(f'{s:+d}' for s in f['steps'])} "
                   f"| مدد16 {f['durs16']} | {' '.join(str(x) for x in ex['lyrics'][:5])}")
        feats = {k: f[k] for k in ('n_notes', 'steps', 'durs16', 'count', 'n_refs', 'range_semitones',
                                   'net_contour', 'shape', 'has_leap_gt4', 'has_repeated_note',
                                   'example_starts_at_line_start_share',
                                   'example_ends_at_line_end_share', 'example_roles')}
        excerpt = shorten(excerpt, 300)
    elif t == 'cadence':
        ex = rec['examples'][0]
        excerpt = (f"آخر {f['n_notes']} نوتات MIDI {ex['midi']} | خطوات "
                   f"{' '.join(f'{s:+d}' for s in f['steps'])} | مدد16 {f['durs16']} | نهاية {f['end_move']}")
        feats = dict(f)
        excerpt = shorten(excerpt, 300)
    elif t == 'melisma':
        ex = rec['examples'][0]
        excerpt = (f"مليسما ({f['position']}) على «{ex['syllable']}»: MIDI {ex['midi']} | خطوات "
                   f"{' '.join(f'{s:+d}' for s in f['steps'])} | مدد16 {f['durs16']}")
        feats = dict(f)
        excerpt = shorten(excerpt, 300)
    elif t == 'breath':
        ex = rec['examples'][0] if rec['examples'] else None
        excerpt = (f"نَفَس {f['category']} قبل مدخل {f['next_entry']} | وسيط "
                   f"{f.get('gap_beats_median')} ضربة | تكرار {f['count']}")
        if ex:
            excerpt += f" | مثال: فجوة {ex['gap_ticks']} tick"
        feats = dict(f)
        excerpt = shorten(excerpt, 300)
    else:
        excerpt, feats = '', dict(f)
    card['features'] = feats
    card['excerpt'] = excerpt
    return card


def _write_jsonl(path: Path, records: list[dict]) -> int:
    with open(path, 'w', encoding='utf-8') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return len(records)


def _agg(values: list[float]) -> dict | None:
    vals = [float(v) for v in values if isinstance(v, (int, float))]
    if not vals:
        return None
    return {'n': len(vals), 'median': _r(statistics.median(vals)), 'q25': _r(abclib.percentile(vals, 25)),
            'q75': _r(abclib.percentile(vals, 75)), 'min': _r(min(vals)), 'max': _r(max(vals))}


UNIT_DEFINITIONS = {
    'blueprint': 'قوس التراك: أقسام بأدوار (opening/verse/build/hook/peak/calm/release/bridge/closing/interlude)، أدوار الأسطر، الذروة/الهدوء، النَّفَس — للتكييف لا للنسخ.',
    'rhythm_template': 'قالب إيقاع مازورة: مدد النوتات بوحدات 1/16 (بلا سكتات) + الوزن؛ مجمّع حسب (القالب، الوزن) مع أنماط السكتات والمداخل.',
    'contour': 'كنتور سطر كامل: خطوات النغمات بالإشارة، الشكل، المدخل، القفلة، المدى، الطاقة والدور.',
    'phrase': 'مقتطف 2–4 أسطر متتالية من نفس القسم مع ABC صالح وw: — وحدة أساسية منذ v0.6.0 بلا حد لكل سكور، تُكيَّف كلماتها وتُفحص الأصالة بعد الكتابة.',
    'motif': 'موتيف 2–5 نوتات مجمّع حسب (العدد، الخطوات، مدد 1/16)؛ تُبقى الأنماط المتكررة ≥2 مع سياق الأمثلة.',
    'cadence': 'آخر 3 نوتات من كل سطر مجمّعة حسب (العدد، الخطوات، مدد 1/16) مع نسبة النوتة الأخيرة والمليسما.',
    'melisma': 'مقطع + نوتاته الزائدة (≥2 نوتة للمقطع) مجمّعة حسب الخطوات والمدد والموضع (initial/internal/final).',
    'breath': 'الفجوة بين نهاية جملة وبداية التالية (بالضربات) مصنّفة legato/short_breath/breath/pause/break مع نوع مدخل الجملة التالية.',
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='بناء bank/ من refs/ (طبقة A)')
    ap.add_argument('--refs', default=str(ROOT / 'refs'))
    ap.add_argument('--out', default=str(ROOT / 'bank'))
    ap.add_argument('--limit', type=int, default=None)
    args = ap.parse_args(argv)

    refs_dir = Path(args.refs)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    ex_by_ref: dict[str, list[dict]] = defaultdict(list)
    exp = refs_dir / 'excerpts.jsonl'
    if exp.exists():
        for line in exp.read_text(encoding='utf-8').splitlines():
            if line.strip():
                e = json.loads(line)
                ex_by_ref[e['ref']].append(e)

    ref_files = sorted(refs_dir.glob('ref_*.json'))
    if args.limit is not None:
        ref_files = ref_files[:args.limit]
    builder = BankBuilder()
    ref_errors: list[dict] = []
    refs_loaded = 0
    for i, jp in enumerate(ref_files, 1):
        ref_id = jp.stem
        rj = json.loads(jp.read_text(encoding='utf-8'))
        apath = refs_dir / f'{ref_id}.abc'
        if not apath.exists():
            ref_errors.append({'ref': ref_id, 'error': 'ملف ABC مفقود'})
            continue
        par = abclib.read_abc(apath.read_text(encoding='utf-8'), strict=True, require_lyrics=True)
        if not par['ok']:
            ref_errors.append({'ref': ref_id, 'errors': par['errors'][:4]})
            continue
        builder.process_ref(ref_id, rj, par, ex_by_ref.get(ref_id, []))
        refs_loaded += 1
        if i % 25 == 0:
            print(f'[bank] ... {i}/{len(ref_files)} مراجع')

    units: dict[str, list[dict]] = {
        'blueprint': builder.blueprints,
        'rhythm_template': builder.finalize_rhythm(),
        'contour': builder.contours,
        'phrase': builder.phrases,
        'motif': builder.finalize_motifs(),
        'cadence': builder.finalize_cadences(),
        'melisma': builder.finalize_melisma(),
        'breath': builder.finalize_breath(),
    }
    for t in ('cadence', 'melisma', 'breath'):
        for r in units[t]:
            r['kind'] = t

    counts = {}
    counts['blueprints.jsonl'] = _write_jsonl(out_dir / 'blueprints.jsonl', units['blueprint'])
    counts['rhythm_templates.jsonl'] = _write_jsonl(out_dir / 'rhythm_templates.jsonl', units['rhythm_template'])
    counts['contours.jsonl'] = _write_jsonl(out_dir / 'contours.jsonl', units['contour'])
    counts['phrases.jsonl'] = _write_jsonl(out_dir / 'phrases.jsonl', units['phrase'])
    counts['motifs.jsonl'] = _write_jsonl(out_dir / 'motifs.jsonl', units['motif'])
    cad_all = units['cadence'] + units['melisma'] + units['breath']
    counts['cadences.jsonl'] = _write_jsonl(out_dir / 'cadences.jsonl', cad_all)

    order = ('blueprint', 'rhythm_template', 'contour', 'phrase', 'motif', 'cadence', 'melisma', 'breath')
    cards = [make_card(r) for t in order for r in units[t]]
    counts['cards.jsonl'] = _write_jsonl(out_dir / 'cards.jsonl', cards)

    # ---- تجميعات ----
    aggs = {}
    bp_feats = [u['features'] for u in units['blueprint']]
    for k in ('range_semitones', 'top3_rhythm_share', 'downbeat_line_starts', 'rest_share',
              'barline_tie_share', 'leap_gt4_share', 'offbeat_share', 'melisma_share',
              'notes_per_syllable', 'n_unique_rhythm_templates', 'peak_position_frac',
              'median_interline_gap16'):
        aggs[k] = _agg([f.get(k) for f in bp_feats])
    motif_by_n = Counter(u['features']['n_notes'] for u in units['motif'])
    phrase_by_lines = Counter(u['n_lines'] for u in units['phrase'])
    breath_by_cat = Counter(u['features']['category'] for u in units['breath'])
    contour_shapes = Counter(u['features']['shape'] for u in units['contour'])
    contour_roles = Counter(u['role'] for u in units['contour'])
    max_phrase_abc = max((len(u['abc']) for u in units['phrase']), default=0)

    report = {
        'generator': 'scripts/bank.py', 'version': BANK_VERSION, 'tier': TIER,
        'refs_dir': str(refs_dir), 'refs_loaded': refs_loaded, 'ref_errors': ref_errors,
        'counts': counts, 'unit_counts': {t: len(units[t]) for t in order},
        'cards': len(cards),
        'phrase_checks': {'checked': builder.n_phrase_checks, 'n_errors': len(builder.phrase_errors),
                          'errors': builder.phrase_errors[:20], 'max_abc_chars': max_phrase_abc},
        'motif_min_count': MOTIF_MIN_COUNT,
        'max_examples_per_group': MAX_EXAMPLES,
        'definition': UNIT_DEFINITIONS,
        'aggregates_of_blueprints': aggs,
        'contour_shapes': dict(contour_shapes),
        'line_roles': dict(contour_roles),
        'motifs_by_n_notes': {str(k): v for k, v in sorted(motif_by_n.items())},
        'phrases_by_n_lines': {str(k): v for k, v in sorted(phrase_by_lines.items())},
        'breath_categories': dict(breath_by_cat),
        'policy': {
            'tier_A_only': 'كل الوحدات من refs/ الطبقة A؛ لا B/C بعد',
            'maqam_not_indexed': 'لا وسم مقام في أي وحدة/بطاقة؛ الفهرس بالمزايا اللحنية والإيقاعية',
            'phrase_limit': 'بلا حد لكل سكور منذ v0.6.0؛ المقتطف وحدة أساسية ويُفحص النسخ بعد الكتابة بـcopy_guard/review',
            'origin_logged': 'كل وحدة فيها ref/pkl_row/source_track_id/lyric_group_id/examples',
            'grouping': {
                'rhythm_template': '(قالب مدد النوتات 1/16، الوزن)',
                'motif': '(عدد النوتات، خطوات الأنصاف، مدد 1/16) مع إبقاء المتكرر ≥2 فقط',
                'cadence': '(عدد النوتات، الخطوات، مدد 1/16) لآخر 3 نوتات/سطر',
                'melisma': '(عدد النوتات، الخطوات، مدد 1/16، الموضع)',
                'breath': '(فئة الفجوة بالضربات، نوع مدخل السطر التالي)',
            },
        },
        'oxford_note': 'المدد بوحدات 1/16 (tick=1/32)؛ الإزاحات/السكتات بوحدات 1/16؛ الفجوات بالنَّفَس بالضربات (8 ticks=ربع).',
    }
    (out_dir / 'bank_report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    print('[bank] الوحدات: ' + '، '.join(f'{t}={len(units[t])}' for t in order)
          + f'، البطاقات={len(cards)}')
    print(f"[bank] المقتطفات: فُحص {builder.n_phrase_checks}، أخطاء {len(builder.phrase_errors)}، "
          f"أطول ABC {max_phrase_abc} حرفًا")
    for k in ('range_semitones', 'top3_rhythm_share', 'rest_share', 'downbeat_line_starts'):
        a = aggs.get(k)
        if a:
            print(f"[bank]   {k}: median {a['median']} (q25 {a['q25']} – q75 {a['q75']})")
    if ref_errors or builder.phrase_errors:
        print(f"[bank] ⚠️ أخطاء مراجع {len(ref_errors)}، أخطاء مقتطفات {len(builder.phrase_errors)}")
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
