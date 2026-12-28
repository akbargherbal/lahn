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
                used_set: set[str]) -> dict:
    feat = c.get('features') or {}
    segs = []
    try:
        raw_segs = PC._phrase_segments(c)
    except Exception:  # noqa: BLE001
        raw_segs = []
    for sg in raw_segs:
        n_syl = sum(1 for t in (sg.get('source_tokens') or []) if t != '_')
        segs.append({
            'segment': sg.get('idx'),
            'n_notes': sg.get('n_notes'),
            'n_syllables': n_syl or None,
            'feasible_for_current_line': (sg.get('n_notes') or 0) >= current_syllables,
        })
    src_key = abclib.card_source_key(c, ROOT / 'refs')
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


def _choice_summary_report(rep: dict, bank=None, *, max_chars: int = CHOICE_SUMMARY_MAX_CHARS) -> str:
    """Bounded text choice summary: full fields for a shortlist, IDs for the rest."""
    def build(preview_limit: int) -> str:
        header = rep.get('header') or {}
        out = [
            f"# choice summary (read-only; full worksheet in --out); cap={CHOICE_SUMMARY_MAX_CHARS}",
            '# P/R/C/D=phrase/rhythm/contour/cadence; 2nd token=tier; u=1 used; '
            'fit trim/tile=preview only (plan strict/cycle/explicit)',
            '# fields: P r=role e=energy k=key f=feasible s=seg(n/syl+/-) pv(first-seg midi:dur); '
            'R len=src/req units pv; C st=src/req rg=near ed=out pv; D cv v f ir seg',
            '# header: '
            f"meter={_fmt_value(header.get('meter'))} key={_fmt_value(header.get('key'))} "
            f"scale_map={_fmt_value(header.get('scale_map'))} "
            f"scale_map_source={_fmt_value(header.get('scale_map_source'))} "
            f"bpm={_fmt_value(header.get('bpm'))} "
            f"design_order={_fmt_value(header.get('design_order'))}",
            f"# lines={len(rep.get('lines') or [])} status={_fmt_value(rep.get('status'))}",
        ]
        if header.get('scale_map_source') == 'default_legacy':
            out.append('# note: input had no scale_map; previews use legacy chromatic default '
                       '(copy scale_map from the plan into lines.json)')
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
            out.append('# I<role> count; fields: id tier bars meter key n range shape entry score')
            for g in inst.get('groups') or []:
                cands = g.get('candidates') or []
                out.append(f"I {_fmt_value(g.get('role'))} {len(cands)}")
                for row in cands:
                    out.append(
                        f"    - {_fmt_value(row.get('id'))} {_fmt_value(row.get('tier'))} "
                        f"bars={_fmt_value(row.get('n_bars'))} {_fmt_value(row.get('meter'))} "
                        f"key={_fmt_value(row.get('key'))} n={_fmt_value(row.get('n_notes'))} "
                        f"rg={_fmt_value(row.get('range_semitones'))} sh={_fmt_value(row.get('shape'))} "
                        f"en={_fmt_value(row.get('entry'))} sc={_fmt_value(row.get('score'))}"
                    )
        return '\n'.join(out) + '\n'

    for limit in _CHOICE_PREVIEW_LIMITS:
        text = build(limit)
        if len(text) <= max_chars:
            return text
    return build(0)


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


def _instrument_row(c: dict) -> dict:
    feat = c.get('features') or {}
    excerpt = ' '.join(str(c.get('excerpt') or '').split())
    preview = excerpt[:180] + ('...' if len(excerpt) > 180 else '')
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
        'energy': feat.get('energy'),
        'score': c.get('score'),
        'fit_score': c.get('fit_score'),
        'why': _short_why(c),
        'adjust': list(c.get('adjust') or [])[:2],
        'adaptation_handles': list(c.get('adaptation_handles') or [])[:3],
        'excerpt_preview': preview,
    }


def _instrument_section(bank: R.Bank, roles: list[str], top_override=None,
                        tiers=None, used=None) -> dict:
    """قسم خيارات الآلة الاختياري (لا يختار بطاقة)."""
    lib = R.Librarian(bank)
    groups = []
    total = 0
    for role in roles:
        need = {'type': 'instrument', 'role': role}
        if tiers:
            need['tiers'] = tiers
        if used:
            need['used'] = list(used)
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
                  instrument_roles: list[str] | None = None) -> dict:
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
        'default_section': doc.get('default_section'),
    }
    design_order = doc.get('design_order')
    if design_order is None:
        plan_block = doc.get('plan') if isinstance(doc.get('plan'), dict) else {}
        design_order = plan_block.get('design_order')
    if design_order is not None:
        header['design_order'] = design_order
    header_tiers = doc.get('tiers')
    lib = R.Librarian(bank)
    accum_seen: list[str] = []
    out_lines = []
    seen_line_nos = set()
    for idx, ldoc in enumerate(lines_in):
        p = _line_params(ldoc, idx, header)
        line_no = p['line']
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
            _phrase_row(c, len(p['syllables']), key, used_set)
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

    rep = {
        'version': VERSION,
        'tool': 'scripts/plan_worksheet.py',
        'status': 'ok',
        'header': dict({
            'meter': meter, 'key': key, 'scale_map': scale_mode,
            'scale_map_source': scale_source, 'bpm': bpm,
            'min_midi': min_midi, 'max_midi': max_midi,
            'exact_len': exact_preference,
        }, **({'design_order': header['design_order']} if 'design_order' in header else {}),
            **({'briefs': brief_info['briefs'],
                'briefs_missing': bool(brief_info.get('missing')),
                'briefs_invalid': list(brief_info.get('invalid') or [])}
               if brief_info else {}),
            **({'lines_filter': lines_filter} if lines_filter is not None else {})),
        'n_lines': len(out_lines),
        'lines': out_lines,
    }
    if instrument_roles:
        rep['instrument'] = _instrument_section(
            bank, list(instrument_roles), top_override=top_override,
            tiers=doc.get('tiers'), used=header_used)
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
                  '--instrument'],
    'input_header_keys': ['meter', 'key', 'scale_map', 'bpm', 'min_midi', 'max_midi',
                          'exact_len', 'used', 'tiers', 'default_section', 'briefs'],
    'input_line_keys': ['line', 'section', 'lyrics', 'role', 'energy', 'prev_end_midi',
                        'target_last_midi', 'melisma', 'melisma_count', 'used', 'top',
                        'tiers', 'shape', 'entry', 'end_move', 'final_long', 'melisma_end'],
    'briefs_keys': ['blueprint', 'motif'],
    'output_top_keys': ['version', 'tool', 'status', 'header', 'n_lines', 'lines', 'brief', 'summary',
                        'instrument'],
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
                            instrument_roles=instrument_roles)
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
            sys.stdout.write(_choice_summary_report(rep, bank))
        else:
            print(_dump(_summary_report(rep)))
    else:
        print(full_txt)
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
