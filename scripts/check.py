#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check.py — فاحص سكور «لحن»: بنية (رفض) + حيوية (تحذير) + أصالة + ملاحظة مقام ناعمة.

الاستعمال:
  python3 scripts/check.py score.abc
  python3 scripts/check.py score.abc --maqam kurd --out report.json
  python3 scripts/check.py refs/ref_005.abc --exclude-group <lyric_group_id>   # لتقييم مرجع محجوز

رموز الخروج:
  0 = مقبول بنيويًا (التحذيرات لا تغيّر الرمز)
  1 = مرفوض بنيويًا (بنية ABC / w: / مازورة / مدى صوتي / نسخ حرفي طويل من مرجع)
  2 = ملف لا يُقرأ، أو thresholds.json / refs غير متاحة
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import yue2_abc  # noqa: E402
import yue2_check  # noqa: E402

VERSION = 1
VOCAL_MIDI_MIN = 40   # E2 — أوسع من كل المراجع (أدناها 53) ويرفض الشواذ الواضحة
VOCAL_MIDI_MAX = 96   # C7 — أعلى المراجع 89
AUTH_K = 12           # حد النسخ الحرفي الطويل: 12 نوتة/خطوة متتالية (مدد 1/16)
AUTH_REPORT_LIMIT = 10

# سلالم تقريبية 12-TET لملاحظة المقام الناعمة فقط (ليست ملفات مقامات ولا عتبات ولا رفض)
MAQAM_SCALES = {
    'ajam': ('عجم', [0, 2, 4, 5, 7, 9, 11]),
    'hijaz': ('حجاز', [0, 1, 4, 5, 7, 8, 10]),
    'kurd': ('كرد', [0, 1, 3, 5, 7, 8, 10]),
    'nahawand': ('نهاوند', [0, 2, 3, 5, 7, 8, 10]),
}
MAQAM_ALIASES = {
    'ajam': 'ajam', 'عجم': 'ajam', 'ajamushayran': 'ajam',
    'hijaz': 'hijaz', 'حجاز': 'hijaz',
    'kurd': 'kurd', 'كرد': 'kurd',
    'nahawand': 'nahawand', 'نهاوند': 'nahawand',
}
_LETTER_PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def load_thresholds(path: str | Path) -> dict:
    p = Path(path)
    doc = json.loads(p.read_text(encoding='utf-8'))
    if not isinstance(doc, dict) or 'thresholds' not in doc or 'distributions_build_only' not in doc:
        raise ValueError('thresholds.json ناقص (thresholds / distributions_build_only)')
    return doc


# ---------------------------------------------------------------------------
# 1) الأصالة: فهرس k-grams لنغمات المراجع (مدد 1/16 + خطوات محافظة على المسافات)
# ---------------------------------------------------------------------------
class RefCorpus:
    """فهرس المراجع لاكتشاف النسخ الحرفي الطويل (نفس النغمات أو منقولة بنفس المسافات)."""

    def __init__(self, refs_dir: str | Path, k: int = AUTH_K):
        self.refs_dir = Path(refs_dir)
        self.k = int(k)
        self.refs: dict[str, dict] = {}
        self.index: dict[tuple, list[tuple[str, int]]] = collections.defaultdict(list)
        self.load_errors: list[dict] = []
        if not self.refs_dir.exists():
            raise FileNotFoundError(f'مجلد المراجع غير موجود: {self.refs_dir}')
        for jp in sorted(self.refs_dir.glob('ref_*.json')):
            ref_id = jp.stem
            try:
                rj = json.loads(jp.read_text(encoding='utf-8'))
            except Exception as exc:  # noqa: BLE001
                self.load_errors.append({'ref': ref_id, 'error': f'json: {exc}'})
                continue
            ap = self.refs_dir / f'{ref_id}.abc'
            if not ap.exists():
                self.load_errors.append({'ref': ref_id, 'error': 'abc مفقود'})
                continue
            try:
                par = abclib.read_abc(ap.read_text(encoding='utf-8'), strict=True, require_lyrics=True)
            except Exception as exc:  # noqa: BLE001
                self.load_errors.append({'ref': ref_id, 'error': f'abc: {exc}'})
                continue
            if not par.get('ok') or not par.get('events'):
                self.load_errors.append({'ref': ref_id, 'error': 'abc غير صالح', 'details': (par.get('errors') or [])[:3]})
                continue
            ev = par['events']
            pitches = [int(e['midi']) for e in ev]
            durs = [abclib._q16(e['dur']) for e in ev]
            steps = [pitches[i + 1] - pitches[i] for i in range(len(pitches) - 1)]
            lm = _event_line_map(par)
            info = {
                'ref': ref_id, 'lyric_group_id': rj.get('lyric_group_id'), 'pkl_row': rj.get('pkl_row'),
                'pitches': pitches, 'durs': durs, 'steps': steps, 'n': len(ev),
                'line_of_event': lm, 'parsed': par,
            }
            self.refs[ref_id] = info
            kk = self.k
            for i in range(len(ev) - kk + 1):
                key = _copy_key(tuple(durs[i:i + kk]), tuple(steps[i:i + kk - 1]))
                self.index[key].append((ref_id, i))

    def find_matches(self, parsed: dict, exclude_groups=(), exclude_refs=()) -> list[dict]:
        """كل التطابقات القصوى بطول ≥ k بين السكور والمراجع (باستثناء المجموعات/المراجع المطلوبة)."""
        k = self.k
        events = parsed.get('events', [])
        n = len(events)
        if n < k or not self.index:
            return []
        ex_groups = set(exclude_groups or ())
        ex_refs = set(exclude_refs or ())
        pitches = [int(e['midi']) for e in events]
        durs = [abclib._q16(e['dur']) for e in events]
        steps = [pitches[i + 1] - pitches[i] for i in range(n - 1)]
        raw: list[tuple[str, int, int, int, int]] = []  # (ref, ref_start, score_start, length, diagonal)
        for i in range(n - k + 1):
            key = _copy_key(tuple(durs[i:i + k]), tuple(steps[i:i + k - 1]))
            occ = self.index.get(key)
            if not occ:
                continue
            for rid, j in occ:
                if rid in ex_refs:
                    continue
                info = self.refs[rid]
                if info['lyric_group_id'] in ex_groups:
                    continue
                # تمديد التطابق حدثًا حدثًا (المسافات + المدد)
                L = k
                while (i + L < n and j + L < info['n']
                       and durs[i + L] == info['durs'][j + L]
                       and steps[i + L - 1] == info['steps'][j + L - 1]):
                    L += 1
                raw.append((rid, j, i, L, j - i))
        if not raw:
            return []
        # دمج النوافذ المتداخلة على نفس القطر (نفس المرجع ونفس الإزاحة) في تطابق أقصى واحد
        by_diag: dict[tuple[str, int], list[tuple[int, int]]] = collections.defaultdict(list)
        for rid, j, i, L, diag in raw:
            by_diag[(rid, diag)].append((i, L))
        merged: list[tuple[str, int, int, int]] = []  # (ref, score_start, length, diagonal)
        for (rid, diag), spans in by_diag.items():
            spans.sort()
            cur_s, cur_l = spans[0]
            for s, L in spans[1:]:
                if s <= cur_s + cur_l:  # متداخل/ملاصق على نفس القطر
                    cur_l = max(cur_l, s + L - cur_s)
                else:
                    merged.append((rid, cur_s, cur_l, diag))
                    cur_s, cur_l = s, L
            merged.append((rid, cur_s, cur_l, diag))
        merged.sort(key=lambda t: (-t[2], t[1], t[0]))
        line_map = _event_line_map(parsed)
        bars = parsed.get('bars', [])
        resolved = []
        seen = set()
        for rid, i, L, diag in merged:
            j = int(i + diag)
            rinfo = self.refs[rid]
            if j < 0 or j + L > rinfo['n']:
                continue
            key = (rid, i, j, L)
            if key in seen:
                continue
            seen.add(key)
            transpose = pitches[i] - rinfo['pitches'][j]
            score_line = line_map[i] if i < len(line_map) else None
            score_end_line = line_map[i + L - 1] if i + L - 1 < len(line_map) else None
            ref_line = rinfo['line_of_event'][j] if j < len(rinfo['line_of_event']) else None
            score_bar = abclib.find_bar(bars, int(events[i]['start'])) + 1 if bars else None
            resolved.append({
                'type': 'exact' if transpose == 0 else 'transposed',
                'length': int(L),
                'transpose_semitones': int(transpose),
                'ref': rid,
                'ref_lyric_group_id': rinfo['lyric_group_id'],
                'ref_pkl_row': rinfo['pkl_row'],
                'ref_start_event': int(j),
                'ref_start_line': ref_line,
                'score_start_event': int(i),
                'score_end_event': int(i + L - 1),
                'score_start_line': score_line,
                'score_end_line': score_end_line,
                'score_start_bar': score_bar,
                'pitches_preview': pitches[i:i + min(L, 12)],
            })
        resolved.sort(key=lambda m: (-m['length'], m['score_start_event'], m['ref']))
        return resolved

