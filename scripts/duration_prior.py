#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""duration_prior.py — تقدير استرشادي للمدة من الأحرف العربية ومراجع البنك.

العدّ يعتمد على أحرف العربية مع الحركات فقط (لا المسافات ولا الترقيم ولا الوسوم
ولا وصف الأسلوب). لا يستعمل عدد المقاطع لأن التقطيع يختلف بين الوكلاء.

التقدير للتوصية فقط: يرجّع متوسطًا ونطاقًا معتادًا ونطاقًا أوسع من توزيع
177 مرجعًا، وتوزيع الـBPM المرجعي. لا يفرض حدًا ولا يمنع قبولًا.

الاستعمال:
  python3 scripts/duration_prior.py --source poem.txt --compact
  python3 scripts/duration_prior.py --text "..." --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
import tool_trace  # noqa: E402

import abclib  # noqa: E402

VERSION = 1

# أحرف العربية (بما فيها الألف المقصورة/الممدودة والهمزات) نطاقات يونيكود.
ARABIC_LETTER_RANGES = (
    (0x0621, 0x063A),  # hamza..ghein
    (0x0641, 0x064A),  # feh..yeh
    (0x066E, 0x06D3),  # extended Arabic letters (incl. alef wasla U+0671)
)
# الحركات وعلامات الضبط (تشمل السكون والشدة والتنوين والمدّة).
HARAKAT_RANGES = (
    (0x064B, 0x065F),
    (0x0670, 0x0670),
    (0x06D6, 0x06ED),
)


def _in_ranges(cp: int, ranges) -> bool:
    return any(lo <= cp <= hi for lo, hi in ranges)


def count_arabic_chars(text: str) -> int:
    """عدد الأحرف العربية مع الحركات في نص خام."""
    return sum(1 for ch in str(text or '')
               if _in_ranges(ord(ch), ARABIC_LETTER_RANGES)
               or _in_ranges(ord(ch), HARAKAT_RANGES))


def count_poem_chars(text: str) -> int:
    """عدّ أحرف أسطر القصيدة العربية فقط: يتجاهل الوسوم والبرومبت والترقيم."""
    total = 0
    for raw in str(text or '').splitlines():
        line = raw.strip()
        if not line or line.startswith('['):
            continue
        if not any('\u0600' <= ch <= '\u06FF' for ch in line):
            continue
        total += count_arabic_chars(line)
    return total


def _percentile(sorted_vals: list[float], p: float) -> float:
    """Percentile خطي (0..100) على قائمة مرتبة."""
    if not sorted_vals:
        raise ValueError('empty percentile input')
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    pos = (len(sorted_vals) - 1) * (p / 100.0)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = pos - lo
    return float(sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * frac)


def _ref_lyrics_text(doc: dict) -> str:
    lines = doc.get('lines')
    if isinstance(lines, list) and lines:
        parts = []
        for row in lines:
            if isinstance(row, dict):
                val = row.get('lyrics') or row.get('text') or ''
            else:
                val = ''
            if val:
                parts.append(str(val))
        return ' '.join(parts)
    return str(doc.get('lyrics') or '')


def load_prior(refs_dir: str | Path | None = None) -> dict:
    """يبني توزيعات المدة والـBPM من ملفات refs/ref_*.json."""
    refs_path = Path(refs_dir or (ROOT / 'refs'))
    with abclib.RefReader(refs_path) as refs:
        files = refs.names('ref_*.json')
        if not files:
            raise FileNotFoundError(f'لا توجد ملفات مراجع في {refs_path}')
        rates: list[float] = []
        bpms: list[float] = []
        durations: list[float] = []
        for name in files:
            try:
                doc = json.loads(refs.read_text(name, encoding='utf-8'))
            except (OSError, ValueError):
                continue
            try:
                dur = float(doc.get('duration_s'))
            except (TypeError, ValueError):
                continue
            if dur <= 0:
                continue
            chars = count_arabic_chars(_ref_lyrics_text(doc))
            if chars <= 0:
                continue
            rates.append(chars / dur)
            durations.append(dur)
            try:
                bpm = float(doc.get('bpm'))
            except (TypeError, ValueError):
                bpm = None
            if bpm and bpm > 0:
                bpms.append(bpm)
    if len(rates) < 2:
        raise ValueError('عدد المراجع الصالحة أقل من 2')
    rates.sort()
    bpms.sort()
    durations.sort()

    def q(vals, p):
        return round(_percentile(vals, p), 3)

    bpm_doc = {}
    if bpms:
        bpm_doc = {
            'n': len(bpms),
            'min': round(bpms[0], 1),
            'p10': round(_percentile(bpms, 10), 1),
            'p25': round(_percentile(bpms, 25), 1),
            'median': round(_percentile(bpms, 50), 1),
            'p75': round(_percentile(bpms, 75), 1),
            'p90': round(_percentile(bpms, 90), 1),
            'max': round(bpms[-1], 1),
            'slow_band_share_le85': round(sum(1 for b in bpms if b <= 85) / len(bpms), 3),
            'fast_band_share_ge100': round(sum(1 for b in bpms if b >= 100) / len(bpms), 3),
            'note': 'توزيع مرجعي استرشادي فقط؛ الـBPM قرار موسيقي لا ناتج من عدد الأحرف.',
        }
    return {
        'version': VERSION,
        'source_refs': len(rates),
        'char_definition': 'Arabic letters + harakat only; spaces, punctuation, tags and style prompt ignored',
        'chars_per_second': {
            'p10': q(rates, 10), 'p25': q(rates, 25), 'median': q(rates, 50),
            'p75': q(rates, 75), 'p90': q(rates, 90),
        },
        'reference_duration_seconds': {
            'min': round(durations[0], 1),
            'median': round(_percentile(durations, 50), 1),
            'max': round(durations[-1], 1),
        },
        'bpm_reference': bpm_doc,
        'note': 'تقدير استرشادي (توصية لا بوابة)؛ المدة الدقيقة تُحسب من الخطة والسرعة.',
    }


