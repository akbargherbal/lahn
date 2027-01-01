#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""plan_worksheet.py — ورقة خيارات توافق للقراءة فقط بين المكتبي ومترجم الخطة.

تعطي لكل سطر مقاطعَه وعدد نواته المطلوب (مع المليسما)، ثم:
  - مرشحي قوالب إيقاع من المكتبي مع طول القالب/المطلوب وأثر الملاءمة (exact/trim/tile) ومعاينة المدد،
  - مرشحي كنتور مع طول الخطوات/المطلوب وأثر الملاءمة، ونطاق بدء الطبقة القانوني داخل المدى،
  - يفضّل افتراضيًا البطاقات المطابقة لطول الشطر (إيقاعًا وكنتورًا)، فإن لم توجد عاد للمرشحين الأقرب
    وسجّل ذلك في exact_preference؛ لا يختار الأداة بطاقة.
    وأقرب بداية لنهاية السطر السابق إن أعطيت، ومدى نغمة النهاية،
  - مرشحي قفلة مع النغمة الأخيرة/المقطع الناتج من نغمة نهاية مرجعية أو target_last_midi.
لا تختار الأداة بطاقة ولا نغمة ولا موضع مليسما، ولا ترتّب حسب التحذيرات أو جمال مفترض،
ولا تكتب خطة؛ المعاينات للعرض فقط ويقرر الوكيل ما يطبّقه صراحةً.

الاستعمال:
  python3 scripts/plan_worksheet.py --input lines.json --out worksheet.json --compact
  python3 scripts/plan_worksheet.py --input lines.json --brief
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402
import plan_compile as PC  # noqa: E402
import retrieve as R  # noqa: E402

VERSION = 1


class WorksheetError(ValueError):
    """مدخل ورقة الخيارات غير صالح."""


