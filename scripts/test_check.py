#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_check.py — اختبار شامل لـ check.py:

1) 100% من المراجع المحجوزة (20% من القصائد) تُقبل بنيويًا (مع تحذيرات حيث يلزم).
2) ≥95% من العيوب البنيوية تُرفض (مع مطابقة رمز الخطأ المتوقع).
3) بذور الرتابة تُقبل بنيويًا وتُلتقط تحذيراتها المتوقعة.
4) الفاحص بلا فحص أصالة/نسخ: لا حقل authenticity ولا علم --refs، والنسخ الحرفي لا يُرفض.
5) اختبار CLI (رموز الخروج 0/1/2) وملاحظة المقام الناعمة لا تغيّر القبول.

الاستعمال:
  python3 scripts/test_check.py
  python3 scripts/test_check.py --out reports/check_test_report.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import check  # noqa: E402
import corrupt  # noqa: E402

VERSION = 1
TMP_DEFAULT = Path('/tmp/opencode/check_test_corruptions')


def _load_groups(refs_dir: Path) -> dict[str, str]:
    out = {}
    for p in sorted(refs_dir.glob('ref_*.json')):
        rj = json.loads(p.read_text(encoding='utf-8'))
        out[rj['id']] = rj.get('lyric_group_id')
    return out