def _copy_key(durs: tuple, steps: tuple) -> tuple:
    """مفتاح k-gram محافظ على النقل: (مدد 1/16 لكل النوتات، خطوات ما بينها)."""
    return (tuple(durs), tuple(steps))


def _event_line_map(parsed: dict) -> list[int | None]:
    ev = parsed.get('events', [])
    lm: list[int | None] = [None] * len(ev)
    for li, g in enumerate(parsed.get('lyric_groups', [])):
        a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
        for ei in range(max(0, a), min(len(ev), b)):
            lm[ei] = li + 1  # 1-based
    return lm


def load_corpus(refs_dir: str | Path) -> RefCorpus:
    return RefCorpus(refs_dir)


# ---------------------------------------------------------------------------
# 2) ملاحظة المقام الناعمة (لا ترفض ولا تعيد كتابة)
# ---------------------------------------------------------------------------
def _parse_key_tonic(key: str | None) -> int | None:
    if not key:
        return None
    m = re.match(r'^\s*([A-Ga-g])([#b]?)', str(key))
    if not m:
        return None
    pc = _LETTER_PC[m.group(1).upper()]
    if m.group(2) == '#':
        pc += 1
    elif m.group(2) == 'b':
        pc -= 1
    return pc % 12


def _event_keys(parsed: dict) -> list[str | None]:
    ev = parsed.get('events', [])
    kes = parsed.get('key_events') or []
    # key_events قد تحتوي تكرارًا عند نفس tick؛ آخر واحد يسود
    seq = []
    for tick, key in kes:
        seq.append((int(tick), str(key)))
    seq.sort(key=lambda x: x[0])
    initial = parsed.get('initial_key') or (seq[0][1] if seq else None)
    out: list[str | None] = []
    cur = initial
    j = 0
    for e in ev:
        st = int(e['start'])
        while j < len(seq) and seq[j][0] <= st:
            cur = seq[j][1]
            j += 1
        out.append(cur)
    return out


def maqam_note(parsed: dict, maqam: str | None) -> dict | None:
    if not maqam:
        return None
    raw = str(maqam).strip().lower()
    key_name = MAQAM_ALIASES.get(raw) or MAQAM_ALIASES.get(str(maqam).strip())
    if key_name is None:
        return {
            'requested': maqam, 'status': 'unknown_maqam',
            'note': 'اسم المقام غير معروف لسلّم الملاحظة الناعمة؛ لم يُحكم على النغمات (لا رفض).',
        }
    ar_name, intervals = MAQAM_SCALES[key_name]
    events = parsed.get('events', [])
    keys = _event_keys(parsed)
    lm = _event_line_map(parsed)
    bars = parsed.get('bars', [])
    outside = []
    pc_counts = collections.Counter()
    n_notes = len(events)
    n_fit = 0
    for ei, e in enumerate(events):
        key = keys[ei] if ei < len(keys) else parsed.get('initial_key')
        tonic = _parse_key_tonic(key)
        pc = int(e['midi']) % 12
        if tonic is None:
            # مفتاح غير مفهوم: لا نحكم
            n_fit += 1
            continue
        scale_pcs = {(tonic + iv) % 12 for iv in intervals}
        if pc in scale_pcs:
            n_fit += 1
        else:
            pc_counts[pc] += 1
            outside.append({
                'event': ei, 'line': lm[ei] if ei < len(lm) else None,
                'bar': (abclib.find_bar(bars, int(e['start'])) + 1) if bars else None,
                'tick': int(e['start']), 'midi': int(e['midi']),
                'pitch_class': pc, 'key': key, 'tonic_pc': tonic,
                'syllable': e.get('lyric'),
            })
    return {
        'requested': maqam, 'status': 'checked', 'name_ar': ar_name,
        'scale_intervals': intervals,
        'n_notes': n_notes, 'n_outside': len(outside), 'n_inside_or_unknown': n_fit,
        'outside_share': abclib._r(len(outside) / n_notes) if n_notes else 0.0,
        'by_pitch_class': [{'pc': pc, 'count': c} for pc, c in pc_counts.most_common()],
        'positions': outside[:60],
        'positions_truncated': max(0, len(outside) - 60),
        'note': ('ملاحظة ناعمة فقط: النغمات خارج السلم التقديري للمقام المطلوب. '
                 'المقام ليس شرط قبول ولا سبب إعادة كتابة.'),
    }


# ---------------------------------------------------------------------------
# 3) التحذيرات (رتابة/حيوية) — تقرأ العتبات من thresholds.json
# ---------------------------------------------------------------------------
def _tpos(parsed: dict, ei: int, lm: list) -> dict:
    bars = parsed.get('bars', [])
    e = parsed['events'][ei]
    return {'event': ei, 'line': lm[ei] if ei < len(lm) else None,
            'bar': (abclib.find_bar(bars, int(e['start'])) + 1) if bars else None}


def _bar_of_event(parsed: dict, ei: int) -> int | None:
    bars = parsed.get('bars', [])
    if not bars:
        return None
    return abclib.find_bar(bars, int(parsed['events'][ei]['start'])) + 1


def _warning(code: str, message: str, value=None, threshold=None, positions=None, **extra) -> dict:
    w = {'code': code, 'severity': 'advisory',
         'message': message, 'value': value, 'threshold': threshold}
    if positions is not None:
        w['positions'] = positions
    w.update(extra)
    return w


