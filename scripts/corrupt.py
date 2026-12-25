#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""corrupt.py — توليد نسخ معيبة من مراجع محجوزة لاختبار check.py.

- عيوب بنيوية (يجب أن يرفضها الفاحص): مازورة ناقصة، مقطع زائد في w:،
  رمز w: ناقص/محذوف، نغمة خارج المدى الصوتي، انقطاع ملف، جملة منسوخة طويلًا.
- بذور رتابة (يجب أن يقبلها بنيويًا ويلتقط تحذيراتها): إيقاع متكرر، مدى ضيق،
  كل الأسطر على أول مازورة، بلا أربطة عبر المازورات، قفلات على درجة واحدة،
  افتتاحيات متطابقة، موتيف حرفي مكرر، طبقات مسطحة، سكتات كثيفة، بلا نَفَس،
  سكتة في بداية كل سطر بنفس الموضع، ومليسما في نهاية كل سطر.

الاستعمال:
  python3 scripts/corrupt.py --out /tmp/lahn_corruptions
  python3 scripts/corrupt.py --out DIR --thresholds thresholds.json --refs refs --bank bank
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402

VERSION = 1
FIELD_RE = re.compile(r'^[A-Za-z]:')
# نغمة ABC: إشارات عرضية + حرف + أوكتاف (فاصلة/أعلى) + مدة + ربط
NOTE_RE = re.compile(r"([\^_=]*)([A-Ga-g])([',]*)(\d*(?:/\d*)?)(-?)")


# ---------------------------------------------------------------------------
# 1) طرق نصية على ملف مرجع (للعيوب البنيوية)
# ---------------------------------------------------------------------------
def _music_line_indices(lines: list[str]) -> list[int]:
    out = []
    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s or s.startswith('%') or s.startswith('w:'):
            continue
        if FIELD_RE.match(s):
            continue
        if '[' in s or '%' in s:
            continue
        out.append(i)
    return out


def _note_matches(line: str):
    return list(NOTE_RE.finditer(line))


def _first_music_with_note(lines: list[str]):
    for li in _music_line_indices(lines):
        ms = _note_matches(lines[li])
        if ms:
            return li, ms
    return None, []


def defect_bar_short(text: str) -> str:
    """حذف نوتة من مازورة (طول مازورة خاطئ + غالبًا w: غير مطابق)."""
    lines = text.split('\n')
    for li in _music_line_indices(lines):
        ms = _note_matches(lines[li])
        for m in ms:
            before = lines[li][:m.start()].rstrip()
            if m.group(5) == '-' or before.endswith('-'):
                continue
            lines[li] = lines[li][:m.start()] + lines[li][m.end():]
            return '\n'.join(lines)
    raise ValueError('لا توجد نوتة غير مربوطة للاختصار')


def defect_out_of_range(text: str) -> str:
    """استبدال نغمة بنغمة عالية جدًا بنفس المدة (خارج المدى الصوتي)."""
    lines = text.split('\n')
    for li in _music_line_indices(lines):
        ms = _note_matches(lines[li])
        for m in ms:
            before = lines[li][:m.start()].rstrip()
            if m.group(5) == '-' or before.endswith('-'):
                continue
            # c'''''' = أوكتاف مرتفع جدًا (MIDI > 96)؛ نفس المدة والربط إن وجد
            rep = "c''''''" + m.group(4) + m.group(5)
            lines[li] = lines[li][:m.start()] + rep + lines[li][m.end():]
            return '\n'.join(lines)
    raise ValueError('لا توجد نوتة مناسبة للإخراج من المدى')


def defect_extra_syllable(text: str) -> str:
    """إضافة مقطع زائد إلى أول سطر w: (w: أطول من النوتات)."""
    lines = text.split('\n')
    for i, raw in enumerate(lines):
        if raw.strip().startswith('w:'):
            lines[i] = raw.rstrip() + ' زَائِد'
            return '\n'.join(lines)
    raise ValueError('لا يوجد سطر w:')


