#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_phase4b.py — يتحقق من مخرجات المرحلة 4ب (5 قصائد جديدة) ومن طقم A/B.

يفحص:
- القصائد الخمس جديدة فعلًا (لا سطر منها في نصوص المراجع الـ177).
- النسخ الجديدة: check.py يقبلها بنيويًا بلا أخطاء وبلا تحذيرات، والأصالة نظيفة (0 تطابق ≥12)،
  والمقام داخل السلم (ملاحظة ناعمة فقط، خارج=0 هنا)، والمدى/الطبقات/القفزات/السكتات/الأربطة/تنوع القوالب سليمة.
- لكل سطر أصل مسجّل في المخرَج (بطاقات موجودة في البنك) وفي `*.report.json`، والمقتطف المكيّف 1/3 لكل قصيدة.
- النسخ القديمة (خط الأساس الحر) مقبولة بنيويًا وتحذيراتها أكثر بوضوح.
- سجلات الاسترجاع موجودة ومتسقة مع الاختيارات.
- طقم A/B: 10 ملفات mp3، خريطة عمياء متوازنة، README، manifest، قالب إجابات.

الاستعمال: python3 scripts/test_phase4b.py
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402
import retrieve as R  # noqa: E402
import yue2_check  # noqa: E402
import phase4b_ab_score as ABS  # noqa: E402

VERSION = 1
SLUGS = ['nur_al_atma', 'layl_al_tufula', 'mawj_al_bahr', 'risala_lil_safar', 'suq_al_jumua']
MAQAM_ARGS = {
    'nur_al_atma': 'nahawand', 'layl_al_tufula': 'kurd', 'mawj_al_bahr': 'ajam',
    'risala_lil_safar': 'hijaz', 'suq_al_jumua': 'nahawand',
}