def evaluate_warnings(parsed: dict, metrics: dict, thresholds_doc: dict) -> list[dict]:
    th = thresholds_doc['thresholds']
    dists = thresholds_doc['distributions_build_only']
    events = parsed['events']
    bars = parsed['bars']
    groups = parsed['lyric_groups']
    lm = _event_line_map(parsed)
    warnings: list[dict] = []
    n = len(events)

    # ---- قوالب الإيقاع ----
    t3 = th.get('top3_rhythm_share', {})
    if 'top3_rhythm_share' in metrics and t3.get('warn_high') is not None and metrics['top3_rhythm_share'] > t3['warn_high']:
        top_t = metrics.get('rhythm_top3', [])
        topset = {tuple(x['template']) for x in top_t}
        pos_bars = []
        for bi, b in enumerate(bars):
            if b.get('kind') == 'notes' and tuple(abclib.bar_rhythm_template(b)) in topset:
                pos_bars.append(bi + 1)
        warnings.append(_warning(
            'rhythm_top3_dominant',
            f"أكثر 3 قوالب إيقاعية تشغل {metrics['top3_rhythm_share'] * 100:.1f}% من المازورات "
            f"(الحد {t3['warn_high'] * 100:.0f}%، وسيط البناء {dists['top3_rhythm_share']['median'] * 100:.0f}%).",
            value=metrics['top3_rhythm_share'], threshold=t3['warn_high'],
            positions=pos_bars[:20],
            detail={'top3_templates': top_t, 'bars_preview': pos_bars[:20], 'n_bars_top3': len(pos_bars)},
        ))
    t1 = th.get('top1_rhythm_share', {})
    if 'top1_rhythm_share' in metrics and t1.get('warn_high') is not None and metrics['top1_rhythm_share'] > t1['warn_high']:
        pos_bars = [bi + 1 for bi, b in enumerate(bars)
                    if b.get('kind') == 'notes' and tuple(abclib.bar_rhythm_template(b)) == tuple(metrics.get('rhythm_top1_template') or [])]
        warnings.append(_warning(
            'rhythm_top1_dominant',
            f"قالب إيقاعي واحد يشغل {metrics['top1_rhythm_share'] * 100:.1f}% من المازورات "
            f"(الحد {t1['warn_high'] * 100:.0f}%).",
            value=metrics['top1_rhythm_share'], threshold=t1['warn_high'],
            positions=pos_bars[:20],
            detail={'template': metrics.get('rhythm_top1_template'), 'n_bars_top1': len(pos_bars)},
        ))
    run = th.get('same_template_run_max', {})
    if 'same_template_run_max' in metrics and run.get('warn_ge') is not None and metrics['same_template_run_max'] >= run['warn_ge']:
        # استخرج أول سلسلة بهذا الطول (أرقام مازورات 1-based)
        cur = 0
        prev = None
        span = None
        for bi, b in enumerate(bars):
            if b.get('kind') != 'notes':
                cur, prev = 0, None
                continue
            t = tuple(abclib.bar_rhythm_template(b))
            if t and t == prev:
                cur += 1
            else:
                cur, prev = 1, t
            if cur >= run['warn_ge'] and span is None:
                span = (bi - cur + 2, bi + 1)  # 1-based start/end
                break
        warnings.append(_warning(
            'rhythm_template_run',
            f"أطول سلسلة مازورات بنفس القالب {metrics['same_template_run_max']} "
            f"(الحد ≥ {run['warn_ge']}).",
            value=metrics['same_template_run_max'], threshold=run['warn_ge'],
            positions=list(range(span[0], span[1] + 1)) if span else [],
            detail={'first_span_bars_1based': list(span) if span else None},
        ))

    # ---- بدايات الأسطر على أول المازورة ----
    db = th.get('downbeat_line_starts', {})
    if 'downbeat_line_starts' in metrics and db.get('warn_high') is not None and metrics['downbeat_line_starts'] > db['warn_high']:
        lines_pos = [int(x) + 1 for x in metrics.get('downbeat_line_indices', [])]
        warnings.append(_warning(
            'line_starts_downbeat_share',
            f"{metrics['downbeat_line_count']} من {metrics['n_lines_with_notes']} سطرًا "
            f"({metrics['downbeat_line_starts'] * 100:.1f}%) تبدأ على أول مازورة "
            f"(الحد {db['warn_high'] * 100:.0f}%، وسيط البناء {dists['downbeat_line_starts']['median'] * 100:.1f}%).",
            value=metrics['downbeat_line_starts'], threshold=db['warn_high'],
            positions=lines_pos[:30],
            detail={'downbeat_lines_1based': lines_pos[:30], 'n_downbeat_lines': len(lines_pos)},
        ))
    dbr = th.get('max_consecutive_downbeat_starts', {})
    if 'max_consecutive_downbeat_starts' in metrics and dbr.get('warn_ge') is not None and metrics['max_consecutive_downbeat_starts'] >= dbr['warn_ge']:
        start = metrics.get('max_consecutive_downbeat_start_at')
        run_len = metrics['max_consecutive_downbeat_starts']
        rng = list(range(start + 1, start + run_len + 1)) if start is not None else []
        warnings.append(_warning(
            'line_starts_downbeat_run',
            f"{run_len} أسطر متجاورة تبدأ كلها على أول مازورة (الحد ≥ {dbr['warn_ge']}).",
            value=run_len, threshold=dbr['warn_ge'],
            positions=rng,
            detail={'lines_1based': rng},
        ))

    # ---- رتابة الخيار الآمن: نفس موضع بداية السطر، ومليسما في نهاية أغلب الأسطر ----
    lsp = th.get('line_start_pattern_share', {})
    if ('line_start_pattern_share' in metrics
            and lsp.get('warn_high') is not None
            and metrics['line_start_pattern_share'] > lsp['warn_high']):
        pos_lines = [int(x) + 1 for x in metrics.get('line_start_pattern_line_indices', [])]
        warnings.append(_warning(
            'line_start_pattern_dominant',
            f"{len(pos_lines)} من {metrics.get('n_lines_with_notes', 0)} سطرًا "
            f"({metrics['line_start_pattern_share'] * 100:.1f}%) تبدأ عند نفس موضع الإيقاع "
            f"({metrics.get('line_start_pattern_mode_16')} وحدة 1/16 من أول المازورة؛ "
            f"الحد {lsp['warn_high'] * 100:.0f}%).",
            value=metrics['line_start_pattern_share'], threshold=lsp['warn_high'],
            positions=pos_lines[:30],
            detail={'mode_offset_16': metrics.get('line_start_pattern_mode_16'),
                    'lines_1based': pos_lines[:30], 'n_mode_lines': len(pos_lines)}))
    me = th.get('melisma_end_line_share', {})
    if ('melisma_end_line_share' in metrics
            and me.get('warn_high') is not None
            and metrics['melisma_end_line_share'] > me['warn_high']):
        pos_lines = [int(x) + 1 for x in metrics.get('melisma_end_line_indices', [])]
        warnings.append(_warning(
            'melisma_end_dominant',
            f"{len(pos_lines)} من {metrics.get('n_lines_with_notes', 0)} سطرًا "
            f"({metrics['melisma_end_line_share'] * 100:.1f}%) تنتهي بمليسما (رمز `_` في آخر السطر؛ "
            f"الحد {me['warn_high'] * 100:.0f}%).",
            value=metrics['melisma_end_line_share'], threshold=me['warn_high'],
            positions=pos_lines[:30],
            detail={'lines_1based': pos_lines[:30], 'n_end_melisma_lines': len(pos_lines)}))

    # ---- المدى والقفزات ----
    rng_t = th.get('range_semitones', {})
    if 'range_semitones' in metrics and rng_t.get('warn_low') is not None and metrics['range_semitones'] < rng_t['warn_low']:
        warnings.append(_warning(
            'range_narrow',
            f"المدى الصوتي (p95−p05) {metrics['range_semitones']} نصف تون "
            f"(الحد الأدنى {rng_t['warn_low']}، وسيط البناء {dists['range_semitones']['median']}).",
            value=metrics['range_semitones'], threshold=rng_t['warn_low'],
            detail={'midi_min': metrics.get('midi_min'), 'midi_max': metrics.get('midi_max')},
        ))
    lp = th.get('leap_gt4_share', {})
    if 'leap_gt4_share' in metrics and lp.get('warn_high') is not None and metrics['leap_gt4_share'] > lp['warn_high']:
        leaps = []
        for i in range(n - 1):
            if abs(int(events[i + 1]['midi']) - int(events[i]['midi'])) > 4:
                leaps.append({**_tpos(parsed, i, lm), 'to_event': i + 1,
                              'from_midi': events[i]['midi'], 'to_midi': events[i + 1]['midi'],
                              'interval': int(events[i + 1]['midi']) - int(events[i]['midi'])})
        warnings.append(_warning(
            'leap_gt4_high',
            f"القفزات > 4 أنصاف تون {metrics['leap_gt4_share'] * 100:.1f}% من الفواصل "
            f"(الحد {lp['warn_high'] * 100:.0f}%).",
            value=metrics['leap_gt4_share'], threshold=lp['warn_high'],
            positions=leaps[:20],
            detail={'n_leaps': metrics.get('leap_gt4_count'), 'positions_truncated': max(0, len(leaps) - 20)},
        ))
    if 'leap_gt4_share' in metrics and lp.get('warn_low_ie') is not None and metrics['leap_gt4_share'] <= lp['warn_low_ie']:
        warnings.append(_warning(
            'leap_none',
            f"لا توجد أي قفزة > 4 أنصاف تون (0%، والحد الأدنى للمقبول > {lp['warn_low_ie']}%)؛ لحن مسطّح الحركة.",
            value=metrics['leap_gt4_share'], threshold=lp['warn_low_ie'],
        ))

    # ---- السكتات ----
    rs = th.get('rest_share', {})
    if 'rest_share' in metrics and rs.get('warn_low') is not None and metrics['rest_share'] < rs['warn_low']:
        warnings.append(_warning(
            'rest_share_low',
            f"نسبة السكتات {metrics['rest_share'] * 100:.1f}% أقل من {rs['warn_low'] * 100:.0f}%.",
            value=metrics['rest_share'], threshold=rs['warn_low'],
        ))
    if 'rest_share' in metrics and rs.get('warn_high') is not None and metrics['rest_share'] > rs['warn_high']:
        warnings.append(_warning(
            'rest_share_high',
            f"نسبة السكتات {metrics['rest_share'] * 100:.1f}% أعلى من {rs['warn_high'] * 100:.0f}%.",
            value=metrics['rest_share'], threshold=rs['warn_high'],
        ))

    # ---- الأربطة عبر المازورات ----
    bt = th.get('barline_ties', {})
    if (metrics.get('n_bars', 0) >= bt.get('min_bars', 20)
            and metrics.get('barline_tie_count', 0) <= bt.get('max_count', 0)):
        warnings.append(_warning(
            'no_barline_ties',
            f"لا توجد أي ربطة تعبر خط مازورة في سكور من {metrics['n_bars']} مازورة "
            f"(وسيط البناء {dists['barline_tie_count']['median']:.0f} ربطة/تراك).",
            value=metrics['barline_tie_count'], threshold='> 0',
            detail={'barline_tie_share': metrics.get('barline_tie_share')},
        ))

    # ---- النَّفَس بين الأسطر ----
    nb = th.get('no_interline_breath', {})
    if (metrics.get('n_lines', 0) >= nb.get('min_lines', 2)
            and metrics.get('interline_breath_share', 0.0) <= nb.get('max_share', 0.0)):
        warnings.append(_warning(
            'no_interline_breath',
            f"لا توجد أي فجوة/نَفَس بين {metrics['n_lines']} سطرًا (كل الأسطر ملتصقة).",
            value=metrics.get('interline_breath_share', 0.0), threshold='> 0',
        ))

    # ---- توزيع الطبقات ----
    lms = th.get('line_mean_spread', {})
    if 'line_mean_spread' in metrics and lms.get('warn_low') is not None and metrics['line_mean_spread'] < lms['warn_low']:
        warnings.append(_warning(
            'line_register_flat',
            f"تباعد متوسط طبقات الأسطر {metrics['line_mean_spread']} نصف تون "
            f"(الحد الأدنى {lms['warn_low']})؛ كل الأسطر في طبقة واحدة تقريبًا.",
            value=metrics['line_mean_spread'], threshold=lms['warn_low'],
            detail={'line_mean_min': metrics.get('line_mean_min'), 'line_mean_max': metrics.get('line_mean_max')},
        ))

    # ---- القفلات ----
    cs = th.get('cadence_same_pc_share', {})
    if 'cadence_same_pc_share' in metrics and cs.get('warn_high') is not None and metrics['cadence_same_pc_share'] > cs['warn_high']:
        dom = metrics.get('cadence_dominant_pc')
        line_pos = []
        for li, g in enumerate(groups):
            a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
            if b > a and a < n and int(events[b - 1]['midi']) % 12 == dom:
                line_pos.append(li + 1)
        warnings.append(_warning(
            'cadence_same_degree',
            f"أكثر درجة (pitch class {dom}) تتكرر في {metrics['cadence_same_pc_share'] * 100:.1f}% من قفلات الأسطر "
            f"(الحد {cs['warn_high'] * 100:.0f}%).",
            value=metrics['cadence_same_pc_share'], threshold=cs['warn_high'],
            positions=line_pos[:30],
            detail={'dominant_pitch_class': dom, 'n_lines_dominant': len(line_pos)},
        ))

    # ---- تشابه الافتتاحيات المتجاورة ----
    ao = th.get('adjacent_same_opening_share', {})
    if 'adjacent_same_opening_share' in metrics and ao.get('warn_high') is not None and metrics['adjacent_same_opening_share'] > ao['warn_high']:
        line_evs = []
        for g in groups:
            a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
            line_evs.append(events[a:b] if b > a else [])
        sigs = []
        for es in line_evs:
            if len(es) >= 3:
                seg = es[:3]
                sigs.append((tuple(int(seg[i + 1]['midi']) - int(seg[i]['midi']) for i in range(2)),
                             tuple(abclib._q16(e['dur']) for e in seg)))
            else:
                sigs.append(None)
        pairs = []
        for i in range(len(sigs) - 1):
            if sigs[i] is not None and sigs[i] == sigs[i + 1]:
                pairs.append([i + 1, i + 2])
        warnings.append(_warning(
            'adjacent_same_opening',
            f"{metrics.get('adjacent_same_opening_count', len(pairs))} زوجًا من الأسطر المتجاورة يبدأ بنفس الحركة والإيقاع "
            f"({metrics['adjacent_same_opening_share'] * 100:.1f}% من الأزواج، الحد {ao['warn_high'] * 100:.0f}%).",
            value=metrics['adjacent_same_opening_share'], threshold=ao['warn_high'],
            positions=pairs[:20],
            detail={'line_pairs_1based': pairs[:20], 'n_pairs': len(pairs)},
        ))

    # ---- تكرار موتيف حرفي (4 أو 5 نوتات) ----
    e4 = th.get('exact4_max_repeat', {})
    e5 = th.get('exact5_max_repeat', {})
    v4 = int(metrics.get('exact4_max_repeat', 0))
    v5 = int(metrics.get('exact5_max_repeat', 0))
    hit4 = e4.get('warn_gt') is not None and v4 > e4['warn_gt']
    hit5 = e5.get('warn_gt') is not None and v5 > e5['warn_gt']
    if hit4 or hit5:
        # اختر الموتيف الأكثر تجاوزًا للعتبة، واجلب أول مواضع تكراره
        k_sel = 4 if (hit4 and (not hit5 or v4 > v5)) else 5
        occ = collections.defaultdict(list)
        for li, g in enumerate(groups):
            a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
            es = events[a:b]
            for i in range(len(es) - k_sel + 1):
                w = es[i:i + k_sel]
                sig = tuple((int(e['midi']), abclib._q16(e['dur'])) for e in w)
                occ[sig].append({'line': li + 1, 'note_in_line': i + 1,
                                 'event': a + i, 'start_tick': int(w[0]['start']),
                                 'bar': _bar_of_event(parsed, a + i)})
        sig_best, poss = max(occ.items(), key=lambda kv: (len(kv[1]), -kv[1][0]['event'])) if occ else ((), [])
        warnings.append(_warning(
            'motif_repeat_unchanged',
            f"موتيف حرفي من {k_sel} نوتات (MIDI + مدة) يتكرر {len(poss)} مرات "
            f"(الحد: 4 نوتات > {e4.get('warn_gt')}، 5 نوتات > {e5.get('warn_gt')}).",
            value=len(poss),
            threshold={'exact4_gt': e4.get('warn_gt'), 'exact5_gt': e5.get('warn_gt')},
            positions=poss[:12],
            detail={'motif_length': k_sel, 'motif_midi': [x[0] for x in sig_best],
                    'motif_durs16': [x[1] for x in sig_best],
                    'exact4_max_repeat': v4, 'exact5_max_repeat': v5,
                    'occurrences_preview': poss[:12]},
        ))
    return warnings