def defect_missing_w_token(text: str) -> str:
    """حذف آخر رمز من أول سطر w: (w: أقصر من النوتات)."""
    lines = text.split('\n')
    for i, raw in enumerate(lines):
        s = raw.strip()
        if s.startswith('w:'):
            toks = s[2:].strip().split()
            if not toks:
                continue
            toks = toks[:-1]
            indent = raw[:len(raw) - len(raw.lstrip())]
            lines[i] = indent + 'w:' + ((' ' + ' '.join(toks)) if toks else '')
            return '\n'.join(lines)
    raise ValueError('لا يوجد سطر w: غير فارغ')


def defect_missing_w_lines(text: str) -> str:
    """حذف كل أسطر w: (لا كلمات/مقاطع)."""
    lines = [raw for raw in text.split('\n') if not raw.strip().startswith('w:')]
    if len(lines) == len(text.split('\n')):
        raise ValueError('لا توجد أسطر w:')
    return '\n'.join(lines)


def defect_truncated(text: str) -> str:
    """قطع الملف في منتصف مازورة قرب الثلث الأخير (انقطاع)."""
    lines = text.split('\n')
    cands = []
    for li in _music_line_indices(lines):
        raw = lines[li]
        if '|' in raw and _note_matches(raw):
            prefix = raw.split('|', 1)[0]
            if prefix.strip():
                cands.append((li, prefix))
    if not cands:
        raise ValueError('لا توجد مازورة مناسبة للقطع')
    # اختر الأقرب إلى 70% من الملف
    target = int(len(lines) * 0.70)
    li, prefix = min(cands, key=lambda x: abs(x[0] - target))
    if li == 0:
        raise ValueError('الملف قصير جدًا للقطع')
    return '\n'.join(lines[:li] + [prefix])


# ---------------------------------------------------------------------------
# 2) بذور الرتابة: ABC مركّب صالح بنيويًا (w: لكل نغمة) بأنماط موسيقية مقصودة
# ---------------------------------------------------------------------------
_TOKENS = ['لا', 'يا', 'ما', 'هُ']


def _w_tokens(n: int) -> list[str]:
    return [_TOKENS[i % len(_TOKENS)] for i in range(n)]


def synth_abc(title: str, bars: list[tuple[list[str], list[str] | None]], *, meter: str = '4/4',
              L: str = '1/16', Q: str = '1/4=100', K: str = 'Dm',
              comments: list[str] | None = None) -> str:
    """يبني ABC بسيطًا: كل مازورة سطر موسيقي مستقل يليه w: إن وُجد.

    bars: [(قائمة رموز النوتات/السكتات، رموز w: أو None لاشتقاقها تلقائيًا من عدد النوتات)].
    """
    lines = ['X:1', f'T:{title}', f'M:{meter}', f'L:{L}', f'Q:{Q}', f'K:{K}']
    if comments:
        lines.extend('% ' + c for c in comments)
    for music, wt in bars:
        lines.append(' '.join(music) + ' |')
        if wt is None:
            n_notes = sum(1 for x in music if NOTE_RE.fullmatch(x))
            wt = _w_tokens(n_notes)
        if wt:
            lines.append('w: ' + ' '.join(wt))
    return '\n'.join(lines) + '\n'


def _bar_quarters(pitches: list[str]) -> list[str]:
    """4 أنصاف/أرباع 1/16 (4 وحدات لكل نغمة = ضربة ربع) تملأ مازورة 4/4."""
    return [p + '4' for p in pitches]


def seed_warn_repetitive_rhythm() -> str:
    pitches = ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'c', 'd', 'e', 'f', 'g']
    bars = []
    for i in range(28):
        p = [pitches[(i + j) % len(pitches)] for j in range(4)]
        bars.append((_bar_quarters(p), None))
    return synth_abc('corrupt: repetitive rhythm', bars,
                     comments=['بذرة رتابة: قالب إيقاع واحد [4,4,4,4] في كل المازورات'])


def seed_warn_narrow_range() -> str:
    bars = []
    for i in range(20):
        p = [['C', 'D', 'D', 'C'], ['C', 'C', 'D', 'C'], ['D', 'C', 'C', 'D']][i % 3]
        bars.append((_bar_quarters(p), None))
    return synth_abc('corrupt: narrow range', bars,
                     comments=['بذرة رتابة: نوتات C4/D4 فقط — مدى ضيق جدًا'])