def format_seconds(seconds: float | None) -> str:
    if seconds is None:
        return '—'
    s = max(0, int(round(float(seconds))))
    return f'{s // 60}:{s % 60:02d}'


def estimate_chars(chars: int, prior: dict) -> dict:
    """تقدير المدة من عدد الأحرف باستعمال توزيعات المعدل المرجعي."""
    if chars <= 0:
        raise ValueError('عدد الأحرف يجب أن يكون > 0')
    rates = prior['chars_per_second']

    def secs(rate):
        return round(chars / rate, 1)

    out = {
        'basis': 'arabic_letters_with_harakat',
        'char_count': chars,
        'estimate_seconds': secs(rates['median']),
        'usual_range_seconds': [secs(rates['p75']), secs(rates['p25'])],
        'broad_range_seconds': [secs(rates['p90']), secs(rates['p10'])],
        'refs': prior['source_refs'],
        'bpm_reference': prior.get('bpm_reference') or {},
        'note': ('تقدير استرشادي من المراجع (توصية لا بوابة)؛ '
                 'المدة الدقيقة تُحسب بعد كتابة الخطة والسرعة.'),
    }
    out['estimate_text'] = format_seconds(out['estimate_seconds'])
    out['usual_range_text'] = [
        format_seconds(out['usual_range_seconds'][0]),
        format_seconds(out['usual_range_seconds'][1]),
    ]
    out['broad_range_text'] = [
        format_seconds(out['broad_range_seconds'][0]),
        format_seconds(out['broad_range_seconds'][1]),
    ]
    return out


def estimate_text(text: str, prior: dict | None = None,
                  refs_dir: str | Path | None = None) -> dict:
    prior = prior or load_prior(refs_dir)
    chars = count_poem_chars(text)
    return estimate_chars(chars, prior)


def estimate_source(path: str | Path, prior: dict | None = None,
                    refs_dir: str | Path | None = None) -> dict:
    text = Path(path).read_text(encoding='utf-8')
    return estimate_text(text, prior=prior, refs_dir=refs_dir)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='تقدير مدة استرشادي من الأحرف العربية وتوزيع 177 مرجعًا (توصية لا بوابة).')
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--source', help='ملف القصيدة/البرومبت')
    src.add_argument('--text', help='نص عربي مباشر')
    ap.add_argument('--refs', default=str(ROOT / 'refs'), help='مجلد المراجع')
    ap.add_argument('--json', action='store_true', help='أخرج JSON')
    ap.add_argument('--compact', action='store_true', help='JSON مضغوط')
    args = ap.parse_args(argv)
    try:
        prior = load_prior(args.refs)
        if args.source:
            est = estimate_source(args.source, prior=prior)
        else:
            est = estimate_text(args.text, prior=prior)
    except (OSError, ValueError) as exc:
        err = {'version': VERSION, 'tool': 'scripts/duration_prior.py',
               'status': 'error', 'error': {'code': 'unavailable', 'message': str(exc)}}
        print(json.dumps(err, ensure_ascii=False))
        return 2
    if args.json or args.compact:
        doc = {'version': VERSION, 'tool': 'scripts/duration_prior.py',
               'status': 'ok', 'estimate': est}
        print(json.dumps(doc, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
    else:
        print(f"الأحرف العربية (مع الحركات): {est['char_count']}")
        print(f"تقدير المدة: {est['estimate_text']} (المعتاد "
              f"{est['usual_range_text'][0]}–{est['usual_range_text'][1]}، "
              f"الأوسع {est['broad_range_text'][0]}–{est['broad_range_text'][1]})")
        b = est.get('bpm_reference') or {}
        if b:
            print(f"BPM المرجعي: وسيط {b.get('median')}، المعتاد {b.get('p10')}–{b.get('p90')}")
        print(est['note'])
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