# ---------------------------------------------------------------------------
# 3b) Native YuE2 mode: validate dialect, analyze the Vocal voice
# ---------------------------------------------------------------------------
_NATIVE_NATURAL = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
_NATIVE_ACC = {'=': 0, '^': 1, '_': -1, '^^': 2, '__': -2}


def _native_analysis_text(text: str) -> str:
    """Rewrite a valid native score as explicit-accidental key-C ABC for analysis.

    The native pitch convention matches YuE2 (accidentals propagate by letter
    across octaves, tied continuations across a barline keep their pitch).  We
    resolve each written token to its exact sounding pitch here and spell it
    back with an explicit accidental, so the analysis parser never depends on
    its own key-signature or accidental-scope conventions.  Chord symbols are
    dropped; the notes/rests/barlines are preserved.  Non-Vocal voice lines are
    left untouched (abclib ignores them when voice='Vocal').
    """
    out_lines: list[str] = []
    voice: str | None = None
    key = 'C'  # current Vocal analysis key
    voice_keys: dict[str, str] = {}
    seen_music = False
    pending = None  # (sounding pitch, written base) for tied continuations
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith('V:'):
            rest = s.split(':', 1)[1].strip()
            voice = rest.split()[0] if rest else ''
            out_lines.append(raw)
            continue
        if s.startswith('K:'):
            rest = s.split(':', 1)[1].strip()
            new_key = rest.split()[0] if rest else 'C'
            if not seen_music:
                # Header key (exported after both V: lines, so voice may be Ins):
                # applies to both voices until a voice block sets its own key.
                key = new_key
                voice_keys['Vocal'] = new_key
                voice_keys['Ins'] = new_key
            elif voice in (None, '', 'Vocal'):
                key = new_key
                voice_keys['Vocal'] = new_key
            else:
                voice_keys[voice] = new_key
            # Keep the key in the analysis text so the maqam check knows the
            # tonic. Vocal notes are rewritten with explicit accidentals, so
            # the key signature will not double-apply.
            out_lines.append(f'K:{new_key}')
            continue
        if not s or s.startswith('%') or re.match(r'^[A-Za-z]:', s):
            out_lines.append(raw)
            continue
        if voice is not None and voice != 'Vocal':
            seen_music = True
            out_lines.append(raw)
            continue
        seen_music = True
        parts = s.split('|')
        rebuilt: list[str] = []
        for seg in parts[:-1]:
            local: dict[str, int] = {}
            cursor = 0
            tokens: list[str] = []
            bar = seg.strip()
            if re.fullmatch(r'Z([2-4])?', bar):
                pending = None
                rebuilt.append(bar)
                continue
            while cursor < len(seg):
                ch = seg[cursor]
                if ch.isspace():
                    cursor += 1
                    continue
                m = yue2_abc.TOKEN.match(seg, cursor)
                if m is None:
                    raise ValueError(f'cannot analyze native token near {seg[cursor:cursor + 24]!r}')
                cursor = m.end()
                chord, inline_key = m.group('chord', 'key')
                if chord is not None:
                    continue
                if inline_key is not None:
                    key = inline_key
                    voice_keys['Vocal'] = inline_key
                    local = {}
                    continue
                note, acc, octave, dur, tie = m.group('note', 'acc', 'oct', 'duration', 'tie')
                if note == 'z':
                    pending = None
                    tokens.append('z' + dur)
                    continue
                letter = note.upper()
                written = (_NATIVE_NATURAL[letter] + (12 if note.islower() else 0)
                           + 12 * (octave.count("'") - octave.count(',')))
                if acc:
                    alt = _NATIVE_ACC[acc]
                    local[letter] = alt
                    pitch = written + alt
                else:
                    pitch = written + local.get(letter, yue2_abc.key_accidentals(key)[letter])
                if pending is not None and not acc and written == pending[1]:
                    pitch = pending[0]
                delta = pitch - written
                prefix = '=' if delta == 0 else '^' * delta if delta > 0 else '_' * (-delta)
                token = prefix + note + octave + dur + tie
                tokens.append(token)
                pending = (pitch, written) if tie else None
            rebuilt.append(''.join(tokens))
        # Preserve the trailing plain barline (and any trailing empty segment).
        rebuilt.append(parts[-1])
        out_lines.append('|'.join(rebuilt))
    return '\n'.join(out_lines) + '\n'


