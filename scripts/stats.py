#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stats.py — توزيعات الحيوية من مجموعة البناء (80% من القصائد) ← thresholds.json.

- التقسيم حسب القصيدة (`lyric_group_id`) لا حسب التراك، حتى لا تتسرّب نسخ
  القصيدة نفسها بين البناء والاختبار.
- التقسيم حتمي: ترتيب `lyric_group_id` بـ sha256(seed + ':' + gid).
- التوزيعات والعتبات تُحسب من **مجموعة البناء فقط**؛ مجموعة الاختبار لا تدخل
  أي مئين أو عتبة (تُذكر معرّفاتها فقط للتوثيق وإعادة الإنتاج).

الاستعمال:
  python3 scripts/stats.py
  python3 scripts/stats.py --refs refs --out thresholds.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402

VERSION = 1
TIER = 'A'
DEFAULT_SEED = 'lahn-split-v1'
DEFAULT_TEST_FRAC = 0.2

# المقاييس التي تدخل thresholds.json (كلها من abclib.liveliness_metrics)
DIST_METRICS = [
    'n_bars', 'n_lines', 'n_notes', 'range_semitones',
    'top3_rhythm_share', 'top1_rhythm_share', 'n_unique_rhythm_templates',
    'same_template_run_max', 'downbeat_line_starts', 'max_consecutive_downbeat_starts',
    'rest_share', 'barline_tie_share', 'barline_tie_count', 'leap_gt4_share',
    'offbeat_share', 'melisma_share', 'line_mean_spread', 'cadence_same_pc_share',
    'cadence_same_pitch_share', 'adjacent_same_opening_share',
    'adjacent_same_opening_count', 'exact4_max_repeat', 'exact5_max_repeat',
    'interline_breath_share', 'positive_breaths',
    'line_start_pattern_share', 'melisma_line_share', 'melisma_end_line_share',
]

METRIC_DEFINITIONS = {
    'n_bars': 'عدد المازورات في المرجع',
    'n_lines': 'عدد الأسطر الغنائية (مجموعات w:)',
    'n_notes': 'عدد النوتات المدموجة (tick=1/32، النغمة الكاملة=32)',
    'range_semitones': 'p95 − p05 لطبقات MIDI للنوتات',
    'top3_rhythm_share': 'حصة أكثر 3 قوالب إيقاع على مستوى المازورة (المازورات ذات النوتات فقط؛ قالب=مدد 1/16 بلا سكتات)',
    'top1_rhythm_share': 'حصة القالب الإيقاعي الأكثر شيوعًا',
    'n_unique_rhythm_templates': 'عدد قوالب الإيقاع المتميزة في التراك',
    'same_template_run_max': 'أطول سلسلة مازورات متتالية بنفس قالب الإيقاع',
    'downbeat_line_starts': 'حصة الأسطر التي تبدأ أول نوتة فيها على بداية مازورة',
    'max_consecutive_downbeat_starts': 'أطول سلسلة أسطر متجاورة تبدأ كلها على بداية مازورة',
    'rest_share': '1 − (مجموع مدد النوتات / المدى من أول نوتة إلى نهاية آخر نوتة) بالتكات',
    'barline_tie_share': 'حصة النوتات المدموجة العابرة لخط مازورة',
    'barline_tie_count': 'عدد النوتات المدموجة العابرة لخط مازورة',
    'leap_gt4_share': 'حصة الفواصل المتتالية التي |فرقها| > 4 أنصاف تون',
    'offbeat_share': 'حصة بدايات النوتات غير الواقعة على ضربة ربع (8 ticks) داخل المازورة',
    'melisma_share': '(عدد النوتات − عدد المقاطع) / عدد النوتات',
    'line_mean_spread': 'أعلى متوسط طبقة لسطر − أدنى متوسط طبقة لسطر (MIDI)',
    'cadence_same_pc_share': 'حصة أكثر درجة (pitch class) ظهورًا بين نهايات الأسطر',
    'cadence_same_pitch_share': 'حصة أكثر طبقة MIDI ظهورًا بين نهايات الأسطر',
    'adjacent_same_opening_share': 'حصة أزواج الأسطر المتجاورة (من أصل كل الأزواج) المتشابهة أول 3 نوتات (خطوتان + مدتان 1/16)',
    'adjacent_same_opening_count': 'عدد أزواج الأسطر المتجاورة المتشابهة الافتتاحية',
    'exact4_max_repeat': 'أكبر عدد مرات ظهور موتيف حرفي من 4 نوتات (MIDI + مدة 1/16) داخل سطور المرجع',
    'exact5_max_repeat': 'أكبر عدد مرات ظهور موتيف حرفي من 5 نوتات (MIDI + مدة 1/16) داخل سطور المرجع',
    'interline_breath_share': 'حصة الفجوات الموجبة (> 0 tick) بين نهاية سطر وبداية التالي بين كل أزواج الأسطر المتجاورة',
    'positive_breaths': 'عدد الفجوات الموجبة بين الأسطر المتجاورة',
    'line_start_pattern_share': 'حصة الأسطر التي تبدأ عند نفس موضع الإيقاع داخل المازورة (1/16) — أكثر موضع شيوعًا',
    'melisma_line_share': 'حصة الأسطر التي تحوي مليسما (رمز _/ *) في أي موضع',
    'melisma_end_line_share': 'حصة الأسطر التي تنتهي بمليسما (آخر رمز _/ *)',
}