def seed_warn_all_downbeat() -> str:
    pitches = ['C', 'E', 'G', 'c', 'd', 'f', 'g', 'e', 'D', 'F', 'A', 'c']
    bars = []
    for i in range(28):
        p = [pitches[(i * 2 + j) % len(pitches)] for j in range(4)]
        bars.append((_bar_quarters(p), None))
    return synth_abc('corrupt: all lines on downbeat', bars,
                     comments=['بذرة رتابة: كل سطر يبدأ على أول مازورة'])


def seed_warn_no_barline_ties() -> str:
    # 24 مازورة بلا أي ربط يعبر خط المازورة
    bars = []
    pats = [
        ['C4', 'D4', 'E4', 'F4'],
        ['G4', 'A4', 'c4', 'd4'],
        ['e4', 'd4', 'c4', 'G4'],
        ['A4', 'A4', 'F4', 'E4'],
        ['D4', 'E4', 'F4', 'G4'],
        ['A4', 'G4', 'F4', 'E4'],
    ]
    for i in range(24):
        bars.append((list(pats[i % len(pats)]), None))
    return synth_abc('corrupt: no barline ties', bars,
                     comments=['بذرة رتابة: 24 مازورة بلا أي ربطة عبر خط المازورة'])


def seed_warn_same_cadence() -> str:
    heads = ['C', 'E', 'G', 'A', 'D', 'F', 'B', 'd', 'e', 'g']
    bars = []
    for i in range(24):
        h = heads[i % len(heads)]
        bars.append((_bar_quarters([h, 'D', 'E', 'C']), None))  # last = C4 دائمًا
    return synth_abc('corrupt: same cadence degree', bars,
                     comments=['بذرة رتابة: كل الأسطر تنتهي على C4'])


def seed_warn_same_opening() -> str:
    tails = ['C', 'D', 'E', 'F', 'G', 'A', 'B', 'c', 'd', 'e', 'f', 'g']
    bars = []
    for i in range(24):
        bars.append((_bar_quarters(['C', 'D', 'E', tails[i % len(tails)]]), None))
    return synth_abc('corrupt: same opening', bars,
                     comments=['بذرة رتابة: كل سطر يفتتح بنفس C4 D4 E4 (ربع ×3)'])


def seed_warn_repeated_motif() -> str:
    bars = []
    # موتيف حرفي 4 نوتات: C2 D2 E2 F2 يتكرر مرتين في كل مازورة (8 نوتات × 24 مازورة)
    motif = ['C2', 'D2', 'E2', 'F2', 'C2', 'D2', 'E2', 'F2']
    for i in range(24):
        # نبدّل الطبقة في بعض المازورات؟ لا: التكرار الحرفي هو المقصود
        bars.append((list(motif), None))
    return synth_abc('corrupt: repeated literal motif', bars,
                     comments=['بذرة رتابة: موتيف C-D-E-F (8th) حرفيًا 48 مرة'])


def seed_warn_line_register_flat() -> str:
    bars = []
    for i in range(24):
        # كل سطر يقفز أوكتافًا ويعود: متوسط الطبقة ثابت تقريبًا رغم المدى الأوسع
        p = [['C', 'c', 'C', 'c'], ['c', 'C', 'c', 'C']][i % 2]
        bars.append((_bar_quarters(p), None))
    return synth_abc('corrupt: flat line register', bars,
                     comments=['بذرة رتابة: متوسطات الأسطر كلها ~C4 رغم القفزات الأوكتاف'])


def seed_warn_rest_high() -> str:
    bars = []
    for i in range(20):
        bars.append((['C4', 'z12'], None))
    return synth_abc('corrupt: rest high', bars,
                     comments=['بذرة رتابة: سكتات طويلة — 12/16 من كل مازورة'])


def seed_warn_no_breath() -> str:
    bars = []
    for i in range(20):
        # سطر من مازورة واحدة، وآخر نغمة تنتهي بالضبط عند حد المازورة،
        # والسطر التالي يبدأ فورًا على أول المازورة التالية: لا فجوة موجبة بين الأسطر.
        if i % 2 == 0:
            bars.append((_bar_quarters(['C', 'D', 'E', 'F']), None))
        else:
            bars.append((_bar_quarters(['G', 'A', 'B', 'c']), None))
    return synth_abc('corrupt: no breath between lines', bars,
                     comments=['بذرة رتابة: 20 سطرًا متلاصقًا بلا أي فجوة نَفَس موجبة'])