def _native_group_spans(text: str) -> list[tuple[int, int]]:
    """Return (start_bar_index, n_bars) for each native Vocal/Vocal group."""
    lines = text.splitlines()
    spans: list[tuple[int, int]] = []
    cursor = 8  # after the exact native header
    bar_idx = 0
    while cursor < len(lines):
        while cursor < len(lines) and lines[cursor].startswith('% '):
            cursor += 1
        if cursor >= len(lines):
            break
        if lines[cursor] != 'V: Vocal':
            break
        cursor += 1
        while cursor < len(lines) and lines[cursor].startswith(('M:', 'K:')):
            cursor += 1
        if cursor >= len(lines):
            break
        music = lines[cursor].strip()
        cursor += 1
        n_bars = 0
        if music.endswith('|'):
            for bar in music[:-1].split('|'):
                bar = bar.strip()
                m = re.fullmatch(r'Z([2-4])?', bar)
                n_bars += int(m.group(1) or 1) if m else 1
        spans.append((bar_idx, n_bars))
        bar_idx += n_bars
        # skip Ins block (expect exact order; the strict parser already checked it)
        if cursor < len(lines) and lines[cursor] == 'V: Ins':
            cursor += 1
            while cursor < len(lines) and lines[cursor].startswith(('M:', 'K:')):
                cursor += 1
            if cursor < len(lines):
                cursor += 1
    return spans


def _parse_native_vocal(text: str, score_summary: dict | None = None) -> dict:
    """Parse the Vocal voice of a valid native score into abclib's structure."""
    clean = _native_analysis_text(text)
    parsed = abclib.read_abc(clean, voice='Vocal', strict=True, require_lyrics=False)
    if not parsed.get('ok'):
        return parsed
    spans = _native_group_spans(text)
    events = parsed.get('events', [])
    bars = parsed.get('bars', [])
    groups = []
    for start_bar, n_bars in spans:
        if start_bar < 0 or start_bar >= len(bars) or n_bars <= 0:
            continue
        end_bar = min(len(bars), start_bar + n_bars)
        t0 = int(bars[start_bar]['start'])
        t1 = int(bars[end_bar - 1]['start']) + int(bars[end_bar - 1]['len'])
        idxs = [i for i, e in enumerate(events) if t0 <= int(e['start']) < t1]
        if idxs:
            groups.append({'idx': len(groups), 'tokens': [], 'lyric_groups': None,
                           'event_start': idxs[0], 'event_end': idxs[-1] + 1})
    parsed['lyric_groups'] = groups
    return parsed


