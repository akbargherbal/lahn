#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""plan_assemble.py — كتابة خطة JSON من اختيارات الوكيل الصريحة (أداة ميكانيكية).

تأخذ خطة هيكل (من plan_scaffold) وملف اختيارات يدويًا (choices JSON)، وتدمج
الاختيارات في أسطرها وتتحقق من البطاقات/الحقول، ثم تكتب خطة مرقّمة ذرّيًا.
لا تختار بطاقة ولا نغمة ولا مليسما ولا تملأ أي قيمة موسيقية ناقصة؛ إن نقص
حقل موسيقي أو بقي سطر بلا مصدر رفضت الخطة.

صيغة الاختيارات:
{
  "key": "D", "scale_map": "diatonic", "bpm": 90,           # اختياري: تجاوزات رأس
  "provenance": ["..."], "motif_returns": [...],            # اختياري
  "lines": [
    {"line": 1,
     "phrase": {"card": "ref_001:e01", "segment": 0, "start_midi": 62},
     "melisma": {"positions": [9, 10]}, "entry_rest_16": 0},
    {"line": 2, "rhythm": {"card": "rt:..."}, "contour": {"card": "ct:...", "start_midi": 62}}
  ]
}
أو "lines" ككائن مفاتيحه أرقام الأسطر.

الاستعمال:
  python3 scripts/plan_assemble.py --plan plan.json --choices choices.json --out plan_002.json
  python3 scripts/plan_assemble.py --plan plan.json --choices choices.json --lines 30,44 --out plan.anchors.json
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402
import plan_compile as PC  # noqa: E402

VERSION = 1

MUSICAL_FIELDS = ('phrase', 'rhythm', 'contour', 'cadence', 'free',
                  'melisma', 'entry_rest_16', 'start_rest_16')
HEADER_FIELDS = ('key', 'scale_map', 'bpm', 'meter', 'title', 'provenance',
                 'motif_returns', 'plan', 'post_join_review', 'design_order',
                 'min_midi', 'max_midi', 'duration_prior', 'join_lines', 'instrument')


class AssembleError(ValueError):
    """اختيارات غير صالحة أو ناقصة."""


def _read_json(raw: str, label: str) -> dict:
    if not raw:
        raise AssembleError(f'مرّر {label}.')
    if raw == '-':
        text = sys.stdin.read()
    elif raw.lstrip().startswith('{'):
        text = raw
    else:
        try:
            text = Path(raw).read_text(encoding='utf-8')
        except OSError as exc:
            raise OSError(f'تعذّر قراءة {label}: {exc}') from exc
    try:
        doc = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        raise AssembleError(f'تعذّر قراءة {label}: {exc}') from exc
    if not isinstance(doc, dict):
        raise AssembleError(f'{label} يجب أن يكون كائن JSON.')
    return doc


def _parse_lines_filter(spec: str | None) -> set[int] | None:
    if not spec:
        return None
    out: set[int] = set()
    for part in str(spec).split(','):
        tok = part.strip()
        if not tok:
            continue
        if '-' in tok:
            a, b = tok.split('-', 1)
            try:
                lo, hi = int(a), int(b)
            except ValueError as exc:
                raise AssembleError(f'--lines غير صالح: {spec}') from exc
            if lo < 1 or hi < lo:
                raise AssembleError(f'--lines غير صالح: {spec}')
            out.update(range(lo, hi + 1))
        else:
            try:
                n = int(tok)
            except ValueError as exc:
                raise AssembleError(f'--lines غير صالح: {spec}') from exc
            if n < 1:
                raise AssembleError(f'--lines غير صالح: {spec}')
            out.add(n)
    return out or None


