#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_provenance.py — التحقق من أصل (provenance) ملف عمل مقابل خطته.

يعيد ترجمة plan.json حتميًا بـplan_compile، ثم يقارن كل كتلة سطر في work.abc
(تعليق `% section:` إن وُجد، `% provenance:`، سطر الموسيقى، سطر `w:`) بالمخرَج
المتوقع. النجاح يعني أن ادعاءات البطاقات في الملف ناتجة فعلًا من الخطة ومن
البطاقات المطبَّقة، لا نصوصًا حرة.

الاستعمال:
  python3 scripts/verify_provenance.py --work work.abc --plan plan.json --compact
  python3 scripts/verify_provenance.py --work work.abc --plan plan.json --out report.json
"""
from __future__ import annotations

import argparse
import hashlib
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
import plan_compile as PC  # noqa: E402


def _parse_blocks(text: str) -> list[dict]:
    lines = text.splitlines()
    blocks: list[dict] = []
    section = None
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith('% section:'):
            section = s.split(':', 1)[1].strip()
            i += 1
            continue
        if s.startswith('% provenance:') and re.match(r'^% provenance: line \d+:', s):
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            music = lines[j].strip() if j < len(lines) else ''
            k = j + 1
            while k < len(lines) and not lines[k].strip():
                k += 1
            wline = lines[k].strip() if k < len(lines) else ''
            raw = '\n'.join([s, music, wline]) + '\n'
            blocks.append({
                'section': section,
                'provenance': s,
                'music': music,
                'w': wline,
                'block_sha256': hashlib.sha256(raw.encode('utf-8')).hexdigest(),
            })
            i = k + 1
            continue
        i += 1
    return blocks


_TWO_VOICE_PROV_RE = re.compile(r'^% provenance: (?:line (\d+)|instrument (\d+)):')


def _parse_two_voice_blocks(text: str) -> list[dict]:
    """Parse blocks of the two-voice authoring work file (Vocal + Ins)."""
    lines = text.splitlines()
    blocks: list[dict] = []
    section = None
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith('% section:'):
            section = s.split(':', 1)[1].strip()
            i += 1
            continue
        m = _TWO_VOICE_PROV_RE.match(s)
        if not m:
            i += 1
            continue
        line_no = int(m.group(1)) if m.group(1) else None
        inst_no = int(m.group(2)) if m.group(2) else None
        kind = 'line' if line_no is not None else 'instrument'
        number = line_no if line_no is not None else inst_no
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        vocal_tag = lines[j].strip() if j < len(lines) else ''
        j += 1
        vocal = lines[j].strip() if j < len(lines) else ''
        j += 1
        wline = ''
        if j < len(lines) and lines[j].strip().startswith('w:'):
            wline = lines[j].strip()
            j += 1
        ins_tag = lines[j].strip() if j < len(lines) else ''
        j += 1
        ins = lines[j].strip() if j < len(lines) else ''
        j += 1
        raw = '\n'.join([s, vocal_tag, vocal] + ([wline] if wline else []) + [ins_tag, ins]) + '\n'
        blocks.append({
            'kind': kind, 'number': number, 'section': section,
            'provenance': s, 'vocal_tag': vocal_tag, 'vocal': vocal,
            'w': wline, 'ins_tag': ins_tag, 'ins': ins,
            'sha256': hashlib.sha256(raw.encode('utf-8')).hexdigest(),
        })
        i = j
    return blocks


def _verify_two_voice(work_text: str, exp_text: str, manifest: dict) -> dict:
    exp_blocks = _parse_two_voice_blocks(exp_text)
    act_blocks = _parse_two_voice_blocks(work_text)
    issues: list[dict] = []
    act_map = {(b['kind'], b['number']): b for b in act_blocks}
    if len(act_blocks) != len(exp_blocks):
        issues.append({'code': 'extra_blocks' if len(act_blocks) > len(exp_blocks) else 'missing_blocks',
                       'expected': len(exp_blocks), 'actual': len(act_blocks)})
    mlines = manifest.get('lines') or []
    line_by_no = {int(r.get('line')): r for r in mlines}
    lines_report: list[dict] = []
    verified = 0
    exp_line_blocks = [b for b in exp_blocks if b['kind'] == 'line']
    for idx, exp in enumerate(exp_line_blocks):
        mline = line_by_no.get(exp['number'], mlines[idx] if idx < len(mlines) else {})
        act = act_map.get(('line', exp['number']))
        fields = []
        if act is None:
            fields = ['missing_block']
        else:
            for field in ('section', 'provenance', 'vocal', 'w', 'ins'):
                if act.get(field) != exp.get(field):
                    fields.append(field)
        ok = not fields
        if ok:
            verified += 1
        else:
            issues.append({'line': exp['number'], 'code': 'line_mismatch', 'fields': fields})
        transforms = mline.get('transforms') or {}
        lines_report.append({
            'line': mline.get('line', exp['number']),
            'section': mline.get('section'),
            'source': mline.get('source'),
            'components': mline.get('components'),
            'cards': mline.get('cards'),
            'fit_effects': {
                'rhythm': transforms.get('rhythm_fit_effect'),
                'contour': transforms.get('contour_fit_effect'),
                'phrase': transforms.get('phrase_fit_effect'),
            },
            'entry_rest': transforms.get('entry_rest'),
            'bank_rhythm_share': mline.get('bank_rhythm_share'),
            'bank_pitch_share': mline.get('bank_pitch_share'),
            'bank_note_share': mline.get('bank_note_share'),
            'verified': ok,
            'provenance': mline.get('provenance'),
            'adaptation': mline.get('adaptation'),
        })
    inst_manifest = manifest.get('instrument') or {}
    inst_blocks_m = inst_manifest.get('blocks') or []
    inst_by_no = {int(b.get('index')): b for b in inst_blocks_m}
    exp_inst_blocks = [b for b in exp_blocks if b['kind'] == 'instrument']
    inst_report_blocks = []
    inst_verified = 0
    for exp in exp_inst_blocks:
        mb = inst_by_no.get(exp['number'], {})
        act = act_map.get(('instrument', exp['number']))
        fields = []
        if act is None:
            fields = ['missing_block']
        else:
            for field in ('section', 'provenance', 'vocal', 'w', 'ins'):
                if act.get(field) != exp.get(field):
                    fields.append(field)
        ok = not fields
        if ok:
            inst_verified += 1
        else:
            issues.append({'instrument': exp['number'], 'code': 'instrument_block_mismatch',
                           'fields': fields})
        inst_report_blocks.append({
            'index': mb.get('index', exp['number']),
            'role': mb.get('role'),
            'placement': mb.get('placement'),
            'card': mb.get('card'),
            'tier': mb.get('tier'),
            'source': mb.get('source'),
            'n_bars': mb.get('n_bars'),
            'n_notes': mb.get('n_notes'),
            'rest_share': mb.get('rest_share'),
            'verified': ok,
            'fields': fields,
        })
    # Verify bar-by-bar alignment of Vocal and Ins directly.
    bar_alignment = False
    bar_error = None
    try:
        pv = abclib.read_abc(work_text, voice='Vocal', strict=True, require_lyrics=True)
        pi = abclib.read_abc(work_text, voice='Ins', strict=True, require_lyrics=False)
        if pv.get('ok') and pi.get('ok'):
            bv, bi = pv.get('bars') or [], pi.get('bars') or []
            if len(bv) == len(bi) and pv.get('total_ticks') == pi.get('total_ticks') \
                    and all(a.get('len') == b.get('len') and a.get('meter') == b.get('meter')
                            for a, b in zip(bv, bi)):
                bar_alignment = True
            else:
                bar_error = 'bar count/meter/ticks differ between Vocal and Ins'
        else:
            bar_error = '; '.join((pv.get('errors') or []) + (pi.get('errors') or []))[:200]
    except Exception as exc:  # noqa: BLE001
        bar_error = f'{type(exc).__name__}: {exc}'
    if not bar_alignment:
        issues.append({'code': 'instrument_bar_alignment', 'message': bar_error})
    if act_blocks and len(act_blocks) == len(exp_blocks) and work_text != exp_text and not issues:
        issues.append({'code': 'work_text_mismatch',
                       'message': 'الملف يختلف عن ناتج ترجمة الخطة (ترويسة أو سطور إضافية).'})
    elif work_text != exp_text and not issues:
        issues.append({'code': 'work_text_mismatch',
                       'message': 'الملف يختلف عن ناتج ترجمة الخطة (ترويسة أو سطور إضافية).'})
    n_lines = len(exp_line_blocks)
    msum = manifest['summary']
    def _is_cycle(row: dict, kind: str) -> bool:
        tr = row.get('transforms') or {}
        eff = tr.get(f'{kind}_fit_effect') or {}
        return eff.get('mode') == 'cycle' or tr.get(f'{kind}_fit') == 'cycle'
    fit_cycle_counts = {
        'rhythm': sum(1 for r in mlines if _is_cycle(r, 'rhythm')),
        'contour': sum(1 for r in mlines if _is_cycle(r, 'contour')),
        'any': sum(1 for r in mlines if _is_cycle(r, 'rhythm') or _is_cycle(r, 'contour')),
        'n_lines': len(mlines),
    }
    warnings: list[dict] = [dict(w) for w in (manifest.get('warnings') or [])]
    summary = {
        'n_lines': n_lines,
        'verified_lines': verified,
        'verified_share': (verified / n_lines) if n_lines else 0.0,
        'full_bank_lines': msum.get('full_bank_lines', 0),
        'partial_bank_lines': msum.get('partial_bank_lines', 0),
        'free_lines': msum.get('free_lines', 0),
        'full_bank_line_share': msum.get('full_bank_line_share', 0.0),
        'partial_bank_line_share': msum.get('partial_bank_line_share', 0.0),
        'free_line_share': msum.get('free_line_share', 0.0),
        'phrase_lines': msum.get('phrase_lines', 0),
        'phrase_line_share': msum.get('phrase_line_share', 0.0),
        'bank_rhythm_share': msum.get('bank_rhythm_share', 0.0),
        'bank_pitch_share': msum.get('bank_pitch_share', 0.0),
        'bank_note_share': msum.get('bank_note_share', 0.0),
        'mean_line_bank_note_share': msum.get('mean_line_bank_note_share', 0.0),
        'rest_share_estimate': msum.get('rest_share_estimate'),
        'trailing_padding_ticks_32': msum.get('trailing_padding_ticks_32'),
        'trailing_padding_share': msum.get('trailing_padding_share'),
        'nominal_duration_s': msum.get('nominal_duration_s'),
        'fit_cycle_counts': fit_cycle_counts,
    }
    plan_meta = manifest.get('plan') or {}
    manual_prov = plan_meta.get('provenance') or []
    generated_prov = plan_meta.get('provenance_generated') or []
    manual_unverified = bool(plan_meta.get('provenance_manual_unverified'))
    inst_summary = inst_manifest.get('summary') or {}
    ok_all = (not issues) and verified == n_lines and n_lines > 0 \
        and inst_verified == len(exp_inst_blocks) and bar_alignment
    result = {
        'version': 1,
        'checker': 'scripts/verify_provenance.py',
        'status': 'ok' if ok_all else 'mismatch',
        'pass': ok_all,
        'summary': summary,
        'manual_provenance_unverified': manual_unverified,
        'score_provenance': {
            'manual_count': len(manual_prov),
            'generated_count': len(generated_prov),
            'manual_unverified': manual_unverified,
        },
        'instrument': {
            'n_blocks': len(exp_inst_blocks),
            'verified_blocks': inst_verified,
            'verified_share': (inst_verified / len(exp_inst_blocks)) if exp_inst_blocks else 0.0,
            'bar_alignment': bar_alignment,
            'n_bars': inst_summary.get('n_bars'),
            'n_notes': inst_summary.get('n_notes'),
            'bank_note_share': inst_summary.get('bank_note_share'),
            'adapted_note_share': inst_summary.get('adapted_note_share'),
            'explicit_note_share': inst_summary.get('explicit_note_share'),
            'blocks': inst_report_blocks,
        },
        'issues': issues,
        'warnings': warnings,
        'lines': lines_report,
    }
    if manifest.get('join_breaths'):
        result['join_breaths'] = manifest.get('join_breaths')
    return result


def verify(work_text: str, plan: dict, bank_dir: Path | str, *,
           include_review: bool = False) -> dict:
    exp_text, manifest = PC.compile_plan(plan, bank_dir, include_review=include_review)
    if manifest.get('instrument') or manifest.get('join_breaths'):
        return _verify_two_voice(work_text, exp_text, manifest)
    exp_blocks = _parse_blocks(exp_text)
    act_blocks = _parse_blocks(work_text)
    issues: list[dict] = []
    lines_report: list[dict] = []
    verified = 0
    mlines = manifest.get('lines') or []
    for idx, exp in enumerate(exp_blocks):
        mline = mlines[idx] if idx < len(mlines) else {}
        act = act_blocks[idx] if idx < len(act_blocks) else None
        ok = False
        fields = []
        if act is None:
            fields = ['missing_block']
        else:
            for field in ('section', 'provenance', 'music', 'w'):
                if act.get(field) != exp.get(field):
                    fields.append(field)
            ok = not fields
        if ok:
            verified += 1
        else:
            issues.append({'line': mline.get('line', idx + 1), 'code': 'line_mismatch',
                           'fields': fields})
        transforms = mline.get('transforms') or {}
        lines_report.append({
            'line': mline.get('line', idx + 1),
            'section': mline.get('section'),
            'source': mline.get('source'),
            'components': mline.get('components'),
            'cards': mline.get('cards'),
            'fit_effects': {
                'rhythm': transforms.get('rhythm_fit_effect'),
                'contour': transforms.get('contour_fit_effect'),
                'phrase': transforms.get('phrase_fit_effect'),
            },
            'entry_rest': transforms.get('entry_rest'),
            'bank_rhythm_share': mline.get('bank_rhythm_share'),
            'bank_pitch_share': mline.get('bank_pitch_share'),
            'bank_note_share': mline.get('bank_note_share'),
            'verified': ok,
            'provenance': mline.get('provenance'),
            'adaptation': mline.get('adaptation'),
        })
    if len(act_blocks) > len(exp_blocks):
        issues.append({'code': 'extra_blocks', 'count': len(act_blocks) - len(exp_blocks)})
    if work_text != exp_text and not issues:
        issues.append({'code': 'work_text_mismatch',
                       'message': 'الملف يختلف عن ناتج ترجمة الخطة (ترويسة أو سطور إضافية).'})
    n_lines = len(exp_blocks)
    msum = manifest['summary']
    def _is_cycle(row: dict, kind: str) -> bool:
        tr = row.get('transforms') or {}
        eff = tr.get(f'{kind}_fit_effect') or {}
        return eff.get('mode') == 'cycle' or tr.get(f'{kind}_fit') == 'cycle'
    fit_cycle_counts = {
        'rhythm': sum(1 for r in mlines if _is_cycle(r, 'rhythm')),
        'contour': sum(1 for r in mlines if _is_cycle(r, 'contour')),
        'any': sum(1 for r in mlines if _is_cycle(r, 'rhythm') or _is_cycle(r, 'contour')),
        'n_lines': len(mlines),
    }
    warnings: list[dict] = [dict(w) for w in (manifest.get('warnings') or [])]
    summary = {
        'n_lines': n_lines,
        'verified_lines': verified,
        'verified_share': (verified / n_lines) if n_lines else 0.0,
        'full_bank_lines': msum.get('full_bank_lines', 0),
        'partial_bank_lines': msum.get('partial_bank_lines', 0),
        'free_lines': msum.get('free_lines', 0),
        'full_bank_line_share': msum.get('full_bank_line_share', 0.0),
        'partial_bank_line_share': msum.get('partial_bank_line_share', 0.0),
        'free_line_share': msum.get('free_line_share', 0.0),
        'phrase_lines': msum.get('phrase_lines', 0),
        'phrase_line_share': msum.get('phrase_line_share', 0.0),
        'bank_rhythm_share': msum.get('bank_rhythm_share', 0.0),
        'bank_pitch_share': msum.get('bank_pitch_share', 0.0),
        'bank_note_share': msum.get('bank_note_share', 0.0),
        'mean_line_bank_note_share': msum.get('mean_line_bank_note_share', 0.0),
        'rest_share_estimate': msum.get('rest_share_estimate'),
        'trailing_padding_ticks_32': msum.get('trailing_padding_ticks_32'),
        'trailing_padding_share': msum.get('trailing_padding_share'),
        'nominal_duration_s': msum.get('nominal_duration_s'),
        'fit_cycle_counts': fit_cycle_counts,
    }
    plan_meta = manifest.get('plan') or {}
    manual_prov = plan_meta.get('provenance') or []
    generated_prov = plan_meta.get('provenance_generated') or []
    manual_unverified = bool(plan_meta.get('provenance_manual_unverified'))
    ok_all = (not issues) and verified == n_lines and n_lines > 0
    return {
        'version': 1,
        'checker': 'scripts/verify_provenance.py',
        'status': 'ok' if ok_all else 'mismatch',
        'pass': ok_all,
        'summary': summary,
        'manual_provenance_unverified': manual_unverified,
        'score_provenance': {
            'manual_count': len(manual_prov),
            'generated_count': len(generated_prov),
            'manual_unverified': manual_unverified,
        },
        'issues': issues,
        'warnings': warnings,
        'lines': lines_report,
    }


SCHEMA = {
    'tool': 'scripts/verify_provenance.py', 'version': 1,
    'description': 'Recompile plan and verify work.abc against it; reports provenance and bank shares.',
    'cli_flags': ['--work', '--plan', '--bank', '--brief', '--review', '--compact', '--out', '--schema'],
    'full_report_keys': ['version', 'checker', 'status', 'pass', 'summary',
                         'manual_provenance_unverified', 'score_provenance', 'issues',
                         'warnings', 'lines'],
    'brief_keys': ['brief', 'version', 'checker', 'status', 'pass', 'verified_lines',
                   'n_lines', 'verified_share', 'issues', 'issues_count',
                   'manual_provenance_unverified', 'fit_cycle_counts', 'warnings',
                   'instrument'],
    'summary_keys': ['n_lines', 'verified_lines', 'verified_share', 'full_bank_lines',
                     'partial_bank_lines', 'free_lines', 'phrase_lines', 'phrase_line_share',
                     'bank_rhythm_share',
                     'bank_pitch_share', 'bank_note_share', 'rest_share_estimate',
                     'trailing_padding_ticks_32', 'trailing_padding_share',
                     'nominal_duration_s', 'fit_cycle_counts'],
    'exit_codes': {'0': 'verified', '1': 'mismatch or invalid plan', '2': 'unreadable work/plan/bank'},
}


def _brief_report(rep: dict) -> dict:
    s = rep.get('summary') or {}
    issues = rep.get('issues') or []
    out = {
        'brief': True,
        'version': rep.get('version'),
        'checker': rep.get('checker'),
        'status': rep.get('status'),
        'pass': rep.get('pass'),
        'verified_lines': s.get('verified_lines'),
        'n_lines': s.get('n_lines'),
        'verified_share': s.get('verified_share'),
        'issues': issues,
        'issues_count': len(issues),
        'manual_provenance_unverified': rep.get('manual_provenance_unverified'),
        'fit_cycle_counts': s.get('fit_cycle_counts'),
        'warnings': rep.get('warnings') or [],
    }
    if 'error' in rep:
        out['error'] = rep.get('error')
    if 'instrument' in rep:
        out['instrument'] = rep.get('instrument')
    if 'join_breaths' in rep:
        out['join_breaths'] = rep.get('join_breaths')
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='تحقق من provenance ملف عمل مقابل خطة plan_compile (إعادة ترجمة حتمية).')
    ap.add_argument('--work', default=None, help='ملف work.abc')
    ap.add_argument('--plan', default=None, help='مسار plan.json أو JSON مباشر أو - لـstdin')
    ap.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك (cards.jsonl)')
    ap.add_argument('--brief', action='store_true',
                    help='اطبع كائن ملخص مسطحًا (القرار والعدّ) بدل التقرير الكامل')
    ap.add_argument('--review', action='store_true',
                    help='أضف التحذيرات الاستشارية (للمراجعة بعد الكتابة)؛ الافتراضي بلا تحذيرات')
    ap.add_argument('--compact', action='store_true', help='JSON مضغوط')
    ap.add_argument('--out', default=None, help='اكتب تقرير JSON هنا أيضًا')
    ap.add_argument('--schema', action='store_true', help='اطبع مخططًا مختصرًا للمدخلات والخيارات')
    args = ap.parse_args(argv)

    def _emit(rep: dict, code: int) -> int:
        out_rep = _brief_report(rep) if args.brief else rep
        txt = json.dumps(out_rep, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1)
        if args.out:
            abclib.atomic_write_text(args.out, txt + '\n')
        print(txt)
        return code

    if args.schema:
        print(json.dumps(SCHEMA, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
        return 0
    if not args.work or not args.plan:
        ap.error('the following arguments are required: --work and --plan')

    try:
        work_text = Path(args.work).read_text(encoding='utf-8')
    except OSError as exc:
        return _emit({'version': 1, 'checker': 'scripts/verify_provenance.py',
                      'status': 'error', 'pass': False,
                      'error': {'code': 'work_unreadable', 'message': str(exc)}}, 2)
    try:
        plan = PC._read_json_arg(args.plan, 'plan')
    except PC.PlanError as exc:
        return _emit({'version': 1, 'checker': 'scripts/verify_provenance.py',
                      'status': 'error', 'pass': False,
                      'error': {'code': 'invalid_plan', 'message': str(exc)}}, 1)
    except OSError as exc:
        return _emit({'version': 1, 'checker': 'scripts/verify_provenance.py',
                      'status': 'error', 'pass': False,
                      'error': {'code': 'plan_unreadable', 'message': str(exc)}}, 2)
    try:
        rep = verify(work_text, plan, args.bank, include_review=args.review)
    except PC.PlanError as exc:
        return _emit({'version': 1, 'checker': 'scripts/verify_provenance.py',
                      'status': 'error', 'pass': False,
                      'error': {'code': 'invalid_plan', 'message': str(exc)}}, 1)
    except OSError as exc:
        return _emit({'version': 1, 'checker': 'scripts/verify_provenance.py',
                      'status': 'error', 'pass': False,
                      'error': {'code': 'bank_unavailable', 'message': str(exc)}}, 2)
    return _emit(rep, 0 if rep['pass'] else 1)


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