def _groups_from_sidecar(sidecar: dict | None, events: list[dict]) -> list[dict] | None:
    """Build lyric line groups from an exported sidecar, or None if unusable."""
    if not isinstance(sidecar, dict):
        return None
    lyrics = sidecar.get('lyrics')
    if not isinstance(lyrics, list) or not lyrics:
        return None
    groups = []
    for i, g in enumerate(lyrics):
        if not isinstance(g, dict):
            return None
        try:
            a, b = int(g.get('event_start')), int(g.get('event_end'))
        except (TypeError, ValueError):
            return None
        if a < 0 or b <= a or b > len(events):
            return None
        groups.append({'idx': i, 'tokens': list(g.get('tokens') or []),
                       'event_start': a, 'event_end': b})
    return groups


LINE_INT_POSITION_CODES = {
    'line_starts_downbeat_share', 'line_starts_downbeat_run',
    'line_start_pattern_dominant', 'melisma_end_dominant',
    'cadence_same_degree', 'adjacent_same_opening', 'motif_repeat_unchanged',
}


def _leap_analysis(parsed: dict) -> dict:
    """Compute all >4-semitone leaps from events, split per line and transition type."""
    events = parsed.get('events', [])
    groups = parsed.get('lyric_groups', [])
    lm = _event_line_map(parsed)
    ranges = {}
    for li, g in enumerate(groups, 1):
        try:
            a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
        except (TypeError, ValueError):
            continue
        if 0 <= a < b <= len(events):
            ranges[li] = (a, b)
    by_line: dict[int, dict] = {}
    totals = collections.Counter()

    def row(ln: int) -> dict:
        if ln not in by_line:
            by_line[ln] = {
                'line': ln, 'total': 0, 'intra': 0, 'boundary_out': 0,
                'line_start': 0, 'internal': 0, 'cadence': 0,
            }
        return by_line[ln]

    for i in range(len(events) - 1):
        diff = int(events[i + 1]['midi']) - int(events[i]['midi'])
        if abs(diff) <= 4:
            continue
        l1 = lm[i] if i < len(lm) else None
        l2 = lm[i + 1] if i + 1 < len(lm) else None
        totals['total'] += 1
        if l1 is not None and l2 is not None and l1 != l2:
            r = row(l1)
            r['boundary_out'] += 1
            r['total'] += 1
            totals['boundary'] += 1
            continue
        line = l1 if l1 is not None else l2
        if line is None:
            totals['internal'] += 1
            continue
        rng = ranges.get(line)
        if rng and i == rng[0]:
            kind = 'line_start'
        elif rng and i + 1 >= max(rng[0], rng[1] - 3):
            kind = 'cadence'
        else:
            kind = 'internal'
        r = row(line)
        r[kind] += 1
        r['intra'] += 1
        r['total'] += 1
        totals['intra'] += 1
        totals[kind] += 1
    return {'by_line': by_line, 'totals': dict(totals)}


def _group_warning_details(parsed: dict, warnings: list[dict]) -> None:
    """Attach grouped line/transition diagnostics without changing codes or thresholds."""
    for w in warnings:
        code = w.get('code')
        if code == 'leap_gt4_high':
            la = _leap_analysis(parsed)
            rows = sorted(
                (r for r in la['by_line'].values() if r['total'] > 0),
                key=lambda r: (-r['total'], r['line']),
            )
            t = la['totals']
            detail = w.get('detail')
            if not isinstance(detail, dict):
                detail = {}
                w['detail'] = detail
            detail.update({
                'boundary_total': t.get('boundary', 0),
                'intra_total': t.get('intra', 0),
                'line_start_total': t.get('line_start', 0),
                'internal_total': t.get('internal', 0),
                'cadence_total': t.get('cadence', 0),
                'affected_lines': sorted(r['line'] for r in rows),
                'affected_line_count': len(rows),
                'by_line': rows,
                'top_lines': [r['line'] for r in rows[:8]],
            })
            continue
        positions = w.get('positions') or []
        counts = collections.Counter()
        for pos in positions:
            lns = []
            if isinstance(pos, dict):
                if pos.get('line') is not None:
                    lns = [pos['line']]
            elif code == 'adjacent_same_opening' and isinstance(pos, (list, tuple)):
                lns = list(pos[:2])
            elif code in LINE_INT_POSITION_CODES and not isinstance(pos, (dict, list, tuple)):
                lns = [pos]
            for x in lns:
                try:
                    ln = int(x)
                except (TypeError, ValueError):
                    continue
                if ln >= 1:
                    counts[ln] += 1
        if not counts:
            continue
        detail = w.get('detail')
        if not isinstance(detail, dict):
            detail = {}
            w['detail'] = detail
        rows = [{'line': ln, 'count': cnt}
                for ln, cnt in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]
        detail.setdefault('by_line', rows)
        detail.setdefault('affected_lines', sorted(counts))
        detail.setdefault('affected_line_count', len(counts))
        detail.setdefault('top_lines', [r['line'] for r in rows[:8]])


def _by_line_report(parsed: dict, warnings: list[dict]) -> list[dict]:
    """Per-line locator table: counts, pitch stats, bar shapes, rests, repeats."""
    events = parsed.get('events', [])
    bars = parsed.get('bars', [])
    groups = parsed.get('lyric_groups', [])
    codes_by_line: dict[int, list[str]] = collections.defaultdict(list)
    for w in warnings:
        code = w.get('code')
        lines_found: set[int] = set()
        detail = w.get('detail') or {}
        if code == 'leap_gt4_high':
            for r in detail.get('by_line') or []:
                try:
                    lines_found.add(int(r.get('line')))
                except (TypeError, ValueError):
                    pass
        else:
            for pos in w.get('positions') or []:
                lns = []
                if isinstance(pos, dict):
                    if pos.get('line') is not None:
                        lns = [pos.get('line')]
                elif code == 'adjacent_same_opening' and isinstance(pos, (list, tuple)):
                    lns = list(pos[:2])
                elif code in LINE_INT_POSITION_CODES and not isinstance(pos, (dict, list, tuple)):
                    lns = [pos]
                for x in lns:
                    try:
                        lines_found.add(int(x))
                    except (TypeError, ValueError):
                        continue
        for ln in lines_found:
            if ln >= 1 and (ln not in codes_by_line or code not in codes_by_line[ln]):
                codes_by_line[ln].append(code)
    leap_map = _leap_analysis(parsed)['by_line']
    rows = []
    for li, g in enumerate(groups, 1):
        a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
        es = events[a:b] if 0 <= a < b <= len(events) else []
        if not es:
            continue
        pitches = [int(e['midi']) for e in es]
        t0 = int(es[0]['start'])
        t1 = max(int(e['start']) + int(e['dur']) for e in es)
        touched = [bar for bar in bars
                   if int(bar.get('start', 0)) < t1 and int(bar.get('start', 0)) + int(bar.get('len', 0)) > t0]
        templates = []
        rest_count = 0
        for bar in touched:
            tmpl = list(abclib.bar_rhythm_template(bar))
            if tmpl:
                templates.append(tmpl)
            rest_count += sum(1 for tok in (bar.get('tokens') or [])
                              if isinstance(tok, dict) and tok.get('kind') == 'rest')
        sig4 = collections.Counter(tuple((int(e['midi']), abclib._q16(e['dur'])) for e in es[i:i + 4])
                                   for i in range(max(0, len(es) - 3)))
        sig5 = collections.Counter(tuple((int(e['midi']), abclib._q16(e['dur'])) for e in es[i:i + 5])
                                   for i in range(max(0, len(es) - 4)))
        rows.append({
            'line': li,
            'event_count': len(es),
            'mean_pitch': round(sum(pitches) / len(pitches), 2),
            'final_pitch': pitches[-1],
            'final_pitch_class': pitches[-1] % 12,
            'bar_templates': templates,
            'rest_count': rest_count,
            'repeat4_max': max(sig4.values()) if sig4 else 0,
            'repeat5_max': max(sig5.values()) if sig5 else 0,
            'leaps': leap_map.get(li, {
                'line': li, 'total': 0, 'intra': 0, 'boundary_out': 0,
                'line_start': 0, 'internal': 0, 'cadence': 0,
            }),
            'warning_codes': sorted(codes_by_line.get(li, [])),
        })
    return rows