def _run_cli(args: list[str]) -> tuple[int, dict | None, str]:
    cp = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'check.py'), *args],
                        capture_output=True, text=True, encoding='utf-8', timeout=180)
    rep = None
    try:
        rep = json.loads(cp.stdout)
    except Exception:  # noqa: BLE001
        pass
    return cp.returncode, rep, (cp.stderr or '')[-400:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='اختبار check.py على المراجع المحجوزة والعيوب والبذور')
    ap.add_argument('--refs', default=str(ROOT / 'refs'))
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'))
    ap.add_argument('--bank', default=str(ROOT / 'bank'))
    ap.add_argument('--corrupt-dir', default=str(TMP_DEFAULT))
    ap.add_argument('--out', default=str(ROOT / 'reports' / 'check_test_report.json'))
    args = ap.parse_args(argv)

    refs_dir = Path(args.refs)
    thresholds_path = Path(args.thresholds)
    bank_dir = Path(args.bank)
    corr_dir = Path(args.corrupt_dir)

    T = check.load_thresholds(thresholds_path)
    groups = _load_groups(refs_dir)
    test_refs = list(T['split']['test_refs'])
    build_refs = list(T['split']['build_refs'])

    rep: dict = {
        'version': VERSION, 'generator': 'scripts/test_check.py',
        'thresholds': str(thresholds_path), 'refs': str(refs_dir),
        'split': {'n_groups_build': T['split']['n_groups_build'],
                  'n_groups_test': T['split']['n_groups_test'],
                  'n_refs_build': T['split']['n_refs_build'],
                  'n_refs_test': T['split']['n_refs_test'],
                  'seed': T['split']['seed']},
    }

    # ------------------------------------------------------------------
    # 1) المراجع المحجوزة: قبول بنيوي 100%
    # ------------------------------------------------------------------
    heldout = []
    max_match_len_heldout = 0
    max_match_ref_heldout = None
    for rid in test_refs:
        text = (refs_dir / f'{rid}.abc').read_text(encoding='utf-8')
        gid = groups[rid]
        r = check.check_score(text, T, filename=f'{rid}.abc')
        # أقصى تطابق مع مراجع خارج مجموعة المرجع (حتى لو <12) عادة لا يُعرض في التقرير لأن find_matches يبدأ من 12
        heldout.append({
            'ref': rid, 'exit_code': r['exit_code'], 'status': r['status'],
            'n_warnings': r['n_warnings'],
            'warning_codes': [w['code'] for w in r['warnings']],
            'structural_errors': [e['code'] for e in r['structural_errors']],
        })
    n_held = len(heldout)
    n_acc = sum(1 for x in heldout if x['exit_code'] == 0)
    warn_codes = Counter(c for x in heldout for c in x['warning_codes'])
    by_ref = {x['ref']: x for x in heldout}
    rep['heldout'] = {
        'n': n_held, 'accepted': n_acc, 'accept_rate': round(n_acc / n_held, 4) if n_held else 0.0,
        'rejected': [x for x in heldout if x['exit_code'] != 0],
        'accepted_with_warnings': sum(1 for x in heldout if x['exit_code'] == 0 and x['n_warnings'] > 0),
        'total_warnings': sum(x['n_warnings'] for x in heldout),
        'warnings_by_code': dict(warn_codes),
        'max_warnings_on_one_ref': max((x['n_warnings'] for x in heldout), default=0),
    }

    # ------------------------------------------------------------------
    # 2) توليد النسخ المعيبة وفحصها
    # ------------------------------------------------------------------
    man = corrupt.make_corruptions(corr_dir, refs_dir, thresholds_path, bank_dir)
    rep['corruptions'] = {'counts': man['counts'], 'dir': str(corr_dir)}

    struct_by_defect = defaultdict(lambda: {'n': 0, 'rejected': 0, 'expected_code_hits': 0,
                                            'exit_counts': Counter(), 'error_codes': Counter(),
                                            'samples': []})
    struct_total = 0
    struct_rejected = 0
    struct_code_hits = 0
    for s in man['seeds']:
        if s['kind'] != 'structural':
            continue
        struct_total += 1
        d = struct_by_defect[s['defect']]
        d['n'] += 1
        f = corr_dir / s['file']
        if not f.exists():
            d['exit_counts']['missing_file'] += 1
            continue
        text = f.read_text(encoding='utf-8')
        r = check.check_score(text, T, filename=s['file'])
        codes = [e['code'] for e in r['structural_errors']]
        d['exit_counts'][r['exit_code']] += 1
        for c in codes:
            d['error_codes'][c] += 1
        if r['exit_code'] == 1:
            struct_rejected += 1
            d['rejected'] += 1
        hit = s['expected_error_code'] in codes
        if hit:
            struct_code_hits += 1
            d['expected_code_hits'] += 1
        if not hit and len(d['samples']) < 3:
            d['samples'].append({'name': s['name'], 'expected': s['expected_error_code'],
                                 'exit_code': r['exit_code'], 'codes': codes[:5]})

    by_defect_out = {}
    for k, v in sorted(struct_by_defect.items()):
        by_defect_out[k] = {
            'n': v['n'], 'rejected': v['rejected'],
            'reject_rate': round(v['rejected'] / v['n'], 4) if v['n'] else 0.0,
            'expected_code_hits': v['expected_code_hits'],
            'exit_counts': {str(kk): vv for kk, vv in v['exit_counts'].items()},
            'error_codes': dict(v['error_codes']),
            'samples_not_hit': v['samples'],
        }
    rep['structural'] = {
        'n': struct_total, 'rejected': struct_rejected,
        'reject_rate': round(struct_rejected / struct_total, 4) if struct_total else 0.0,
        'expected_code_hits': struct_code_hits,
        'expected_code_hit_rate': round(struct_code_hits / struct_total, 4) if struct_total else 0.0,
        'by_defect': by_defect_out,
    }

    # ------------------------------------------------------------------
    # 3) بذور الرتابة: قبول بنيوي + التقاط كل التحذيرات المتوقعة
    # ------------------------------------------------------------------
    warn_seeds = []
    for s in man['seeds']:
        if s['kind'] != 'warning':
            continue
        text = (corr_dir / s['file']).read_text(encoding='utf-8')
        r = check.check_score(text, T, filename=s['file'])
        wcodes = [w['code'] for w in r['warnings']]
        expected = list(s.get('expected_warning_codes') or [])
        missing = [c for c in expected if c not in wcodes]
        new_codes = {'line_start_pattern_dominant', 'melisma_end_dominant'}
        new_positions_ok = all(
            bool(w.get('positions'))
            for w in r['warnings']
            if w['code'] in new_codes and w['code'] in expected
        )
        warn_seeds.append({
            'name': s['name'], 'defect': s['defect'],
            'exit_code': r['exit_code'], 'status': r['status'],
            'expected_warning_codes': expected, 'missing_warning_codes': missing,
            'detected': not missing, 'structurally_accepted': r['exit_code'] == 0,
            'warning_codes': wcodes,
            'new_warning_positions_ok': new_positions_ok,
            'n_structural_errors': r['n_structural_errors'],
        })
    rep['warning_seeds'] = {
        'n': len(warn_seeds),
        'structurally_accepted': sum(1 for x in warn_seeds if x['structurally_accepted']),
        'detected': sum(1 for x in warn_seeds if x['detected']),
        'all_detected': all(x['detected'] for x in warn_seeds),
        'all_accepted': all(x['structurally_accepted'] for x in warn_seeds),
        'seeds': warn_seeds,
    }

    # ------------------------------------------------------------------
    # 4) لا فحص أصالة/نسخ: التقرير بلا حقل authenticity والعلم --refs غير موجود
    # ------------------------------------------------------------------
    _probe = check.check_score((refs_dir / f'{test_refs[0]}.abc').read_text(encoding='utf-8'), T)
    rep['no_originality_feature'] = {
        'report_has_authenticity': 'authenticity' in _probe,
        'report_has_originality': 'originality' in _probe,
        'has_load_corpus': hasattr(check, 'load_corpus'),
        'has_refcorpus': hasattr(check, 'RefCorpus'),
        'has_auth_k': hasattr(check, 'AUTH_K'),
        'pass': ('authenticity' not in _probe and 'originality' not in _probe
                 and not hasattr(check, 'load_corpus') and not hasattr(check, 'RefCorpus')
                 and not hasattr(check, 'AUTH_K')),
    }

    # ------------------------------------------------------------------
    # 5) اختبار CLI (0/1/2) + ملاحظة المقام الناعمة
    # ------------------------------------------------------------------
    cli_tests = []
    # 5a) مرجع محجوز + مقام ناعم: يجب أن يبقى مقبولًا (0)
    rid0 = test_refs[0]
    base_wo_maqam = check.check_score((refs_dir / f'{rid0}.abc').read_text(encoding='utf-8'), T,
                                      filename=f'{rid0}.abc')
    rc, j, errtail = _run_cli([str(refs_dir / f'{rid0}.abc'),
                               '--thresholds', str(thresholds_path),
                               '--maqam', 'kurd', '--compact'])
    ok = rc == 0 and isinstance(j, dict) and j.get('status') == 'accepted' and j.get('maqam_note', {}).get('status') == 'checked'
    cli_tests.append({'name': 'heldout_ref_with_soft_maqam', 'returncode': rc, 'expected': 0,
                      'pass': ok, 'stderr_tail': errtail})
    soft = (j or {}).get('maqam_note') or {}
    rep['maqam_soft_note'] = {
        'ref': rid0, 'requested': 'kurd',
        'exit_code_with_maqam': rc, 'exit_code_without_maqam': base_wo_maqam['exit_code'],
        'status': (j or {}).get('status'),
        'maqam_status': soft.get('status'),
        'n_notes': soft.get('n_notes'), 'n_outside': soft.get('n_outside'),
        'outside_share': soft.get('outside_share'),
        'does_not_change_exit_code': rc == base_wo_maqam['exit_code'],
        'soft_note_only': soft.get('note'),
    }

    # 5b) عيب بنيوي محدد: نغمة خارج المدى (مع استبعاد مجموعة المرجع)
    bad = next(s for s in man['seeds'] if s.get('defect') == 'out_of_range' and s['base_ref'] == rid0)
    rc_bad, j_bad, err_bad = _run_cli([str(corr_dir / bad['file']),
                                       '--thresholds', str(thresholds_path),
                                       '--compact'])
    ok_bad = (rc_bad == 1 and isinstance(j_bad, dict)
              and any(e.get('code') == 'out_of_vocal_range' for e in j_bad.get('structural_errors', [])))
    cli_tests.append({'name': 'structural_out_of_range', 'returncode': rc_bad, 'expected': 1,
                      'pass': ok_bad, 'stderr_tail': err_bad})

    # 5d) ملف غير موجود: 2
    rc_nf, j_nf, err_nf = _run_cli([str(corr_dir / 'does_not_exist_12345.abc'),
                                    '--thresholds', str(thresholds_path), '--compact'])
    ok_nf = rc_nf == 2 and isinstance(j_nf, dict) and j_nf.get('status') == 'unreadable'
    cli_tests.append({'name': 'missing_file', 'returncode': rc_nf, 'expected': 2,
                      'pass': ok_nf, 'stderr_tail': err_nf})

    # 5e) --by-line: جدول لكل سطر يطابق عدد الأسطر ومجموع الأحداث
    by_rep = check.check_score((refs_dir / f'{rid0}.abc').read_text(encoding='utf-8'), T,
                               filename=f'{rid0}.abc', include_by_line=True)
    rows = by_rep.get('by_line') or []
    rows_ok = (len(rows) == (by_rep.get('metrics') or {}).get('n_lines')
               and sum(r['event_count'] for r in rows) == (by_rep.get('metrics') or {}).get('n_notes')
               and all({'line', 'event_count', 'mean_pitch', 'final_pitch', 'bar_templates',
                        'rest_count', 'repeat4_max', 'warning_codes'} <= set(r) for r in rows))
    rc_by, j_by, err_by = _run_cli([str(refs_dir / f'{rid0}.abc'),
                                    '--thresholds', str(thresholds_path),
                                    '--by-line', '--compact'])
    ok_by = (rc_by == 0 and isinstance(j_by, dict)
             and len(j_by.get('by_line') or []) == (by_rep.get('metrics') or {}).get('n_lines'))
    cli_tests.append({'name': 'by_line_table', 'returncode': rc_by, 'expected': 0,
                      'pass': ok_by and rows_ok, 'stderr_tail': err_by,
                      'rows_ok': rows_ok, 'n_rows': len(rows)})
    rep['by_line'] = {'ref': rid0, 'rows_ok': rows_ok, 'n_rows': len(rows),
                      'fields': sorted(rows[0].keys()) if rows else []}

    # 5f) regresion: native key header order (V: Vocal, V: Ins, K:Bb) must agree
    # with authoring-mode maqam analysis for an in-scale Bb/Ajam line.
    with tempfile.TemporaryDirectory(prefix='check_native_key_', dir='/tmp/opencode') as tmp:
        td = Path(tmp)
        work = td / 'work.abc'
        score = td / 'score.abc'
        sidecar = td / 'score.sidecar.json'
        work.write_text(
            'X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=96\nK:Bb\n'
            '% section: verse\n% provenance: regression test\n'
            'B32|c32|\nw: يَا أَ\n',
            encoding='utf-8')
        exp = subprocess.run(
            [sys.executable, str(ROOT / 'scripts' / 'yue2_export.py'), str(work),
             '-o', str(score), '--sidecar', str(sidecar)],
            capture_output=True, text=True, encoding='utf-8', timeout=120)
        rc_w, j_w, _ = _run_cli([str(work), '--compact', '--maqam', 'Ajam'])
        rc_n, j_n, _ = _run_cli([str(score), '--compact', '--maqam', 'Ajam',
                                 '--sidecar', str(sidecar)])
        out_w = ((j_w or {}).get('maqam_note') or {}).get('n_outside')
        out_n = ((j_n or {}).get('maqam_note') or {}).get('n_outside')
        ok_native_key = (exp.returncode == 0 and rc_w == 0 and rc_n == 0
                         and out_w == 0 and out_n == 0
                         and (j_n or {}).get('dialect') == 'yue2-native')
    cli_tests.append({'name': 'native_key_header_order', 'returncode': rc_n, 'expected': 0,
                      'pass': ok_native_key, 'authoring_outside': out_w,
                      'native_outside': out_n, 'stderr_tail': exp.stderr[-400:]})
    rep['native_key_regression'] = {'pass': ok_native_key, 'authoring_outside': out_w,
                                    'native_outside': out_n,
                                    'export_returncode': exp.returncode}
    rep['cli'] = {'tests': cli_tests, 'all_pass': all(x['pass'] for x in cli_tests)}

    # 5g) Diagnostic grouping: per-line/boundary/intra leaps and blocking/advisory labels
    tok8 = ' '.join(['يَا'] * 8)
    diag_text = (
        'X:1\nT:diag\nM:4/4\nL:1/32\nQ:1/4=96\nK:C\n'
        '% section: verse\n% provenance: synthetic\n'
        'C4^C4D4^D4E4F4^F4G4|\nw: ' + tok8 + '\n'
        'C4^d4^C4e4D4f4^D4^f4|\nw: ' + tok8 + '\n'
        '^A4B4c4^c4d4^d4e4f4|\nw: ' + tok8 + '\n'
    )
    diag_rep = check.check_score(diag_text, T, filename='diag.abc',
                                 include_by_line=True)
    diag_w = next((w for w in diag_rep['warnings'] if w['code'] == 'leap_gt4_high'), {})
    diag_detail = diag_w.get('detail') or {}
    diag_rows = diag_rep.get('by_line') or []
    diag_by_line = {r['line']: r for r in diag_rows}
    diag_ok = (
        diag_rep['exit_code'] == 0 and diag_rep['status'] == 'accepted'
        and diag_rep.get('outcome') == {'blocking_errors': 0,
                                       'advisory_warnings': diag_rep['n_warnings']}
        and all(w.get('severity') == 'advisory' for w in diag_rep['warnings'])
        and diag_w.get('severity') == 'advisory'
        and diag_detail.get('boundary_total') == 2
        and diag_detail.get('intra_total') == 7
        and diag_detail.get('line_start_total') == 1
        and diag_detail.get('internal_total') == 3
        and diag_detail.get('cadence_total') == 3
        and diag_detail.get('affected_line_count') == 2
        and diag_detail.get('top_lines', [])[:2] == [2, 1]
        and diag_by_line[1]['leaps']['boundary_out'] == 1
        and diag_by_line[2]['leaps']['total'] == 8
        and diag_by_line[2]['leaps']['intra'] == 7
        and diag_by_line[2]['leaps']['boundary_out'] == 1
        and 'leap_gt4_high' in diag_by_line[2]['warning_codes']
    )
    trunc_text = (
        'X:1\nT:trunc\nM:4/4\nL:1/32\nQ:1/4=96\nK:C\n'
        '% section: verse\n% provenance: synthetic\n'
        + ''.join('C' if i % 2 == 0 else 'G' for i in range(32))
        + '|\nw: ' + ' '.join(['يَا'] * 32) + '\n'
    )
    trunc_rep = check.check_score(trunc_text, T, filename='trunc.abc',
                                  include_by_line=True)
    trunc_w = next((w for w in trunc_rep['warnings'] if w['code'] == 'leap_gt4_high'), {})
    trunc_detail = trunc_w.get('detail') or {}
    trunc_ok = (
        len(trunc_w.get('positions') or []) == 20
        and trunc_detail.get('positions_truncated') == 11
        and trunc_detail.get('by_line') and trunc_detail['by_line'][0]['total'] == 31
        and trunc_rep['by_line'][0]['leaps']['total'] == 31
    )
    rep['diagnostics'] = {
        'pass': bool(diag_ok and trunc_ok), 'diag_ok': diag_ok, 'trunc_ok': trunc_ok,
        'leap_detail': diag_detail, 'trunc_detail': trunc_detail,
        'by_line_leaps': {str(r['line']): r['leaps'] for r in diag_rows},
    }

    # 5h) Advisory final cadence in comparison/review only, never in --gate.
    def _cadence_fixture(final_note: str) -> str:
        return (
            'X:1\nT:cadence\nM:4/4\nL:1/32\nQ:1/4=96\nK:D\n'
            '% section: verse\n% provenance: synthetic cadence\n'
            f'D4E4F4G4A4G4F4{final_note}4|\nw: ' + ' '.join(['يَا'] * 8) + '\n'
        )
    cad_a = check.check_score(_cadence_fixture('B,,'), T, filename='a.abc',
                              include_compare=True)
    cad_b = check.check_score(_cadence_fixture('E'), T, filename='b.abc',
                              include_compare=True)
    cad_d = check.check_score(_cadence_fixture('D'), T, filename='d.abc',
                              include_compare=True)
    cad_gate = check.check_score(_cadence_fixture('B,,'), T, filename='gate.abc',
                                 gate=True, include_compare=True)
    ca = (cad_a.get('comparison') or {}).get('final_cadence') or {}
    cb = (cad_b.get('comparison') or {}).get('final_cadence') or {}
    cd = (cad_d.get('comparison') or {}).get('final_cadence') or {}
    cad_ok = (
        cad_a['exit_code'] == 0 and cad_b['exit_code'] == 0
        and ca.get('final_pitch') == 47 and ca.get('tonic_pc') == 2
        and ca.get('matches_tonic') is False
        and cb.get('final_pitch') == 64 and cb.get('matches_tonic') is False
        and cd.get('final_pitch') == 62 and cd.get('matches_tonic') is True
        and all(x.get('note') for x in (ca, cb, cd))
        and cad_gate['exit_code'] == 0 and 'comparison' not in cad_gate
    )
    rep['final_cadence_advisory'] = {
        'pass': cad_ok,
        'A_B2_in_D': ca, 'B_E4_in_D': cb, 'tonic_D_in_D': cd,
        'gate_has_comparison': 'comparison' in cad_gate,
    }

    # 5i) two-voice authoring work gate (optional Ins, v0.11.0)
    two_voice_work = (
        'X:1\nT:two\nM:4/4\nL:1/32\nQ:1/4=96\nK:D\n'
        '% section: intro\n'
        '% provenance: instrument 0: intro before_line 1; card ip:test:001 (tier A, start 62) — bank\n'
        'V: Vocal\nZ|\n'
        'V: Ins\nC8D8E8F8|\n'
        '% section: verse\n'
        '% provenance: line 1: synthetic — free\n'
        'V: Vocal\nC8D8E8F8|\n'
        'w: a b c d\n'
        'V: Ins\nZ|\n'
    )
    tv_ok = check.check_score(two_voice_work, T, gate=True)
    tv_chord = check.check_score(
        two_voice_work.replace('V: Ins\nC8D8E8F8|', 'V: Ins\n"C"C8D8E8F8|', 1),
        T, gate=True)
    tv_bar = check.check_score(
        two_voice_work.replace('V: Ins\nC8D8E8F8|', 'V: Ins\nC8D8E8|', 1),
        T, gate=True)
    tv_final = check.check_score(
        two_voice_work.replace('V: Ins\nZ|\n', 'V: Ins\nz32|\n'),
        T, gate=True)
    inst_ok = (
        tv_ok['status'] == 'accepted'
        and tv_chord['status'] == 'rejected'
        and any(e.get('code') == 'ins_chord' for e in tv_chord['structural_errors'])
        and tv_bar['status'] == 'rejected'
        and any(e.get('code') in ('ins_structure', 'ins_bar_mismatch', 'ins_bar_count')
                for e in tv_bar['structural_errors'])
        and tv_final['status'] == 'rejected'
        and any(e.get('code') == 'ins_final_bar_not_Z'
                for e in tv_final['structural_errors'])
    )
    rep['instrument_work_gate'] = {
        'pass': inst_ok,
        'valid': tv_ok['status'], 'chord': tv_chord['status'],
        'bar': tv_bar['status'], 'final_z': tv_final['status'],
    }

    # ------------------------------------------------------------------
    # 6) معايير القبول
    # ------------------------------------------------------------------
    acc = {
        'heldout_100pct_structurally_accepted': n_held > 0 and n_acc == n_held,
        'structural_reject_ge_95pct': struct_total > 0 and struct_rejected / struct_total >= 0.95,
        'structural_expected_codes_ge_95pct': struct_total > 0 and struct_code_hits / struct_total >= 0.95,
        'warning_seeds_all_accepted_and_detected': (len(warn_seeds) > 0 and bool(rep['warning_seeds']['all_accepted'])
                                                   and bool(rep['warning_seeds']['all_detected'])),
        'new_uniform_warning_positions': all(x.get('new_warning_positions_ok', True) for x in warn_seeds),
        'no_originality_feature': bool(rep['no_originality_feature']['pass']),
        'cli_exit_codes_0_1_2': bool(rep['cli']['all_pass']),
        'native_key_header_order_agrees': bool(rep['native_key_regression']['pass']),
        'leap_diagnostics_groups': bool(rep['diagnostics']['pass']),
        'final_cadence_advisory': bool(rep['final_cadence_advisory']['pass']),
        'instrument_work_gate': bool(rep['instrument_work_gate']['pass']),
        'maqam_soft_note_does_not_change_exit': bool(rep['maqam_soft_note']['does_not_change_exit_code'])
                                               and rep['maqam_soft_note']['maqam_status'] == 'checked',
    }
    rep['acceptance'] = acc
    rep['pass'] = all(acc.values())
    out_path = Path(args.out)
    out_path.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    # ملخص للطرفية
    print(f"[test_check] المراجع المحجوزة: {n_acc}/{n_held} مقبولة بنيويًا "
          f"(تحذيرات على {rep['heldout']['accepted_with_warnings']} مرجعًا، مجموع {rep['heldout']['total_warnings']})")
    print(f"[test_check] العيوب البنيوية: رُفض {struct_rejected}/{struct_total} "
          f"({rep['structural']['reject_rate'] * 100:.1f}%)، رمز متوقع {struct_code_hits}/{struct_total}")
    for k, v in by_defect_out.items():
        print(f"[test_check]   {k:16s} {v['rejected']}/{v['n']}  رمز={v['expected_code_hits']}/{v['n']}")
    print(f"[test_check] بذور الرتابة: قُبلت {rep['warning_seeds']['structurally_accepted']}/{rep['warning_seeds']['n']}، "
          f"التُقطت {rep['warning_seeds']['detected']}/{rep['warning_seeds']['n']}")
    print(f"[test_check] لا أصالة/نسخ: {rep['no_originality_feature']['pass']}")
    print(f"[test_check] CLI: " + '، '.join(f"{t['name']}={t['returncode']}({'✓' if t['pass'] else '✗'})" for t in cli_tests))
    print(f"[test_check] المقام الناعم: خارج السلم {soft.get('n_outside')}/{soft.get('n_notes')} "
          f"({(soft.get('outside_share') or 0) * 100:.1f}%) — رمز الخروج بقي {rc} (لا رفض)")
    print(f"[test_check] النتيجة: {'PASS' if rep['pass'] else 'FAIL'} — كُتب {out_path}")
    if not rep['pass']:
        print('[test_check] فشل: ' + '، '.join(k for k, v in acc.items() if not v))
    return 0 if rep['pass'] else 1


class AnswerGateTest(unittest.TestCase):
    def test_answer_two_voice_work_passes_gate(self):
        import sys as _sys
        from pathlib import Path as _Path
        _sys.path.insert(0, str(_Path(__file__).resolve().parent))
        import test_plan_compile as TP
        import plan_compile as PC
        plan = TP.base_plan()
        plan['scale_map'] = 'diatonic'
        plan['instrument'] = [
            {'role': 'answer', 'after_line': 2, 'card': 'ip:ref_001:005', 'start_midi': 70},
        ]
        text, _man = PC.compile_plan(plan, ROOT / 'bank')
        tdoc = check.load_thresholds(ROOT / 'thresholds.json')
        gate = check.check_score(text, tdoc, gate=True, filename='answer.abc')
        self.assertEqual(gate['status'], 'accepted')
        self.assertEqual(gate['exit_code'], 0)


if __name__ == '__main__':
    raise SystemExit(main())
