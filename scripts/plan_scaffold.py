#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""plan_scaffold.py — بناء هيكل خطة JSON من نص القصيدة (بلا اختيار موسيقي).

يقرأ ملف القصيدة/البرومبت: يتجاهل سطر وصف الأسلوب و`Lyrics:`/`---` والفراغات،
يأخذ وسوم الأقسام المربعة الإنجليزية ويحوّلها لقسم/دور، ويحفظ كل سطر عربي كما هو
بالترتيب والتكرار. يكتب هيكل plan.json بحقول فارغة للبطاقات/الطبقة/المليسما
لتعبئة الاختيارات لاحقًا؛ لا يختار بطاقة ولا نغمة ولا موضع `_`.

الاستعمال:
  python3 scripts/plan_scaffold.py --source poem.txt --meter 4/4 --key D --bpm 80 --out plan.json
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
import duration_prior  # noqa: E402

VERSION = 1

SECTION_ROLES = {
    'intro': 'opening', 'opening': 'opening',
    'verse': 'verse',
    'chorus': 'hook', 'hook': 'hook',
    'pre-chorus': 'build', 'pre_chorus': 'build', 'build': 'build',
    'bridge': 'bridge',
    'outro': 'closing', 'closing': 'closing',
    'peak': 'peak',
    'calm': 'calm',
    'interlude': 'interlude',
}


class ScaffoldError(ValueError):
    """مدخل بناء الهيكل غير صالح."""


def _int_value(v, label: str, *, minimum: int | None = None, maximum: int | None = None) -> int:
    if isinstance(v, bool):
        raise ScaffoldError(f'{label} يجب أن يكون عددًا صحيحًا.')
    try:
        n = int(str(v).strip())
    except (TypeError, ValueError) as exc:
        raise ScaffoldError(f'{label} يجب أن يكون عددًا صحيحًا.') from exc
    if minimum is not None and n < minimum:
        raise ScaffoldError(f'{label} يجب أن يكون >= {minimum}.')
    if maximum is not None and n > maximum:
        raise ScaffoldError(f'{label} يجب أن يكون <= {maximum}.')
    return n


def _has_arabic(text: str) -> bool:
    return bool(re.search(r'[\u0600-\u06FF]', text))


def _section_from_tag(tag_line: str) -> tuple[str, str]:
    inside = tag_line.strip()[1:]
    if ']' in inside:
        inside = inside.split(']', 1)[0]
    head = inside.split('|', 1)[0].strip().lower()
    head = re.sub(r'\s+\d+$', '', head).strip()
    head = head.replace(' ', '-')
    section = head or 'verse'
    role = SECTION_ROLES.get(section, 'verse')
    return section, role


def scaffold_from_text(text: str, *, meter: str = '4/4', key: str = 'C',
                       bpm: int = 90, title: str = '',
                       min_midi: int = 40, max_midi: int = 96,
                       refs_dir: str | None = None,
                       climax_line: int | None = None,
                       calm_line: int | None = None) -> dict:
    meter = str(meter or '4/4').replace(' ', '')
    try:
        if abclib.meter_ticks(meter) <= 0:
            raise ValueError
    except Exception as exc:  # noqa: BLE001
        raise ScaffoldError(f'وزن غير صالح: {meter!r}') from exc
    key = str(key or '').strip()
    if not key:
        raise ScaffoldError('key مطلوب.')
    bpm = _int_value(bpm, 'bpm', minimum=1)
    min_midi = _int_value(min_midi, 'min_midi')
    max_midi = _int_value(max_midi, 'max_midi')
    if min_midi > max_midi:
        raise ScaffoldError('min_midi يجب أن يكون <= max_midi.')

    current_section = 'verse'
    current_role = 'verse'
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith('[') and ']' in line:
            current_section, current_role = _section_from_tag(line)
            continue
        if not _has_arabic(line):
            # style prompt, Lyrics:, ---, or other non-lyric text
            continue
        syllables = abclib.syllabify_tokens(line)
        if not syllables:
            raise ScaffoldError(f'سطر عربي بلا مقاطع: {line!r}')
        lines.append({
            'line': len(lines) + 1,
            'section': current_section,
            'role': current_role,
            'lyrics': line,
            'rhythm': {'card': None},
            'contour': {'card': None, 'start_midi': None},
            'melisma': {'positions': []},
        })
    if not lines:
        raise ScaffoldError(
            'لا توجد أسطر عربية في المدخل. توقّف واسأل المالك عن كلمات القصيدة؛ '
            'لا تخترع كلمات بديلة أو حشوًا مثل آ / لا، ولا تنسخ كلمات من المراجع تلقائيًا.')
    n_lines = len(lines)
    climax_line = _int_value(climax_line, 'climax_line', minimum=1) if climax_line is not None else None
    calm_line = _int_value(calm_line, 'calm_line', minimum=1) if calm_line is not None else None
    if climax_line is not None and climax_line > n_lines:
        raise ScaffoldError(f'climax_line خارج الأسطر 1..{n_lines}.')
    if calm_line is not None and calm_line > n_lines:
        raise ScaffoldError(f'calm_line خارج الأسطر 1..{n_lines}.')
    order = []
    for anchor in (climax_line, calm_line):
        if anchor is not None and anchor not in order:
            order.append(anchor)
    order.extend(i for i in range(1, n_lines + 1) if i not in order)
    plan = {
        'title': ' '.join(str(title or '').split()),
        'meter': meter,
        'key': key,
        'scale_map': 'diatonic',
        'bpm': bpm,
        'min_midi': min_midi,
        'max_midi': max_midi,
        'design_order': order,
        'provenance': [],
        # كتلة تصميم قصيرة يملؤها الوكيل (لا تختار الأداة موسيقى ولا مزاجًا)
        'plan': {
            'mood': '',
            'climax_line': climax_line,
            'calm_line': calm_line,
            'motif_card': None,
            'motif_return_lines': [],
            'join_breaths': [],
        },
        'post_join_review': [],
        'lines': lines,
    }
    if not plan['title']:
        plan.pop('title')
    try:
        plan['duration_prior'] = duration_prior.estimate_text(text, refs_dir=refs_dir)
    except (OSError, ValueError):
        pass
    return plan