def _choices_lines(doc: dict) -> list[dict]:
    raw = doc.get('lines')
    if isinstance(raw, list):
        return [x for x in raw if isinstance(x, dict)]
    if isinstance(raw, dict):
        out = []
        for k, v in raw.items():
            if not isinstance(v, dict):
                raise AssembleError(f'choices.lines[{k}] يجب أن يكون كائنًا.')
            item = dict(v)
            try:
                item.setdefault('line', int(k))
            except (TypeError, ValueError) as exc:
                raise AssembleError(f'choices.lines مفتاح غير رقمي: {k!r}') from exc
            out.append(item)
        return out
    raise AssembleError('choices.lines يجب أن تكون قائمة أو كائنًا بأرقام الأسطر.')


def _choice_has_source(line: dict) -> bool:
    for k in ('phrase', 'free'):
        if line.get(k) is not None:
            return True
    return line.get('rhythm') is not None or line.get('contour') is not None


def _rhythm_filled(obj) -> bool:
    if not isinstance(obj, dict):
        return False
    if obj.get('card'):
        return True
    return obj.get('durs_16') is not None or obj.get('template') is not None


def _contour_filled(obj) -> bool:
    if not isinstance(obj, dict):
        return False
    if obj.get('card'):
        return True
    return obj.get('steps') is not None or (obj.get('steps') == [] and obj.get('start_midi') is not None)


def _line_has_source(line: dict) -> bool:
    if line.get('phrase') is not None or line.get('free') is not None:
        return True
    return _rhythm_filled(line.get('rhythm')) and _contour_filled(line.get('contour'))