# ---------------------------------------------------------------------------
# 4) الفحص الكامل
# ---------------------------------------------------------------------------
def _fingerprint(metrics: dict, thresholds_doc: dict) -> dict:
    d = thresholds_doc['distributions_build_only']

    def pair(k):
        return {'value': metrics.get(k), 'ref_median': d.get(k, {}).get('median'),
                'ref_p25': d.get(k, {}).get('p25'), 'ref_p75': d.get(k, {}).get('p75')}

    return {
        'rhythm_top3': {'value': metrics.get('top3_rhythm_share'), 'ref_median': d['top3_rhythm_share']['median'],
                        'templates': metrics.get('rhythm_top3', [])},
        'downbeat_line_starts': pair('downbeat_line_starts'),
        'barline_ties': {'count': metrics.get('barline_tie_count'), 'share': metrics.get('barline_tie_share'),
                         'ref_median_count': d['barline_tie_count']['median'],
                         'ref_median_share': d['barline_tie_share']['median']},
        'range_semitones': pair('range_semitones'),
        'rest_share': pair('rest_share'),
        'leap_gt4_share': pair('leap_gt4_share'),
        'offbeat_share': pair('offbeat_share'),
    }


def _headline(status: str, n_errors: int, n_warnings: int) -> str:
    if status == 'unreadable':
        return 'غير قابل للقراءة'
    if status == 'rejected':
        return f'مرفوض بنيويًا ({n_errors} خطأ) — {n_warnings} تحذير رتابة'
    return ('مقبول بنيويًا — بلا تحذيرات' if n_warnings == 0
            else f'مقبول بنيويًا — {n_warnings} تحذير رتابة/حيوية')


def check_score(text: str, thresholds_doc: dict, corpus: RefCorpus | None = None,
                maqam: str | None = None, exclude_groups=(), exclude_refs=(),
                filename: str | None = None, native: bool | None = None,
                sidecar: dict | None = None, include_by_line: bool = False) -> dict:
    """يفحص نص ABC ويرجع تقريرًا كاملًا (dict). لا يطبع ولا يخرج من العملية.

    native=None auto-detects the exact native two-voice header; native=True forces
    the strict YuE2 dialect gate, native=False forces authoring (w:) mode.
    In native mode, sidecar lyric groups are used for line-based metrics. If no
    usable sidecar is given, line-only warnings are skipped.
    """
    errors: list[dict] = []
    warnings: list[dict] = []
    metrics: dict | None = None
    auth = {'checked': False, 'k': AUTH_K, 'n_corpus_refs': len(corpus.refs) if corpus else 0,
            'matches': [], 'n_matches': 0, 'max_length': 0}
    parsed = None
    parser_warnings: list[str] = []
    is_native = bool(native) if native is not None else yue2_check.looks_native(text)
    native_validation = None
    line_group_source = None
    line_warnings_skipped = False

    if is_native:
        native_validation = yue2_check.validate_text(text)
        for err in native_validation.get('errors') or []:
            e = dict(err)
            e['code'] = 'yue2_' + str(e.get('code') or 'invalid')
            errors.append(e)
        parser_warnings = [w.get('message', str(w)) for w in (native_validation.get('warnings') or [])]
        if native_validation.get('ok'):
            try:
                parsed = _parse_native_vocal(text, native_validation.get('summary'))
            except Exception as exc:  # noqa: BLE001
                errors.append({'code': 'parse_exception',
                               'message': f'{type(exc).__name__}: {exc}'})
                parsed = None
            if parsed is not None:
                if not parsed.get('ok'):
                    for msg in parsed.get('errors') or ['ABC غير صالح']:
                        errors.append({'code': 'native_vocal_parse', 'message': str(msg)})
                elif not parsed.get('events'):
                    errors.append({'code': 'no_notes', 'message': 'السكور لا يحتوي أي نوتات غنائية.'})
                else:
                    groups = _groups_from_sidecar(sidecar, parsed['events'])
                    if groups is not None:
                        parsed['lyric_groups'] = groups
                        line_group_source = 'sidecar'
                    else:
                        parsed['lyric_groups'] = []
                        line_group_source = 'none'
                        line_warnings_skipped = True
                        parser_warnings.append(
                            'لا يوجد sidecar صالح لمحاذاة الأسطر؛ تخطّي تحذيرات الأسطر في وضع YuE2 الأصلي.')
    else:
        try:
            parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
        except Exception as exc:  # noqa: BLE001
            errors.append({'code': 'parse_exception', 'message': f'{type(exc).__name__}: {exc}'})
            parsed = None
        if parsed is not None:
            parser_warnings = list(parsed.get('warnings') or [])
            if not parsed.get('ok'):
                for msg in parsed.get('errors') or ['ABC غير صالح']:
                    errors.append({'code': 'abc_structure', 'message': str(msg)})
            elif not parsed.get('events'):
                errors.append({'code': 'no_notes', 'message': 'السكور لا يحتوي أي نوتات غنائية.'})

    if parsed is not None and parsed.get('ok') and parsed.get('events'):
        events = parsed['events']
        lm = _event_line_map(parsed)
        bars = parsed.get('bars', [])

        # ---- المدى الصوتي المعقول ----
        oor = []
        for ei, e in enumerate(events):
            m = int(e['midi'])
            if m < VOCAL_MIDI_MIN or m > VOCAL_MIDI_MAX:
                oor.append({'event': ei, 'midi': m, 'line': lm[ei],
                            'bar': (abclib.find_bar(bars, int(e['start'])) + 1) if bars else None,
                            'tick': int(e['start'])})
        if oor:
            errors.append({
                'code': 'out_of_vocal_range',
                'message': f"{len(oor)} نوتة خارج المدى الصوتي المعقول ({VOCAL_MIDI_MIN}–{VOCAL_MIDI_MAX} MIDI).",
                'positions': oor[:20], 'n_offending': len(oor),
            })

        # ---- الأصالة: نسخ حرفي طويل (≥ 12 نوتة/خطوة، مدد 1/16) ----
        if corpus is not None:
            matches = corpus.find_matches(parsed, exclude_groups=exclude_groups, exclude_refs=exclude_refs)
            # احتفظ بأطول AUTH_REPORT_LIMIT فقط في التقرير
            matches_top = matches[:AUTH_REPORT_LIMIT]
            auth = {
                'checked': True, 'k': AUTH_K, 'n_corpus_refs': len(corpus.refs),
                'exclude_groups': sorted(exclude_groups or ()),
                'exclude_refs': sorted(exclude_refs or ()),
                'matches': matches_top, 'n_matches': len(matches),
                'max_length': max((m['length'] for m in matches), default=0),
                'corpus_load_errors': corpus.load_errors[:5],
                'policy': 'رفض إذا وُجد تطابق ≥ 12 حدثًا متتاليًا (نفس النغمات أو منقولة) بنفس مدد 1/16؛ القفلات/الموتيفات القصيرة لا تُعدّ نسخًا.',
            }
            if matches:
                m0 = matches[0]
                errors.append({
                    'code': 'long_literal_copy',
                    'message': (f"نسخ لحني حرفي طويل: {m0['length']} حدثًا متتاليًا تطابق "
                                f"{'حرفيًا' if m0['type'] == 'exact' else 'منقولًا'} من {m0['ref']} "
                                f"(الحد {AUTH_K})."),
                    'matches': matches_top[:5], 'n_matches': len(matches),
                })
        else:
            auth = {'checked': False, 'k': AUTH_K, 'note': 'لم يُمرَّر فهرس مراجع؛ لم يُفحص النسخ.'}

        # ---- مقاييس الحيوية والتحذيرات ----
        metrics = abclib.liveliness_metrics(parsed)
        warnings = evaluate_warnings(parsed, metrics, thresholds_doc)
        if warnings:
            _group_warning_details(parsed, warnings)

    # ---- ملاحظة المقام الناعمة ----
    maqam_note_obj = maqam_note(parsed, maqam) if (parsed is not None and parsed.get('ok') and maqam) else None

    status = 'rejected' if errors else 'accepted'
    exit_code = 1 if errors else 0
    for e in errors:
        e.setdefault('severity', 'blocking')
    report = {
        'version': VERSION,
        'checker': 'scripts/check.py',
        'filename': filename,
        'status': status,
        'exit_code': exit_code,
        'dialect': 'yue2-native' if is_native else 'authoring',
        'native_validation': (native_validation or {}).get('summary') if is_native else None,
        'native_errors': (native_validation or {}).get('errors') if is_native else None,
        'headline': _headline(status, len(errors), len(warnings)),
        'structural_errors': errors,
        'n_structural_errors': len(errors),
        'warnings': warnings,
        'n_warnings': len(warnings),
        'outcome': {'blocking_errors': len(errors), 'advisory_warnings': len(warnings)},
        'metrics': metrics,
        'fingerprint': _fingerprint(metrics, thresholds_doc) if metrics else None,
        'authenticity': auth,
        'maqam_note': maqam_note_obj,
        'parser_warnings': parser_warnings[:20],
        'line_group_source': line_group_source if is_native else ('work_lyrics' if parsed else None),
        'line_warnings_skipped': line_warnings_skipped,
        'thresholds_meta': {
            'version': thresholds_doc.get('version'),
            'split_seed': thresholds_doc.get('split', {}).get('seed'),
            'n_refs_build': thresholds_doc.get('split', {}).get('n_refs_build'),
            'tier': thresholds_doc.get('tier'),
        },
    }
    if include_by_line:
        report['by_line'] = _by_line_report(parsed, warnings) if (
            parsed is not None and parsed.get('ok') and parsed.get('events')) else []
    return report