def _ceil2(x: float) -> float:
    return math.ceil(float(x) * 100.0 - 1e-9) / 100.0


def _floor1(x: float) -> float:
    return math.floor(float(x) * 10.0 + 1e-9) / 10.0


def _ceil1(x: float) -> float:
    return math.ceil(float(x) * 10.0 - 1e-9) / 10.0


def split_groups(group_ids, test_frac: float = DEFAULT_TEST_FRAC, seed: str = DEFAULT_SEED) -> tuple[list[str], list[str]]:
    """تقسيم حتمي للقصائد: ~test_frac للاختبار والباقي للبناء (لا يعتمد على ترتيب الملفات)."""
    gids = sorted(set(group_ids))
    n_test = int(round(len(gids) * float(test_frac)))
    if len(gids) >= 2:
        n_test = max(1, min(len(gids) - 1, n_test))
    ranked = sorted(gids, key=lambda g: hashlib.sha256(f'{seed}:{g}'.encode('utf-8')).hexdigest())
    test = sorted(ranked[:n_test])
    build = sorted(ranked[n_test:])
    return build, test


def summarize(values: list) -> dict:
    return abclib.pct_summary(values)


def make_thresholds(build_dists: dict) -> dict:
    """عتبات التحذير: مشتقة من مئينات البناء مع سقوف/أرضيات من PLAN.md §4."""
    d = build_dists

    def p95(k):
        return float(d[k]['p95'])

    def maxv(k):
        return float(d[k]['max'])

    th = {}

    def add(k, obj):
        th[k] = obj

    hi3 = max(0.28, min(0.35, _ceil2(p95('top3_rhythm_share'))))
    add('top3_rhythm_share', {
        'warn_high': hi3, 'build_p95': d['top3_rhythm_share']['p95'],
        'basis': 'p95 من البناء مقرب لأعلى، محصور في نطاق خطة القسم 4 (28–35%)',
    })
    add('top1_rhythm_share', {
        'warn_high': max(0.15, _ceil2(p95('top1_rhythm_share'))),
        'build_p95': d['top1_rhythm_share']['p95'],
        'basis': 'p95 من البناء مقرب لأعلى، بحد أدنى 15%',
    })
    run_ge = max(5, int(math.ceil(p95('same_template_run_max'))) + 1)
    add('same_template_run_max', {
        'warn_ge': run_ge,
        'build_p95': d['same_template_run_max']['p95'], 'build_max': d['same_template_run_max']['max'],
        'basis': f'سلسلة ≥ {run_ge} مازورات بنفس القالب (أطول سلسلة في البناء {d["same_template_run_max"]["max"]})؛ تُنبّه على سيطرة قالب واحد',
    })
    add('downbeat_line_starts', {
        'warn_high': 0.40, 'build_p95': d['downbeat_line_starts']['p95'],
        'basis': 'حد خطة القسم 4 (> 40% من الأسطر تبدأ على أول مازورة)',
    })
    add('max_consecutive_downbeat_starts', {
        'warn_ge': 3, 'build_p95': d['max_consecutive_downbeat_starts']['p95'],
        'basis': '3 أسطر متجاورة أو أكثر تبدأ كلها على أول المازورة (خطة القسم 4)',
    })
    add('range_semitones', {
        'warn_low': max(8.0, _floor1(d['range_semitones']['p05'])),
        'build_p05': d['range_semitones']['p05'],
        'basis': 'أقل من p05 البناء مقربًا لأسفل؛ تُنبّه على مدى ضيّق (الخطة تقترح ~13 تقديريًا)',
    })
    add('leap_gt4_share', {
        'warn_high': max(0.10, _ceil2(p95('leap_gt4_share'))),
        'warn_low_ie': 0.0, 'build_p95': d['leap_gt4_share']['p95'],
        'basis': 'أعلى من 10% أو يساوي 0% (خطة القسم 4)',
    })
    add('rest_share', {
        'warn_low': 0.15, 'warn_high': 0.50, 'build_p05': d['rest_share']['p05'],
        'build_p95': d['rest_share']['p95'],
        'basis': 'أقل من 15% أو أعلى من 50% (خطة القسم 4)',
    })
    add('barline_ties', {
        'min_bars': 20, 'max_count': 0,
        'basis': 'سكور من 20+ مازورة بلا أي ربطة تعبر خط مازورة (خطة القسم 4)',
    })
    add('no_interline_breath', {
        'min_lines': 2, 'max_share': 0.0,
        'basis': 'سكور من سطرين+ بلا أي فجوة موجبة بين الأسطر (لا نَفَس)',
    })
    add('line_mean_spread', {
        'warn_low': max(6.0, _floor1(d['line_mean_spread']['p05'])),
        'build_p05': d['line_mean_spread']['p05'],
        'basis': 'أقل من p05 البناء مقربًا لأسفل (بحد أدنى 6 أنصاف تون) = كل الأسطر في طبقة واحدة',
    })
    add('cadence_same_pc_share', {
        'warn_high': max(0.55, _ceil2(p95('cadence_same_pc_share'))),
        'build_p95': d['cadence_same_pc_share']['p95'],
        'basis': 'أعلى من 55% أو p95 البناء؛ يُنبّه إذا اجتمعت أغلب القفلات على درجة واحدة',
    })
    add('adjacent_same_opening_share', {
        'warn_high': max(0.20, _ceil2(p95('adjacent_same_opening_share'))),
        'build_p95': d['adjacent_same_opening_share']['p95'],
        'basis': 'أعلى من p95 البناء (بحد أدنى 20%)؛ جملتان متجاورتان بنفس الحركة/القالب',
    })
    add('exact4_max_repeat', {
        'warn_gt': max(8, int(math.ceil(p95('exact4_max_repeat')))),
        'build_p95': d['exact4_max_repeat']['p95'],
        'basis': 'تكرار موتيف حرفي من 4 نوتات أكثر من p95 البناء (بحد أدنى 8 مرات)',
    })
    add('exact5_max_repeat', {
        'warn_gt': max(5, int(math.ceil(p95('exact5_max_repeat')))),
        'build_p95': d['exact5_max_repeat']['p95'],
        'basis': 'تكرار موتيف حرفي من 5 نوتات أكثر من p95 البناء (بحد أدنى 5 مرات)',
    })
    add('line_start_pattern_share', {
        'warn_high': max(0.90, _ceil2(p95('line_start_pattern_share'))),
        'build_p95': d['line_start_pattern_share']['p95'],
        'basis': 'أعلى من p95 البناء (بحد أدنى 90%)؛ كل الأسطر تبدأ بنفس موضع الإيقاع/السكتة — رتابة الخيار الآمن من الطرف الآخر',
    })
    add('melisma_end_line_share', {
        'warn_high': max(0.65, _ceil2(p95('melisma_end_line_share'))),
        'build_p95': d['melisma_end_line_share']['p95'],
        'basis': 'أعلى من p95 البناء (بحد أدنى 65%)؛ أغلب الأسطر تنتهي بمليسما (إلحاق كل الزوائد بآخر مقطع)',
    })
    return th


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='توزيعات الحيوية من مجموعة البناء ← thresholds.json')
    ap.add_argument('--refs', default=str(ROOT / 'refs'))
    ap.add_argument('--out', default=str(ROOT / 'thresholds.json'))
    ap.add_argument('--test-frac', type=float, default=DEFAULT_TEST_FRAC)
    ap.add_argument('--seed', default=DEFAULT_SEED)
    args = ap.parse_args(argv)

    refs_dir = Path(args.refs)
    out_path = Path(args.out)
    ref_jsons = sorted(refs_dir.glob('ref_*.json'))
    if not ref_jsons:
        print(f'[stats] لا توجد مراجع في {refs_dir}', file=sys.stderr)
        return 2

    meta: list[dict] = []
    errors: list[dict] = []
    for jp in ref_jsons:
        rj = json.loads(jp.read_text(encoding='utf-8'))
        ref_id = rj.get('id') or jp.stem
        gid = rj.get('lyric_group_id')
        if not gid:
            errors.append({'ref': ref_id, 'error': 'lyric_group_id مفقود'})
            continue
        apath = refs_dir / f'{ref_id}.abc'
        if not apath.exists():
            errors.append({'ref': ref_id, 'error': 'ملف ABC مفقود'})
            continue
        par = abclib.read_abc(apath.read_text(encoding='utf-8'), strict=True, require_lyrics=True)
        if not par['ok']:
            errors.append({'ref': ref_id, 'error': 'ABC غير صالح', 'details': par['errors'][:3]})
            continue
        m = abclib.liveliness_metrics(par)
        m['ref'] = ref_id
        m['lyric_group_id'] = gid
        m['pkl_row'] = rj.get('pkl_row')
        meta.append(m)

    if errors:
        print(f'[stats] أخطاء في {len(errors)} مرجعًا: {errors[:5]}', file=sys.stderr)
        return 1

    build_groups, test_groups = split_groups([m['lyric_group_id'] for m in meta], args.test_frac, args.seed)
    build_set, test_set = set(build_groups), set(test_groups)
    build_meta = [m for m in meta if m['lyric_group_id'] in build_set]
    test_meta = [m for m in meta if m['lyric_group_id'] in test_set]
    if not build_meta:
        print('[stats] مجموعة البناء فارغة', file=sys.stderr)
        return 1

    dists = {k: summarize([m.get(k) for m in build_meta]) for k in DIST_METRICS}
    thresholds = make_thresholds(dists)

    # تحقق: لا تراك في الاختبار موجود في البناء، وكل القصائد مصنّفة
    overlap_groups = sorted(build_set & test_set)
    overlap_refs = sorted(set(m['ref'] for m in build_meta) & set(m['ref'] for m in test_meta))
    by_group = Counter(m['lyric_group_id'] for m in meta)
    report = {
        'version': VERSION,
        'generator': 'scripts/stats.py',
        'tier': TIER,
        'source': 'refs/ (الطبقة A فقط)',
        'split': {
            'unit': 'lyric_group_id',
            'method': "sha256(seed + ':' + lyric_group_id)؛ الأدنى ترتيبًا للاختبار",
            'seed': args.seed,
            'test_frac_requested': args.test_frac,
            'n_groups_total': len(by_group),
            'n_groups_build': len(build_groups),
            'n_groups_test': len(test_groups),
            'n_refs_total': len(meta),
            'n_refs_build': len(build_meta),
            'n_refs_test': len(test_meta),
            'build_frac_groups': round(len(build_groups) / len(by_group), 4),
            'build_frac_refs': round(len(build_meta) / len(meta), 4),
            'build_groups': build_groups,
            'test_groups': test_groups,
            'build_refs': [m['ref'] for m in build_meta],
            'test_refs': [m['ref'] for m in test_meta],
            'leak_check': {'group_overlap': overlap_groups, 'ref_overlap': overlap_refs},
        },
        'distributions_build_only': dists,
        'thresholds': thresholds,
        'metric_definitions': METRIC_DEFINITIONS,
        'notes': [
            'كل التوزيعات والعتبات محسوبة من مجموعة البناء فقط (80% من القصائد)؛ مجموعة الاختبار محجوزة ولا تدخل أي رقم.',
            'نفس تعريفات المقاييس في scripts/abclib.py::liveliness_metrics تستعملها stats.py و check.py.',
            'المقام غير مستعمل في التقسيم أو العتبات؛ الوسم برومبت فقط.',
            'العتبات تحذيرية (warnings) لا ترفض السكور؛ الرفض البنيوي في check.py.',
            'الطبقات B/C لا تدخل هذه العتبات؛ عند إضافتها لاحقًا تُوسَّع distributions_build_only بمصادر موسومة ولا تُستبدل قدوة A.',
        ],
    }
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    print(f"[stats] القصائد: {len(by_group)} = بناء {len(build_groups)} + اختبار {len(test_groups)} | "
          f"المراجع: {len(meta)} = بناء {len(build_meta)} + اختبار {len(test_meta)}")
    for k in ('range_semitones', 'top3_rhythm_share', 'downbeat_line_starts',
              'rest_share', 'leap_gt4_share', 'line_mean_spread',
              'cadence_same_pc_share', 'adjacent_same_opening_share'):
        s = dists[k]
        print(f"[stats]   {k:28s} p05={s['p05']} p25={s['p25']} median={s['median']} "
              f"p75={s['p75']} p95={s['p95']} max={s['max']}")
    print(f'[stats] كُتب {out_path} (build-only)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