def assemble_plan(base_plan: dict, choices: dict, bank_dir: Path | str, *,
                  lines_filter: set[int] | None = None) -> tuple[dict, dict]:
    if not isinstance(base_plan, dict) or not isinstance(base_plan.get('lines'), list):
        raise AssembleError('الخطة الأساسية يجب أن تكون كائنًا فيه lines.')
    plan = copy.deepcopy(base_plan)
    for k in HEADER_FIELDS:
        if k in choices:
            if k == 'plan' and isinstance(choices[k], dict) and isinstance(plan.get('plan'), dict):
                merged = dict(plan['plan'])
                merged.update(choices[k])
                plan['plan'] = merged
            else:
                plan[k] = copy.deepcopy(choices[k])
    if 'join_lines' in plan and plan.get('join_lines') is not None and not isinstance(plan.get('join_lines'), bool):
        raise AssembleError('join_lines في رأس الخطة يجب أن يكون true أو false.')
    by_line = {}
    for i, ln in enumerate(plan['lines']):
        if not isinstance(ln, dict):
            raise AssembleError(f'سطر الخطة {i + 1} ليس كائنًا.')
        by_line[int(ln.get('line', i + 1))] = i
    choices_list = _choices_lines(choices)
    if not choices_list:
        raise AssembleError('choices.lines فارغة؛ لا اختيارات لكتابتها.')
    seen = set()
    updated_lines = []
    for ch in choices_list:
        try:
            line_no = int(ch.get('line'))
        except (TypeError, ValueError) as exc:
            raise AssembleError('كل عنصر في choices.lines يحتاج line رقمًا.') from exc
        if line_no in seen:
            raise AssembleError(f'السطر {line_no} مكرر في choices.')
        seen.add(line_no)
        if lines_filter is not None and line_no not in lines_filter:
            raise AssembleError(f'خط الاختيار {line_no} غير موجود في --lines.')
        if line_no not in by_line:
            raise AssembleError(f'السطر {line_no} غير موجود في الخطة الأساسية.')
        if 'lyrics' in ch or 'text' in ch:
            base_lyrics = plan['lines'][by_line[line_no]].get('lyrics')
            new_lyrics = ch.get('lyrics', ch.get('text'))
            if new_lyrics is not None and new_lyrics != base_lyrics:
                raise AssembleError(f'line {line_no}: لا تغيّر كلمات القصيدة (الأبيات ثابتة).')
        if not any(ch.get(k) is not None for k in MUSICAL_FIELDS):
            raise AssembleError(f'line {line_no}: لا اختيار موسيقي؛ الأداة لا تملأ قيمًا ناقصة.')
        if not _choice_has_source(ch):
            raise AssembleError(f'line {line_no}: الاختيار بلا مصدر لحني (phrase/rhythm+contour/free).')
        target = plan['lines'][by_line[line_no]]
        # clear any source fields not supplied by this choice (e.g. scaffold placeholders)
        for k in ('phrase', 'rhythm', 'contour', 'cadence', 'free'):
            if k not in ch:
                target.pop(k, None)
        for k in MUSICAL_FIELDS:
            if k in ch:
                target[k] = copy.deepcopy(ch[k])
        # العروض/الأسلوب من الخطة الأساسية تبقى كما هي.
        updated_lines.append(line_no)
    if lines_filter is not None:
        missing = sorted(lines_filter - seen)
        if missing:
            raise AssembleError(f'--lines يطلب أسطرًا بلا اختيار: {missing}')

    # validate chosen lines individually with compiler helpers
    bank_dir = Path(bank_dir)
    refs_dir = bank_dir.parent / 'refs'
    needed: set[str] = set()
    for ln in plan['lines']:
        if not isinstance(ln, dict):
            continue
        for field in ('rhythm', 'contour', 'cadence', 'phrase'):
            obj = ln.get(field)
            if isinstance(obj, dict) and obj.get('card'):
                needed.add(str(obj['card']).strip())
    needed_instrument: set[str] = set()
    raw_instrument = plan.get('instrument')
    if isinstance(raw_instrument, list):
        for blk in raw_instrument:
            if isinstance(blk, dict) and isinstance(blk.get('card'), str) and blk['card'].strip():
                needed_instrument.add(blk['card'].strip())
    try:
        cards = PC._load_cards(needed, bank_dir)
        instrument_cards = (PC._load_instrument_cards(needed_instrument, bank_dir)
                            if needed_instrument else {})
    except PC.PlanError as exc:
        raise AssembleError(str(exc)) from exc
    except OSError as exc:
        raise OSError(f'تعذّر قراءة البنك: {exc}') from exc
    key = plan.get('key')
    scale_default = plan.get('scale_map') or 'chromatic'
    min_midi = plan.get('min_midi', 40)
    max_midi = plan.get('max_midi', 96)
    instrument_present = isinstance(raw_instrument, list) and bool(raw_instrument)
    if raw_instrument is not None and not isinstance(raw_instrument, list):
        raise AssembleError('instrument في الخطة يجب أن تكون قائمة كتل.')
    if instrument_present:
        line_order = []
        for idx, ln in enumerate(plan['lines']):
            if isinstance(ln, dict):
                line_order.append(int(ln.get('line', idx + 1)))
        try:
            PC._parse_instrument_blocks(
                plan, instrument_cards, line_order=line_order,
                header_key=key, meter=str(plan.get('meter') or '4/4').replace(' ', ''),
                min_midi=int(min_midi), max_midi=int(max_midi),
                header_scale_map=str(scale_default), refs_dir=refs_dir)
        except PC.PlanError as exc:
            raise AssembleError(str(exc)) from exc
    # validate updated lines only (partial assemble may leave placeholders)
    for idx, ln in enumerate(plan['lines']):
        lno = int(ln.get('line', idx + 1))
        if lno not in updated_lines:
            continue
        for field in ('rhythm', 'contour'):
            obj = ln.get(field)
            if isinstance(obj, dict) and obj.get('fit') is not None:
                fit = str(obj.get('fit'))
                if fit not in ('strict', 'cycle'):
                    raise AssembleError(
                        f"line {lno}: fit={fit!r} غير مدعوم في {field}. القيم المقبولة في الخطة: "
                        f"strict (افتراضي، طول مطابق) أو cycle (تكرار/قصّ ميكانيكي)؛ "
                        f"trim/tile معاينات ورقة فقط. اكتب {field}.steps/template صريحة بالطول "
                        f"المطلوب أو استعمل fit=\"cycle\".")
        try:
            PC._parse_line(ln, idx, cards, min_midi=int(min_midi), max_midi=int(max_midi),
                           header_key=key, refs_dir=refs_dir,
                           header_scale_map=str(scale_default))
        except PC.PlanError as exc:
            raise AssembleError(str(exc)) from exc
    complete = all(_line_has_source(ln) for ln in plan['lines'] if isinstance(ln, dict))
    if lines_filter is None:
        if not complete:
            missing_lines = [ln.get('line') for ln in plan['lines']
                             if isinstance(ln, dict) and not _line_has_source(ln)]
            raise AssembleError(f'خطوط بلا اختيار موسيقي: {missing_lines}؛ أكملها أو استعمل --lines.')
        try:
            PC.compile_plan(plan, bank_dir)
        except PC.PlanError as exc:
            raise AssembleError(str(exc)) from exc
    meta = {
        'status': 'ok', 'tool': 'scripts/plan_assemble.py',
        'n_lines': len(plan['lines']),
        'lines_updated': sorted(updated_lines),
        'complete': complete,
    }
    return plan, meta