class BriefError(WorksheetError):
    """بوابة موجز القوس/الموتيف: الملف مفقود أو غير صالح."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _brief_candidate_count(doc: dict) -> int:
    total = 0
    groups = doc.get('groups')
    if isinstance(groups, list):
        for g in groups:
            if isinstance(g, dict) and isinstance(g.get('candidates'), list):
                total += len(g['candidates'])
    return total


def _first_brief_id(doc: dict) -> str | None:
    for g in doc.get('groups') or []:
        if not isinstance(g, dict):
            continue
        for c in g.get('candidates') or []:
            if isinstance(c, dict) and c.get('id'):
                return str(c['id'])
    return None


def _load_brief(path, kind: str) -> dict:
    if not isinstance(path, str) or not path.strip():
        raise BriefError('briefs_missing', f'موجز {kind} مفقود: مرّر --{kind}-brief أو briefs.{kind} في المدخل.')
    p = Path(path)
    try:
        raw = p.read_text(encoding='utf-8')
    except OSError as exc:
        raise BriefError('briefs_missing', f'تعذّر قراءة موجز {kind} ({p}): {exc}') from exc
    try:
        doc = json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        raise BriefError('briefs_invalid', f'موجز {kind} ليس JSON صالحًا ({p}): {exc}') from exc
    if not isinstance(doc, dict):
        raise BriefError('briefs_invalid', f'موجز {kind} يجب أن يكون كائن JSON ({p}).')
    if doc.get('status') != 'ok':
        raise BriefError('briefs_invalid', f'موجز {kind} حالته ليست ok ({p}).')
    groups = doc.get('groups')
    if not isinstance(groups, list) or not groups:
        raise BriefError('briefs_invalid', f'موجز {kind} بلا groups ({p}).')
    want_types = {'blueprint'} if kind == 'blueprint' else {'motif'}
    matched = False
    for g in groups:
        if not isinstance(g, dict):
            continue
        ut = g.get('unit_type')
        cands = g.get('candidates')
        if isinstance(cands, list):
            for c in cands:
                if isinstance(c, dict) and (ut in want_types or c.get('type') in want_types or ut is None):
                    matched = True
                    break
        if matched:
            break
    if not matched:
        raise BriefError('briefs_invalid', f'موجز {kind} لا يحتوي مرشحًا من نوع {kind} ({p}).')
    n = _brief_candidate_count(doc)
    if n <= 0:
        raise BriefError('briefs_invalid', f'موجز {kind} لا يحتوي مرشحين ({p}).')
    return {'path': str(p), 'status': 'ok', 'n_candidates': n,
            'first_id': _first_brief_id(doc)}


def _resolve_briefs(doc: dict, bp_path, motif_path, allow_missing: bool) -> dict:
    """Briefs are optional since v0.6.0; store them when passed, never gate on them."""
    header = doc.get('briefs') if isinstance(doc.get('briefs'), dict) else {}
    bp = bp_path if bp_path is not None else header.get('blueprint')
    motif = motif_path if motif_path is not None else header.get('motif')
    info = {}
    missing = []
    invalid = []
    for kind, path in (('blueprint', bp), ('motif', motif)):
        if path is None or (isinstance(path, str) and not path.strip()):
            continue
        try:
            info[kind] = _load_brief(str(path), kind)
        except BriefError as exc:
            info[kind] = {'status': 'missing' if exc.code == 'briefs_missing' else 'invalid',
                          'error': str(exc), 'code': exc.code}
            if exc.code == 'briefs_missing':
                missing.append(kind)
            else:
                invalid.append(kind)
    return {'briefs': info, 'missing': missing, 'invalid': invalid}


def _int_value(v, label: str, *, minimum: int | None = None, maximum: int | None = None) -> int:
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise WorksheetError(f'{label} يجب أن يكون عددًا صحيحًا.')
    try:
        n = int(v)
    except (TypeError, ValueError) as exc:
        raise WorksheetError(f'{label} يجب أن يكون عددًا صحيحًا.') from exc
    if isinstance(v, float) and v != n:
        raise WorksheetError(f'{label} يجب أن يكون عددًا صحيحًا.')
    if minimum is not None and n < minimum:
        raise WorksheetError(f'{label} يجب أن يكون >= {minimum}.')
    if maximum is not None and n > maximum:
        raise WorksheetError(f'{label} يجب أن يكون <= {maximum}.')
    return n


def _seed_value(v, label: str = 'seed') -> int:
    if isinstance(v, bool) or not isinstance(v, (int, str)):
        raise WorksheetError(f'{label} يجب أن يكون عددًا صحيحًا.')
    try:
        n = int(v.strip()) if isinstance(v, str) else int(v)
    except (TypeError, ValueError) as exc:
        raise WorksheetError(f'{label} يجب أن يكون عددًا صحيحًا.') from exc
    return n


def _num_value(v, label: str) -> float:
    if isinstance(v, bool):
        raise WorksheetError(f'{label} يجب أن يكون رقمًا.')
    try:
        return float(v)
    except (TypeError, ValueError) as exc:
        raise WorksheetError(f'{label} يجب أن يكون رقمًا.') from exc


def _short_why(c) -> str:
    why = c.get('why') or []
    if isinstance(why, list):
        why = why[0] if why else ''
    text = ' '.join(str(why).split())
    return text[:180] + ('...' if len(text) > 180 else '')


def _fit_preview(source: list, target_len: int) -> tuple[str, list, int, int]:
    """Return (mode, preview_list, added, removed) matching plan_compile cycle semantics."""
    if not isinstance(source, list):
        source = []
    n = len(source)
    if target_len == 0:
        return ('exact' if n == 0 else 'trim'), [], 0, n
    if n == target_len:
        return 'exact', list(source), 0, 0
    if n > target_len:
        return 'trim', list(source[:target_len]), 0, n - target_len
    reps = (target_len + n - 1) // n if n else 0
    preview = (list(source) * reps)[:target_len] if n else []
    return 'tile', preview, target_len - n, 0


def _fit_obj(mode: str, added: int, removed: int) -> dict:
    return {'mode': mode, 'added': added, 'removed': removed}


def _contour_geometry(preview_steps: list[int], min_midi: int, max_midi: int,
                      prev_end_midi) -> dict:
    rel = [0]
    for st in preview_steps:
        rel.append(rel[-1] + st)
    rel_min, rel_max = min(rel), max(rel)
    lo = min_midi - rel_min
    hi = max_midi - rel_max
    fits = lo <= hi
    out = {
        'fits_range': fits,
        'steps_delta': rel[-1],
        'preview_pitches_relative': rel,
    }
    if not fits:
        out.update({
            'legal_start_range': None,
            'near_prev_starts': [],
            'nearest_to_prev': None,
            'end_pitch_range': None,
            'end_pitch_near_prev': None,
        })
        return out
    lo, hi = int(lo), int(hi)
    out['legal_start_range'] = [lo, hi]
    out['end_pitch_range'] = [lo + rel[-1], hi + rel[-1]]
    near = []
    nearest = None
    end_near = None
    if prev_end_midi is not None:
        p = int(round(prev_end_midi))
        near_lo, near_hi = max(lo, p - 2), min(hi, p + 2)
        if near_lo <= near_hi:
            near = list(range(near_lo, near_hi + 1))
        nearest = min(max(p, lo), hi)
        end_near = nearest + rel[-1]
    out['near_prev_starts'] = near
    out['nearest_to_prev'] = nearest
    out['end_pitch_near_prev'] = end_near
    return out


def _rhythm_row(c: dict, n_notes: int, used_set: set[str]) -> dict:
    feat = c.get('features') or {}
    tmpl = feat.get('template')
    tmpl = list(tmpl) if isinstance(tmpl, list) else []
    mode, preview, added, removed = _fit_preview(tmpl, n_notes)
    return {
        'id': c.get('id'), 'type': c.get('unit_type'), 'tier': c.get('tier'),
        'score': c.get('score'),
        'why': _short_why(c),
        'meter': feat.get('meter'),
        'template': tmpl,
        'total_note_units_16': feat.get('total_note_units_16'),
        'source_len': len(tmpl), 'required_len': n_notes,
        'fit': _fit_obj(mode, added, removed),
        'preview_durs_16': preview,
        'already_used': c.get('id') in used_set,
    }


def _contour_row(c: dict, n_notes: int, min_midi: int, max_midi: int,
                 prev_end_midi, used_set: set[str], scale_cfg: dict | None = None) -> dict:
    feat = c.get('features') or {}
    steps = feat.get('steps')
    steps = list(steps) if isinstance(steps, list) else []
    required = max(0, n_notes - 1)
    mode, preview, added, removed = _fit_preview(steps, required)
    scale_cfg = scale_cfg or {}
    scale_mode = str(scale_cfg.get('mode') or 'chromatic').strip().lower()
    target_key = scale_cfg.get('target_key')
    scale_info = {'mode': scale_mode, 'applied': False,
                  'source_key': None, 'target_key': target_key}
    mapped_preview = preview
    scale_mode_eff = scale_mode
    mapped_first_pitch = None
    if scale_mode == 'diatonic':
        src_key = abclib.card_source_key(c, scale_cfg.get('refs_dir') or (ROOT / 'refs'))
        scale_info['source_key'] = src_key
        first_p = feat.get('first_pitch')
        mapped_steps, minfo = abclib.map_steps_to_scale(
            preview, first_p if first_p is not None else 60, src_key, target_key)
        if mapped_steps is not None:
            mapped_preview = mapped_steps
            mapped_first_pitch = minfo.get('mapped_first_pitch')
            scale_info.update({
                'mode': 'diatonic', 'applied': True,
                'mapped_notes': minfo.get('mapped_notes'),
                'snapped_notes': minfo.get('snapped_notes'),
            })
        else:
            scale_mode_eff = 'none'
            scale_info.update({'mode': 'none', 'applied': False,
                               'source_ok': minfo.get('source_ok'),
                               'target_ok': minfo.get('target_ok')})
    geo = _contour_geometry(mapped_preview, min_midi, max_midi, prev_end_midi)
    target_pcs = abclib.target_scale_pcs(target_key)
    outside_est = None
    outside_raw = None
    if target_pcs is not None and geo.get('legal_start_range'):
        lo, hi = geo['legal_start_range']
        sample_start = geo.get('nearest_to_prev')
        if sample_start is None:
            sample_start = (lo + hi) // 2
        mapped_sample_start = sample_start
        if scale_info.get('applied') and mapped_first_pitch is not None:
            k = round((sample_start - mapped_first_pitch) / 12.0)
            mapped_sample_start = mapped_first_pitch + 12 * k
            scale_info['mapped_start_estimate'] = mapped_sample_start

        def _count_outside(start_p, sts):
            rel = [start_p]
            for st in sts:
                rel.append(rel[-1] + st)
            return sum(1 for p in rel if p % 12 not in target_pcs)
        outside_est = _count_outside(mapped_sample_start, mapped_preview)
        outside_raw = _count_outside(sample_start, preview)
    return {
        'id': c.get('id'), 'type': c.get('unit_type'), 'tier': c.get('tier'),
        'score': c.get('score'),
        'why': _short_why(c),
        'steps_len': len(steps), 'required_steps': required,
        'fit': _fit_obj(mode, added, removed),
        'preview_steps': preview,
        'scale_map': scale_info,
        'mapped_preview_steps': mapped_preview if mapped_preview != preview else None,
        'outside_target_scale_estimate': outside_est,
        'outside_target_scale_without_map': outside_raw,
        'fits_range': geo['fits_range'],
        'legal_start_range': geo['legal_start_range'],
        'near_prev_starts': geo['near_prev_starts'],
        'nearest_to_prev': geo['nearest_to_prev'],
        'end_pitch_range': geo['end_pitch_range'],
        'end_pitch_near_prev': geo['end_pitch_near_prev'],
        'already_used': c.get('id') in used_set,
    }


def _phrase_row(c: dict, current_syllables: int, target_key: str,
                used_set: set[str], scale_mode: str = 'chromatic') -> dict:
    feat = c.get('features') or {}
    segs = []
    try:
        raw_segs = PC._phrase_segments(c)
    except Exception:  # noqa: BLE001
        raw_segs = []
    src_key = abclib.card_source_key(c, ROOT / 'refs')
    for sg in raw_segs:
        n_syl = sum(1 for t in (sg.get('source_tokens') or []) if t != '_')
        seg_src_key = sg.get('source_key') or src_key
        mapped, minfo = _map_segment_pitches(sg, seg_src_key, scale_mode, target_key)
        natural, basis = _natural_start_for_segment(sg, mapped, minfo, scale_mode)
        segs.append({
            'segment': sg.get('idx'),
            'n_notes': sg.get('n_notes'),
            'n_syllables': n_syl or None,
            'feasible_for_current_line': (sg.get('n_notes') or 0) >= current_syllables,
            'source_key': seg_src_key,
            'source_pitches': [int(p) for p in (sg.get('pitches') or [])],
            'mapped_pitches': mapped,
            'durs_16': [int(d) for d in (sg.get('durs_16') or [])],
            'natural_start_midi': natural,
            'natural_start_basis': basis,
            'natural_start_reason': minfo.get('reason'),
            'scale_map': {
                'mode': minfo.get('mode'), 'applied': bool(minfo.get('applied')),
                'source_key': minfo.get('source_key'), 'target_key': minfo.get('target_key'),
                'mapped_notes': minfo.get('mapped_notes'),
                'snapped_notes': minfo.get('snapped_notes'),
                'reason': minfo.get('reason'),
            },
        })
    feasible = [sg['segment'] for sg in segs if sg['feasible_for_current_line']]
    return {
        'id': c.get('id'), 'type': c.get('unit_type'), 'tier': c.get('tier'),
        'ref': c.get('ref'),
        'score': c.get('score'),
        'why': _short_why(c),
        'n_lines': feat.get('n_lines') or len(segs) or None,
        'n_notes': feat.get('n_notes'),
        'n_syllables': feat.get('n_syllables'),
        'source_key': src_key,
        'target_key': target_key,
        'segments': segs,
        'feasible_for_line_segments': feasible,
        'feasible_for_current_line': bool(feasible),
        'role': feat.get('role'),
        'energy': feat.get('energy'),
        'already_used': c.get('id') in used_set,
    }



# ---------------------------------------------------------------------------
# v0.13.0: living phrase-card panels (read-only presentation)
# ---------------------------------------------------------------------------
PANEL_MAX_LINES = 4
PANEL_POOL_LIMIT = 24
PANEL_SHORTLIST_LIMIT = 4

JSON_TO_LABELS = {
    'role': {
        'opening': 'افتتاح', 'verse': 'سرد/بيت', 'hook': 'لازمة تعود',
        'peak': 'ذروة', 'calm': 'هدوء/تأمل', 'build': 'صعود وبناء',
        'release': 'انفراج', 'closing': 'خاتمة', 'interlude': 'فاصل',
        'bridge': 'جسر',
    },
    'shape': {
        'arch': 'يصعد ثم ينزل', 'valley': 'ينزل ثم يصعد', 'rising': 'صاعد',
        'falling': 'هابط', 'wave': 'متموّج', 'flat': 'مستقر',
    },
    'entry': {
        'downbeat': 'يبدأ على الضربة', 'offbeat': 'يبدأ قبل الضربة',
    },
}
LABEL_DEFS = {
    'note': 'الوصف للعرض فقط: لا يفلتر ولا يرتّب ولا يختار بطاقة.',
    'density': {'spacious_max': 1.8, 'mid_max': 2.4,
                'formula': 'n_notes / (sum(durs_16) / 4)',
                'labels': ['فسيح فيه نَفَس', 'متوسط الحركة', 'مزدحم/سريع النَفَس']},
    'neighbour': {'ornament_min': 0.15,
                  'formula': 'reversed_adjacent_intervals / all_intervals (مجمّع على مقاطع البطاقة)',
                  'labels': ['فيه التفات وزخرفة حول النغمة', 'خط قريب من المستقيم']},
    'energy': {'strong_min': 0.66, 'calm_max': 0.34,
               'labels': ['هادئة', 'متوسطة', 'قوية']},
    'melisma': {'much_min': 0.25, 'some_min': 0.12,
                'labels': ['مقاطع واضحة قليلة الميليسما', 'بعض الميليسما', 'مليسما كثيرة']},
}
PANEL_POOL_RULE = (
    'seeded greedy mixed pool: covers source_track, role, energy band, shape, melisma label '
    'and parsed density/neighbour labels; seeded shuffle order is the tie-break. '
    'No aesthetic score or role_fit threshold; descriptors are display-only.'
)
PANEL_SHORTLIST_RULE = (
    'seeded greedy shortlist from the panel pool: pick the option adding the most '
    'new values of source_track/role/energy/shape/density/neighbour; seeded order is the '
    'tie-break. Reasons are recorded in why_shown; the rest stay in the full worksheet and --more.'
)


def _label_role(v):
    if v is None:
        return None
    return JSON_TO_LABELS['role'].get(str(v), str(v))


def _label_shape(v):
    if v is None:
        return None
    return JSON_TO_LABELS['shape'].get(str(v), str(v))


def _label_entry(v):
    if v is None:
        return None
    return JSON_TO_LABELS['entry'].get(str(v), str(v))


def _energy_label(e) -> str:
    if e is None:
        return 'غير محددة'
    e = float(e)
    if e >= LABEL_DEFS['energy']['strong_min']:
        return 'قوية'
    if e < LABEL_DEFS['energy']['calm_max']:
        return 'هادئة'
    return 'متوسطة'


def _density_label(d) -> str:
    if d is None:
        return 'غير محددة'
    d = float(d)
    if d <= LABEL_DEFS['density']['spacious_max']:
        return 'فسيح فيه نَفَس'
    if d <= LABEL_DEFS['density']['mid_max']:
        return 'متوسط الحركة'
    return 'مزدحم/سريع النَفَس'


def _neighbour_label(share) -> str:
    if share is None:
        return 'غير محدد'
    if float(share) >= LABEL_DEFS['neighbour']['ornament_min']:
        return 'فيه التفات وزخرفة حول النغمة'
    return 'خط قريب من المستقيم'


def _melisma_label(rate) -> str:
    if rate is None:
        return 'غير محددة'
    rate = float(rate)
    if rate >= LABEL_DEFS['melisma']['much_min']:
        return 'مليسما كثيرة'
    if rate >= LABEL_DEFS['melisma']['some_min']:
        return 'بعض الميليسما'
    return 'مقاطع واضحة قليلة الميليسما'


def _map_segment_pitches(seg: dict, source_key: str | None, scale_mode: str,
                         target_key: str | None) -> tuple[list[int] | None, dict]:
    """Map one segment with the same helper plan_compile uses.

    Returns (pitches, info). pitches is None only when diatonic mapping was
    requested but could not be produced; chromatic/none returns source pitches.
    """
    src = [int(p) for p in (seg.get('pitches') or [])]
    info = {'mode': scale_mode, 'applied': False,
            'source_key': source_key, 'target_key': target_key,
            'mapped_notes': 0, 'snapped_notes': 0}
    if not src:
        info['reason'] = 'empty_segment'
        return None, info
    if scale_mode == 'diatonic':
        mapped, minfo = abclib.map_pitches_to_scale(src, source_key, target_key)
        info.update({k: minfo.get(k) for k in
                     ('mode', 'applied', 'source_key', 'target_key',
                      'source_ok', 'target_ok', 'mapped_notes', 'snapped_notes')})
        if mapped is None:
            if not minfo.get('source_ok'):
                info['reason'] = 'source_key_missing'
            elif not minfo.get('target_ok'):
                info['reason'] = 'target_key_invalid'
            else:
                info['reason'] = 'mapping_failed'
            info['mode'] = 'none'
            return None, info
        info['applied'] = True
        info['mode'] = 'diatonic'
        return list(mapped), info
    info['mode'] = scale_mode
    info['reason'] = 'chromatic_no_mapping' if scale_mode == 'chromatic' else 'mapping_disabled'
    return src, info


def _natural_start_for_segment(seg: dict, mapped: list[int] | None,
                               minfo: dict, scale_mode: str) -> tuple[int | None, str]:
    """Natural starting MIDI for a segment, matching compiler register behavior.

    Returns (value, basis). basis is one of: diatonic_mapped, chromatic_source,
    unavailable.
    """
    if scale_mode == 'diatonic':
        if mapped is None:
            return None, 'unavailable'
        return int(mapped[0]), 'diatonic_mapped'
    src = seg.get('pitches') or []
    if not src:
        return None, 'unavailable'
    return int(src[0]), 'chromatic_source'


ANSWER_PICK_RULE = (
    'deterministic pick among same-track same-meter answer cards: fewest bars, '
    'then most notes, then highest rest_share, then card id ascending; no aesthetic score'
)
ANSWER_OPTIONS_RULE = (
    'answer_options lists up to three distinct bar lengths from that same ordering '
    '(shortest, middle, longest where lengths differ); each item is optional and removable '
    'with its own ready instrument_block; no aesthetic score'
)
ANSWER_POLICY = (
    'Attach only an existing answer-role instrument card from the same source_track and '
    'same meter; never borrow from another track and never invent or lengthen an answer. '
    'The answer is optional and removable, shown after the panel last line with an exact '
    'instrument_block entry to copy into the top-level instrument list if wanted; the '
    'worksheet never writes instrument or fills any plan value. answer_options, when '
    'present, lists up to three distinct-length optional answer cards, each with its own '
    'ready instrument_block; pick one or none. After any block, give the '
    'next sung line a handover: either the card already has trailing_rest_16 > 0, or set '
    'entry_rest_16 > 0 on that line; length and shape are the writer\'s musical decision.'
)

HANDOVER_NOTE = (
    'تسليم الآلة إلى الغناء: بعد أي كتلة آلة تسبق الغناء، اجعل للسطر الغنائي التالي '
    'مدخلاً يسمعه المستمع: إن كانت البطاقة تنتهي بسكتة (tr>0) فقد حصل التسليم، وإلا '
    'ضع entry_rest_16 أكبر من صفر في السطر الغنائي التالي (إن كانت الكتلة before_line:N '
    'فهو السطر N، وإن كانت after_line:N فهو السطر N+1). الطول والاختيار موسيقيان حران.'
)

READING_POLICY = (
    'Sections and roles stay literal exactly as given; reading cues are display-only. '
    'Exact normalized repeated lyrics are shown as return/reuse opportunities. Reusing an '
    'earlier whole card in order is one valid way to make a hook or return; choosing a new '
    'card is equally valid. Nothing is forced, renamed, or invented.'
)
REUSE_PANEL_NOTE = (
    'Earlier panel card offered again for these repeated lines as an explicit reuse option '
    'alongside new-card options (return/reuse opportunity). Reusing the whole card in order '
    'is one way to make a return; choosing a new card is equally valid.'
)
RETURN_POLICY = (
    'Sections and roles stay literal exactly as given; reading cues are display-only. '
    'A later panel in a chorus/hook, opening/intro, or a section label that already appeared '
    'earlier shows optional return opportunities from compatible earlier whole cards, even '
    'when lyrics differ. Reusing an earlier whole card in order or choosing a new card are '
    'both valid; nothing is forced, renamed, or invented, and no lyrics or melody are '
    'copied automatically.'
)
RETURN_PANEL_NOTE = (
    'Earlier whole panel card offered as an optional section-return opportunity based on '
    'literal section/role labels, not exact lyric repeats. Reusing the whole card in order '
    'or choosing a new card are both valid.'
)


def _instrument_answer_index(bank: R.Bank) -> dict:
    cache = getattr(bank, '_ws_answer_index', None)
    if isinstance(cache, dict):
        return cache
    bank.ensure_instrument_cards()
    index: dict[str, list[dict]] = {}
    for card in bank.by_type.get('instrument_phrase', []):
        feat = card.get('features') or {}
        if str(feat.get('role') or card.get('role') or '').strip().lower() != 'answer':
            continue
        track = card.get('source_track_id')
        if track is None:
            continue
        index.setdefault(str(track), []).append(card)
    try:
        bank._ws_answer_index = index
    except Exception:  # noqa: BLE001
        pass
    return index


def _answer_entry(card: dict, data: dict, *, track, eligible_ids: list[str],
                  placement_after, scale_mode: str, target_key: str,
                  scale_source: str) -> dict:
    feat = card.get('features') or {}
    mids = [int(e['midi']) for e in (data.get('events') or [])]
    src_key = data.get('key') or feat.get('key') or abclib.card_source_key(card, None)
    mapped, minfo = _map_segment_pitches(
        {'pitches': mids}, src_key, scale_mode, target_key)
    natural, basis = _natural_start_for_segment(
        {'pitches': mids}, mapped, minfo, scale_mode)
    n_rests = 0
    try:
        for item in PC._instrument_items(data.get('events') or [],
                                         int(data.get('total_ticks') or 0)):
            if item and item[0] == 'rest' and len(item) > 1 and int(item[1]) > 0:
                n_rests += 1
    except Exception:  # noqa: BLE001
        n_rests = None
    shape = feat.get('shape')
    entry = feat.get('entry')
    energy = feat.get('energy')
    try:
        energy_f = round(float(energy), 4) if energy is not None else None
    except (TypeError, ValueError):
        energy_f = None
    own_id = str(card.get('id'))
    other_ids = sorted(i for i in eligible_ids if i != own_id)
    instrument_block = None
    if natural is not None and placement_after is not None:
        instrument_block = {
            'role': 'answer',
            'after_line': int(placement_after),
            'card': card.get('id'),
            'start_midi': int(natural),
        }
    trailing_rest_16 = _trailing_rest_16(data)
    return {
        'id': card.get('id'),
        'type': card.get('unit_type') or 'instrument_phrase',
        'tier': card.get('tier'),
        'ref': card.get('ref'),
        'role': 'answer',
        'same_track': True,
        'source_track_id': track,
        'n_bars': data.get('n_bars'),
        'n_notes': data.get('n_notes'),
        'n_rests': n_rests,
        'rest_share': data.get('rest_share'),
        'trailing_rest_16': trailing_rest_16,
        'shape': shape,
        'shape_label': _label_shape(shape),
        'entry': entry,
        'entry_label': _label_entry(entry),
        'energy': energy_f,
        'energy_label': _energy_label(energy_f),
        'meter': data.get('meter'),
        'key': src_key,
        'target_key': target_key,
        'scale_mode': scale_mode,
        'scale_map_source': scale_source,
        'source_pitches': mids,
        'mapped_pitches': mapped,
        'natural_start_midi': natural,
        'natural_start_basis': basis,
        'natural_start_reason': minfo.get('reason'),
        'scale_map': {
            'mode': minfo.get('mode'), 'applied': bool(minfo.get('applied')),
            'source_key': minfo.get('source_key'), 'target_key': minfo.get('target_key'),
            'mapped_notes': minfo.get('mapped_notes'),
            'snapped_notes': minfo.get('snapped_notes'),
            'reason': minfo.get('reason'),
        },
        'other_same_track_answer_ids': other_ids,
        'n_same_track_compatible_answers': len(eligible_ids),
        'placement_after_line': placement_after,
        'instrument_block': instrument_block,
        'optional': True,
        'pick_rule': ANSWER_PICK_RULE,
    }


def _attach_same_track_answer(opt: dict, *, answer_index: dict | None, meter,
                              scale_mode: str, target_key: str,
                              scale_source: str) -> None:
    opt['answer'] = None
    opt['answer_options'] = []
    opt['answer_reason'] = None
    opt['answer_note'] = ANSWER_POLICY
    track = opt.get('source_track_id')
    track_list = list((answer_index or {}).get(str(track)) or [])
    eligible: list[tuple[dict, dict]] = []
    for card in track_list:
        try:
            data = PC._instrument_card_timeline(card, 0)
        except Exception:  # noqa: BLE001
            continue
        if str(data.get('meter')) != str(meter):
            continue
        eligible.append((card, data))
    if not eligible:
        opt['answer_reason'] = 'no_same_track_answer'
        return
    eligible.sort(key=lambda item: (
        int(item[1].get('n_bars') or 0),
        -int(item[1].get('n_notes') or 0),
        -float(item[1].get('rest_share') or 0.0),
        str(item[0].get('id') or ''),
    ))
    eligible_ids = [str(c.get('id')) for c, _d in eligible]
    lengths = sorted({int(d.get('n_bars') or 0) for _c, d in eligible})
    if len(lengths) >= 3:
        pick_lengths = [lengths[0], lengths[(len(lengths) - 1) // 2], lengths[-1]]
    else:
        pick_lengths = list(lengths)
    chosen: list[tuple[dict, dict]] = []
    seen_ids: set[str] = set()
    for n_bars in pick_lengths:
        for card, data in eligible:
            if int(data.get('n_bars') or 0) != n_bars:
                continue
            cid = str(card.get('id'))
            if cid in seen_ids:
                continue
            chosen.append((card, data))
            seen_ids.add(cid)
            break
    placement_after = (opt.get('panel_lines') or [None])[-1]
    entries = [
        _answer_entry(
            card, data, track=track, eligible_ids=eligible_ids,
            placement_after=placement_after, scale_mode=scale_mode,
            target_key=target_key, scale_source=scale_source)
        for card, data in chosen
    ]
    opt['answer'] = entries[0]
    opt['answer_options'] = entries


def _norm_lyrics(text) -> str:
    return ' '.join(str(text or '').split())


_AR_POEM_TRANS = str.maketrans({
    'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا',
    'ؤ': 'و', 'ئ': 'ي', 'ة': 'ه', 'ى': 'ي',
})
_REF_LINE_INDEX_CACHE: dict[tuple, dict[str, set[str]]] = {}


def _norm_poem_line(text) -> str:
    """Normalize an Arabic verse line for own-poem source matching."""
    s = unicodedata.normalize('NFKC', str(text or ''))
    kept = []
    for ch in s:
        if ch == '\u0640':  # tatweel
            continue
        if unicodedata.category(ch).startswith('M'):  # diacritics/combining marks
            continue
        kept.append(ch)
    s = ''.join(kept).translate(_AR_POEM_TRANS).lower()
    s = ''.join(ch if (ch.isalnum() or ch.isspace()) else ' ' for ch in s)
    return ' '.join(s.split())


def _ref_line_index(refs_dir: Path) -> dict[str, set[str]]:
    """Build/cached normalized-line -> ref-id index for plain or compressed refs."""
    try:
        with abclib.RefReader(refs_dir) as refs:
            names = refs.names('ref_*.json')
            fp = tuple((name, refs.fingerprint(name)) for name in names)
    except OSError:
        return {}
    cached = _REF_LINE_INDEX_CACHE.get(fp)
    if cached is not None:
        return cached
    index: dict[str, set[str]] = {}
    try:
        with abclib.RefReader(refs_dir) as refs:
            for name in names:
                rid = name[:-5] if name.endswith('.json') else name
                try:
                    doc = json.loads(refs.read_text(name, encoding='utf-8'))
                except (OSError, ValueError):
                    continue
                if not isinstance(doc, dict):
                    continue
                for ln in doc.get('lines') or []:
                    if not isinstance(ln, dict):
                        continue
                    norm = _norm_poem_line(ln.get('text'))
                    if norm:
                        index.setdefault(norm, set()).add(rid)
    except OSError:
        return {}
    _REF_LINE_INDEX_CACHE[fp] = index
    return index


def _own_poem_refs(lines_in: list, refs_dir: Path) -> list[str]:
    """Return sorted ref ids whose stored lines match any input lyric line."""
    norms = set()
    for ldoc in lines_in or []:
        if isinstance(ldoc, dict):
            norm = _norm_poem_line(ldoc.get('lyrics'))
            if norm:
                norms.add(norm)
    if not norms:
        return []
    index = _ref_line_index(refs_dir)
    found: set[str] = set()
    for norm in norms:
        found.update(index.get(norm, ()))
    return sorted(found)


def _build_reading(p_infos: list[dict], cues: dict | None = None) -> dict:
    """Read-only reading cues, literal section/role sequence, exact repeat groups."""
    cues = cues or {}
    groups: dict[str, list[dict]] = {}
    order: list[str] = []
    for p in p_infos:
        norm = _norm_lyrics(p.get('lyrics'))
        if norm not in groups:
            groups[norm] = []
            order.append(norm)
        groups[norm].append(p)
    repeats = []
    gi = 0
    for norm in order:
        ps = groups[norm]
        if len(ps) < 2:
            continue
        gi += 1
        lines = [int(x.get('line')) for x in ps]
        repeats.append({
            'group': gi,
            'lyrics': norm,
            'lines': lines,
            'first_line': lines[0],
            'repeat_lines': lines[1:],
            'opportunity': 'return/reuse opportunity',
            'normalization': 'whitespace_collapsed_exact',
            'reuse_policy': READING_POLICY,
            'reuse_panels': [],
        })
    out = {
        'literal_tags': True,
        'policy': READING_POLICY,
        'return_policy': RETURN_POLICY,
        'sections_roles': [
            {'line': int(p.get('line')), 'section': p.get('section'),
             'role': p.get('role')}
            for p in p_infos
        ],
        'repeat_groups': repeats,
        'return_opportunities': [],
    }
    for cue in ('design_order', 'climax_line', 'calm_line'):
        if cue in cues and cues.get(cue) is not None:
            out[cue] = cues.get(cue)
    return out


def _attach_panel_reuse(panels_out: list[dict], p_infos: list[dict],
                        reading: dict, used_set: set[str] | None = None) -> None:
    """Offer compatible earlier-panel cards as explicit reuse options on later panels."""
    norms = {int(p.get('line')): _norm_lyrics(p.get('lyrics')) for p in p_infos}
    sylls = {int(p.get('line')): int(p.get('syllable_count') or 0) for p in p_infos}
    repeat_lines = set()
    for grp in (reading.get('repeat_groups') or []):
        repeat_lines.update(int(x) for x in (grp.get('lines') or [])[1:])
    for ci, panel in enumerate(panels_out):
        panel.setdefault('reuse_options', [])
        panel.setdefault('reuse_option_ids', [])
        panel.setdefault('reuse_shortlist_ids', [])
        panel.setdefault('reuse_more_ids', [])
        panel.setdefault('reuse_of_panels', [])
        panel.setdefault('reuse_reason', None)
        panel.setdefault('return_options', [])
        panel.setdefault('return_option_ids', [])
        panel.setdefault('return_shortlist_ids', [])
        panel.setdefault('return_more_ids', [])
        panel.setdefault('return_of_panels', [])
        panel.setdefault('return_reason', None)
        cur_lines = [int(x) for x in panel.get('lines') or []]
        cur_norms = [norms.get(ln) for ln in cur_lines]
        if len(cur_lines) < 2 or not (set(cur_lines) & repeat_lines) or not all(cur_norms):
            continue
        reuse = []
        seen_ids = set()
        source_panels = []
        for si in range(ci):
            src = panels_out[si]
            src_lines = [int(x) for x in src.get('lines') or []]
            src_norms = [norms.get(ln) for ln in src_lines]
            # Match the actual ordered repeated lyric span, not just panel size.
            if src_norms != cur_norms:
                continue
            # The earlier whole card must cover the repeated span in order.
            for opt in src.get('options') or []:
                oid = str(opt.get('id'))
                if oid in seen_ids:
                    continue
                segs = opt.get('segments') or []
                if len(segs) != len(cur_norms):
                    continue
                if any(int(sg.get('n_notes') or 0) < sylls.get(ln, 0)
                       for sg, ln in zip(segs, cur_lines)):
                    continue
                copy_opt = copy.deepcopy(opt)
                copy_opt['panel_lines'] = list(cur_lines)
                for sg, ln in zip(copy_opt.get('segments') or [], cur_lines):
                    sg['target_line'] = int(ln)
                    sg['required_melisma_extra'] = (
                        int(sg.get('n_notes') or 0) - sylls.get(ln, 0))
                copy_opt['already_used'] = copy_opt.get('id') in (used_set or set())
                for ans in ([copy_opt.get('answer')] if isinstance(copy_opt.get('answer'), dict) else []) + [
                        a for a in (copy_opt.get('answer_options') or []) if isinstance(a, dict)]:
                    ans['placement_after_line'] = int(cur_lines[-1])
                    if isinstance(ans.get('instrument_block'), dict):
                        ans['instrument_block']['after_line'] = int(cur_lines[-1])
                copy_opt['reuse_of_panel'] = src.get('panel')
                copy_opt['reuse_from_lines'] = list(src_lines)
                copy_opt['reuse_target_lines'] = list(cur_lines)
                copy_opt['reuse_kind'] = 'earlier_card_reuse'
                copy_opt['reuse_reason'] = REUSE_PANEL_NOTE
                reuse.append(copy_opt)
                seen_ids.add(oid)
                if src.get('panel') not in source_panels:
                    source_panels.append(src.get('panel'))
        if not reuse:
            continue
        panel['reuse_options'] = reuse
        panel['reuse_option_ids'] = [str(o.get('id')) for o in reuse]
        panel['reuse_shortlist_ids'] = [
            str(o.get('id')) for o in reuse if o.get('shortlisted')]
        panel['reuse_more_ids'] = [
            str(o.get('id')) for o in reuse
            if not o.get('shortlisted')]
        panel['reuse_of_panels'] = source_panels
        panel['reuse_reason'] = REUSE_PANEL_NOTE
    for grp in (reading.get('repeat_groups') or []):
        rlines = set(int(x) for x in (grp.get('repeat_lines') or []))
        linked = []
        for panel in panels_out:
            if not panel.get('reuse_options'):
                continue
            if not (set(int(x) for x in panel.get('lines') or []) & rlines):
                continue
            linked.append({
                'panel': panel.get('panel'),
                'lines': list(panel.get('lines') or []),
                'reuse_of_panels': list(panel.get('reuse_of_panels') or []),
                'reuse_option_ids': list(panel.get('reuse_option_ids') or []),
                'reuse_shortlist_ids': list(panel.get('reuse_shortlist_ids') or []),
            })
        grp['reuse_panels'] = linked
    # Section-based return opportunities: display-only cues from literal section/role
    # labels, independent of exact lyric repeats. Exact-reuse panels stay untouched.
    def _label(v) -> str:
        return ' '.join(str(v or '').strip().lower().split())

    by_line = {int(p.get('line')): p for p in p_infos}
    history_before: dict[int, set[str]] = {}
    seen_sections: set[str] = set()
    for p in p_infos:
        ln = int(p.get('line'))
        history_before[ln] = set(seen_sections)
        sec = _label(p.get('section'))
        if sec:
            seen_sections.add(sec)
    return_entries = []
    for ci, panel in enumerate(panels_out):
        cur_lines = [int(x) for x in panel.get('lines') or []]
        if ci == 0 or not cur_lines:
            continue
        reasons = []
        for ln in cur_lines:
            p = by_line.get(ln) or {}
            sec = _label(p.get('section'))
            role = _label(p.get('role'))
            if sec in ('chorus', 'hook') or role in ('chorus', 'hook'):
                reasons.append('chorus_or_hook')
            elif sec in ('intro', 'opening') or role in ('intro', 'opening'):
                reasons.append('opening_or_intro')
            elif sec and sec in history_before.get(ln, set()):
                reasons.append('returning_section_label')
        if not reasons:
            continue
        # Keep exact-repeat reuse behavior and output untouched.
        if panel.get('reuse_options'):
            continue
        reuse = []
        seen_ids = set()
        source_panels = []
        for si in range(ci):
            src = panels_out[si]
            src_lines = [int(x) for x in src.get('lines') or []]
            if len(src_lines) != len(cur_lines):
                continue
            for opt in src.get('options') or []:
                oid = str(opt.get('id'))
                if oid in seen_ids:
                    continue
                segs = opt.get('segments') or []
                if len(segs) != len(cur_lines):
                    continue
                if any(int(sg.get('n_notes') or 0) < sylls.get(ln, 0)
                       for sg, ln in zip(segs, cur_lines)):
                    continue
                copy_opt = copy.deepcopy(opt)
                copy_opt['panel_lines'] = list(cur_lines)
                for sg, ln in zip(copy_opt.get('segments') or [], cur_lines):
                    sg['target_line'] = int(ln)
                    sg['required_melisma_extra'] = (
                        int(sg.get('n_notes') or 0) - sylls.get(ln, 0))
                copy_opt['already_used'] = copy_opt.get('id') in (used_set or set())
                for ans in ([copy_opt.get('answer')] if isinstance(copy_opt.get('answer'), dict) else []) + [
                        a for a in (copy_opt.get('answer_options') or []) if isinstance(a, dict)]:
                    ans['placement_after_line'] = int(cur_lines[-1])
                    if isinstance(ans.get('instrument_block'), dict):
                        ans['instrument_block']['after_line'] = int(cur_lines[-1])
                copy_opt['return_of_panel'] = src.get('panel')
                copy_opt['return_from_lines'] = list(src_lines)
                copy_opt['return_target_lines'] = list(cur_lines)
                copy_opt['return_kind'] = 'section_return_opportunity'
                copy_opt['return_reason'] = RETURN_PANEL_NOTE
                copy_opt['return_trigger'] = sorted(set(reasons))
                reuse.append(copy_opt)
                seen_ids.add(oid)
                if src.get('panel') not in source_panels:
                    source_panels.append(src.get('panel'))
        unique_reasons = sorted(set(reasons))
        entry = {
            'panel': panel.get('panel'),
            'lines': list(cur_lines),
            'section': (by_line.get(cur_lines[0]) or {}).get('section'),
            'role': (by_line.get(cur_lines[0]) or {}).get('role'),
            'trigger': unique_reasons,
            'opportunity': 'section return opportunity',
            'source_panels': source_panels,
            'option_ids': [],
            'shortlist_ids': [],
            'more_ids': [],
            'policy': RETURN_POLICY,
        }
        if reuse:
            short = _select_panel_shortlist(reuse, seed=int(cur_lines[0]))
            panel['return_options'] = reuse
            panel['return_option_ids'] = [str(o.get('id')) for o in reuse]
            panel['return_shortlist_ids'] = list(short)
            panel['return_more_ids'] = [
                str(o.get('id')) for o in reuse if str(o.get('id')) not in set(short)]
            panel['return_of_panels'] = source_panels
            panel['return_reason'] = RETURN_PANEL_NOTE
            entry['option_ids'] = list(panel['return_option_ids'])
            entry['shortlist_ids'] = list(panel['return_shortlist_ids'])
            entry['more_ids'] = list(panel['return_more_ids'])
        return_entries.append(entry)
    reading['return_opportunities'] = return_entries


def _raw_duration_profile(durs_16: list[int]) -> dict:
    """Raw duration facts for one complete card option (display only)."""
    vals = sorted(int(d) for d in durs_16)
    n = len(vals)
    if not n:
        return {'n_notes': 0, 'short16_share': None, 'median_dur_16': None}
    short = sum(1 for d in vals if d <= 1)
    mid = n // 2
    median = vals[mid] if n % 2 else (vals[mid - 1] + vals[mid]) / 2.0
    return {
        'n_notes': n,
        'short16_share': round(short / n, 4),
        'median_dur_16': round(median, 4),
    }


def _panel_card_option(card: dict, targets: list[dict], *, scale_mode: str,
                       target_key: str, refs_dir: Path,
                       used_set: set[str], answer_index: dict | None = None,
                       meter=None, scale_source: str = 'input') -> tuple[dict | None, str | None]:
    """Build one complete phrase-card option, or return (None, reason)."""
    try:
        segs = PC._phrase_segments(card)
    except Exception:  # noqa: BLE001
        return None, 'unreadable_segment'
    if len(segs) != len(targets):
        return None, 'n_lines_mismatch'
    for seg, tgt in zip(segs, targets):
        if int(seg.get('n_notes') or 0) < int(tgt['syllable_count']):
            return None, 'segment_shorter_than_line_syllables'
        if int(seg.get('n_notes') or 0) > int(tgt['syllable_count']) + 40:
            # Still presentable, but keep payload bounded for pathological cards.
            return None, 'segment_too_long_for_display'
    feat = card.get('features') or {}
    src_key = abclib.card_source_key(card, refs_dir) or segs[0].get('source_key')
    segments = []
    all_pitches = []
    all_durs = []
    mapping_applied_all = True
    metrics_basis = 'mapped' if scale_mode == 'diatonic' else 'source_chromatic'
    for seg, tgt in zip(segs, targets):
        seg_src_key = seg.get('source_key') or src_key
        mapped, minfo = _map_segment_pitches(seg, seg_src_key, scale_mode, target_key)
        natural, basis = _natural_start_for_segment(seg, mapped, minfo, scale_mode)
        use_pitches = mapped if mapped is not None else [int(p) for p in seg.get('pitches') or []]
        if scale_mode == 'diatonic' and mapped is None:
            mapping_applied_all = False
            metrics_basis = 'source_fallback'
        all_pitches.extend(use_pitches)
        all_durs.extend(int(d) for d in (seg.get('durs_16') or []))
        n_syl = sum(1 for t in (seg.get('source_tokens') or []) if t != '_')
        segments.append({
            'segment': int(seg.get('idx', len(segments))),
            'target_line': int(tgt['line']),
            'n_notes': int(seg.get('n_notes') or 0),
            'source_n_syllables': n_syl,
            'required_melisma_extra': int(seg.get('n_notes') or 0) - int(tgt['syllable_count']),
            'feasible_for_line': True,
            'source_tokens': list(seg.get('source_tokens') or []),
            'source_pitches': [int(p) for p in (seg.get('pitches') or [])],
            'mapped_pitches': mapped,
            'pitches': use_pitches,
            'durs_16': [int(d) for d in (seg.get('durs_16') or [])],
            'natural_start_midi': natural,
            'natural_start_basis': basis,
            'natural_start_reason': minfo.get('reason'),
            'scale_map': {
                'mode': minfo.get('mode'), 'applied': bool(minfo.get('applied')),
                'source_key': minfo.get('source_key'), 'target_key': minfo.get('target_key'),
                'mapped_notes': minfo.get('mapped_notes'),
                'snapped_notes': minfo.get('snapped_notes'),
                'reason': minfo.get('reason'),
            },
        })
    active = (sum(all_durs) / 4.0) if all_durs else 0.0
    density = round(len(all_pitches) / active, 4) if active > 0 else None
    intervals = [b - a for a, b in zip(all_pitches, all_pitches[1:])]
    if intervals:
        neighbour = round(
            sum(1 for a, b in zip(intervals, intervals[1:]) if b == -a and a != 0)
            / len(intervals), 4)
    else:
        neighbour = 0.0
    energy = feat.get('energy')
    try:
        energy_f = round(float(energy), 4) if energy is not None else None
    except (TypeError, ValueError):
        energy_f = None
    mel_rate = feat.get('melisma_rate')
    try:
        mel_f = round(float(mel_rate), 4) if mel_rate is not None else None
    except (TypeError, ValueError):
        mel_f = None
    shape = feat.get('shape')
    entry = feat.get('entry')
    role = feat.get('role') or card.get('role')
    option = {
        'id': card.get('id'),
        'type': card.get('unit_type') or 'phrase',
        'tier': card.get('tier'),
        'ref': card.get('ref'),
        'source_track_id': card.get('source_track_id'),
        'role': role,
        'role_label': _label_role(role),
        'end_role': feat.get('end_role') or card.get('end_role'),
        'shape': shape,
        'shape_label': _label_shape(shape),
        'entry': entry,
        'entry_label': _label_entry(entry),
        'energy': energy_f,
        'energy_label': _energy_label(energy_f),
        'melisma_rate': mel_f,
        'melisma_label': _melisma_label(mel_f),
        'melisma_count': feat.get('n_melisma'),
        'density': density,
        'density_label': _density_label(density),
        'neighbour_share': neighbour,
        'neighbour_label': _neighbour_label(neighbour),
        'metrics_basis': metrics_basis,
        'scale_mode': scale_mode,
        'source_key': src_key,
        'target_key': target_key,
        'n_lines': len(segs),
        'n_notes': sum(int(s.get('n_notes') or 0) for s in segs),
        'duration_profile': _raw_duration_profile(all_durs),
        'n_syllables': feat.get('n_syllables'),
        'panel_lines': [int(t['line']) for t in targets],
        'segments': segments,
        'already_used': card.get('id') in used_set,
        'shortlisted': False,
        'why_shown': [],
        'why_in_pool': [],
    }
    _attach_same_track_answer(option, answer_index=answer_index, meter=meter,
                              scale_mode=scale_mode, target_key=target_key,
                              scale_source=scale_source)
    return option, None


def _cheap_signature(card: dict, feat: dict) -> list[tuple[str, object]]:
    energy = feat.get('energy')
    try:
        energy_f = float(energy) if energy is not None else None
    except (TypeError, ValueError):
        energy_f = None
    mel = feat.get('melisma_rate')
    try:
        mel_f = float(mel) if mel is not None else None
    except (TypeError, ValueError):
        mel_f = None
    role = feat.get('role') or card.get('role')
    shape = feat.get('shape')
    return [
        ('source_track', card.get('source_track_id')),
        ('role', role),
        ('energy', _energy_label(energy_f)),
        ('shape', shape),
        ('melisma', _melisma_label(mel_f)),
    ]


def _full_signature(opt: dict) -> list[tuple[str, object]]:
    return [
        ('source_track', opt.get('source_track_id')),
        ('role', opt.get('role')),
        ('energy', opt.get('energy_label')),
        ('shape', opt.get('shape')),
        ('density', opt.get('density_label')),
        ('neighbour', opt.get('neighbour_label')),
    ]


def _build_panel_pool(targets: list[dict], bank: R.Bank, *, scale_mode: str,
                      target_key: str, refs_dir: Path, tiers,
                      used_set: set[str], meter=None, scale_source: str = 'input',
                      answer_index: dict | None = None, seed: int = 0,
                      excluded_refs: set[str] | None = None) -> tuple[list[dict], int, str]:
    """Seeded mixed pool of complete phrase-card options for a panel."""
    allowed = None
    if tiers is not None and tiers != '':
        vals = tiers if isinstance(tiers, (list, tuple)) else str(tiers).split(',')
        allowed = {str(x).strip().upper() for x in vals if str(x).strip()}
    excluded = set(excluded_refs or ())
    total_syl = sum(int(t['syllable_count']) for t in targets)
    n_lines = len(targets)
    candidates = []
    for idx, card in enumerate(bank.by_type.get('phrase', [])):
        if card.get('ref') in excluded:
            continue
        feat = card.get('features') or {}
        card_n_lines = feat.get('n_lines') or card.get('n_lines')
        try:
            card_n_lines = int(card_n_lines) if card_n_lines is not None else None
        except (TypeError, ValueError):
            card_n_lines = None
        if card_n_lines != n_lines:
            continue
        try:
            card_notes = int(feat.get('n_notes') or card.get('n_notes') or 0)
        except (TypeError, ValueError):
            card_notes = 0
        if card_notes < total_syl:
            continue
        tier = str(card.get('tier', 'A')).upper()
        if allowed is not None and tier not in allowed:
            continue
        strict_c = not (allowed is not None and 'C' in allowed)
        if not R.tier_allowed('phrase', tier, feat, card=card, strict_c=strict_c):
            continue
        candidates.append((idx, card, feat))
    # Seed only changes the tie-break order; gains and eligibility stay untouched.
    rng = random.Random(f'{seed}:panel_pool')
    rng.shuffle(candidates)
    covered: set[tuple[str, object]] = set()
    selected: list[dict] = []
    rejected: set[str] = set()
    selected_ids: set[str] = set()
    while len(selected) < PANEL_POOL_LIMIT:
        best = None
        for pos, (_orig_idx, card, feat) in enumerate(candidates):
            cid = str(card.get('id'))
            if cid in rejected or cid in selected_ids:
                continue
            sig = _cheap_signature(card, feat)
            gain = sum(1 for dim in sig if dim not in covered
                       and dim[1] is not None and dim[1] != '')
            key = (gain, -pos)
            if best is None or key > best[0]:
                best = (key, card, feat, sig)
        if best is None:
            break
        _key, card, _feat, sig = best
        opt, reason = _panel_card_option(card, targets, scale_mode=scale_mode,
                                         target_key=target_key, refs_dir=refs_dir,
                                         used_set=used_set, answer_index=answer_index,
                                         meter=meter, scale_source=scale_source)
        if opt is None:
            rejected.add(str(card.get('id')))
            continue
        full_sig = _full_signature(opt)
        added = [dim for dim in full_sig
                 if dim not in covered and dim[1] is not None and dim[1] != '']
        opt['why_in_pool'] = [f'different_{d[0]}' for d in added] or ['repeats_labels']
        covered.update(dim for dim in full_sig if dim[1] is not None and dim[1] != '')
        selected.append(opt)
        selected_ids.add(str(opt.get('id')))
    return selected, len(candidates), PANEL_POOL_RULE


def _select_panel_shortlist(options: list[dict],
                            limit: int = PANEL_SHORTLIST_LIMIT,
                            seed: int = 0) -> list[str]:
    remaining = list(range(len(options)))
    covered: set[tuple[str, object]] = set()
    chosen_ids: list[str] = []
    order = list(range(len(options)))
    random.Random(f'{seed}:panel_shortlist').shuffle(order)
    rank = {i: pos for pos, i in enumerate(order)}
    for opt in options:
        opt['shortlisted'] = False
        opt['why_shown'] = []
    while remaining and len(chosen_ids) < limit:
        best = None
        for pos, i in enumerate(remaining):
            opt = options[i]
            sig = _full_signature(opt)
            added = [dim for dim in sig
                     if dim not in covered and dim[1] is not None and dim[1] != '']
            key = (len(added), -rank.get(i, i))
            if best is None or key > best[0]:
                best = (key, pos, i, added, sig)
        if best is None:
            break
        _key, pos, i, added, sig = best
        opt = options[i]
        opt['shortlisted'] = True
        if not covered:
            opt['why_shown'] = ['first_option_in_pool']
        else:
            opt['why_shown'] = [f'different_{d[0]}' for d in added] or ['additional_option_in_pool']
        covered.update(dim for dim in sig if dim[1] is not None and dim[1] != '')
        chosen_ids.append(str(opt.get('id')))
        remaining.pop(pos)
    return chosen_ids


def _repeat_span_chunks(p_infos: list[dict]) -> dict[int, list[tuple[int, int]]]:
    """Return repeated-line chunk starts -> [(length, end_index), ...].

    Only contiguous exact-normalized lyric spans of 2..PANEL_MAX_LINES lines
    inside disjoint occurrences are returned.  Chunks are maximal and their
    line counts are the exact repeated span lengths.
    """
    norms = [_norm_lyrics(p.get('lyrics')) for p in p_infos]
    n = len(norms)
    raw: list[tuple[int, int, int]] = []
    for i in range(n):
        for j in range(i + 1, n):
            if norms[i] != norms[j]:
                continue
            if i > 0 and j > 0 and norms[i - 1] == norms[j - 1]:
                continue
            length = 0
            while (i + length < n and j + length < n
                   and norms[i + length] == norms[j + length]
                   and i + length < j):
                length += 1
            if length >= 2:
                raw.append((i, j, length))
    raw.sort(key=lambda x: (x[1], x[0], -x[2]))
    chunks: dict[int, list[tuple[int, int, int]]] = {}
    for i, j, length in raw:
        rem = length
        off = 0
        while rem > 0:
            if rem <= PANEL_MAX_LINES:
                take = rem
            else:
                take = 3 if rem == 5 else PANEL_MAX_LINES
            if take >= 2:
                a, b = i + off, j + off
                # Keep occurrences disjoint; skip chunks that overlap a
                # previously aligned span in either occurrence.
                ok = True
                for start, items in chunks.items():
                    for ln, _other in items:
                        end = start + ln
                        if a < end and start < a + take:
                            ok = False
                        if b < end and start < b + take:
                            ok = False
                if ok:
                    chunks.setdefault(a, []).append((take, b))
                    chunks.setdefault(b, []).append((take, a))
            off += take
            rem -= take
    return {k: [(ln, other) for ln, other in v]
            for k, v in sorted(chunks.items())}


def _panel_groups(p_infos: list[dict]) -> list[list[dict]]:
    """Split input lines into consecutive panels (<= PANEL_MAX_LINES, section-aware).

    Exact repeated lyric spans of 2..4 lines get their own panel(s) of their
    exact length, so shorter complete cards stay visible and later occurrences
    can reuse earlier cards.  Non-repeat chunks use the existing section-aware
    2..4-line rule.  With no repeat span the grouping is unchanged.
    """
    if not p_infos:
        return []
    chunks = _repeat_span_chunks(p_infos)
    n = len(p_infos)
    groups: list[list[dict]] = []
    pos = 0
    while pos < n:
        if pos in chunks:
            length, _other = chunks[pos][0]
            length = min(length, n - pos)
            groups.append(p_infos[pos:pos + length])
            pos += length
            continue
        # Gather the non-repeat gap up to the next repeat span or section change.
        gap_start = pos
        pos += 1
        while pos < n and pos not in chunks:
            if p_infos[pos].get('section') != p_infos[pos - 1].get('section'):
                break
            pos += 1
        gap = p_infos[gap_start:pos]
        i = 0
        while len(gap) - i > PANEL_MAX_LINES:
            remain = len(gap) - i
            take = 3 if remain == 5 else PANEL_MAX_LINES
            groups.append(gap[i:i + take])
            i += take
        if i < len(gap):
            groups.append(gap[i:])
    return groups

def _panel_cache_key(targets: list[dict], scale_mode: str, target_key: str,
                     tiers, meter=None, scale_source: str = 'input',
                     seed: int = 0, excluded_refs=(), used_set=()) -> tuple:
    if isinstance(tiers, (list, tuple)):
        tkey = tuple(str(x).strip().upper() for x in tiers)
    elif tiers is None or tiers == '':
        tkey = None
    else:
        tkey = tuple(x.strip().upper() for x in str(tiers).split(',') if x.strip())
    return (tuple((int(t['line']), int(t['syllable_count'])) for t in targets),
            scale_mode, target_key, tkey, str(meter), scale_source,
            int(seed), tuple(sorted(str(x) for x in (excluded_refs or ()))),
            tuple(sorted(str(x) for x in (used_set or ()))))


def _build_phrase_cards(p_infos: list[dict], bank: R.Bank, *, scale_mode: str,
                        target_key: str, refs_dir: Path, tiers,
                        used_set: set[str], meter=None,
                        scale_source: str = 'input',
                        reading: dict | None = None,
                        seed: int = 0, excluded_refs=None) -> dict:
    panels_out = []
    answer_index = _instrument_answer_index(bank)
    cache = getattr(bank, '_ws_panel_cache', None)
    if not isinstance(cache, dict):
        cache = {}
        try:
            bank._ws_panel_cache = cache
        except Exception:  # noqa: BLE001
            cache = {}
    excluded_tuple = tuple(sorted(str(x) for x in (excluded_refs or ())))
    for pi, group in enumerate(_panel_groups(p_infos), start=1):
        targets = group
        cache_key = _panel_cache_key(targets, scale_mode, target_key, tiers,
                                     meter=meter, scale_source=scale_source,
                                     seed=seed, excluded_refs=excluded_tuple,
                                     used_set=used_set)
        cached = cache.get(cache_key)
        if cached is None:
            options, n_matching, pool_rule = _build_panel_pool(
                targets, bank, scale_mode=scale_mode, target_key=target_key,
                refs_dir=refs_dir, tiers=tiers, used_set=set(),
                meter=meter, scale_source=scale_source, answer_index=answer_index,
                seed=seed, excluded_refs=set(excluded_tuple))
            shortlist_ids = _select_panel_shortlist(options, seed=seed)
            cached = {
                'options': options,
                'n_matching_by_features': n_matching,
                'pool_rule': pool_rule,
                'shortlist_ids': shortlist_ids,
            }
            cache[cache_key] = cached
        options = copy.deepcopy(cached['options'])
        for opt in options:
            opt['already_used'] = opt.get('id') in used_set
            opt['panel_lines'] = [int(t['line']) for t in targets]
            for seg, tgt in zip(opt.get('segments') or [], targets):
                seg['target_line'] = int(tgt['line'])
                seg['required_melisma_extra'] = (
                    int(seg.get('n_notes') or 0) - int(tgt['syllable_count']))
        shortlist_ids = list(cached['shortlist_ids'])
        more_ids = [str(o.get('id')) for o in options
                    if str(o.get('id')) not in set(shortlist_ids)]
        panels_out.append({
            'panel': pi,
            'lines': [int(t['line']) for t in targets],
            'start_line': int(targets[0]['line']),
            'end_line': int(targets[-1]['line']),
            'n_lines': len(targets),
            'n_matching_by_features': cached['n_matching_by_features'],
            'n_options': len(options),
            'pool_limited': len(options) >= PANEL_POOL_LIMIT,
            'shortlist_ids': shortlist_ids,
            'more_ids': more_ids,
            'options': options,
        })
    if isinstance(reading, dict):
        _attach_panel_reuse(panels_out, p_infos, reading, used_set=used_set)
    return {
        'panel_pool_limit': PANEL_POOL_LIMIT,
        'shortlist_limit': PANEL_SHORTLIST_LIMIT,
        'pool_rule': PANEL_POOL_RULE,
        'shortlist_rule': PANEL_SHORTLIST_RULE,
        'label_definitions': LABEL_DEFS,
        'natural_start_note': (
            'natural_start_midi is the first mapped pitch of each segment under the header '
            'scale_map (diatonic uses the compiler mapping; chromatic legacy uses source pitch). '
            'It is a suggested register, changing phrase.start_midi is allowed; the worksheet '
            'never fills plan values.'),
        'answer_pick_rule': ANSWER_PICK_RULE,
        'answer_options_rule': ANSWER_OPTIONS_RULE,
        'answer_policy': ANSWER_POLICY,
        'panels': panels_out,
    }

def _cadence_row(c: dict, n_notes: int, reference_last, min_midi: int,
                 max_midi: int, used_set: set[str]) -> dict:
    feat = c.get('features') or {}
    steps = feat.get('steps')
    steps = list(steps) if isinstance(steps, list) else []
    k = len(steps) + 1
    valid_for_line = k <= n_notes
    segment = None
    final_pitch = None
    fits = None
    if reference_last is not None and valid_for_line:
        try:
            last_p = int(round(float(reference_last)))
        except (TypeError, ValueError):
            last_p = None
        if last_p is not None:
            seg = [0] * k
            seg[-1] = last_p
            for i in range(k - 2, -1, -1):
                seg[i] = seg[i + 1] - int(steps[i])
            segment = seg
            final_pitch = last_p
            fits = all(min_midi <= p <= max_midi for p in seg)
    return {
        'id': c.get('id'), 'type': c.get('unit_type'), 'tier': c.get('tier'),
        'score': c.get('score'),
        'why': _short_why(c),
        'steps': steps, 'covers_notes': k,
        'valid_for_line': valid_for_line,
        'resulting_segment': segment,
        'final_pitch': final_pitch,
        'segment_in_range': fits,
        'already_used': c.get('id') in used_set,
    }


def _line_params(ldoc: dict, idx: int, header: dict) -> dict:
    if not isinstance(ldoc, dict):
        raise WorksheetError(f'lines[{idx}] يجب أن يكون كائنًا.')
    line_no = _int_value(ldoc.get('line', idx + 1), f'lines[{idx}].line', minimum=1)
    lyrics = ldoc.get('lyrics', ldoc.get('text'))
    if not isinstance(lyrics, str) or not lyrics.strip():
        raise WorksheetError(f'line {line_no}: lyrics مطلوبة (نص عربي غير فارغ).')
    syllables = abclib.syllabify_tokens(lyrics)
    if not syllables:
        raise WorksheetError(f'line {line_no}: لا مقاطع في lyrics.')
    mel = ldoc.get('melisma')
    mel_count = ldoc.get('melisma_count')
    if mel is not None and mel_count is not None:
        raise WorksheetError(f'line {line_no}: استعمل melisma.positions أو melisma_count لا كليهما.')
    if mel is not None:
        tokens, positions, n_notes = PC._tokens_for_line(syllables, mel, line_no)
    else:
        if mel_count is None:
            extra = 0
        else:
            extra = _int_value(mel_count, f'line {line_no}: melisma_count', minimum=0)
        positions = []
        n_notes = len(syllables) + extra
        tokens = list(syllables) + ['_'] * extra
    prev = ldoc.get('prev_end_midi')
    if prev is not None:
        prev = _num_value(prev, f'line {line_no}: prev_end_midi')
    target_last = ldoc.get('target_last_midi')
    if target_last is not None:
        target_last = _num_value(target_last, f'line {line_no}: target_last_midi')
    section = str(ldoc.get('section') or header.get('default_section') or 'verse').strip() or 'verse'
    section = ' '.join(section.split())
    role = ldoc.get('role') or section
    energy = ldoc.get('energy')
    if energy is not None:
        energy = _num_value(energy, f'line {line_no}: energy')
        if not (0.0 <= energy <= 1.0):
            raise WorksheetError(f'line {line_no}: energy يجب أن يكون بين 0 و1.')
    line_used_raw = ldoc.get('used') or []
    if not isinstance(line_used_raw, list):
        raise WorksheetError(f'line {line_no}: used يجب أن تكون قائمة.')
    line_used = [str(x) for x in line_used_raw]
    return {
        'line': line_no, 'section': section, 'lyrics': lyrics,
        'syllables': syllables, 'tokens': tokens,
        'melisma_positions': positions, 'n_notes': n_notes,
        'role': role, 'energy': energy, 'prev_end_midi': prev,
        'target_last_midi': target_last, 'line_used': line_used,
        'shape': ldoc.get('shape'), 'entry': ldoc.get('entry'),
        'end_move': ldoc.get('end_move'), 'final_long': ldoc.get('final_long'),
        'melisma_end': ldoc.get('melisma_end'),
        'top': ldoc.get('top'),
        'tiers': ldoc.get('tiers'),
    }


def _bound_list(v, limit: int = 24):
    if isinstance(v, list) and len(v) > limit:
        return list(v[:limit]) + [f'... {len(v) - limit} more']
    return v


def _brief_row(row: dict) -> dict:
    out = {k: v for k, v in row.items() if k != 'fallback_alternative'}
    if row.get('fallback_alternative'):
        out['fallback_alternative'] = True
    out.pop('near_prev_starts', None)
    for k in ('template', 'preview_durs_16', 'preview_steps', 'mapped_preview_steps',
              'steps', 'resulting_segment'):
        if k in out:
            out[k] = _bound_list(out[k])
    return out


def _brief_report(rep: dict) -> dict:
    out = dict(rep)
    out['brief'] = True
    out['lines'] = []
    for line in rep.get('lines') or []:
        row = {k: line.get(k) for k in (
            'line', 'section', 'role', 'syllable_count', 'tokens_preview',
            'melisma_positions', 'n_notes', 'exact_preference',
            'cadence_preview_basis', 'preview_reference_last_pitch', 'notes')}
        for key in ('rhythm', 'contour', 'cadence', 'phrase'):
            row[key] = [_brief_row(r) for r in line.get(key) or []]
        out['lines'].append(row)
    return out


def _type_summary(rows: list[dict]) -> dict:
    if not rows:
        return {'n': 0, 'top_id': None, 'top_mode': None, 'top_score': None,
                'fallback_alternative_id': None}
    top = rows[0]
    out = {
        'n': len(rows),
        'top_id': top.get('id'),
        'top_mode': (top.get('fit') or {}).get('mode') if isinstance(top.get('fit'), dict) else None,
        'top_score': top.get('score'),
        'candidate_ids': [r.get('id') for r in rows],
        'fallback_alternative_id': next(
            (r.get('id') for r in rows if r.get('fallback_alternative')), None),
    }
    units = [r.get('total_note_units_16') for r in rows
             if isinstance(r.get('total_note_units_16'), (int, float))
             and not isinstance(r.get('total_note_units_16'), bool)]
    if units:
        out['top_total_note_units_16'] = units[0]
        out['candidate_total_note_units_16'] = units
    outs = [r.get('outside_target_scale_estimate') for r in rows
            if isinstance(r.get('outside_target_scale_estimate'), int)]
    if outs:
        out['top_outside_target_scale_estimate'] = outs[0]
        out['candidate_outside_target_scale_estimate'] = outs
    return out


def _summary_report(rep: dict) -> dict:
    lines = []
    for line in rep.get('lines') or []:
        lines.append({
            'line': line.get('line'),
            'section': line.get('section'),
            'role': line.get('role'),
            'syllable_count': line.get('syllable_count'),
            'n_notes': line.get('n_notes'),
            'melisma_positions': line.get('melisma_positions'),
            'tokens_preview': line.get('tokens_preview'),
            'exact_preference': line.get('exact_preference'),
            'rhythm': _type_summary(line.get('rhythm') or []),
            'contour': _type_summary(line.get('contour') or []),
            'cadence': _type_summary(line.get('cadence') or []),
            'phrase': _type_summary(line.get('phrase') or []),
        })
    out = {
        'version': rep.get('version'), 'tool': rep.get('tool'),
        'status': rep.get('status'), 'summary': True,
        'header': rep.get('header'), 'n_lines': len(lines), 'lines': lines,
    }
    header = rep.get('header') or {}
    if 'design_order' in header:
        out['design_order'] = header.get('design_order')
    pc = rep.get('phrase_cards') if isinstance(rep.get('phrase_cards'), dict) else None
    if pc:
        panels = []
        for panel in pc.get('panels') or []:
            opts = []
            for opt in panel.get('options') or []:
                opts.append({
                    'id': opt.get('id'),
                    'role': opt.get('role'),
                    'shape': opt.get('shape'),
                    'energy': opt.get('energy'),
                    'energy_label': opt.get('energy_label'),
                    'density': opt.get('density'),
                    'density_label': opt.get('density_label'),
                    'neighbour_share': opt.get('neighbour_share'),
                    'neighbour_label': opt.get('neighbour_label'),
                    'melisma_rate': opt.get('melisma_rate'),
                    'melisma_label': opt.get('melisma_label'),
                    'duration_profile': opt.get('duration_profile'),
                    'source_track_id': opt.get('source_track_id'),
                    'natural_starts': [sg.get('natural_start_midi')
                                       for sg in (opt.get('segments') or [])],
                    'shortlisted': opt.get('shortlisted'),
                    'why_shown': list(opt.get('why_shown') or []),
                    'answer': ({
                        'id': (opt.get('answer') or {}).get('id'),
                        'same_track': (opt.get('answer') or {}).get('same_track'),
                        'n_bars': (opt.get('answer') or {}).get('n_bars'),
                        'n_notes': (opt.get('answer') or {}).get('n_notes'),
                        'rest_share': (opt.get('answer') or {}).get('rest_share'),
                        'shape': (opt.get('answer') or {}).get('shape'),
                        'natural_start_midi': (opt.get('answer') or {}).get('natural_start_midi'),
                        'instrument_block': (opt.get('answer') or {}).get('instrument_block'),
                        'other_same_track_answer_ids': (
                            (opt.get('answer') or {}).get('other_same_track_answer_ids')),
                    } if isinstance(opt.get('answer'), dict) else None),
                    'answer_options': [
                        {
                            'id': a.get('id'),
                            'n_bars': a.get('n_bars'),
                            'n_notes': a.get('n_notes'),
                            'rest_share': a.get('rest_share'),
                            'trailing_rest_16': a.get('trailing_rest_16'),
                            'instrument_block': a.get('instrument_block'),
                        }
                        for a in (opt.get('answer_options') or [])
                    ],
                    'answer_reason': opt.get('answer_reason'),
                })
            reuse_opts = []
            for opt in panel.get('reuse_options') or []:
                reuse_opts.append({
                    'id': opt.get('id'),
                    'reuse_of_panel': opt.get('reuse_of_panel'),
                    'reuse_from_lines': opt.get('reuse_from_lines'),
                    'reuse_target_lines': opt.get('reuse_target_lines'),
                    'shortlisted': opt.get('shortlisted'),
                    'source_track_id': opt.get('source_track_id'),
                    'role': opt.get('role'),
                    'natural_starts': [sg.get('natural_start_midi')
                                       for sg in (opt.get('segments') or [])],
                })
            return_opts = []
            for opt in panel.get('return_options') or []:
                return_opts.append({
                    'id': opt.get('id'),
                    'return_of_panel': opt.get('return_of_panel'),
                    'return_from_lines': opt.get('return_from_lines'),
                    'return_target_lines': opt.get('return_target_lines'),
                    'return_trigger': opt.get('return_trigger'),
                    'shortlisted': opt.get('shortlisted'),
                    'source_track_id': opt.get('source_track_id'),
                    'role': opt.get('role'),
                    'natural_starts': [sg.get('natural_start_midi')
                                       for sg in (opt.get('segments') or [])],
                })
            panels.append({
                'panel': panel.get('panel'),
                'lines': panel.get('lines'),
                'n_options': panel.get('n_options'),
                'shortlist_ids': panel.get('shortlist_ids'),
                'more_ids': panel.get('more_ids'),
                'options': opts,
                'reuse_option_ids': panel.get('reuse_option_ids') or [],
                'reuse_shortlist_ids': panel.get('reuse_shortlist_ids') or [],
                'reuse_more_ids': panel.get('reuse_more_ids') or [],
                'reuse_of_panels': panel.get('reuse_of_panels') or [],
                'reuse_reason': panel.get('reuse_reason'),
                'reuse_options': reuse_opts,
                'return_option_ids': panel.get('return_option_ids') or [],
                'return_shortlist_ids': panel.get('return_shortlist_ids') or [],
                'return_more_ids': panel.get('return_more_ids') or [],
                'return_of_panels': panel.get('return_of_panels') or [],
                'return_reason': panel.get('return_reason'),
                'return_options': return_opts,
            })
        out['phrase_cards'] = {
            'panel_pool_limit': pc.get('panel_pool_limit'),
            'shortlist_limit': pc.get('shortlist_limit'),
            'answer_pick_rule': pc.get('answer_pick_rule'),
            'answer_options_rule': pc.get('answer_options_rule'),
            'answer_policy': pc.get('answer_policy'),
            'panels': panels,
        }
    if isinstance(rep.get('reading'), dict):
        out['reading'] = copy.deepcopy(rep.get('reading'))
    inst = rep.get('instrument')
    if isinstance(inst, dict):
        groups = []
        for g in inst.get('groups') or []:
            cands = g.get('candidates') or []
            groups.append({
                'role': g.get('role'),
                'n': len(cands),
                'candidate_ids': [c.get('id') for c in cands],
            })
        out['instrument'] = {
            'roles': inst.get('roles') or [],
            'n_candidates': inst.get('n_candidates', 0),
            'groups': groups,
            'notes': inst.get('notes') or [],
        }
    return out


CHOICE_SUMMARY_MAX_CHARS = 24000
CHOICE_SUMMARY_SHORTLIST = {
    'phrase': 1, 'rhythm': 1, 'contour': 1, 'cadence': 1,
}
_CHOICE_PREVIEW_LIMITS = (6, 4, 2, 0)


def _limit_preview(values, limit: int):
    if limit <= 0 or not isinstance(values, list):
        return None
    return list(values[:limit])


def _phrase_preview(row: dict, bank, limit: int):
    if limit <= 0 or bank is None:
        return None
    card = (getattr(bank, 'by_id', {}) or {}).get(row.get('id'))
    if not isinstance(card, dict):
        return None
    try:
        segs = PC._phrase_segments(card)
    except Exception:  # noqa: BLE001
        return None
    previews = []
    for seg in segs:
        pitches = seg.get('pitches') or []
        durs = seg.get('durs_16') or []
        previews.append([
            [int(pitches[i]), int(durs[i])]
            for i in range(min(limit, len(pitches), len(durs)))
        ])
    return previews or None


def _fmt_value(v) -> str:
    if v is None:
        return '-'
    if isinstance(v, bool):
        return '1' if v else '0'
    if isinstance(v, float):
        return f'{v:g}'
    if isinstance(v, (list, tuple)):
        return '[' + ','.join(_fmt_value(x) for x in v) + ']'
    return str(v)


def _fmt_range(v) -> str:
    if isinstance(v, (list, tuple)) and len(v) == 2:
        return f'{_fmt_value(v[0])}-{_fmt_value(v[1])}'
    return _fmt_value(v)


def _choice_candidate_line(kind: str, row: dict, bank, preview_limit: int) -> str:
    base = [str(row.get('id')), _fmt_value(row.get('tier'))]
    if row.get('already_used'):
        base.append('u=1')
    if kind == 'phrase':
        segs = ','.join(
            f"{s.get('segment')}:{s.get('n_notes')}/{s.get('n_syllables')}"
            f"{'+' if s.get('feasible_for_current_line') else '-'}"
            for s in (row.get('segments') or [])
        )
        base.extend([
            f'r={_fmt_value(row.get("role"))}',
            f'e={_fmt_value(row.get("energy"))}',
            f'k={_fmt_value(row.get("source_key"))}',
            f'f={",".join(str(x) for x in (row.get("feasible_for_line_segments") or []))}',
            f's={segs}',
        ])
        preview = _phrase_preview(row, bank, preview_limit)
        if preview:
            pv = ','.join(
                f'{p}:{d}' for seg in preview[:1] for p, d in seg
            )
            if pv:
                base.append(f'pv=[{pv}]')
    elif kind == 'rhythm':
        fit = row.get('fit') if isinstance(row.get('fit'), dict) else {}
        base.extend([
            f'fit={_fmt_value(fit.get("mode"))}',
            f'len={_fmt_value(row.get("source_len"))}/{_fmt_value(row.get("required_len"))}',
            f'units={_fmt_value(row.get("total_note_units_16"))}',
        ])
        preview = _limit_preview(row.get('preview_durs_16') or row.get('template'), preview_limit)
        if preview:
            base.append(f'pv={_fmt_value(preview)}')
    elif kind == 'contour':
        fit = row.get('fit') if isinstance(row.get('fit'), dict) else {}
        base.extend([
            f'fit={_fmt_value(fit.get("mode"))}',
            f'st={_fmt_value(row.get("steps_len"))}/{_fmt_value(row.get("required_steps"))}',
            f'rg={_fmt_range(row.get("legal_start_range"))}',
            f'nr={_fmt_value(row.get("nearest_to_prev"))}',
            f'ed={_fmt_range(row.get("end_pitch_range"))}',
            f'o={_fmt_value(row.get("outside_target_scale_estimate"))}',
        ])
        preview = _limit_preview(
            row.get('mapped_preview_steps') if row.get('mapped_preview_steps') is not None
            else row.get('preview_steps'), preview_limit)
        if preview:
            base.append(f'pv={_fmt_value(preview)}')
    else:  # cadence
        base.extend([
            f'cv={_fmt_value(row.get("covers_notes"))}',
            f'v={_fmt_value(row.get("valid_for_line"))}',
            f'f={_fmt_value(row.get("final_pitch"))}',
            f'ir={_fmt_value(row.get("segment_in_range"))}',
        ])
        preview = _limit_preview(row.get('resulting_segment'), preview_limit)
        if preview:
            base.append(f'seg={_fmt_value(preview)}')
    return '    - ' + ' '.join(base)


def _answer_opts_summary(opt: dict, *, detail: bool = True,
                         include_block: bool = True) -> str | None:
    answers = [a for a in (opt.get('answer_options') or []) if isinstance(a, dict)]
    if len(answers) < 2:
        return None
    rows = []
    for a in answers:
        row = {'id': a.get('id'), 'bars': a.get('n_bars'), 'tr': a.get('trailing_rest_16')}
        if detail:
            row.update({
                'notes': a.get('n_notes'),
                'rest': a.get('rest_share'),
                'shape': a.get('shape'),
                'nat': a.get('natural_start_midi'),
            })
        if include_block:
            row['ins_block'] = a.get('instrument_block')
        rows.append(row)
    return json.dumps(rows, ensure_ascii=False, separators=(',', ':'))


def _answer_opts_compact(opt: dict) -> str | None:
    answers = [a for a in (opt.get('answer_options') or []) if isinstance(a, dict)]
    if len(answers) < 2:
        return None
    parts = []
    for a in answers[1:]:
        parts.append(
            f"{_fmt_value(a.get('n_bars'))}:{_fmt_value(a.get('id'))}:"
            f"{_fmt_value(a.get('natural_start_midi'))}:{_fmt_value(a.get('trailing_rest_16'))}")
    return ','.join(parts) or None


def _panel_option_line(opt: dict, preview_limit: int, show_why: bool = True,
                       include_answer_opts: bool = True) -> str:
    segs = opt.get('segments') or []
    seg_bits = []
    for sg in segs:
        seg_bits.append(
            f"{sg.get('segment')}:{sg.get('n_notes')}/{sg.get('source_n_syllables')}"
            f"+{sg.get('required_melisma_extra')}"
        )
    starts = [sg.get('natural_start_midi') for sg in segs]
    base = [
        '    - ' + str(opt.get('id')),
        't=' + _fmt_value(opt.get('tier')),
    ]
    if opt.get('already_used'):
        base.append('u=1')
    base.extend([
        'src=' + _fmt_value(opt.get('source_track_id')),
        'r=' + _fmt_value(opt.get('role')),
        'rl=' + _fmt_value(opt.get('role_label')),
        'sh=' + _fmt_value(opt.get('shape')),
        'shl=' + _fmt_value(opt.get('shape_label')),
        'e=' + _fmt_value(opt.get('energy')),
        'el=' + _fmt_value(opt.get('energy_label')),
        'den=' + _fmt_value(opt.get('density')),
        'dl=' + _fmt_value(opt.get('density_label')),
        'nb=' + _fmt_value(opt.get('neighbour_share')),
        'nl=' + _fmt_value(opt.get('neighbour_label')),
        'dn=' + _fmt_value((opt.get('duration_profile') or {}).get('n_notes')),
        'sn=' + _fmt_value((opt.get('duration_profile') or {}).get('short16_share')),
        'md=' + _fmt_value((opt.get('duration_profile') or {}).get('median_dur_16')),
        'mel=' + _fmt_value(opt.get('melisma_rate')),
        'ml=' + _fmt_value(opt.get('melisma_label')),
        'k=' + _fmt_value(opt.get('source_key')),
        'n=' + _fmt_value(opt.get('n_lines')),
        's=' + ','.join(seg_bits),
        'f=1',
        'nat=' + _fmt_value(starts),
    ])
    if preview_limit > 0 and segs:
        preview = []
        sg = segs[0]
        for p, d in zip((sg.get('pitches') or [])[:preview_limit],
                        (sg.get('durs_16') or [])[:preview_limit]):
            preview.append(f'{p}:{d}')
        if preview:
            base.append('pv=[' + ','.join(preview) + ']')
    ans = opt.get('answer')
    if isinstance(ans, dict):
        block = ans.get('instrument_block')
        if isinstance(block, dict):
            base.append('ins_block=' + json.dumps(block, ensure_ascii=False, separators=(',', ':')))
        base.extend([
            'ans=' + _fmt_value(ans.get('id')),
            'ans_after=' + _fmt_value(ans.get('placement_after_line')),
            'ans_bars=' + _fmt_value(ans.get('n_bars')),
            'ans_notes=' + _fmt_value(ans.get('n_notes')),
            'ans_rests=' + _fmt_value(ans.get('n_rests')),
            'ans_rest=' + _fmt_value(ans.get('rest_share')),
            'ans_tr=' + _fmt_value(ans.get('trailing_rest_16')),
            'ans_shape=' + _fmt_value(ans.get('shape')),
            'ans_nat=' + _fmt_value(ans.get('natural_start_midi')),
            'ans_other=' + _fmt_value(ans.get('other_same_track_answer_ids')),
        ])
        opts_txt = _answer_opts_summary(opt) if include_answer_opts else None
        if opts_txt:
            base.append('ans_opts=' + opts_txt)
    else:
        base.append('ans=-')
        base.append('ans_reason=' + _fmt_value(opt.get('answer_reason')))
    if opt.get('reuse_of_panel') is not None:
        base.extend([
            'reuse_from=' + _fmt_value(opt.get('reuse_of_panel')),
            'reuse_lines=' + _fmt_value(opt.get('reuse_target_lines')),
        ])
    if opt.get('return_of_panel') is not None:
        base.extend([
            'return_from=' + _fmt_value(opt.get('return_of_panel')),
            'return_lines=' + _fmt_value(opt.get('return_target_lines')),
        ])
    if show_why:
        base.append('why=' + ';'.join(opt.get('why_shown') or []) or 'why=-')
    return ' '.join(base)


def _panel_option_line_compact(opt: dict, level: int = 1) -> str:
    """Short option line used only when full --more text would exceed the cap."""
    segs = opt.get('segments') or []
    seg_bits = ','.join(
        f"{sg.get('segment')}:{sg.get('n_notes')}/{sg.get('source_n_syllables')}"
        f"+{sg.get('required_melisma_extra')}" for sg in segs)
    starts = [sg.get('natural_start_midi') for sg in segs]
    bits = ['    - ' + str(opt.get('id')), 't=' + _fmt_value(opt.get('tier'))]
    if level <= 2:
        bits.append('src=' + _fmt_value(opt.get('source_track_id')))
    bits.extend([
        'r=' + _fmt_value(opt.get('role')),
        'sh=' + _fmt_value(opt.get('shape')),
        'e=' + _fmt_value(opt.get('energy')),
        'den=' + _fmt_value(opt.get('density')),
        'nb=' + _fmt_value(opt.get('neighbour_share')),
        'dn=' + _fmt_value((opt.get('duration_profile') or {}).get('n_notes')),
        'sn=' + _fmt_value((opt.get('duration_profile') or {}).get('short16_share')),
        'md=' + _fmt_value((opt.get('duration_profile') or {}).get('median_dur_16')),
        'mel=' + _fmt_value(opt.get('melisma_rate')),
    ])
    if level == 1:
        bits.extend([
            'k=' + _fmt_value(opt.get('source_key')),
            'n=' + _fmt_value(opt.get('n_lines')),
            's=' + seg_bits,
        ])
    bits.append('nat=' + _fmt_value(starts))
    if opt.get('reuse_of_panel') is not None:
        bits.extend([
            'reuse_from=' + _fmt_value(opt.get('reuse_of_panel')),
            'reuse_lines=' + _fmt_value(opt.get('reuse_target_lines')),
        ])
    if opt.get('return_of_panel') is not None:
        bits.extend([
            'return_from=' + _fmt_value(opt.get('return_of_panel')),
            'return_lines=' + _fmt_value(opt.get('return_target_lines')),
        ])
    ans = opt.get('answer')
    if isinstance(ans, dict):
        block = ans.get('instrument_block')
        if level == 1 and isinstance(block, dict):
            bits.append('ins_block=' + json.dumps(block, ensure_ascii=False, separators=(',', ':')))
        bits.extend([
            'ans=' + _fmt_value(ans.get('id')),
            'ans_after=' + _fmt_value(ans.get('placement_after_line')),
            'ans_bars=' + _fmt_value(ans.get('n_bars')),
        ])
        if level == 1:
            bits.extend([
                'ans_notes=' + _fmt_value(ans.get('n_notes')),
                'ans_rests=' + _fmt_value(ans.get('n_rests')),
            ])
        bits.extend([
            'ans_rest=' + _fmt_value(ans.get('rest_share')),
            'ans_tr=' + _fmt_value(ans.get('trailing_rest_16')),
            'ans_shape=' + _fmt_value(ans.get('shape')),
            'ans_nat=' + _fmt_value(ans.get('natural_start_midi')),
        ])
        if level == 1:
            bits.append('ans_other=' + _fmt_value(
                ans.get('other_same_track_answer_ids')))
        else:
            other = ans.get('other_same_track_answer_ids') or []
            bits.append('ans_other_n=' + str(len(other)))
        opts_txt = _answer_opts_summary(opt, detail=(level == 1),
                                        include_block=(level == 1))
        if opts_txt:
            bits.append('ans_opts=' + opts_txt)
    else:
        bits.append('ans=-')
        if level <= 2:
            bits.append('ans_reason=' + _fmt_value(opt.get('answer_reason')))
    if level <= 3 or opt.get('why_shown'):
        bits.append('why=' + (';'.join(opt.get('why_shown') or []) or '-'))
    return ' '.join(bits)


def _choice_summary_report(rep: dict, bank=None, *, max_chars: int = CHOICE_SUMMARY_MAX_CHARS,
                            show_more: bool = False) -> str:
    """Bounded text choice summary: full fields for a shortlist, IDs for the rest."""
    def _option_ref(opt: dict | None, fallback_id=None) -> str:
        oid = str((opt or {}).get('id') if (opt or {}).get('id') is not None else fallback_id)
        ans = (opt or {}).get('answer')
        if isinstance(ans, dict) and ans.get('id'):
            return oid + '>' + str(ans.get('id'))
        return oid

    def build(preview_limit: int, compact: int = 0,
              include_answer_opts: bool = True) -> str:
        header = rep.get('header') or {}
        out = [
            f"# choice summary (read-only; full worksheet in --out); cap={CHOICE_SUMMARY_MAX_CHARS}",
            '# P/R/C/D=phrase/rhythm/contour/cadence; 2nd token=tier; u=1 used; '
            'fit trim/tile=preview only (plan strict/cycle/explicit)',
            '# fields: P r=role e=energy k=key f=feasible s=seg(n/syl+/-) pv(first-seg midi:dur); '
            'R len=src/req units pv; C st=src/req rg=near ed=out pv; D cv v f ir seg',
            '# card duration raw facts: dn=notes sn=share(durs_16<=1) md=median(durs_16); '
            'display-only, no threshold/ranking/warning',
            '# more/reuse_more lists option ids; id>ans attaches that option\'s answer id; '
            'ans_opts lists up to three distinct-length optional answers with ready ins_block',
            '# header: '
            f"meter={_fmt_value(header.get('meter'))} key={_fmt_value(header.get('key'))} "
            f"scale_map={_fmt_value(header.get('scale_map'))} "
            f"scale_map_source={_fmt_value(header.get('scale_map_source'))} "
            f"bpm={_fmt_value(header.get('bpm'))} "
            f"seed={_fmt_value(header.get('seed'))} "
            f"excluded_refs={_fmt_value(header.get('excluded_refs'))} "
            f"design_order={_fmt_value(header.get('design_order'))}",
            f"# lines={len(rep.get('lines') or [])} status={_fmt_value(rep.get('status'))}",
        ]
        if header.get('scale_map_source') == 'default_legacy':
            out.append('# note: input had no scale_map; previews use legacy chromatic default '
                       '(copy scale_map from the plan into lines.json)')
        reading = rep.get('reading') if isinstance(rep.get('reading'), dict) else None
        if reading:
            cues = []
            for cue in ('design_order', 'climax_line', 'calm_line'):
                if cue in reading and reading.get(cue) is not None:
                    cues.append(f'{cue}={_fmt_value(reading.get(cue))}')
            if cues:
                out.append('# reading cues (display-only): ' + ' '.join(cues))
            sr = reading.get('sections_roles') or []
            if sr:
                out.append('# literal sections/roles: ' + ' '.join(
                    f"L{_fmt_value(r.get('line'))}={_fmt_value(r.get('section'))}/"
                    f"{_fmt_value(r.get('role'))}" for r in sr))
            rgs = reading.get('repeat_groups') or []
            if rgs:
                for g in rgs:
                    out.append(
                        f"# repeat group {_fmt_value(g.get('group'))} "
                        f"lines={_fmt_value(g.get('lines'))} "
                        f"lyrics={_fmt_value(g.get('lyrics'))} "
                        'opportunity=return/reuse opportunity; reusing the earlier whole '
                        'card in order or choosing a new card is equally valid'
                    )
            else:
                out.append('# repeat groups=- (no exact repeated lyric lines)')
            for ro in reading.get('return_opportunities') or []:
                out.append(
                    f"# section return opportunity panel={_fmt_value(ro.get('panel'))} "
                    f"lines={_fmt_value(ro.get('lines'))} "
                    f"trigger={_fmt_value(ro.get('trigger'))} "
                    f"source_panels={_fmt_value(ro.get('source_panels'))} options="
                    f"{','.join(str(x) for x in (ro.get('option_ids') or [])) or '-'}; "
                    'reusing an earlier whole card or choosing a new card is equally valid')
            out.append('# reading policy: literal tags; reuse and new-card paths both valid; '
                       'nothing forced or invented')
        pc = rep.get('phrase_cards') if isinstance(rep.get('phrase_cards'), dict) else None
        if pc:
            out.append(
                '# phrase cards: complete cards over consecutive lines; shortlist options show '
                'why=why_shown; descriptions are display-only, not filters or ranking. '
                'natural start nat= is the mapped first pitch (suggested register; changing it is allowed).'
            )
            out.append(
                f"# pool_limit={_fmt_value(pc.get('panel_pool_limit'))} "
                f"shortlist_limit={_fmt_value(pc.get('shortlist_limit'))} "
                f"panels={len(pc.get('panels') or [])}; --more prints every pooled option"
            )
            out.append(
                '# answer ans= is the shortest optional same-track same-meter answer card shown '
                'after the panel last line; ans=- means no same-track answer available. '
                'ans_opts (when present) lists up to three distinct-length optional answers '
                '(short/middle/long), each with its own ready ins_block; pick one or none. '
                'ins_block is the exact entry to copy into "instrument" in choices.json if wanted '
                '(omission is valid); the worksheet never writes instrument. '
                'Handover after any instrument block before singing: ans_tr>0 (or tr>0 on an '
                'instrument row) already ends in a rest; otherwise set entry_rest_16>0 on the '
                'next sung line (block before_line:N -> line N, block after_line:N -> line N+1); '
                'length is the writer\'s musical decision.'
            )
            for panel in pc.get('panels') or []:
                opts = panel.get('options') or []
                by_id = {str(o.get('id')): o for o in opts}
                lines_txt = ','.join(str(x) for x in (panel.get('lines') or []))
                short_ids = list(panel.get('shortlist_ids') or [])
                more_ids = list(panel.get('more_ids') or [])
                out.append(
                    f"PANEL {_fmt_value(panel.get('panel'))} lines={lines_txt} "
                    f"n={_fmt_value(panel.get('n_options'))} "
                    f"matching={_fmt_value(panel.get('n_matching_by_features'))} "
                    f"pool_limited={_fmt_value(panel.get('pool_limited'))}"
                )
                show_ids = ([str(o.get('id')) for o in opts] if show_more else short_ids)
                for oid in show_ids:
                    opt = by_id.get(str(oid))
                    if opt is not None:
                        out.append(_panel_option_line_compact(opt, compact) if compact
                                   else _panel_option_line(
                                       opt, preview_limit, show_why=True,
                                       include_answer_opts=include_answer_opts))
                if not show_more and more_ids:
                    out.append('  more[%d]=%s' % (
                        len(more_ids),
                        ','.join(_option_ref(by_id.get(str(x)), x) for x in more_ids)))
                reuse_opts = panel.get('reuse_options') or []
                if reuse_opts:
                    rby = {str(o.get('id')): o for o in reuse_opts}
                    rshort = [str(x) for x in (panel.get('reuse_shortlist_ids') or [])]
                    rmore = [str(x) for x in (panel.get('reuse_more_ids') or [])]
                    out.append(
                        '  REUSE earlier panel cards: from_panels='
                        + _fmt_value(panel.get('reuse_of_panels'))
                        + ' lines=' + _fmt_value(panel.get('reuse_target_lines')
                                                 if panel.get('reuse_target_lines') is not None
                                                 else (reuse_opts[0].get('reuse_target_lines')))
                        + '; reuse whole card in order or choose a new card, both valid'
                    )
                    rids = ([str(o.get('id')) for o in reuse_opts] if show_more
                            else (rshort or rmore[:1]))
                    for rid in rids:
                        ropt = rby.get(rid)
                        if ropt is not None:
                            out.append(_panel_option_line_compact(ropt, compact) if compact
                                       else _panel_option_line(
                                           ropt, preview_limit, show_why=True,
                                           include_answer_opts=include_answer_opts))
                    if not show_more:
                        shown_r = set(str(x) for x in rids)
                        rmore_show = [str(o.get('id')) for o in reuse_opts
                                      if str(o.get('id')) not in shown_r]
                        if rmore_show:
                            out.append('  reuse_more[%d]=%s' % (
                                len(rmore_show),
                                ','.join(_option_ref(rby.get(str(x)), x)
                                         for x in rmore_show)))
                return_opts = panel.get('return_options') or []
                if return_opts:
                    tby = {str(o.get('id')): o for o in return_opts}
                    tshort = [str(x) for x in (panel.get('return_shortlist_ids') or [])]
                    tmore = [str(x) for x in (panel.get('return_more_ids') or [])]
                    out.append(
                        '  RETURN section opportunity: from_panels='
                        + _fmt_value(panel.get('return_of_panels'))
                        + ' lines=' + _fmt_value(return_opts[0].get('return_target_lines'))
                        + '; reuse whole card in order or choose a new card, both valid'
                    )
                    tids = ([str(o.get('id')) for o in return_opts] if show_more
                            else (tshort or tmore[:1]))
                    for tid in tids:
                        topt = tby.get(tid)
                        if topt is not None:
                            out.append(_panel_option_line_compact(topt, compact) if compact
                                       else _panel_option_line(
                                           topt, preview_limit, show_why=True,
                                           include_answer_opts=include_answer_opts))
                    if not show_more:
                        shown_t = set(str(x) for x in tids)
                        tmore_show = [str(o.get('id')) for o in return_opts
                                      if str(o.get('id')) not in shown_t]
                        if tmore_show:
                            out.append('  return_more[%d]=%s' % (
                                len(tmore_show),
                                ','.join(_option_ref(tby.get(str(x)), x)
                                         for x in tmore_show)))
        for line in rep.get('lines') or []:
            exact = line.get('exact_preference') or {}
            mel = line.get('melisma_positions') or []
            out.append(
                f"L{_fmt_value(line.get('line'))} {_fmt_value(line.get('section'))}/{_fmt_value(line.get('role'))} "
                f"syl={_fmt_value(line.get('syllable_count'))} n={_fmt_value(line.get('n_notes'))} "
                f"mel={_fmt_value(mel) if mel else '-'} "
                f"ex={_fmt_value(exact.get('rhythm'))},{_fmt_value(exact.get('contour'))}"
            )
            for kind, label in (('phrase', 'P'), ('rhythm', 'R'), ('contour', 'C'), ('cadence', 'D')):
                rows = line.get(kind) or []
                limit = CHOICE_SUMMARY_SHORTLIST.get(kind, 1)
                shown = rows[:limit]
                rest = rows[limit:]
                out.append(f'  {label}{len(rows)}')
                if kind == 'phrase' and pc is not None:
                    if rows:
                        out.append('   ids=' + ','.join(str(r.get('id')) for r in rows))
                    continue
                for row in shown:
                    out.append(_choice_candidate_line(kind, row, bank, preview_limit))
                if rest:
                    out.append('   + ' + ','.join(str(r.get('id')) for r in rest))
        inst = rep.get('instrument')
        if isinstance(inst, dict):
            out.append(
                f"# instrument (opt-in) roles={_fmt_value(inst.get('roles'))} "
                f"n={_fmt_value(inst.get('n_candidates'))}"
            )
            out.append('# I<role> count; fields: id tier bars meter key n range shape entry tr score')
            out.append('# ' + HANDOVER_NOTE)
            for g in inst.get('groups') or []:
                cands = g.get('candidates') or []
                out.append(f"I {_fmt_value(g.get('role'))} {len(cands)}")
                for row in cands:
                    out.append(
                        f"    - {_fmt_value(row.get('id'))} {_fmt_value(row.get('tier'))} "
                        f"bars={_fmt_value(row.get('n_bars'))} {_fmt_value(row.get('meter'))} "
                        f"key={_fmt_value(row.get('key'))} n={_fmt_value(row.get('n_notes'))} "
                        f"rg={_fmt_value(row.get('range_semitones'))} sh={_fmt_value(row.get('shape'))} "
                        f"en={_fmt_value(row.get('entry'))} tr={_fmt_value(row.get('trailing_rest_16'))} "
                        f"sc={_fmt_value(row.get('score'))}"
                    )
        return '\n'.join(out) + '\n'

    def build_fallback(fact_level: int = 1, include_answer_opts: bool = True) -> str:
        """ID-complete fallback that keeps compact facts for shortlisted/reuse options.

        fact_level 0 = pure ID index, 1 = compact facts for shortlist + reuse
        shortlist, 2 = same with fewer fields.  The pure index remains the last
        resort when even one compact fact line per shortlisted option cannot fit.
        """
        header = rep.get('header') or {}
        if fact_level <= 0:
            out = [
                f"# choice summary (read-only; full worksheet in --out); cap={CHOICE_SUMMARY_MAX_CHARS}",
                '# minimal id index: normal/compact summary exceeded the cap; details and previews omitted to stay under the cap; full worksheet stays in --out worksheet.json (use --lines/--more for details)',
                '# *shortlisted=1; id>ans = option id and optional attached answer id',
            ]
        else:
            out = [
                f"# choice summary (read-only; full worksheet in --out); cap={CHOICE_SUMMARY_MAX_CHARS}",
                '# shortened to stay under the cap: compact facts for shortlisted/reuse options and answers, then all IDs; full details/previews stay in --out worksheet.json (use --lines/--more for details)',
                '# facts are display-only (no threshold/ranking/automatic choice); *shortlisted=1; id>ans = option id and optional attached answer id'
                + ('; ans_opts=additional answer bars:id:nat:tr (ready blocks in full worksheet)'
                   if include_answer_opts else ''),
            ]

        def fact_line(opt: dict) -> str:
            segs = opt.get('segments') or []
            starts = [sg.get('natural_start_midi') for sg in segs]
            bits = [
                '    - ' + str(opt.get('id')),
                'r=' + _fmt_value(opt.get('role')),
                'sh=' + _fmt_value(opt.get('shape')),
                'e=' + _fmt_value(opt.get('energy')),
            ]
            if fact_level >= 1:
                bits.extend([
                    'den=' + _fmt_value(opt.get('density')),
                    'nb=' + _fmt_value(opt.get('neighbour_share')),
                ])
            bits.extend([
                'dn=' + _fmt_value((opt.get('duration_profile') or {}).get('n_notes')),
                'sn=' + _fmt_value((opt.get('duration_profile') or {}).get('short16_share')),
                'md=' + _fmt_value((opt.get('duration_profile') or {}).get('median_dur_16')),
                'mel=' + _fmt_value(opt.get('melisma_rate')),
                'nat=' + _fmt_value(starts),
            ])
            ans = opt.get('answer')
            if isinstance(ans, dict):
                bits.extend([
                    'ans=' + _fmt_value(ans.get('id')),
                    'ans_after=' + _fmt_value(ans.get('placement_after_line')),
                    'ans_bars=' + _fmt_value(ans.get('n_bars')),
                    'ans_rest=' + _fmt_value(ans.get('rest_share')),
                    'ans_tr=' + _fmt_value(ans.get('trailing_rest_16')),
                    'ans_nat=' + _fmt_value(ans.get('natural_start_midi')),
                ])
                if include_answer_opts and opt.get('reuse_of_panel') is None:
                    opts_txt = _answer_opts_compact(opt)
                    if opts_txt:
                        bits.append('ans_opts=' + opts_txt)
            else:
                bits.append('ans=-')
            if opt.get('reuse_of_panel') is not None:
                bits.extend([
                    'reuse_from=' + _fmt_value(opt.get('reuse_of_panel')),
                    'reuse_lines=' + _fmt_value(opt.get('reuse_target_lines')),
                ])
            if opt.get('return_of_panel') is not None:
                bits.extend([
                    'return_from=' + _fmt_value(opt.get('return_of_panel')),
                    'return_lines=' + _fmt_value(opt.get('return_target_lines')),
                ])
            return ' '.join(bits)

        out.append(
            '# header: '
            f"meter={_fmt_value(header.get('meter'))} key={_fmt_value(header.get('key'))} "
            f"scale_map={_fmt_value(header.get('scale_map'))} "
            f"bpm={_fmt_value(header.get('bpm'))} "
            f"seed={_fmt_value(header.get('seed'))} "
            f"excluded_refs={_fmt_value(header.get('excluded_refs'))} "
            f"design_order={_fmt_value(header.get('design_order'))}")
        out.append(f"# lines={len(rep.get('lines') or [])} status={_fmt_value(rep.get('status'))}")
        reading = rep.get('reading') if isinstance(rep.get('reading'), dict) else None
        if reading:
            out.append('# reading: literal tags; reuse and new-card paths both valid')
            rgs = reading.get('repeat_groups') or []
            if rgs:
                for g in rgs:
                    out.append(
                        f"# repeat group {_fmt_value(g.get('group'))} "
                        f"lines={_fmt_value(g.get('lines'))} (reuse optional)")
            else:
                out.append('# repeat groups=-')
            for ro in reading.get('return_opportunities') or []:
                out.append(
                    f"# section return opportunity panel={_fmt_value(ro.get('panel'))} "
                    f"lines={_fmt_value(ro.get('lines'))} "
                    f"trigger={_fmt_value(ro.get('trigger'))} "
                    f"options={','.join(str(x) for x in (ro.get('option_ids') or [])) or '-'}")
        pc = rep.get('phrase_cards') if isinstance(rep.get('phrase_cards'), dict) else None
        if pc:
            out.append(
                f"# panels={len(pc.get('panels') or [])} "
                f"pool_limit={_fmt_value(pc.get('panel_pool_limit'))} "
                f"shortlist_limit={_fmt_value(pc.get('shortlist_limit'))}")
            for panel in pc.get('panels') or []:
                opts = panel.get('options') or []
                short_ids = [str(x) for x in (panel.get('shortlist_ids') or [])]
                short_set = set(short_ids)
                by_id = {str(o.get('id')): o for o in opts}
                lines_txt = ','.join(str(x) for x in (panel.get('lines') or []))
                out.append(
                    f"PANEL {_fmt_value(panel.get('panel'))} lines={lines_txt} "
                    f"n={_fmt_value(panel.get('n_options'))} "
                    f"matching={_fmt_value(panel.get('n_matching_by_features'))}")
                if fact_level > 0:
                    for oid in short_ids:
                        opt = by_id.get(oid)
                        if opt is not None:
                            out.append(fact_line(opt))
                refs = []
                for opt in opts:
                    ref = _option_ref(opt)
                    if str(opt.get('id')) in short_set:
                        ref = '*' + ref
                    refs.append(ref)
                if refs:
                    out.append('  options=' + ','.join(refs))
                reuse_opts = panel.get('reuse_options') or []
                if reuse_opts:
                    rby = {str(o.get('id')): o for o in reuse_opts}
                    rshort = [str(x) for x in (panel.get('reuse_shortlist_ids') or [])]
                    rshort_set = set(rshort)
                    out.append(
                        '  REUSE from_panels='
                        + _fmt_value(panel.get('reuse_of_panels'))
                        + ' lines=' + _fmt_value(
                            panel.get('reuse_target_lines')
                            if panel.get('reuse_target_lines') is not None
                            else reuse_opts[0].get('reuse_target_lines')))
                    if fact_level > 0:
                        fact_ids = rshort if fact_level >= 2 else [
                            str(o.get('id')) for o in reuse_opts]
                        for rid in fact_ids:
                            ropt = rby.get(rid)
                            if ropt is not None:
                                out.append(fact_line(ropt))
                    rrefs = []
                    for opt in reuse_opts:
                        ref = _option_ref(opt)
                        if str(opt.get('id')) in rshort_set:
                            ref = '*' + ref
                        rrefs.append(ref)
                    out.append('  reuse_options=' + ','.join(rrefs))
                return_opts = panel.get('return_options') or []
                if return_opts:
                    tby = {str(o.get('id')): o for o in return_opts}
                    tshort = [str(x) for x in (panel.get('return_shortlist_ids') or [])]
                    tshort_set = set(tshort)
                    out.append(
                        '  RETURN from_panels='
                        + _fmt_value(panel.get('return_of_panels'))
                        + ' lines=' + _fmt_value(return_opts[0].get('return_target_lines')))
                    if fact_level > 0:
                        fact_ids = tshort if fact_level >= 2 else [
                            str(o.get('id')) for o in return_opts]
                        for tid in fact_ids:
                            topt = tby.get(tid)
                            if topt is not None:
                                out.append(fact_line(topt))
                    trefs = []
                    for opt in return_opts:
                        ref = _option_ref(opt)
                        if str(opt.get('id')) in tshort_set:
                            ref = '*' + ref
                        trefs.append(ref)
                    out.append('  return_options=' + ','.join(trefs))
        for line in rep.get('lines') or []:
            out.append(
                f"L{_fmt_value(line.get('line'))} "
                f"{_fmt_value(line.get('section'))}/{_fmt_value(line.get('role'))} "
                f"syl={_fmt_value(line.get('syllable_count'))} n={_fmt_value(line.get('n_notes'))}")
            for kind, label in (('phrase', 'P'), ('rhythm', 'R'),
                                ('contour', 'C'), ('cadence', 'D')):
                rows = line.get(kind) or []
                if rows:
                    out.append(f"  {label}=" + ','.join(str(r.get('id')) for r in rows))
        inst = rep.get('instrument')
        if isinstance(inst, dict):
            out.append(
                f"# instrument (opt-in) roles={_fmt_value(inst.get('roles'))} "
                f"n={_fmt_value(inst.get('n_candidates'))}")
            for g in inst.get('groups') or []:
                ids = [str(c.get('id')) for c in (g.get('candidates') or [])]
                out.append(f"I {_fmt_value(g.get('role'))}=" + ','.join(ids))
        return '\n'.join(out) + '\n'

    def build_minimal() -> str:
        """Deterministic ID-complete fallback when normal/compact summaries exceed the cap."""
        header = rep.get('header') or {}
        out = [
            f"# choice summary (read-only; full worksheet in --out); cap={CHOICE_SUMMARY_MAX_CHARS}",
            '# minimal id index: normal/compact summary exceeded the cap; details and previews omitted to stay under the cap; full worksheet stays in --out worksheet.json (use --lines/--more for details)',
            '# *shortlisted=1; id>ans = option id and optional attached answer id',
        ]
        out.append(
            '# header: '
            f"meter={_fmt_value(header.get('meter'))} key={_fmt_value(header.get('key'))} "
            f"scale_map={_fmt_value(header.get('scale_map'))} "
            f"bpm={_fmt_value(header.get('bpm'))} "
            f"seed={_fmt_value(header.get('seed'))} "
            f"excluded_refs={_fmt_value(header.get('excluded_refs'))} "
            f"design_order={_fmt_value(header.get('design_order'))}")
        out.append(f"# lines={len(rep.get('lines') or [])} status={_fmt_value(rep.get('status'))}")
        reading = rep.get('reading') if isinstance(rep.get('reading'), dict) else None
        if reading:
            out.append('# reading: literal tags; reuse and new-card paths both valid')
            rgs = reading.get('repeat_groups') or []
            if rgs:
                for g in rgs:
                    out.append(
                        f"# repeat group {_fmt_value(g.get('group'))} "
                        f"lines={_fmt_value(g.get('lines'))} (reuse optional)")
            else:
                out.append('# repeat groups=-')
            for ro in reading.get('return_opportunities') or []:
                out.append(
                    f"# section return opportunity panel={_fmt_value(ro.get('panel'))} "
                    f"lines={_fmt_value(ro.get('lines'))} "
                    f"trigger={_fmt_value(ro.get('trigger'))} "
                    f"options={','.join(str(x) for x in (ro.get('option_ids') or [])) or '-'}")
        pc = rep.get('phrase_cards') if isinstance(rep.get('phrase_cards'), dict) else None
        if pc:
            out.append(
                f"# panels={len(pc.get('panels') or [])} "
                f"pool_limit={_fmt_value(pc.get('panel_pool_limit'))} "
                f"shortlist_limit={_fmt_value(pc.get('shortlist_limit'))}")
            for panel in pc.get('panels') or []:
                opts = panel.get('options') or []
                short_ids = {str(x) for x in (panel.get('shortlist_ids') or [])}
                lines_txt = ','.join(str(x) for x in (panel.get('lines') or []))
                out.append(
                    f"PANEL {_fmt_value(panel.get('panel'))} lines={lines_txt} "
                    f"n={_fmt_value(panel.get('n_options'))} "
                    f"matching={_fmt_value(panel.get('n_matching_by_features'))}")
                refs = []
                for opt in opts:
                    ref = _option_ref(opt)
                    if str(opt.get('id')) in short_ids:
                        ref = '*' + ref
                    refs.append(ref)
                if refs:
                    out.append('  options=' + ','.join(refs))
                reuse_opts = panel.get('reuse_options') or []
                if reuse_opts:
                    rshort = {str(x) for x in (panel.get('reuse_shortlist_ids') or [])}
                    out.append(
                        '  REUSE from_panels='
                        + _fmt_value(panel.get('reuse_of_panels'))
                        + ' lines=' + _fmt_value(reuse_opts[0].get('reuse_target_lines')))
                    rrefs = []
                    for opt in reuse_opts:
                        ref = _option_ref(opt)
                        if str(opt.get('id')) in rshort:
                            ref = '*' + ref
                        rrefs.append(ref)
                    out.append('  reuse_options=' + ','.join(rrefs))
                return_opts = panel.get('return_options') or []
                if return_opts:
                    tshort = {str(x) for x in (panel.get('return_shortlist_ids') or [])}
                    out.append(
                        '  RETURN from_panels='
                        + _fmt_value(panel.get('return_of_panels'))
                        + ' lines=' + _fmt_value(return_opts[0].get('return_target_lines')))
                    trefs = []
                    for opt in return_opts:
                        ref = _option_ref(opt)
                        if str(opt.get('id')) in tshort:
                            ref = '*' + ref
                        trefs.append(ref)
                    out.append('  return_options=' + ','.join(trefs))
        for line in rep.get('lines') or []:
            out.append(
                f"L{_fmt_value(line.get('line'))} "
                f"{_fmt_value(line.get('section'))}/{_fmt_value(line.get('role'))} "
                f"syl={_fmt_value(line.get('syllable_count'))} n={_fmt_value(line.get('n_notes'))}")
            for kind, label in (('phrase', 'P'), ('rhythm', 'R'),
                                ('contour', 'C'), ('cadence', 'D')):
                rows = line.get(kind) or []
                if rows:
                    out.append(f"  {label}=" + ','.join(str(r.get('id')) for r in rows))
        inst = rep.get('instrument')
        if isinstance(inst, dict):
            out.append(
                f"# instrument (opt-in) roles={_fmt_value(inst.get('roles'))} "
                f"n={_fmt_value(inst.get('n_candidates'))}")
            for g in inst.get('groups') or []:
                ids = [str(c.get('id')) for c in (g.get('candidates') or [])]
                out.append(f"I {_fmt_value(g.get('role'))}=" + ','.join(ids))
        return '\n'.join(out) + '\n'

    for include_answer_opts in (True, False):
        for limit in _CHOICE_PREVIEW_LIMITS:
            if limit <= 0:
                continue
            text = build(limit, include_answer_opts=include_answer_opts)
            if len(text) <= max_chars:
                return text
    for include_answer_opts in (True, False):
        text = build(0, include_answer_opts=include_answer_opts)
        if len(text) <= max_chars:
            return text
    for level in (1, 2, 3):
        text = build(0, compact=level)
        if len(text) <= max_chars:
            return text
    # Before dropping to the pure ID index, try compact one-line facts for the
    # shortlisted/reuse options and their attached answers.  Everything stays
    # deterministic and every ID remains present in the options/lines lines.
    for fact_level in (1, 2):
        for include_answer_opts in (True, False):
            fallback = build_fallback(fact_level, include_answer_opts=include_answer_opts)
            if len(fallback) <= max_chars:
                return fallback
    minimal = build_minimal()
    if len(minimal) <= max_chars:
        return minimal
    # The cap is smaller than the irreducible ID index itself.  Keep a
    # deterministic compact rendering (no previews/reasons inflation) rather
    # than hiding identifiers; callers asking for a tiny cap still get a
    # stable, inspectable fallback.
    if max_chars < 64:
        return build(0, compact=1)
    return minimal


def _parse_instrument_roles(spec) -> list[str]:
    if spec is None:
        return []
    text = str(spec).strip()
    if not text:
        raise WorksheetError('--instrument يتطلب أدوارًا: intro/interlude/outro/answer')
    out: list[str] = []
    for part in text.split(','):
        tok = part.strip()
        if not tok:
            continue
        role = R.norm_instrument_role(tok)
        if role is None:
            raise WorksheetError(
                f'دور آلة غير معروف: {tok!r}. الأدوار: {", ".join(R.INSTRUMENT_ROLES)}')
        if role not in out:
            out.append(role)
    if not out:
        raise WorksheetError('--instrument يتطلب أدوارًا: intro/interlude/outro/answer')
    return out


def _trailing_rest_16(data: dict) -> int:
    events = data.get('events') or []
    total = int(data.get('total_ticks') or 0)
    if not events or total <= 0:
        return 0
    end = max(int(e.get('start') or 0) + int(e.get('dur') or 0) for e in events)
    return max(0, (total - end) // 2)


def _instrument_row(c: dict) -> dict:
    feat = c.get('features') or {}
    excerpt = ' '.join(str(c.get('excerpt') or '').split())
    preview = excerpt[:180] + ('...' if len(excerpt) > 180 else '')
    trailing_rest_16 = 0
    try:
        trailing_rest_16 = _trailing_rest_16(PC._instrument_card_timeline(c, 0))
    except Exception:  # noqa: BLE001
        pass
    return {
        'id': c.get('id'),
        'type': c.get('unit_type'),
        'tier': c.get('tier'),
        'role': feat.get('role'),
        'n_bars': feat.get('n_bars'),
        'meter': feat.get('meter'),
        'key': feat.get('key'),
        'bpm': feat.get('bpm'),
        'n_notes': feat.get('n_notes'),
        'start_midi': feat.get('start_midi'),
        'end_midi': feat.get('end_midi'),
        'min_midi': feat.get('min_midi'),
        'max_midi': feat.get('max_midi'),
        'mean_midi': feat.get('mean_midi'),
        'range_semitones': feat.get('range_semitones'),
        'shape': feat.get('shape'),
        'entry': feat.get('entry'),
        'rest_share': feat.get('rest_share'),
        'trailing_rest_16': trailing_rest_16,
        'energy': feat.get('energy'),
        'score': c.get('score'),
        'fit_score': c.get('fit_score'),
        'why': _short_why(c),
        'adjust': list(c.get('adjust') or [])[:2],
        'adaptation_handles': list(c.get('adaptation_handles') or [])[:3],
        'excerpt_preview': preview,
    }


def _instrument_section(bank: R.Bank, roles: list[str], top_override=None,
                        tiers=None, used=None, seed: int = 0,
                        exclude_refs=None) -> dict:
    """قسم خيارات الآلة الاختياري (لا يختار بطاقة)."""
    lib = R.Librarian(bank)
    groups = []
    total = 0
    excluded = list(exclude_refs or [])
    for role in roles:
        need = {'type': 'instrument', 'role': role}
        if tiers:
            need['tiers'] = tiers
        if used:
            need['used'] = list(used)
        if excluded:
            need['exclude_refs'] = list(excluded)
        need['_seed'] = f'{seed}:instrument:{role}'
        try:
            resp = lib.retrieve(need, top_override=top_override)
        except R.NeedError as exc:
            raise WorksheetError(str(exc)) from exc
        g = (resp.get('groups') or [{}])[0]
        rows = [_instrument_row(c) for c in (g.get('candidates') or [])]
        entry = {'role': role, 'n_candidates': len(rows), 'candidates': rows}
        if g.get('note'):
            entry['note'] = g['note']
        groups.append(entry)
        total += len(rows)
    return {
        'roles': list(roles),
        'n_candidates': total,
        'groups': groups,
        'notes': [
            'هذا القسم خيارات آلة اختيارية فقط؛ الورقة لا تختار بطاقة ولا موضعًا.',
            'الآلة خط أحادي بين الأسطر (مقدمة/فاصل/خاتمة/ردّ)؛ لا مصاحبة متزامنة ولا كوردات ولا إلزام.',
            'استعمل بطاقة كاملة، وإن لم تحتج الآلة فالسكتات الكاملة خيار صحيح.',
            HANDOVER_NOTE,
        ],
    }


def _parse_lines_spec(spec: str) -> list[int]:
    if spec is None or not str(spec).strip():
        raise WorksheetError('--lines يتطلب أرقام أسطر مثل 5,9 أو 5-9.')
    out: list[int] = []
    for part in str(spec).split(','):
        tok = part.strip()
        if not tok:
            continue
        if '-' in tok:
            a, b = tok.split('-', 1)
            try:
                lo, hi = int(a), int(b)
            except ValueError as exc:
                raise WorksheetError(f'--lines صيغة غير صالحة: {spec!r}') from exc
            if lo < 1 or hi < lo:
                raise WorksheetError(f'--lines مدى غير صالح: {tok!r}')
            vals = range(lo, hi + 1)
        else:
            try:
                n = int(tok)
            except ValueError as exc:
                raise WorksheetError(f'--lines صيغة غير صالحة: {spec!r}') from exc
            if n < 1:
                raise WorksheetError(f'--lines رقم غير صالح: {tok!r}')
            vals = [n]
        for n in vals:
            if n not in out:
                out.append(n)
    if not out:
        raise WorksheetError('--lines لا يحتوي أرقام أسطر صالحة.')
    return out


def _line_number_of(ldoc, idx: int) -> int:
    if not isinstance(ldoc, dict):
        raise WorksheetError(f'lines[{idx}] يجب أن يكون كائنًا.')
    return _int_value(ldoc.get('line', idx + 1), f'lines[{idx}].line', minimum=1)


def run_worksheet(doc: dict, bank: R.Bank, *, top_override=None,
                  independent: bool = False, brief_info: dict | None = None,
                  lines_filter: list[int] | None = None,
                  instrument_roles: list[str] | None = None,
                  seed=None, excluded_refs=None) -> dict:
    if not isinstance(doc, dict):
        raise WorksheetError('المدخل يجب أن يكون كائن JSON (dict).')
    meter = str(doc.get('meter') or '4/4').replace(' ', '')
    try:
        if abclib.meter_ticks(meter) <= 0:
            raise ValueError
    except Exception as exc:  # noqa: BLE001
        raise WorksheetError(f'وزن غير صالح: {meter!r}') from exc
    key = str(doc.get('key') or 'C').strip() or 'C'
    bpm = _int_value(doc.get('bpm', 90), 'bpm', minimum=1)
    min_midi = _int_value(doc.get('min_midi', PC.line_helper.VOCAL_MIN), 'min_midi')
    max_midi = _int_value(doc.get('max_midi', PC.line_helper.VOCAL_MAX), 'max_midi')
    if min_midi > max_midi:
        raise WorksheetError('min_midi يجب أن يكون <= max_midi.')
    exact_pref_raw = doc.get('exact_len', True)
    if isinstance(exact_pref_raw, str):
        exact_preference = exact_pref_raw.strip().lower() not in ('0', 'false', 'no', 'off', 'لا')
    else:
        exact_preference = bool(exact_pref_raw)
    raw_used = doc.get('used') or []
    if not isinstance(raw_used, list):
        raise WorksheetError('used يجب أن تكون قائمة.')
    header_used = [str(x) for x in raw_used]
    lines_in = doc.get('lines')
    if not isinstance(lines_in, list) or not lines_in:
        raise WorksheetError('lines يجب أن تكون قائمة غير فارغة.')
    if seed is not None:
        seed_val = _seed_value(seed)
    elif doc.get('seed') is not None:
        seed_val = _seed_value(doc.get('seed'))
    else:
        seed_val = random.SystemRandom().randrange(0, 2 ** 31)
    if excluded_refs is None:
        excluded_refs_out = _own_poem_refs(lines_in, ROOT / 'refs')
    else:
        excluded_refs_out = sorted({str(x) for x in excluded_refs})

    raw_scale_map = doc.get('scale_map')
    if raw_scale_map is None or not str(raw_scale_map).strip():
        scale_mode = 'chromatic'
        scale_source = 'default_legacy'
    else:
        scale_mode = str(raw_scale_map).strip().lower()
        scale_source = 'input'
    if scale_mode not in ('diatonic', 'chromatic'):
        raise WorksheetError('scale_map يجب أن يكون diatonic أو chromatic.')
    scale_cfg = {'mode': scale_mode, 'target_key': key,
                 'refs_dir': ROOT / 'refs'}
    header = {
        'meter': meter, 'key': key, 'scale_map': scale_mode,
        'scale_map_source': scale_source, 'bpm': bpm,
        'min_midi': min_midi, 'max_midi': max_midi,
        'exact_len': exact_preference,
        'seed': seed_val,
        'excluded_refs': list(excluded_refs_out),
        'default_section': doc.get('default_section'),
    }
    plan_block = doc.get('plan') if isinstance(doc.get('plan'), dict) else {}
    reading_cues = {}
    for cue in ('design_order', 'climax_line', 'calm_line'):
        val = doc.get(cue)
        if val is None:
            val = plan_block.get(cue)
        if val is not None:
            header[cue] = val
            reading_cues[cue] = val
    header_tiers = doc.get('tiers')
    lib = R.Librarian(bank)
    accum_seen: list[str] = []
    out_lines = []
    seen_line_nos = set()
    panel_targets: list[dict] = []
    panel_used: set[str] = set(header_used)
    for idx, ldoc in enumerate(lines_in):
        p = _line_params(ldoc, idx, header)
        line_no = p['line']
        panel_targets.append({'line': line_no, 'section': p['section'],
                              'lyrics': p['lyrics'], 'role': p['role'],
                              'syllable_count': len(p['syllables'])})
        panel_used.update(p['line_used'])
        if line_no in seen_line_nos:
            raise WorksheetError(f'رقم السطر مكرر: {line_no}')
        seen_line_nos.add(line_no)
        if top_override is not None:
            top, _ = R._clamp_top(top_override, top_max=R.TOP_MAX)
        elif p['top'] is not None:
            top, _ = R._clamp_top(p['top'], top_max=R.TOP_MAX)
        else:
            top = 3
        used_line = header_used + p['line_used']
        used_set = set(used_line)
        seen_line = [] if independent else list(accum_seen)
        base = {'top': top, 'used': used_line, 'seen': seen_line}
        if excluded_refs_out:
            base['exclude_refs'] = list(excluded_refs_out)
        tiers = p.get('tiers') if p.get('tiers') is not None else header_tiers
        if tiers is not None:
            base['tiers'] = tiers
        if p['entry']:
            base['entry'] = p['entry']
        if p['shape']:
            base['shape'] = p['shape']
        if p['energy'] is not None:
            base['energy'] = p['energy']
        if p['role']:
            base['role'] = p['role']

        rhythm_need = dict(base, type='rhythm_template', meter=meter,
                           n_syllables=len(p['syllables']), line_notes=p['n_notes'])
        contour_need = dict(base, type='contour', n_notes=p['n_notes'])
        cadence_need = dict(base, type='cadence')
        phrase_need = dict(base, type='phrase', n_syllables=len(p['syllables']))
        for k in ('end_move', 'final_long', 'melisma_end'):
            if p[k] is not None:
                cadence_need[k] = p[k]

        def _retrieve_pref(need: dict) -> tuple[dict, str, dict | None]:
            if not exact_preference:
                return lib.retrieve(need), 'off', None
            resp = lib.retrieve(dict(need, exact_len=True))
            has = any((g.get('candidates') or []) for g in (resp.get('groups') or []))
            if has:
                return resp, 'exact', lib.retrieve(need)
            return lib.retrieve(need), 'fallback', None

        r_resp, r_pref, r_alt_resp = _retrieve_pref(rhythm_need)
        c_resp, c_pref, c_alt_resp = _retrieve_pref(contour_need)
        d_resp = lib.retrieve(cadence_need)
        ph_resp = lib.retrieve(phrase_need)
        rhythm_rows = [
            _rhythm_row(c, p['n_notes'], used_set)
            for g in (r_resp.get('groups') or []) for c in (g.get('candidates') or [])
        ]
        contour_rows = [
            _contour_row(c, p['n_notes'], min_midi, max_midi,
                         p['prev_end_midi'], used_set, scale_cfg)
            for g in (c_resp.get('groups') or []) for c in (g.get('candidates') or [])
        ]
        rhythm_rows.sort(key=lambda r: (0 if r['fit']['mode'] == 'exact' else 1,
                                        -(r.get('score') or 0.0)))
        contour_rows.sort(key=lambda r: (0 if r['fit']['mode'] == 'exact' else 1,
                                         -(r.get('score') or 0.0)))
        if r_alt_resp is not None and any(r['fit']['mode'] == 'exact' for r in rhythm_rows):
            alt_rows = [_rhythm_row(c, p['n_notes'], used_set)
                        for g in (r_alt_resp.get('groups') or [])
                        for c in (g.get('candidates') or [])]
            seen_ids = {r.get('id') for r in rhythm_rows}
            alt = next((r for r in alt_rows if r['fit']['mode'] != 'exact'
                        and r.get('id') not in seen_ids), None)
            if alt is not None:
                alt['fallback_alternative'] = True
                rhythm_rows.append(alt)
        if c_alt_resp is not None and any(r['fit']['mode'] == 'exact' for r in contour_rows):
            alt_rows = [_contour_row(c, p['n_notes'], min_midi, max_midi,
                                     p['prev_end_midi'], used_set, scale_cfg)
                        for g in (c_alt_resp.get('groups') or [])
                        for c in (g.get('candidates') or [])]
            seen_ids = {r.get('id') for r in contour_rows}
            alt = next((r for r in alt_rows if r['fit']['mode'] != 'exact'
                        and r.get('id') not in seen_ids), None)
            if alt is not None:
                alt['fallback_alternative'] = True
                contour_rows.append(alt)

        reference_last = p['target_last_midi']
        basis = 'target_last_midi' if reference_last is not None else None
        if reference_last is None and contour_rows:
            top_c = contour_rows[0]
            if top_c.get('end_pitch_near_prev') is not None:
                reference_last = top_c['end_pitch_near_prev']
                basis = 'top_contour_near_prev'
            elif top_c.get('end_pitch_range'):
                reference_last = sum(top_c['end_pitch_range']) / 2.0
                basis = 'top_contour_end_mid'
        cadence_rows = [
            _cadence_row(c, p['n_notes'], reference_last, min_midi, max_midi, used_set)
            for g in (d_resp.get('groups') or []) for c in (g.get('candidates') or [])
        ]
        phrase_rows = [
            _phrase_row(c, len(p['syllables']), key, used_set, scale_mode)
            for g in (ph_resp.get('groups') or []) for c in (g.get('candidates') or [])
        ]
        if not independent:
            for row in rhythm_rows + contour_rows + cadence_rows + phrase_rows:
                cid = row.get('id')
                if cid and cid not in accum_seen:
                    accum_seen.append(cid)

        out_lines.append({
            'line': line_no,
            'section': p['section'],
            'role': p['role'],
            'syllable_count': len(p['syllables']),
            'tokens': p['tokens'],
            'syllable_weights': [abclib.syllable_weight(t) for t in p['tokens']],
            'tokens_preview': p['tokens'][:6],
            'melisma_positions': p['melisma_positions'],
            'n_notes': p['n_notes'],
            'rhythm': rhythm_rows,
            'contour': contour_rows,
            'cadence': cadence_rows,
            'phrase': phrase_rows,
            'cadence_preview_basis': basis,
            'preview_reference_last_pitch': reference_last,
            'exact_preference': {'rhythm': r_pref, 'contour': c_pref},
            'notes': [
                'rhythm/contour previews are display-only tilings/trims; write an explicit '
                'template/steps override in the plan to accept an adaptation.',
                'cadence previews are computed backward from preview_reference_last_pitch '
                '(target_last_midi when provided); pass target_last_midi to preview a '
                'cadence against your chosen contour ending.',
                'syllable_weights is an approximate long/short heuristic for prosody '
                'guidance only, not a gate.',
                'the worksheet chooses nothing; pick cards and pitches yourself.',
            ],
        })

    reading = _build_reading(panel_targets, reading_cues)
    rep = {
        'version': VERSION,
        'tool': 'scripts/plan_worksheet.py',
        'status': 'ok',
        'header': dict({
            'meter': meter, 'key': key, 'scale_map': scale_mode,
            'scale_map_source': scale_source, 'bpm': bpm,
            'min_midi': min_midi, 'max_midi': max_midi,
            'exact_len': exact_preference,
            'seed': seed_val,
            'excluded_refs': list(excluded_refs_out),
        }, **({k: header[k] for k in ('design_order', 'climax_line', 'calm_line')
              if k in header}),
            **({'briefs': brief_info['briefs'],
                'briefs_missing': bool(brief_info.get('missing')),
                'briefs_invalid': list(brief_info.get('invalid') or [])}
               if brief_info else {}),
            **({'lines_filter': lines_filter} if lines_filter is not None else {})),
        'n_lines': len(out_lines),
        'lines': out_lines,
        'phrase_cards': _build_phrase_cards(
            panel_targets, bank, scale_mode=scale_mode, target_key=key,
            refs_dir=ROOT / 'refs', tiers=header_tiers, used_set=panel_used,
            meter=meter, scale_source=scale_source, reading=reading,
            seed=seed_val, excluded_refs=excluded_refs_out),
        'reading': reading,
    }
    if instrument_roles:
        rep['instrument'] = _instrument_section(
            bank, list(instrument_roles), top_override=top_override,
            tiers=doc.get('tiers'), used=header_used, seed=seed_val,
            exclude_refs=excluded_refs_out)
    return rep


def _read_input(path: str) -> dict:
    try:
        text = Path(path).read_text(encoding='utf-8')
    except OSError as exc:
        raise OSError(f'تعذّر قراءة مدخل ورقة الخيارات: {exc}') from exc
    try:
        doc = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        raise WorksheetError(f'JSON غير صالح: {exc}') from exc
    if not isinstance(doc, dict):
        raise WorksheetError('المدخل يجب أن يكون كائن JSON (dict).')
    return doc


SCHEMA = {
    'tool': 'scripts/plan_worksheet.py', 'version': VERSION,
    'description': 'Read-only line options worksheet; chooses no card, pitch, or melisma.',
    'cli_flags': ['--input', '--blueprint-brief', '--motif-brief', '--allow-missing-briefs',
                  '--lines', '--summary', '--brief', '--out', '--compact', '--top', '--tiers',
                  '--independent', '--no-exact-preference', '--bank', '--thresholds', '--schema',
                  '--instrument', '--more', '--seed'],
    'input_header_keys': ['meter', 'key', 'scale_map', 'bpm', 'min_midi', 'max_midi',
                          'exact_len', 'used', 'tiers', 'default_section', 'briefs',
                          'design_order', 'climax_line', 'calm_line', 'seed'],
    'header_output_keys': ['seed', 'excluded_refs'],
    'input_line_keys': ['line', 'section', 'lyrics', 'role', 'energy', 'prev_end_midi',
                        'target_last_midi', 'melisma', 'melisma_count', 'used', 'top',
                        'tiers', 'shape', 'entry', 'end_move', 'final_long', 'melisma_end'],
    'briefs_keys': ['blueprint', 'motif'],
    'output_top_keys': ['version', 'tool', 'status', 'header', 'n_lines', 'lines', 'brief', 'summary',
                        'instrument', 'phrase_cards', 'reading'],
    'briefs_optional': True,
    'line_keys': ['line', 'section', 'syllable_count', 'tokens', 'melisma_positions', 'n_notes',
                  'exact_preference', 'rhythm', 'contour', 'cadence', 'phrase'],
    'candidate_fit_modes': ['exact', 'trim', 'tile'],
    'plan_fit_values': ['strict', 'cycle'],
    'preview_only_fit_modes': ['trim', 'tile'],
    'summary_type_keys': ['n', 'top_id', 'top_mode', 'top_score', 'candidate_ids',
                          'candidate_total_note_units_16', 'fallback_alternative_id'],
    'choice_summary': {
        'flag_pair': '--summary --brief',
        'max_chars': CHOICE_SUMMARY_MAX_CHARS,
        'shortlist': CHOICE_SUMMARY_SHORTLIST,
        'preview_limits': list(_CHOICE_PREVIEW_LIMITS),
        'per_type_keys': ['n', 'shown', 'more_ids'],
        'full_worksheet_with_out': True,
        'chooses_nothing': True,
        'panel_shortlist_limit': PANEL_SHORTLIST_LIMIT,
        'panel_pool_limit': PANEL_POOL_LIMIT,
        'more_flag': '--more',
    },
    'phrase_cards': {
        'panel_max_lines': PANEL_MAX_LINES,
        'pool_limit': PANEL_POOL_LIMIT,
        'shortlist_limit': PANEL_SHORTLIST_LIMIT,
        'pool_rule': PANEL_POOL_RULE,
        'shortlist_rule': PANEL_SHORTLIST_RULE,
        'label_definitions': dict(LABEL_DEFS, duration_profile={
            'n_notes': 'count of notes across the complete card',
            'short16_share': 'share of notes with durs_16 <= 1, rounded to 4 places',
            'median_dur_16': 'median of durs_16 values across the complete card',
            'note': 'raw display-only facts; no threshold, ranking, filter or warning',
        }),
        'display_only': True,
        'chooses_nothing': True,
        'option_keys': ['id', 'type', 'tier', 'ref', 'source_track_id', 'role', 'role_label',
                        'end_role', 'shape', 'shape_label', 'entry', 'entry_label', 'energy',
                        'energy_label', 'melisma_rate', 'melisma_label', 'melisma_count',
                        'density', 'density_label', 'neighbour_share', 'neighbour_label',
                        'duration_profile',
                        'metrics_basis', 'scale_mode', 'source_key', 'target_key', 'n_lines',
                        'n_notes', 'n_syllables', 'panel_lines', 'segments', 'already_used',
                        'shortlisted', 'why_shown', 'why_in_pool', 'answer',
                        'answer_options', 'answer_reason', 'answer_note'],
        'segment_keys': ['segment', 'target_line', 'n_notes', 'source_n_syllables',
                         'required_melisma_extra', 'feasible_for_line', 'source_tokens',
                         'source_pitches', 'mapped_pitches', 'pitches', 'durs_16',
                         'natural_start_midi', 'natural_start_basis', 'natural_start_reason',
                         'scale_map'],
        'option_answer_keys': ['answer', 'answer_options', 'answer_reason', 'answer_note'],
        'answer_keys': ['id', 'type', 'tier', 'ref', 'role', 'same_track',
                        'source_track_id', 'n_bars', 'n_notes', 'n_rests', 'rest_share',
                        'trailing_rest_16',
                        'shape', 'shape_label', 'entry', 'entry_label', 'energy',
                        'energy_label', 'meter', 'key', 'target_key', 'scale_mode',
                        'scale_map_source', 'source_pitches', 'mapped_pitches',
                        'natural_start_midi', 'natural_start_basis',
                        'natural_start_reason', 'scale_map',
                        'other_same_track_answer_ids', 'n_same_track_compatible_answers',
                        'placement_after_line', 'instrument_block', 'optional', 'pick_rule'],
        'answer_pick_rule': ANSWER_PICK_RULE,
        'answer_options_rule': ANSWER_OPTIONS_RULE,
        'answer_policy': ANSWER_POLICY,
        'panel_keys': ['panel', 'lines', 'start_line', 'end_line', 'n_lines',
                       'n_matching_by_features', 'n_options', 'pool_limited',
                       'shortlist_ids', 'more_ids', 'options', 'reuse_options',
                       'reuse_option_ids', 'reuse_shortlist_ids', 'reuse_more_ids',
                       'reuse_of_panels', 'reuse_reason', 'return_options',
                       'return_option_ids', 'return_shortlist_ids', 'return_more_ids',
                       'return_of_panels', 'return_reason'],
        'reuse_option_keys': ['reuse_of_panel', 'reuse_from_lines',
                              'reuse_target_lines', 'reuse_kind', 'reuse_reason'],
        'reuse_reason': REUSE_PANEL_NOTE,
        'return_option_keys': ['return_of_panel', 'return_from_lines',
                               'return_target_lines', 'return_kind', 'return_reason',
                               'return_trigger'],
        'return_reason': RETURN_PANEL_NOTE,
        'answers_are_optional_and_never_filled': True,
        'labels_are_descriptive_only': True,
        'natural_start_note': ('natural_start_midi is the mapped first pitch per segment; '
                               'a suggested register, manual changes remain valid.'),
    },
    'reading': {
        'literal_tags': True,
        'policy': READING_POLICY,
        'return_policy': RETURN_POLICY,
        'keys': ['literal_tags', 'policy', 'return_policy', 'sections_roles',
                 'repeat_groups', 'return_opportunities',
                 'design_order', 'climax_line', 'calm_line'],
        'repeat_group_keys': ['group', 'lyrics', 'lines', 'first_line',
                              'repeat_lines', 'opportunity', 'normalization',
                              'reuse_policy', 'reuse_panels'],
        'return_opportunity_keys': ['panel', 'lines', 'section', 'role', 'trigger',
                                    'opportunity', 'source_panels', 'option_ids',
                                    'shortlist_ids', 'more_ids', 'policy'],
        'forced_reuse': False,
        'forced_return': False,
        'invented_sections': False,
    },
    'exit_codes': {'0': 'ok', '1': 'invalid input or missing/invalid briefs', '2': 'unavailable'},
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='ورقة خيارات توافق للقراءة فقط: بطاقات متوافقة + أثر الطول ونطاق الطبقة والقفلة (بلا اختيار).')
    ap.add_argument('--input', default=None, help='ملف JSON لاحتياجات السطور (أو - لـstdin)')
    ap.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك (cards.jsonl + blueprints.jsonl)')
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'),
                    help='ملف thresholds.json للترتيب/الحيوية')
    ap.add_argument('--top', default=None, help='عدد المرشحين لكل نوع لكل سطر (3–5)')
    ap.add_argument('--seed', default=None,
                    help='بذرة اختيار عشوائية حتمية للورقة (عدد صحيح)؛ نفس البذرة والمدخل يعيدان نفس المخرج')
    ap.add_argument('--tiers', default=None, help='فلتر طبقات البطاقات: A/B/C أو قائمة بفواصل')
    ap.add_argument('--independent', action='store_true',
                    help='لا تورّث seen بين الأسطر')
    ap.add_argument('--no-exact-preference', action='store_true',
                    help='لا تفضّل البطاقات المطابقة لطول الشطر (السلوك القديم)')
    ap.add_argument('--blueprint-brief', default=None,
                    help='ملف موجز القوس من retrieve.py (إلزامي افتراضيًا)')
    ap.add_argument('--motif-brief', default=None,
                    help='ملف موجز الموتيف من retrieve.py (إلزامي افتراضيًا)')
    ap.add_argument('--allow-missing-briefs', action='store_true',
                    help='مسار قديم/تجريبي فقط: يسمح بغياب الموجزين ويسجّل briefs_missing')
    ap.add_argument('--out', default=None, help='اكتب ورقة الخيارات JSON هنا')
    ap.add_argument('--compact', action='store_true', help='JSON مضغوط')
    ap.add_argument('--brief', action='store_true',
                    help='صفوف مرشحين مختصرة فعليًا (بلا قوائم المعاينات الطويلة)؛ '
                         'مع --summary يطبع ملخص اختيار مهيكلًا ومحدود الحجم')
    ap.add_argument('--summary', action='store_true',
                    help='اطبع ملخصًا مختصرًا لكل سطر إلى stdout؛ مع --brief ملخص اختيار '
                         'يحمل حقول الاختيار، و--out يكتب الورقة الكاملة')
    ap.add_argument('--lines', default=None,
                    help='فلتر أرقام الأسطر المطلوبة مثل 5,9 أو 5-9 لإعادة جزئية')
    ap.add_argument('--more', action='store_true',
                    help='مع --summary --brief: اطبع كل خيارات البطاقات المجمّعة بدل الاقتصار على '
                         'القائمة القصيرة؛ الورقة الكاملة تحويها دائمًا')
    ap.add_argument('--instrument', default=None,
                    help='أدوار الآلة الاختيارية المطلوبة (قائمة بفواصل: intro,interlude,outro,answer)؛ '
                         'يضيف قسم instrument منفصلًا للخيارات فقط')
    ap.add_argument('--schema', action='store_true', help='اطبع مخططًا مختصرًا للمدخلات والخيارات')
    args = ap.parse_args(argv)

    def _dump(rep: dict) -> str:
        return json.dumps(rep, ensure_ascii=False,
                          separators=(',', ':') if args.compact else None,
                          indent=None if args.compact else 1)

    if args.schema:
        print(_dump(SCHEMA))
        return 0
    if not args.input:
        ap.error('the following arguments are required: --input')

    try:
        if args.input == '-':
            try:
                doc = json.loads(sys.stdin.read())
            except Exception as exc:  # noqa: BLE001
                raise WorksheetError(f'JSON غير صالح: {exc}') from exc
            if not isinstance(doc, dict):
                raise WorksheetError('المدخل يجب أن يكون كائن JSON (dict).')
        else:
            doc = _read_input(args.input)
        if args.tiers is not None:
            doc = dict(doc)
            doc['tiers'] = args.tiers
        if args.no_exact_preference:
            doc = dict(doc)
            doc['exact_len'] = False
        top_override = None
        if args.top is not None:
            top_override = _int_value(args.top, '--top', minimum=1)
        own_refs = None
        if isinstance(doc.get('lines'), list):
            own_refs = _own_poem_refs(doc.get('lines'), ROOT / 'refs')
        lines_filter = None
        if args.lines is not None:
            lines_filter = _parse_lines_spec(args.lines)
            raw_lines = doc.get('lines')
            if not isinstance(raw_lines, list):
                raise WorksheetError('lines يجب أن تكون قائمة غير فارغة.')
            by_line = {}
            for i, ldoc in enumerate(raw_lines):
                ln = _line_number_of(ldoc, i)
                if ln in by_line:
                    raise WorksheetError(f'رقم السطر مكرر: {ln}')
                by_line[ln] = ldoc
            missing_lines = [n for n in lines_filter if n not in by_line]
            if missing_lines:
                raise WorksheetError(f'--lines يطلب أسطرًا غير موجودة: {missing_lines}')
            doc = dict(doc, lines=[by_line[n] for n in lines_filter if n in by_line])
        header_briefs = doc.get('briefs') if isinstance(doc.get('briefs'), dict) else {}
        has_briefs = bool(args.blueprint_brief or args.motif_brief or header_briefs)
        brief_info = (_resolve_briefs(doc, args.blueprint_brief, args.motif_brief,
                                      args.allow_missing_briefs)
                      if has_briefs else None)
        tdoc = R.load_thresholds(args.thresholds)
        if tdoc is None:
            raise OSError(f'thresholds غير متاح: {args.thresholds}')
        instrument_roles = (_parse_instrument_roles(args.instrument)
                            if args.instrument is not None else None)
        bank = R.Bank(args.bank, thresholds_doc=tdoc, split='all')
        rep = run_worksheet(doc, bank, top_override=top_override,
                            independent=args.independent, brief_info=brief_info,
                            lines_filter=lines_filter,
                            instrument_roles=instrument_roles,
                            seed=args.seed, excluded_refs=own_refs)
        full_rep = rep
        if args.brief and not args.summary:
            rep = _brief_report(rep)
    except BriefError as exc:
        err = {'version': VERSION, 'tool': 'scripts/plan_worksheet.py', 'status': 'error',
               'error': {'code': exc.code, 'message': str(exc)}}
        txt = _dump(err)
        print(txt)
        return 1
    except WorksheetError as exc:
        err = {'version': VERSION, 'tool': 'scripts/plan_worksheet.py', 'status': 'error',
               'error': {'code': 'invalid_input', 'message': str(exc)}}
        txt = _dump(err)
        print(txt)
        return 1
    except Exception as exc:  # noqa: BLE001
        err = {'version': VERSION, 'tool': 'scripts/plan_worksheet.py', 'status': 'error',
               'error': {'code': 'unavailable', 'message': str(exc)}}
        txt = _dump(err)
        print(txt)
        return 2
    full_txt = _dump(rep)
    if args.out:
        # Combined --summary --brief always keeps the full worksheet on disk.
        out_rep = full_rep if (args.summary and args.brief) else rep
        abclib.atomic_write_text(args.out, _dump(out_rep) + '\n')
    if args.summary:
        if args.brief:
            sys.stdout.write(_choice_summary_report(rep, bank, show_more=args.more))
        else:
            print(_dump(_summary_report(rep)))
    else:
        print(full_txt)
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