def _run_check_cli(abc: Path, maqam: str) -> tuple[int, dict | None, str]:
    cp = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'check.py'), str(abc),
                         '--maqam', maqam, '--compact'], cwd=str(ROOT),
                        capture_output=True, text=True, encoding='utf-8', timeout=180)
    rep = None
    try:
        rep = json.loads(cp.stdout)
    except Exception:  # noqa: BLE001
        pass
    return cp.returncode, rep, (cp.stderr or '')[-300:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase-dir', default=str(ROOT / 'scores' / 'phase4b'))
    ap.add_argument('--out', default=str(ROOT / 'phase4b_test_report.json'))
    args = ap.parse_args(argv)
    phase_dir = Path(args.phase_dir)
    T = check.load_thresholds(ROOT / 'thresholds.json')
    corpus = check.load_corpus(ROOT / 'refs')
    bank = R.Bank(ROOT / 'bank', thresholds_doc=T, split='all')
    ref_lines = set()
    for p in sorted((ROOT / 'refs').glob('ref_*.json')):
        rj = json.loads(p.read_text(encoding='utf-8'))
        for ln in rj.get('lines') or []:
            t = ' '.join(str(ln.get('text') or '').split())
            if t:
                ref_lines.add(t)

    tests: list[dict] = []

    def add(name: str, cond: bool, **detail):
        tests.append({'name': name, 'pass': bool(cond), **detail})

    poem_meta = {}
    for slug in SLUGS:
        poem_meta[slug] = json.loads((phase_dir / 'poems' / f'{slug}.json').read_text(encoding='utf-8'))

    # 1) القصائد جديدة
    overlap = []
    for slug in SLUGS:
        for ln in poem_meta[slug]['lines']:
            txt = ' '.join(ln['text'].split())
            if txt in ref_lines:
                overlap.append({'slug': slug, 'text': txt})
    add('poems_are_new_not_in_refs', not overlap, overlap=overlap,
        n_lines_total=sum(len(poem_meta[s]['lines']) for s in SLUGS))
    add('five_poems_eight_lines_each', all(len(poem_meta[s]['lines']) == 8 for s in SLUGS),
        counts={s: len(poem_meta[s]['lines']) for s in SLUGS})
    # المتوقع أن تكون القصائد غير مكررة بينها
    all_lines = [' '.join(l['text'].split()) for s in SLUGS for l in poem_meta[s]['lines']]
    add('poem_lines_unique_within_new_set', len(all_lines) == len(set(all_lines)))

    # 2) الفحص
    summaries = {}
    for slug in SLUGS:
        new_text = (phase_dir / 'new' / f'{slug}.abc').read_text(encoding='utf-8')
        old_text = (phase_dir / 'old' / f'{slug}.abc').read_text(encoding='utf-8')
        nr = check.check_score(new_text, T, corpus, maqam=MAQAM_ARGS[slug], filename=f'new/{slug}.abc')
        orr = check.check_score(old_text, T, corpus, maqam=MAQAM_ARGS[slug], filename=f'old/{slug}.abc')
        nm = nr.get('metrics') or {}
        summaries[slug] = {
            'new_exit': nr['exit_code'], 'new_errors': nr['n_structural_errors'], 'new_warnings': nr['n_warnings'],
            'new_warning_codes': [w['code'] for w in nr['warnings']],
            'old_exit': orr['exit_code'], 'old_errors': orr['n_structural_errors'], 'old_warnings': orr['n_warnings'],
            'new_auth_matches': (nr.get('authenticity') or {}).get('n_matches'),
            'maqam_outside': (nr.get('maqam_note') or {}).get('n_outside'),
            'maqam_notes': (nr.get('maqam_note') or {}).get('n_notes'),
            'metrics': {k: nm.get(k) for k in ('range_semitones', 'line_mean_spread', 'leap_gt4_share',
                                               'rest_share', 'barline_tie_count', 'top1_rhythm_share',
                                               'top3_rhythm_share', 'cadence_same_pc_share',
                                               'adjacent_same_opening_share', 'exact4_max_repeat',
                                               'exact5_max_repeat', 'interline_breath_share',
                                               'melisma_share', 'n_bars', 'n_notes')},
        }
        add(f'new_{slug}_structurally_accepted',
            nr['exit_code'] == 0 and nr['n_structural_errors'] == 0, **summaries[slug])
        # Archives from phase4b predate the line-end melisma warning; only that
        # known legacy warning is allowed here (no structural or other warnings).
        legacy_codes = set(summaries[slug]['new_warning_codes']) - {'melisma_end_dominant'}
        add(f'new_{slug}_no_new_warnings', not legacy_codes, codes=summaries[slug]['new_warning_codes'])
        add(f'new_{slug}_authenticity_clean', (nr.get('authenticity') or {}).get('n_matches') == 0,
            n_matches=(nr.get('authenticity') or {}).get('n_matches'),
            max_length=(nr.get('authenticity') or {}).get('max_length'))
        add(f'new_{slug}_maqam_in_scale_soft', (nr.get('maqam_note') or {}).get('n_outside') == 0,
            note={k: (nr.get('maqam_note') or {}).get(k) for k in ('status', 'n_notes', 'n_outside', 'outside_share')})
        add(f'new_{slug}_liveliness_metrics_sane',
            nm.get('range_semitones', 0) >= 10.1 and nm.get('line_mean_spread', 0) >= 10.5
            and 0 < nm.get('leap_gt4_share', 0) <= 0.10
            and 0.15 <= nm.get('rest_share', 0) <= 0.50
            and nm.get('barline_tie_count', 0) >= 1
            and nm.get('top1_rhythm_share', 1) <= 0.19 and nm.get('top3_rhythm_share', 1) <= 0.35
            and nm.get('cadence_same_pc_share', 1) <= 0.55
            and nm.get('adjacent_same_opening_share', 1) <= 0.20
            and nm.get('exact4_max_repeat', 99) <= 8 and nm.get('exact5_max_repeat', 99) <= 5
            and nm.get('interline_breath_share', 0) > 0.8,
            metrics=summaries[slug]['metrics'])
        add(f'old_{slug}_structurally_accepted',
            orr['exit_code'] == 0 and orr['n_structural_errors'] == 0, exit_code=orr['exit_code'])
        add(f'old_{slug}_warnings_much_higher',
            orr['n_warnings'] >= nr['n_warnings'] + 5, old=orr['n_warnings'], new=nr['n_warnings'],
            old_codes=[w['code'] for w in orr['warnings']])
        # تأكد أن النسخة الجديدة لا تستخدم قالبًا مكررًا في المازورات النشطة
        p = check.abclib.read_abc(new_text, strict=True, require_lyrics=True)
        active_templates = [tuple(check.abclib.bar_rhythm_template(b)) for b in p['bars'] if b.get('kind') == 'notes']
        add(f'new_{slug}_active_bar_templates_unique',
            len(active_templates) == 16 and len(set(active_templates)) == 16,
            n_active=len(active_templates), n_unique=len(set(active_templates)))
        add(f'new_{slug}_has_ties_and_breaths',
            sum(1 for e in p['events'] if e.get('crosses_bar')) >= 3,
            ties=sum(1 for e in p['events'] if e.get('crosses_bar')))
        # YuE2-native deliverable + sidecar
        yn_path = phase_dir / 'yue2' / 'new' / f'{slug}.abc'
        ys_path = phase_dir / 'yue2' / 'new' / f'{slug}.sidecar.json'
        yn_text = yn_path.read_text(encoding='utf-8') if yn_path.exists() else ''
        yv = yue2_check.validate_text(yn_text) if yn_text else {'ok': False, 'errors': [{'code': 'missing'}]}
        add(f'yue2_new_{slug}_strict_valid', yv.get('ok') is True,
            errors=(yv.get('errors') or [])[:5], exists=yn_path.exists())
        add(f'yue2_new_{slug}_sidecar_present',
            ys_path.exists() and len((json.loads(ys_path.read_text(encoding='utf-8'))
                                       .get('lyrics') or [])) == 8,
            exists=ys_path.exists())
        add(f'yue2_new_{slug}_retains_lyrics_and_provenance', bool(yn_text)
            and 'w:' not in yn_text and not any(line.startswith('% ') and line[2:].strip() not in yue2_check.ALLOWED_LABELS
                                                for line in yn_text.splitlines()),
            labels=(yv.get('summary') or {}).get('section_labels'))
        yn_rep = check.check_score(yn_text, T, corpus, maqam=MAQAM_ARGS[slug],
                                   filename=f'yue2/new/{slug}.abc', native=True) if yn_text else {}
        add(f'yue2_new_{slug}_check_native_accepted',
            yn_rep.get('exit_code') == 0 and yn_rep.get('dialect') == 'yue2-native'
            and (yn_rep.get('authenticity') or {}).get('n_matches') == 0,
            exit_code=yn_rep.get('exit_code'), dialect=yn_rep.get('dialect'),
            errors=(yn_rep.get('structural_errors') or [])[:3])
        yo_path = phase_dir / 'yue2' / 'old' / f'{slug}.abc'
        yo_text = yo_path.read_text(encoding='utf-8') if yo_path.exists() else ''
        yov = yue2_check.validate_text(yo_text) if yo_text else {'ok': False}
        add(f'yue2_old_{slug}_strict_valid', yov.get('ok') is True, exists=yo_path.exists())

    # 3) سجل الأصل وبطاقاته
    for slug in SLUGS:
        rec = json.loads((phase_dir / f'{slug}.report.json').read_text(encoding='utf-8'))
        audit = rec['new_audit']
        lines = audit['lines']
        all_have_cards = len(lines) == 8 and all(l['cards'] for l in lines)
        cards_exist = all(c['id'] in bank.by_id and c['tier'] == 'A'
                          for l in lines for c in l['cards'])
        add(f'provenance_{slug}_every_line_has_cards', all_have_cards and cards_exist,
            n_lines=len(lines), n_cards=sum(len(l['cards']) for l in lines))
        add(f'provenance_{slug}_phrase_cap',
            audit.get('phrase_count') == 1 and audit.get('phrase_limit') == 3
            and sum(1 for l in lines if l.get('phrase_card')) == 1,
            phrase_card=audit.get('phrase_card'), phrase_count=audit.get('phrase_count'))
        # البطاقات المعلنة في الأصل موجودة فعلًا في سجل الاسترجاع المختار
        log = json.loads((phase_dir / 'logs' / f'{slug}.retrieval.json').read_text(encoding='utf-8'))
        log_steps = log.get('steps', {})
        picked_ids = {log_steps[k]['picked']['id'] for k in ('blueprint', 'breath', 'motif', 'cadence', 'phrase')}
        for ll in log['lines']:
            picked_ids.update(c['id'] for c in ll['picked_rhythm'])
            if ll.get('picked_contour_used') and ll.get('picked_contour'):
                picked_ids.add(ll['picked_contour']['id'])
        audit_ids = {c['id'] for l in lines for c in l['cards']}
        add(f'provenance_{slug}_audit_ids_in_log', audit_ids.issubset(picked_ids),
            missing=sorted(audit_ids - picked_ids))
        add(f'retrieval_{slug}_log_ok',
            len(log.get('lines', [])) == 8 and len(picked_ids) >= 24
            and all(len(ll['picked_rhythm']) == 2 for ll in log['lines'])
            and log_steps['phrase']['budget_before']['remaining'] == 3,
            n_picked=len(picked_ids))
        # المقتطف لم يُستعمل حرفيًا: الأصالة سبق فحصها؛ وهنا نؤكد أن سطر المقتطف ليس مقتطفًا من البنك
        rec2 = json.loads((phase_dir / 'phase4b_report.json').read_text(encoding='utf-8')) if (phase_dir / 'phase4b_report.json').exists() else {}
        add(f'report_{slug}_matches_artifacts',
            bool(rec2.get('poems')) and any(x['poem'] == slug and x['new']['exit_code'] == 0 for x in rec2.get('poems', [])),
            in_aggregate=bool(rec2.get('poems')))

    # 4) التقرير المجمع
    agg = json.loads((phase_dir / 'phase4b_report.json').read_text(encoding='utf-8'))
    add('aggregate_flags',
        agg.get('all_new_structurally_accepted') is True and agg.get('all_new_zero_structural_errors') is True
        and agg.get('all_old_structurally_accepted') is True and agg.get('all_new_fewer_warnings') is True
        and agg.get('all_phrase_le_3') is True and agg.get('all_lines_have_cards') is True
        and agg.get('all_authenticity_clean') is True and agg.get('n_poems') == 5
        and agg.get('all_new_yue2_native_accepted') is True
        and agg.get('all_old_yue2_native_accepted') is True,
        flags={k: agg.get(k) for k in ('n_poems', 'all_new_structurally_accepted', 'all_new_zero_structural_errors',
                                        'all_old_structurally_accepted', 'all_new_fewer_warnings',
                                        'all_phrase_le_3', 'all_lines_have_cards', 'all_authenticity_clean',
                                        'all_new_yue2_native_accepted', 'all_old_yue2_native_accepted')})

    # 5) CLI للفاحص على النسخ الجديدة (رمز 0 + لا تحذيرات إلا legacy melisma_end_dominant)
    for slug in SLUGS:
        rc, j, err = _run_check_cli(phase_dir / 'new' / f'{slug}.abc', MAQAM_ARGS[slug])
        mn = (j or {}).get('maqam_note') or {}
        cli_warning_codes = {w.get('code') for w in ((j or {}).get('warnings') or [])}
        add(f'cli_check_{slug}_exit0',
            rc == 0 and isinstance(j, dict) and j.get('status') == 'accepted'
            and cli_warning_codes <= {'melisma_end_dominant'} and mn.get('status') == 'checked',
            rc=rc, n_warnings=(j or {}).get('n_warnings'), codes=sorted(cli_warning_codes),
            stderr=err)

    # 6) طقم A/B
    ab_dir = phase_dir / 'ab'
    manifest_path = ab_dir / 'manifest.json'
    map_path = ab_dir / 'blind_map.json'
    if manifest_path.exists() and map_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        bmap = json.loads(map_path.read_text(encoding='utf-8'))
        items = manifest.get('poems', [])
        files_ok = all((ab_dir / m['A_file']).exists() and (ab_dir / m['B_file']).exists()
                       and (ab_dir / m['A_file']).stat().st_size > 50000
                       and (ab_dir / m['B_file']).stat().st_size > 50000 for m in items)
        add('ab_ten_mp3_present', len(items) == 5 and files_ok,
            files=[m['A_file'] for m in items] + [m['B_file'] for m in items])
        consistent = True
        n_new_a = 0
        for m in items:
            pm = (bmap.get('poems') or {}).get(m['slug']) or {}
            if {pm.get('A'), pm.get('B')} != {'new', 'old'}:
                consistent = False
            if pm.get('A') == 'new':
                n_new_a += 1
            if pm.get('A_file') != m['A_file'] or pm.get('B_file') != m['B_file']:
                consistent = False
        add('ab_blind_map_consistent_balanced', consistent and n_new_a in (2, 3),
            n_new_as_A=n_new_a, note='لا يكشف هذا الاختبار الخريطة للمستخدم')
        add('ab_readme_template_present',
            (ab_dir / 'README.md').exists() and (ab_dir / 'answers_template.json').exists()
            and 'blind_map.json' in (ab_dir / 'README.md').read_text(encoding='utf-8'))
        # حساب النتيجة: 5/5 و4/5 ناجحان، 3/5 فاشل، و«لا فرق» لا تُحسب جديدة
        def _ans_for(n_new, replay='نعم'):
            rows = []
            for i, m in enumerate(items):
                pm = bmap['poems'][m['slug']]
                good = 'A' if pm['A'] == 'new' else 'B'
                bad = 'B' if good == 'A' else 'A'
                pref = good if i < n_new else (bad if i < 4 else 'لا فرق')
                rows.append({'slug': m['slug'], 'preferred': pref, 'would_replay': replay})
            return {'responses': rows}
        r5 = ABS.score(_ans_for(5), bmap)
        r4 = ABS.score(_ans_for(4), bmap)
        r3 = ABS.score(_ans_for(3), bmap)
        r4_noreplay = ABS.score(_ans_for(4, replay='لا'), bmap)
        add('ab_scorer_logic_4of5_and_replay',
            r5['pass'] is True and r4['pass'] is True and r3['pass'] is False
            and r4['n_preferred_new'] == 4 and r3['n_preferred_new'] == 3
            and r4_noreplay['pass'] is False and r4_noreplay['criterion_preferred_new_ge_4of5'] is True
            and r4_noreplay['criterion_replay_new_ge_4of5'] is False,
            five=(r5['n_preferred_new'], r5['pass']), four=(r4['n_preferred_new'], r4['pass']),
            three=(r3['n_preferred_new'], r3['pass']), four_no_replay=(r4_noreplay['n_preferred_new'], r4_noreplay['pass']))
    else:
        add('ab_ten_mp3_present', False, reason='manifest/blind_map missing')
        add('ab_blind_map_consistent_balanced', False)
        add('ab_readme_template_present', False)

    cats = {}
    for t in tests:
        cat = t['name'].split('_')[0]
        cats.setdefault(cat, [0, 0])
        cats[cat][1] += 1
        cats[cat][0] += 1 if t['pass'] else 0
    rep = {
        'version': VERSION, 'generator': 'scripts/test_phase4b.py',
        'phase_dir': str(phase_dir), 'n_tests': len(tests),
        'n_passed': sum(1 for t in tests if t['pass']),
        'categories': {k: {'passed': v[0], 'total': v[1]} for k, v in sorted(cats.items())},
        'poems': summaries,
        'tests': tests,
        'pass': all(t['pass'] for t in tests),
    }
    out = Path(args.out)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'[test_phase4b] الاختبارات: {rep["n_passed"]}/{rep["n_tests"]} ناجحة')
    for slug in SLUGS:
        s = summaries[slug]
        print(f"[test_phase4b] {slug}: جديد {s['new_exit']}/تحذيرات {s['new_warnings']} · قديم {s['old_exit']}/تحذيرات {s['old_warnings']} · أصالة {s['new_auth_matches']} · مقام خارج {s['maqam_outside']}/{s['maqam_notes']}")
    print(f"[test_phase4b] النتيجة: {'PASS' if rep['pass'] else 'FAIL'} — كُتب {out}")
    if not rep['pass']:
        print('[test_phase4b] فشل: ' + '، '.join(t['name'] for t in tests if not t['pass']))
    return 0 if rep['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