def seed_warn_rest_every_line() -> str:
    """كل سطر يبدأ بسكتة z2 في نفس الموضع (بعد سكتة) — الخيار الآمن المكرر."""
    bars = []
    for i in range(20):
        # z2 + 7 نوتات × 2 = 16 وحدة 1/16 (مازورة 4/4)
        bars.append((['z2', 'C2', 'D2', 'E2', 'F2', 'G2', 'A2', 'B2'], None))
    return synth_abc('corrupt: rest at every line start', bars,
                     comments=['بذرة رتابة: كل الأسطر تبدأ بسكتة z2 في نفس الموضع داخل المازورة'])


def seed_warn_melisma_every_line() -> str:
    """كل سطر ينتهي بمليسما (آخر رمز _) — إلحاق كل الزوائد بآخر الشطر."""
    bars = []
    for i in range(20):
        bars.append((_bar_quarters(['C', 'D', 'E', 'F']), ['لا', 'يا', 'ما', '_']))
    return synth_abc('corrupt: melisma at every line end', bars,
                     comments=['بذرة رتابة: كل الأسطر العشرين تنتهي بمليسما (آخر رمز _)'])

WARNING_SEEDS = [
    ('repetitive_rhythm', seed_warn_repetitive_rhythm,
     ['rhythm_top3_dominant', 'rhythm_top1_dominant', 'rhythm_template_run']),
    ('narrow_range', seed_warn_narrow_range,
     ['range_narrow', 'leap_none', 'line_register_flat']),
    ('all_downbeat', seed_warn_all_downbeat,
     ['line_starts_downbeat_share', 'line_starts_downbeat_run']),
    ('no_barline_ties', seed_warn_no_barline_ties,
     ['no_barline_ties']),
    ('same_cadence', seed_warn_same_cadence,
     ['cadence_same_degree']),
    ('same_opening', seed_warn_same_opening,
     ['adjacent_same_opening']),
    ('repeated_motif', seed_warn_repeated_motif,
     ['motif_repeat_unchanged']),
    ('line_register_flat', seed_warn_line_register_flat,
     ['line_register_flat', 'leap_gt4_high']),
    ('rest_high', seed_warn_rest_high,
     ['rest_share_high']),
    ('no_breath', seed_warn_no_breath,
     ['no_interline_breath']),
    ('rest_every_line', seed_warn_rest_every_line,
     ['line_start_pattern_dominant']),
    ('melisma_every_line', seed_warn_melisma_every_line,
     ['melisma_end_dominant']),
]

STRUCTURAL_DEFECTS = [
    ('bar_short', defect_bar_short, 'abc_structure'),
    ('extra_syllable', defect_extra_syllable, 'abc_structure'),
    ('w_missing_token', defect_missing_w_token, 'abc_structure'),
    ('missing_w_lines', defect_missing_w_lines, 'abc_structure'),
    ('out_of_range', defect_out_of_range, 'out_of_vocal_range'),
    ('truncated', defect_truncated, 'abc_structure'),
]


# ---------------------------------------------------------------------------
# 3) التوليد والتصدير
# ---------------------------------------------------------------------------
def _load_test_refs(thresholds_path: Path) -> list[str]:
    doc = json.loads(thresholds_path.read_text(encoding='utf-8'))
    return list(doc['split']['test_refs'])