SCHEMA = {
    'tool': 'scripts/plan_assemble.py', 'version': VERSION,
    'description': 'Merge explicit agent choices into a numbered plan; validates cards/fields, chooses nothing.',
    'cli_flags': ['--plan', '--choices', '--out', '--bank', '--lines', '--compact', '--schema'],
    'choices_keys': ['lines', 'provenance', 'motif_returns', 'plan', 'post_join_review',
                     'key', 'scale_map', 'bpm', 'meter', 'design_order', 'join_lines',
                     'instrument'],
    'instrument_keys': ['role', 'before_line', 'after_line', 'card', 'start_midi',
                        'scale_map', 'notes', 'steps'],
    'line_keys': ['line', 'phrase', 'rhythm', 'contour', 'cadence', 'free',
                  'melisma', 'entry_rest_16', 'start_rest_16'],
    'fit_values': ['strict', 'cycle'],
    'preview_only_fit_modes': ['trim', 'tile'],
    'exit_codes': {'0': 'ok', '1': 'invalid choices/plan', '2': 'unreadable input/bank'},
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='كتابة خطة JSON من اختيارات الوكيل الصريحة (بلا اختيار آلي)')
    ap.add_argument('--plan', default=None, help='خطة الهيكل/الأساس (JSON أو ملف)')
    ap.add_argument('--choices', default=None, help='ملف اختيارات الوكيل (JSON أو ملف)')
    ap.add_argument('--out', default=None, help='ملف الخطة الناتج (كتابة ذرّية)')
    ap.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك')
    ap.add_argument('--lines', default=None, help='أسطر محددة فقط مثل 30,44 (لعمل الذروة/الهدوء أولًا)')
    ap.add_argument('--compact', action='store_true', help='JSON مضغوط')
    ap.add_argument('--schema', action='store_true', help='اطبع مخططًا مختصرًا')
    args = ap.parse_args(argv)
    if args.schema:
        print(json.dumps(SCHEMA, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
        return 0
    if not args.plan or not args.choices or not args.out:
        ap.error('the following arguments are required: --plan --choices --out')
    try:
        base = _read_json(args.plan, 'plan')
        choices = _read_json(args.choices, 'choices')
        lfilter = _parse_lines_filter(args.lines)
        plan, meta = assemble_plan(base, choices, args.bank, lines_filter=lfilter)
        text = json.dumps(plan, ensure_ascii=False,
                          separators=(',', ':') if args.compact else None,
                          indent=None if args.compact else 1)
        abclib.atomic_write_text(args.out, text + '\n')
        meta['out'] = str(args.out)
        print(json.dumps(meta, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
        return 0
    except AssembleError as exc:
        err = {'version': VERSION, 'tool': 'scripts/plan_assemble.py', 'status': 'error',
               'error': {'code': 'invalid_input', 'message': str(exc)}}
        print(json.dumps(err, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None))
        return 1
    except OSError as exc:
        err = {'version': VERSION, 'tool': 'scripts/plan_assemble.py', 'status': 'error',
               'error': {'code': 'unavailable', 'message': str(exc)}}
        print(json.dumps(err, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None))
        return 2


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