def _unreadable_report(filename: str | None, code: str, message: str, exit_code: int = 2) -> dict:
    status = 'unreadable'
    return {
        'version': VERSION, 'checker': 'scripts/check.py', 'filename': filename,
        'status': status, 'exit_code': exit_code, 'dialect': None,
        'native_validation': None, 'native_errors': None, 'headline': _headline(status, 0, 0),
        'structural_errors': [{'code': code, 'message': message, 'severity': 'blocking'}],
        'n_structural_errors': 1, 'warnings': [], 'n_warnings': 0,
        'outcome': {'blocking_errors': 1, 'advisory_warnings': 0},
        'metrics': None, 'fingerprint': None, 'authenticity': None,
        'maqam_note': None, 'parser_warnings': [],
        'line_group_source': None, 'line_warnings_skipped': False, 'by_line': [],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='فاحص سكور «لحن» (ABC + w:)')
    ap.add_argument('score', help='ملف ABC المراد فحصه')
    ap.add_argument('--refs', default=str(ROOT / 'refs'), help='مجلد المراجع للأصالة')
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'), help='ملف العتبات')
    ap.add_argument('--maqam', default=None, help='اسم مقام لملاحظة ناعمة فقط (kurd/hijaz/ajam/nahawand)')
    ap.add_argument('--exclude-group', action='append', default=[], help='lyric_group_id يُستبعد من فحص الأصالة (لتقييم مرجع محجوز)')
    ap.add_argument('--exclude-ref', action='append', default=[], help='ref_NNN يُستبعد من فحص الأصالة')
    ap.add_argument('--out', default=None, help='اكتب تقرير JSON هنا أيضًا')
    ap.add_argument('--sidecar', default=None, help='ملف sidecar لربط الأسطر في فحص YuE2 الأصلي')
    ap.add_argument('--by-line', action='store_true', help='أضف جدول تشخيص لكل سطر (عدد، طبقة، قفلة، قوالب، سكتات، تكرار)')
    ap.add_argument('--native', action='store_true', help='فرض فحص صيغة YuE2 الأصلية ثنائية الصوت')
    ap.add_argument('--compact', action='store_true', help='اطبع JSON بلا تنسيق')
    args = ap.parse_args(argv)

    score_path = Path(args.score)
    try:
        # Preserve raw line endings/BOM so the strict native gate can reject them.
        text = score_path.read_bytes().decode('utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        rep = _unreadable_report(str(score_path), 'file_unreadable', f'تعذّر قراءة الملف: {exc}', 2)
        _emit(rep, args)
        return 2

    try:
        tdoc = load_thresholds(args.thresholds)
    except Exception as exc:  # noqa: BLE001
        rep = _unreadable_report(str(score_path), 'thresholds_unavailable', f'تعذّر تحميل العتبات: {exc}', 2)
        _emit(rep, args)
        return 2

    try:
        corpus = load_corpus(args.refs)
        if not corpus.refs:
            raise ValueError(f'لا مراجع صالحة في {args.refs}')
    except Exception as exc:  # noqa: BLE001
        rep = _unreadable_report(str(score_path), 'refs_unavailable', f'تعذّر تحميل المراجع: {exc}', 2)
        _emit(rep, args)
        return 2

    sidecar = None
    if args.sidecar:
        try:
            sidecar = json.loads(Path(args.sidecar).read_text(encoding='utf-8'))
        except Exception as exc:  # noqa: BLE001
            rep = _unreadable_report(str(score_path), 'sidecar_unreadable',
                                     f'تعذّر قراءة الـsidecar: {exc}', 2)
            _emit(rep, args)
            return 2

    rep = check_score(text, tdoc, corpus, maqam=args.maqam,
                      exclude_groups=args.exclude_group, exclude_refs=args.exclude_ref,
                      filename=str(score_path), native=True if args.native else None,
                      sidecar=sidecar, include_by_line=args.by_line)
    _emit(rep, args)
    return int(rep['exit_code'])


def _emit(rep: dict, args) -> None:
    txt = json.dumps(rep, ensure_ascii=False, separators=(',', ':') if args.compact else None,
                     indent=None if args.compact else 1)
    if args.out:
        Path(args.out).write_text(txt + '\n', encoding='utf-8')
    print(txt)


if __name__ == '__main__':
    raise SystemExit(main())