def _load_copy_phrases(bank_dir: Path) -> dict[str, list[dict]]:
    by_ref: dict[str, list[dict]] = {}
    p = bank_dir / 'phrases.jsonl'
    if not p.exists():
        return by_ref
    with open(p, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if int(r.get('n_notes') or 0) >= 12:
                by_ref.setdefault(r['ref'], []).append(r)
    return by_ref


def make_corruptions(out_dir: str | Path, refs_dir: str | Path = ROOT / 'refs',
                     thresholds_path: str | Path = ROOT / 'thresholds.json',
                     bank_dir: str | Path = ROOT / 'bank') -> dict:
    """يكتب النسخ المعيبة إلى out_dir ويرجع manifest (dict) يصف كل بذرة."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    refs_dir = Path(refs_dir)
    thresholds_path = Path(thresholds_path)
    bank_dir = Path(bank_dir)
    test_refs = _load_test_refs(thresholds_path)
    copy_by_ref = _load_copy_phrases(bank_dir)

    seeds: list[dict] = []
    counts = {'structural': 0, 'warning': 0, 'copy': 0, 'map_errors': 0}

    # ---- عيوب بنيوية من كل مرجع محجوز ----
    for rid in test_refs:
        ap = refs_dir / f'{rid}.abc'
        if not ap.exists():
            counts['map_errors'] += 1
            continue
        base = ap.read_text(encoding='utf-8')
        for defect, fn, expected_code in STRUCTURAL_DEFECTS:
            try:
                mutated = fn(base)
            except Exception as exc:  # noqa: BLE001
                counts['map_errors'] += 1
                seeds.append({
                    'name': f'{rid}__{defect}', 'kind': 'structural', 'defect': defect,
                    'base_ref': rid, 'file': None, 'expected_structural': True,
                    'expected_error_code': expected_code, 'generation_error': str(exc),
                })
                continue
            name = f'{rid}__{defect}'
            fname = f'{name}.abc'
            (out / fname).write_text(mutated, encoding='utf-8')
            counts['structural'] += 1
            seeds.append({
                'name': name, 'kind': 'structural', 'defect': defect, 'base_ref': rid,
                'file': fname, 'expected_structural': True, 'expected_error_code': expected_code,
            })

    # ---- جملة منسوخة من البنك (≥12 نوتة متتالية حرفيًا) ----
    for rid in test_refs:
        phrases = copy_by_ref.get(rid) or []
        if not phrases:
            counts['map_errors'] += 1
            continue
        # اختر أول مقتطف من المرجع المحجوز (كلها ≥12 نوتة)
        ph = sorted(phrases, key=lambda p: (-int(p.get('n_notes') or 0), p['id']))[0]
        name = f'{rid}__copied_phrase'
        fname = f'{name}.abc'
        (out / fname).write_text(ph['abc'], encoding='utf-8')
        counts['copy'] += 1
        counts['structural'] += 1
        seeds.append({
            'name': name, 'kind': 'structural', 'defect': 'copied_phrase', 'base_ref': rid,
            'file': fname, 'expected_structural': True, 'expected_error_code': 'long_literal_copy',
            'phrase_id': ph['id'], 'phrase_n_notes': int(ph['n_notes']),
            'copy_source_ref': ph['ref'],
        })

    # ---- بذور الرتابة المركّبة ----
    for defect, fn, expected_codes in WARNING_SEEDS:
        text = fn()
        name = f'seed__warn_{defect}'
        fname = f'{name}.abc'
        (out / fname).write_text(text, encoding='utf-8')
        counts['warning'] += 1
        seeds.append({
            'name': name, 'kind': 'warning', 'defect': defect, 'base_ref': None,
            'file': fname, 'expected_structural': False,
            'expected_warning_codes': expected_codes,
        })

    manifest = {
        'version': VERSION,
        'generator': 'scripts/corrupt.py',
        'source_refs': str(refs_dir),
        'thresholds': str(thresholds_path),
        'bank': str(bank_dir),
        'auth_k': 12,
        'out_dir': str(out),
        'counts': counts,
        'seeds': seeds,
    }
    (out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='توليد نسخ معيبة وبذور رتابة لاختبار check.py')
    ap.add_argument('--out', default=str(ROOT / 'corruptions'), help='مجلد الإخراج')
    ap.add_argument('--refs', default=str(ROOT / 'refs'))
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'))
    ap.add_argument('--bank', default=str(ROOT / 'bank'))
    args = ap.parse_args(argv)
    man = make_corruptions(args.out, args.refs, args.thresholds, args.bank)
    c = man['counts']
    print(f"[corrupt] كُتبت في {args.out}: بنيوية {c['structural']} (منها منسوخة {c['copy']})، "
          f"بذور رتابة {c['warning']}، فشل تحويل {c['map_errors']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