SCHEMA = {
    'tool': 'scripts/plan_scaffold.py', 'version': VERSION,
    'description': 'Build an empty plan skeleton from poem text; chooses no music.',
    'cli_flags': ['--source', '--meter', '--key', '--bpm', '--title', '--min-midi',
                  '--max-midi', '--climax-line', '--calm-line', '--out', '--compact', '--schema'],
    'input': {'kind': 'poem text file', 'fields': ['title', 'meter', 'key', 'scale_map', 'bpm',
              'min_midi', 'max_midi', 'plan', 'post_join_review', 'lines', 'duration_prior']},
    'output_top_keys': ['title', 'meter', 'key', 'scale_map', 'bpm', 'min_midi', 'max_midi',
                        'design_order', 'plan', 'post_join_review', 'lines', 'duration_prior'],
    'exit_codes': {'0': 'ok', '1': 'invalid input', '2': 'unavailable'},
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='بناء هيكل plan.json من نص القصيدة (بلا اختيار بطاقة/نغمة/مليسما).')
    ap.add_argument('--source', default=None, help='ملف القصيدة/البرومبت')
    ap.add_argument('--meter', default='4/4', help='الوزن (افتراضي 4/4)')
    ap.add_argument('--key', default='C', help='المفتاح (افتراضي C)')
    ap.add_argument('--bpm', default='90', help='السرعة (افتراضي 90)')
    ap.add_argument('--title', default='', help='عنوان السكور (اختياري)')
    ap.add_argument('--min-midi', default='40', help='أدنى MIDI (افتراضي 40)')
    ap.add_argument('--max-midi', default='96', help='أعلى MIDI (افتراضي 96)')
    ap.add_argument('--climax-line', default=None, help='رقم سطر الذروة (يبدأ به ترتيب التصميم)')
    ap.add_argument('--calm-line', default=None, help='رقم أهدأ سطر (يأتي ثانيًا في ترتيب التصميم)')
    ap.add_argument('--out', default=None, help='اكتب plan.json هنا (ذرّيًا)')
    ap.add_argument('--compact', action='store_true', help='JSON مضغوط')
    ap.add_argument('--schema', action='store_true', help='اطبع مخططًا مختصرًا للمدخلات والخيارات')
    args = ap.parse_args(argv)
    if args.schema:
        print(json.dumps(SCHEMA, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
        return 0
    if not args.source:
        ap.error('the following arguments are required: --source')

    def _dump(doc: dict) -> str:
        return json.dumps(doc, ensure_ascii=False,
                          separators=(',', ':') if args.compact else None,
                          indent=None if args.compact else 1)

    try:
        try:
            text = Path(args.source).read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            raise OSError(f'تعذّر قراءة ملف القصيدة: {exc}') from exc
        plan = scaffold_from_text(
            text, meter=args.meter, key=args.key, bpm=args.bpm,
            title=args.title, min_midi=args.min_midi, max_midi=args.max_midi,
            climax_line=args.climax_line, calm_line=args.calm_line)
        out_text = _dump(plan)
        if args.out:
            abclib.atomic_write_text(args.out, out_text + '\n')
        print(out_text)
        return 0
    except ScaffoldError as exc:
        err = {'version': VERSION, 'tool': 'scripts/plan_scaffold.py', 'status': 'error',
               'error': {'code': 'invalid_input', 'message': str(exc)}}
        print(_dump(err))
        return 1
    except OSError as exc:
        err = {'version': VERSION, 'tool': 'scripts/plan_scaffold.py', 'status': 'error',
               'error': {'code': 'unavailable', 'message': str(exc)}}
        print(_dump(err))
        return 2


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main, create_from_arg='--out'))
