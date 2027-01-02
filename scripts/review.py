#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""review.py — تقرير مراجعة ما بعد الكتابة (خط الإنتاج/الإنسان، خارج حلقة الوكيل).

يجمع في تقرير JSON واحد:
  - فحص work.abc الكامل (تحذيرات الرتابة/الحيوية والمقاييس والمقارنات والملاحظة الناعمة)،
  - فحص score.abc الاختياري مع sidecar،
  - حارس النسخ على work.abc بأرقام أسطر غنائية 1-based،
  - تحذيرات الخطة الاستشارية إن مُرّرت الخطة (بإعادة ترجمة قراءة فقط عبر plan_compile --review)،
  - اختياريًا تسجيل استخدام البطاقات في سجل JSONL محلي لخط الإنتاج.

لا يغيّر أي ملف موسيقي ولا يختار شيئًا. الافتراضي رمز خروج 0؛
مع --fail-on-copy يصبح 1 عند وجود تطابق نسخ؛ و2 عند تعذّر قراءة مدخل.

الاستعمال:
  python3 scripts/review.py --work work.abc --score score.abc --sidecar score.sidecar.json \
      --plan plan.json --out review.json --compact
"""
from __future__ import annotations

import argparse
import difflib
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
import check as C  # noqa: E402
import copy_guard as G  # noqa: E402
import plan_compile as PC  # noqa: E402
import yue2_abc  # noqa: E402

VERSION = 1


def _instrument_stats_from_work(text: str) -> dict | None:
    if not C._authoring_has_two_voices(text):
        return None
    try:
        ins = abclib.read_abc(text, voice='Ins', strict=True, require_lyrics=False)
    except Exception:  # noqa: BLE001
        return None
    if not ins.get('ok'):
        return None
    events = ins.get('events') or []
    bars = ins.get('bars') or []
    if not events or not bars:
        return None
    total_ticks = int(ins.get('total_ticks') or 0)
    note_ticks = sum(int(e['dur']) for e in events)
    pitches = [int(e['midi']) for e in events]
    active = sum(1 for b in bars if any(t.get('kind') == 'note' for t in (b.get('tokens') or [])))
    return {
        'n_notes': len(events),
        'n_bars': len(bars),
        'n_active_bars': active,
        'rest_share': round(1.0 - note_ticks / total_ticks, 4) if total_ticks else None,
        'min_midi': min(pitches),
        'max_midi': max(pitches),
        'range_semitones': max(pitches) - min(pitches),
        'mean_midi': round(sum(pitches) / len(pitches), 2),
    }


def _instrument_stats_from_score(text: str) -> dict | None:
    try:
        score = yue2_abc.parse(text)
    except Exception:  # noqa: BLE001
        return None
    voice = score.voices.get('Ins')
    if voice is None or not voice.notes or not voice.bars:
        return None
    pitches = [int(p) for _t, p, _d in voice.notes]
    total = sum(l for _s, l, _m in voice.bars)
    note_total = sum(d for _t, _p, d in voice.notes)
    active = 0
    for start, length, _meter in voice.bars:
        end = start + length
        if any(t < end and t + d > start for t, _p, d in voice.notes):
            active += 1
    return {
        'n_notes': len(voice.notes),
        'n_bars': len(voice.bars),
        'n_active_bars': active,
        'rest_share': round(1.0 - float(note_total / total), 4) if total else None,
        'min_midi': min(pitches),
        'max_midi': max(pitches),
        'range_semitones': max(pitches) - min(pitches),
        'mean_midi': round(sum(pitches) / len(pitches), 2),
    }


def _instrument_source_from_manifest(manifest: dict | None) -> dict | None:
    if not isinstance(manifest, dict):
        return None
    inst = manifest.get('instrument')
    if not isinstance(inst, dict) or not inst.get('blocks'):
        return None
    blocks = inst.get('blocks') or []
    roles = {}
    tiers = {}
    cards = []
    placements = []
    for b in blocks:
        r = str(b.get('role') or '')
        if r:
            roles[r] = roles.get(r, 0) + 1
        t = str(b.get('tier') or '').upper()
        if t:
            tiers[t] = tiers.get(t, 0) + 1
        cid = b.get('card')
        if cid and cid not in cards:
            cards.append(cid)
        placements.append(b.get('placement'))
    return {'n_blocks': len(blocks), 'roles': roles, 'tiers': tiers,
            'cards': cards, 'placements': placements,
            'summary': inst.get('summary')}


def _instrument_provenance_from_work(text: str) -> list[str]:
    return [raw.strip() for raw in text.splitlines()
            if raw.strip().startswith('% provenance: instrument')]


_REFERENCE_CONTEXT = {
    'source': '177 reference scores; context only, not targets or thresholds',
    'first_vocal_s_median': 13.64,
    'instrument_before_vocal_count': '155/177',
    'instrument_note_time_share_median': 0.189,
    'vocal_rest_share_median': 0.363,
    'chorus_pitch_similarity_median': 0.658,
    'chorus_contour_similarity_median': 0.613,
}


def _lcs_similarity(first: list, second: list) -> float | None:
    if not first or not second:
        return None
    blocks = difflib.SequenceMatcher(None, first, second).get_matching_blocks()
    return round(sum(b.size for b in blocks) / min(len(first), len(second)), 4)


def _contour_intervals(seq: list) -> list:
    return [seq[i + 1] - seq[i] for i in range(len(seq) - 1)]


def _empty_repeated_return(status: str, note: str) -> dict:
    return {
        'status': status,
        'note': note,
        'repeated_sections': {},
        'selected_section': None,
        'pitch_similarity': None,
        'contour_similarity': None,
        'comparisons': [],
    }


def _repeated_section_return(manifest: dict | None) -> dict:
    if not isinstance(manifest, dict):
        return _empty_repeated_return(
            'not_checked',
            'لم تُمرَّر --plan؛ قياس عودة الأقسام يحتاج أقسام الخطة ونغماتها.')
    lines = [ln for ln in (manifest.get('lines') or []) if isinstance(ln, dict)]
    runs = []
    for ln in lines:
        section = str(ln.get('section') or '')
        if runs and runs[-1][0] == section:
            runs[-1][1].append(ln)
        else:
            runs.append((section, [ln]))
    by_section = {}
    for section, run_lines in runs:
        if section:
            by_section.setdefault(section, []).append(run_lines)
    repeated = {sec: len(occ) for sec, occ in by_section.items() if len(occ) >= 2}
    if not repeated:
        return _empty_repeated_return(
            'no_repeated_section',
            'لا قسم مكرر في الخطة؛ لا عودة أقسام تُقاس.')
    chosen = ['chorus'] if 'chorus' in repeated else list(repeated)
    comparisons = []
    for section in chosen:
        occurrences = by_section[section]
        first = [int(p) for ln in occurrences[0] for p in (ln.get('pitches') or [])]
        for occ_idx, later in enumerate(occurrences[1:], start=2):
            other = [int(p) for ln in later for p in (ln.get('pitches') or [])]
            comparisons.append({
                'section': section,
                'occurrence': occ_idx,
                'lines': [ln.get('line') for ln in later],
                'pitch_similarity': _lcs_similarity(first, other),
                'contour_similarity': _lcs_similarity(
                    _contour_intervals(first), _contour_intervals(other)),
            })
    selected = chosen[0]
    if len(chosen) > 1:
        selected = max(
            chosen,
            key=lambda sec: max(
                (c['pitch_similarity'] or 0.0 for c in comparisons
                 if c['section'] == sec), default=0.0))
    own = [c for c in comparisons if c['section'] == selected]
    pitches = [c['pitch_similarity'] for c in own if c['pitch_similarity'] is not None]
    contours = [c['contour_similarity'] for c in own if c['contour_similarity'] is not None]
    return {
        'status': 'measured',
        'note': 'تشابه العودة للعلم فقط؛ لا عتبة ولا حكم على الجمال.',
        'repeated_sections': repeated,
        'selected_section': selected,
        'pitch_similarity': max(pitches) if pitches else None,
        'contour_similarity': max(contours) if contours else None,
        'comparisons': comparisons,
    }


def _form_timing_from_score(text: str | None) -> dict | None:
    if not text:
        return None
    try:
        score = yue2_abc.parse(text)
    except Exception:  # noqa: BLE001
        return None
    vocal = score.voices.get('Vocal')
    ins = score.voices.get('Ins')
    if vocal is None or not vocal.bars:
        return None
    bpm = score.bpm
    total = sum(float(length) for _start, length, _meter in vocal.bars)
    if not total or not bpm:
        return None
    ins_notes = ins.notes if ins is not None else []
    ins_bars = ins.bars if ins is not None else []
    vdur = sum(float(duration) for _t, _p, duration in vocal.notes)
    idur = sum(float(duration) for _t, _p, duration in ins_notes)
    first_vocal = min((t for t, _p, _d in vocal.notes), default=None)
    first_ins = min((t for t, _p, _d in ins_notes), default=None)
    pre_notes = [n for n in ins_notes if first_vocal is not None and n[0] < first_vocal]
    pre_dur = sum(float(d) for _t, _p, d in pre_notes)
    active_ins_bars = sum(
        1 for start, length, _meter in ins_bars
        if any(t < start + length and t + d > start for t, _p, d in ins_notes))
    seconds = lambda ticks: round(float(ticks) * 60.0 / float(bpm), 2)  # noqa: E731
    return {
        'bpm': bpm,
        'total_duration_s': round(total * 60.0 / float(bpm), 2),
        'first_vocal_s': seconds(first_vocal) if first_vocal is not None else None,
        'first_instrument_s': seconds(first_ins) if first_ins is not None else None,
        'instrument_before_vocal': bool(
            first_ins is not None and first_vocal is not None and first_ins < first_vocal),
        'pre_vocal_instrument_s': round(pre_dur * 60.0 / float(bpm), 2),
        'pre_vocal_instrument_notes': len(pre_notes),
        'instrument_active_bars': active_ins_bars,
        'instrument_total_bars': len(vocal.bars),
        'instrument_note_time_share': round(idur / total, 4),
        'instrument_note_time_share_of_notes': (
            round(idur / (vdur + idur), 4) if (vdur + idur) else None),
        'vocal_rest_share': round(1.0 - vdur / total, 4),
    }


def _form_timing_from_work(text: str) -> dict | None:
    try:
        vocal = abclib.read_abc(text, voice='Vocal', strict=True, require_lyrics=True)
    except Exception:  # noqa: BLE001
        return None
    if not vocal.get('ok'):
        return None
    bpm = vocal.get('bpm')
    total_ticks = float(vocal.get('total_ticks') or 0)
    if not bpm or not total_ticks:
        return None
    v_events = vocal.get('events') or []
    ins_events = []
    ins_parsed = None
    if C._authoring_has_two_voices(text):
        try:
            ins_parsed = abclib.read_abc(
                text, voice='Ins', strict=True, require_lyrics=False)
            if ins_parsed.get('ok'):
                ins_events = ins_parsed.get('events') or []
            else:
                ins_parsed = None
        except Exception:  # noqa: BLE001
            ins_parsed = None
    vdur = sum(float(e.get('dur') or 0) for e in v_events)
    idur = sum(float(e.get('dur') or 0) for e in ins_events)
    first_vocal = min((e.get('start') or 0 for e in v_events), default=None)
    first_ins = min((e.get('start') or 0 for e in ins_events), default=None)
    pre_events = [e for e in ins_events
                  if first_vocal is not None and (e.get('start') or 0) < first_vocal]
    pre_dur = sum(float(e.get('dur') or 0) for e in pre_events)
    ins_bars = (ins_parsed or {}).get('bars') or []
    active_ins_bars = sum(
        1 for bar in ins_bars
        if any(tok.get('kind') == 'note' for tok in (bar.get('tokens') or [])))
    seconds = lambda ticks: round(float(ticks) * 60.0 / (float(bpm) * 8.0), 2)  # noqa: E731
    return {
        'bpm': bpm,
        'total_duration_s': seconds(total_ticks),
        'first_vocal_s': seconds(first_vocal) if first_vocal is not None else None,
        'first_instrument_s': seconds(first_ins) if first_ins is not None else None,
        'instrument_before_vocal': bool(
            first_ins is not None and first_vocal is not None and first_ins < first_vocal),
        'pre_vocal_instrument_s': seconds(pre_dur),
        'pre_vocal_instrument_notes': len(pre_events),
        'instrument_active_bars': active_ins_bars,
        'instrument_total_bars': len(vocal.get('bars') or []),
        'instrument_note_time_share': round(idur / total_ticks, 4),
        'instrument_note_time_share_of_notes': (
            round(idur / (vdur + idur), 4) if (vdur + idur) else None),
        'vocal_rest_share': round(1.0 - vdur / total_ticks, 4),
    }


def _form_measures(work_text: str, score_text: str | None,
                   manifest: dict | None) -> dict:
    timing = _form_timing_from_score(score_text)
    timing_source = 'score' if timing is not None else None
    if timing is None:
        timing = _form_timing_from_work(work_text)
        timing_source = 'work' if timing is not None else None
    result = {
        'info_only': True,
        'note': ('قياسات شكل للعلم فقط: بلا تحذيرات ولا عتبات ولا أثر على رمز '
                 'الخروج ولا تغذية راجعة لحلقة الوكيل؛ سماع المالك هو الحكم.'),
        'timing_source': timing_source,
    }
    if timing:
        result.update(timing)
    if isinstance(manifest, dict):
        summary = manifest.get('summary') or {}
        jb = summary.get('join_breath_bars')
        if jb is None:
            jb = sum(int(b.get('n_bars') or 1)
                     for b in (manifest.get('join_breaths') or []))
        result['join_breath_bars'] = int(jb)
    else:
        result['join_breath_bars'] = None
    result['repeated_section_return'] = _repeated_section_return(manifest)
    result['reference_context'] = dict(_REFERENCE_CONTEXT)
    return result


def _compact_report(rep: dict) -> dict:
    return {
        'status': rep.get('status'),
        'exit_code': rep.get('exit_code'),
        'dialect': rep.get('dialect'),
        'headline': rep.get('headline'),
        'outcome': rep.get('outcome'),
        'warnings': rep.get('warnings') or [],
        'n_warnings': rep.get('n_warnings'),
        'structural_errors': rep.get('structural_errors') or [],
        'n_structural_errors': rep.get('n_structural_errors'),
        'metrics': rep.get('metrics'),
        'maqam_note': rep.get('maqam_note'),
        'line_group_source': rep.get('line_group_source'),
        'line_warnings_skipped': rep.get('line_warnings_skipped'),
        'by_line': rep.get('by_line') or [],
        'comparison': rep.get('comparison'),
    }


def _cadence_context(plan_path: str | Path | None) -> dict:
    """Advisory plan context: does the final line record a cadence choice?"""
    ctx = {
        'plan_supplied': bool(plan_path),
        'status': 'not_checked',
        'final_line': None,
        'has_cadence_choice': None,
        'cadence_card': None,
        'override_last_midi': None,
        'explicit_steps': False,
        'note': 'لم تُمرَّر --plan؛ لم يُفحص اختيار قفلة السطر الأخير.',
    }
    if not plan_path:
        return ctx
    try:
        plan = PC._read_json_arg(str(plan_path), 'plan')
    except (PC.PlanError, OSError) as exc:
        ctx.update({'status': 'unknown', 'error': str(exc)})
        return ctx
    lines = plan.get('lines') if isinstance(plan, dict) else None
    if not isinstance(lines, list) or not lines:
        ctx['status'] = 'unknown'
        return ctx
    final_line = next((ln for ln in reversed(lines) if isinstance(ln, dict)), None)
    if final_line is None:
        ctx['status'] = 'unknown'
        return ctx
    cad = final_line.get('cadence')
    card = None
    override = None
    explicit_steps = False
    if isinstance(cad, dict):
        raw_card = cad.get('card')
        if isinstance(raw_card, str) and raw_card.strip():
            card = raw_card.strip()
        if cad.get('override_last_midi') is not None:
            override = cad.get('override_last_midi')
        explicit_steps = bool(cad.get('steps') or cad.get('notes'))
    has_choice = bool(card or override is not None or explicit_steps)
    ctx.update({
        'status': 'checked',
        'final_line': final_line.get('line'),
        'has_cadence_choice': has_choice,
        'cadence_card': card,
        'override_last_midi': override,
        'explicit_steps': explicit_steps,
        'note': ('سياق استرشادي فقط من الخطة: لا يشترط بطاقة قفلة ولا يغيّر رمز الخروج.'),
    })
    return ctx


def review(work_path: str | Path, *, score_path: str | Path | None = None,
           sidecar_path: str | Path | None = None,
           plan_path: str | Path | None = None,
           bank_dir: str | Path | None = None,
           refs_dir: str | Path | None = None,
           ledger_path: str | Path | None = None,
           maqam: str | None = None,
           thresholds_path: str | Path | None = None) -> dict:
    work_path = Path(work_path)
    try:
        work_text = work_path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        raise OSError(f'تعذّر قراءة work: {exc}') from exc
    try:
        tdoc = C.load_thresholds(thresholds_path or (ROOT / 'thresholds.json'))
    except Exception as exc:  # noqa: BLE001
        raise OSError(f'تعذّر تحميل العتبات: {exc}') from exc
    work_rep = C.check_score(
        work_text, tdoc, maqam=maqam, filename=str(work_path), native=False,
        include_by_line=True, include_compare=True)
    copy_rep = G.guard_text(work_text, refs_dir=refs_dir or (ROOT / 'refs'))

    score_rep = None
    score_text = None
    if score_path:
        score_path = Path(score_path)
        try:
            score_text = score_path.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            raise OSError(f'تعذّر قراءة score: {exc}') from exc
        sidecar = None
        if sidecar_path:
            try:
                sidecar = json.loads(Path(sidecar_path).read_text(encoding='utf-8'))
            except (OSError, ValueError) as exc:
                raise OSError(f'تعذّر قراءة sidecar: {exc}') from exc
        srep = C.check_score(
            score_text, tdoc, maqam=maqam, filename=str(score_path), native=None,
            sidecar=sidecar, include_by_line=True, include_compare=True)
        score_rep = _compact_report(srep)

    plan_review = None
    plan_manifest = None
    if plan_path:
        try:
            plan = PC._read_json_arg(str(plan_path), 'plan')
            bdir = Path(bank_dir) if bank_dir else (ROOT / 'bank')
            _text, manifest = PC.compile_plan(plan, bdir, include_review=True)
            plan_manifest = manifest
            msum = manifest.get('summary') or {}
            plan_review = {
                'warnings': manifest.get('warnings') or [],
                'summary': {k: msum.get(k) for k in (
                    'n_lines', 'bpm', 'nominal_duration_s', 'rest_share_estimate',
                    'trailing_padding_share', 'fit_cycle_counts', 'phrase_lines',
                    'phrase_line_share', 'bank_note_share') if k in msum},
            }
        except (PC.PlanError, OSError) as exc:
            plan_review = {'error': str(exc), 'warnings': []}

    ledger_entry = None
    if ledger_path:
        entry = {}
        if plan_path:
            try:
                plan = PC._read_json_arg(str(plan_path), 'plan')
                cards, refs = [], []
                for ln in plan.get('lines') or []:
                    if not isinstance(ln, dict):
                        continue
                    for field in ('phrase', 'rhythm', 'contour', 'cadence'):
                        obj = ln.get(field)
                        if isinstance(obj, dict) and obj.get('card'):
                            cid = str(obj['card'])
                            if cid not in cards:
                                cards.append(cid)
                            m = re.search(r'(?:ref_\d+|yt_[A-Za-z0-9_-]+)', cid)
                            if m and m.group(0) not in refs:
                                refs.append(m.group(0))
                entry = {
                    'score_id': Path(score_path).name if score_path else work_path.name,
                    'cards': cards,
                    'refs': refs,
                    'bpm': plan.get('bpm'),
                    'meter': plan.get('meter'),
                    'key': plan.get('key'),
                }
            except (PC.PlanError, OSError):
                entry = {'score_id': Path(score_path).name if score_path else work_path.name}
        else:
            entry = {'score_id': Path(score_path).name if score_path else work_path.name}
        import usage_log  # noqa: E402
        rec = usage_log.append_entry(ledger_path, entry)
        ledger_entry = {'path': str(ledger_path), 'entry': rec}

    out = {
        'version': VERSION,
        'tool': 'scripts/review.py',
        'work': str(work_path),
        'score': str(score_path) if score_path else None,
        'work_report': _compact_report(work_rep),
        'score_report': score_rep,
        'copy_guard': copy_rep,
        'plan_review': plan_review,
        'cadence_context': _cadence_context(plan_path),
        'ledger': ledger_entry,
        'advisory_codes': ([w.get('code') for w in (work_rep.get('warnings') or [])]
                           + (['copy_guard_scale_robust']
                              if (copy_rep.get('scale_robust_matches') or []) else [])),
    }
    work_inst = _instrument_stats_from_work(work_text)
    score_inst = _instrument_stats_from_score(score_text) if score_text else None
    source = _instrument_source_from_manifest(plan_manifest)
    if source is None:
        prov = _instrument_provenance_from_work(work_text)
        if prov:
            source = {'provenance': prov}
    if work_inst or score_inst or source:
        primary = work_inst or score_inst or {}
        inst_block = {
            'info_only': True,
            'note': 'معلومات الآلة للعلم فقط؛ لا تحذيرات ولا عتبات ولا تأثير على رمز الخروج.',
        }
        for k in ('n_notes', 'n_bars', 'n_active_bars', 'rest_share',
                  'min_midi', 'max_midi', 'range_semitones', 'mean_midi'):
            if k in primary:
                inst_block[k] = primary[k]
        if work_inst:
            inst_block['work'] = work_inst
        if score_inst:
            inst_block['score'] = score_inst
        if source:
            inst_block['source'] = source
        out['instrument'] = inst_block
    out['form_measures'] = _form_measures(work_text, score_text, plan_manifest)
    return out


SCHEMA = {
    'tool': 'scripts/review.py', 'version': VERSION,
    'description': 'Production-line post-write report: full check + copy guard on work.abc + plan advisories; changes nothing.',
    'cli_flags': ['--work', '--score', '--sidecar', '--plan', '--bank', '--refs',
                  '--ledger', '--thresholds', '--maqam', '--out', '--compact',
                  '--fail-on-copy', '--schema'],
    'output_top_keys': ['version', 'tool', 'work', 'score', 'work_report',
                        'score_report', 'copy_guard', 'plan_review', 'cadence_context',
                        'ledger', 'advisory_codes', 'instrument', 'form_measures'],
    'exit_codes': {'0': 'report produced', '1': '--fail-on-copy and copy match',
                   '2': 'unreadable input'},
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='مراجعة ما بعد الكتابة (خط الإنتاج): فحص كامل + حارس نسخ')
    ap.add_argument('--work', default=None, help='ملف work.abc (مطلوب إلا مع --schema)')
    ap.add_argument('--score', default=None, help='ملف score.abc (اختياري)')
    ap.add_argument('--sidecar', default=None, help='sidecar.score.json (اختياري مع --score)')
    ap.add_argument('--plan', default=None, help='plan.json (لتحذيرات الخطة الاستشارية)')
    ap.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك')
    ap.add_argument('--refs', default=str(ROOT / 'refs'), help='مجلد المراجع')
    ap.add_argument('--ledger', default=None, help='سجل JSONL محلي لخط الإنتاج (اختياري)')
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'))
    ap.add_argument('--maqam', default=None)
    ap.add_argument('--out', default=None, help='اكتب التقرير JSON هنا')
    ap.add_argument('--compact', action='store_true')
    ap.add_argument('--fail-on-copy', action='store_true',
                    help='أعطِ رمز 1 عند وجود تطابق نسخ')
    ap.add_argument('--schema', action='store_true')
    args = ap.parse_args(argv)
    if args.schema:
        print(json.dumps(SCHEMA, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
        return 0
    if not args.work:
        ap.error('the following arguments are required: --work')
    try:
        rep = review(
            args.work, score_path=args.score, sidecar_path=args.sidecar,
            plan_path=args.plan, bank_dir=args.bank, refs_dir=args.refs,
            ledger_path=args.ledger, maqam=args.maqam,
            thresholds_path=args.thresholds)
    except OSError as exc:
        err = {'version': VERSION, 'tool': 'scripts/review.py', 'status': 'error',
               'error': str(exc)}
        print(json.dumps(err, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None))
        return 2
    txt = json.dumps(rep, ensure_ascii=False,
                     separators=(',', ':') if args.compact else None,
                     indent=None if args.compact else 1)
    if args.out:
        Path(args.out).write_text(txt + '\n', encoding='utf-8')
    print(txt)
    if args.fail_on_copy and not (rep.get('copy_guard') or {}).get('ok'):
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
