#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_retrieve.py — اختبار المكتبي (scripts/retrieve.py) على بنك A الحقيقي:

1) البنك: 38,547 بطاقة، 8 أنواع، 177 مرجعًا، ولا فهرس بالمقام؛ split=build يحصر في 148 مرجعًا.
2) الاسترجاع: 3–5 بطاقات لكل نوع مع why/adaptation_handles/adjust، تنويع في المصدر/القالب،
   ومطابقة أقرب لا تامة مع «وش تعدّل».
3) العقوبات: البطاقة/القالب المستعمل يُخفَّض، ولا حد للمقتطفات لكل سكور (وطلب line يحترمه).
4) الطبقات: A للأقواس فقط؛ C للخلايا/المفردات ومع المقتطف C بشرط كلمات موثوقة (بنك مصغّر).
5) الإصلاح: كل أكواد check.py الـ16 تُربط بالنوع الصحيح، والرد كله ≤ top، والسياق يُدمج.
6) المقام/المزاج: لا يغيّران المرشحين (ملاحظة فقط)؛ لا كلمة maqam في البطاقات.
7) CLI: نجاح 0، مدخل غير صالح 2 مع JSON، split=build، --top يُحصر 3–5، و--out.

الاستعمال:
  python3 scripts/test_retrieve.py
  python3 scripts/test_retrieve.py --out reports/retrieve_test_report.json
"""
from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import retrieve as R  # noqa: E402
import abclib  # noqa: E402

VERSION = 1
TMP_DEFAULT = Path('/tmp/opencode/retrieve_test')

EXPECTED_COUNTS = {
    'blueprint': 177, 'rhythm_template': 1821, 'contour': 4992, 'phrase': 9204,
    'motif': 19348, 'cadence': 1152, 'melisma': 1843, 'breath': 10,
}
EXPECTED_TOTAL = sum(EXPECTED_COUNTS.values())  # 38,547
EXPECTED_TOTAL = 38547
EXPECTED_BUILD_REFS = 148

BASE_QUERIES = {
    'blueprint': {'type': 'blueprint', 'n_lines': 24, 'n_sections': 6},
    'rhythm_template': {'type': 'rhythm_template', 'n_syllables': 11, 'role': 'verse'},
    'contour': {'type': 'contour', 'role': 'peak', 'energy': 0.8, 'shape': 'arch', 'n_syllables': 10},
    'phrase': {'type': 'phrase', 'role': 'verse', 'energy': 0.7, 'n_syllables': 12},
    'motif': {'type': 'motif', 'n_notes': 4, 'role': 'peak', 'shape': 'rising'},
    'cadence': {'type': 'cadence', 'role': 'peak', 'end_move': 'down', 'final_long': True},
    'melisma': {'type': 'melisma', 'position': 'final', 'n_notes': 3, 'shape': 'falling'},
    'breath': {'type': 'breath', 'category': 'pause', 'next_entry': 'offbeat'},
}

REQUIRED_CARD_KEYS = ('id', 'unit_type', 'tier', 'tier_label', 'ref', 'score', 'fit_score',
                      'why', 'adjust', 'adaptation_handles', 'features', 'excerpt',
                      'used_before', 'reuse_flags', 'reuse_penalty')


def _run_cli(args: list[str], stdin_text: str | None = None) -> tuple[int, dict | None, str, str]:
    cp = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'retrieve.py'), *args],
                        input=stdin_text, capture_output=True, text=True, encoding='utf-8', timeout=240)
    rep = None
    try:
        rep = json.loads(cp.stdout)
    except Exception:  # noqa: BLE001
        pass
    return cp.returncode, rep, cp.stdout, (cp.stderr or '')[-300:]


def _ids(resp) -> list[str]:
    out = []
    for g in (resp or {}).get('groups', []):
        out.extend(c['id'] for c in g.get('candidates', []))
    return out


def _strip_notes(resp: dict) -> dict:
    r = copy.deepcopy(resp)
    r.pop('notes', None)
    return r


def _write_mini_bank(bank: R.Bank, tmp_dir: Path) -> Path:
    """بنك مصغّر: 9 بطاقات لاختبار سياسة الطبقات بلا لمس البنك الحقيقي."""
    def cp_card(unit_type: str, new_id: str, tier: str, **extra_feat):
        src = bank.by_type[unit_type][0]
        c = copy.deepcopy(src)
        c['id'] = new_id
        c['tier'] = tier
        for k in ('lyrics_trusted', 'synced_lyrics'):
            c['features'].pop(k, None)
        c['features'].update(extra_feat)
        return c

    bp_a = cp_card('blueprint', 'bp:testA', 'A')
    bp_b = cp_card('blueprint', 'bp:testB', 'B', ref='ref_777', ref_custom=True)
    ph_a = cp_card('phrase', 'ph:testA', 'A')
    ph_c_unt = cp_card('phrase', 'ph:testC_unt', 'C', ref='ref_778')
    ph_c_tru = cp_card('phrase', 'ph:testC_tru', 'C', ref='ref_779', lyrics_trusted=True)
    ph_c_tru['text'] = 'يَا أَيُّهَا النَّاسُ'
    ph_c_tru['n_words'] = 3
    ph_c_tru['n_syllables'] = 6
    ct_a = cp_card('contour', 'ct:testA', 'A')
    ct_c = cp_card('contour', 'ct:testC', 'C', ref='ref_780')
    mt_a = cp_card('motif', 'mt:testA', 'A')
    mt_c = cp_card('motif', 'mt:testC', 'C', ref='ref_781')
    cards = [bp_a, bp_b, ph_a, ph_c_unt, ph_c_tru, ct_a, ct_c, mt_a, mt_c]

    tmp_dir.mkdir(parents=True, exist_ok=True)
    with (tmp_dir / 'cards.jsonl').open('w', encoding='utf-8') as fh:
        for c in cards:
            fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    # blueprints.jsonl للـref_group/الأقسام فقط
    with (tmp_dir / 'blueprints.jsonl').open('w', encoding='utf-8') as fh:
        for bp in bank.by_type['blueprint'][:1]:
            fh.write(json.dumps(bp, ensure_ascii=False) + '\n')
    return tmp_dir


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='اختبار المكتبي retrieve.py')
    ap.add_argument('--bank', default=str(ROOT / 'bank'))
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'))
    ap.add_argument('--out', default=str(ROOT / 'reports' / 'retrieve_test_report.json'))
    ap.add_argument('--tmp-dir', default=str(TMP_DEFAULT))
    args = ap.parse_args(argv)

    bank_dir = Path(args.bank)
    thresholds_path = Path(args.thresholds)
    tmp_dir = Path(args.tmp_dir)
    T = R.load_thresholds(thresholds_path)
    if T is None:
        print(f'[test_retrieve] لا يوجد thresholds.json في {thresholds_path}')
        return 2
    bank = R.Bank(bank_dir, thresholds_doc=T, split='all')
    lib = R.Librarian(bank)
    tests: list[dict] = []

    def add(name: str, cond: bool, **detail):
        tests.append({'name': name, 'pass': bool(cond), **detail})

    # ------------------------------------------------------------------
    # 1) البنك
    # ------------------------------------------------------------------
    a_counts = {}
    for t in EXPECTED_COUNTS:
        a_counts[t] = sum(1 for c in bank.by_type.get(t, []) if str(c.get('tier', 'A')).upper() == 'A')
    a_total = sum(a_counts.values())
    has_c = (bank_dir / 'cards_c.jsonl').exists()
    c_total = bank.tier_counts.get('C', 0)
    add('bank_counts_A_baseline', a_counts == EXPECTED_COUNTS and a_total == EXPECTED_TOTAL,
        counts=a_counts, total_A=a_total, expected_total=EXPECTED_TOTAL)
    add('bank_tiers_A_and_optional_C',
        dict(bank.tier_counts).get('A', 0) == EXPECTED_TOTAL
        and (not has_c or c_total > 0)
        and len(bank.by_id) == a_total + c_total,
        tiers=dict(bank.tier_counts), has_c_file=has_c)
    a_refs = {r for r in bank.ref_group if r.startswith('ref_')}
    add('bank_refs_177', len(a_refs) == 177, n_refs_A=len(a_refs), n_groups_total=len(bank.ref_group))
    # لا مقام في الفهرس
    maqam_lines = 0
    with (bank_dir / 'cards.jsonl').open(encoding='utf-8') as fh:
        for line in fh:
            if 'maqam' in line.lower():
                maqam_lines += 1
    add('bank_no_maqam_index', maqam_lines == 0, lines_with_maqam=maqam_lines)

    bank_build = R.Bank(bank_dir, thresholds_doc=T, split='build')
    build_refs = {r for r in bank_build.ref_group if r.startswith('ref_')} | {
        c.get('ref') for c in bank_build.by_id.values()
        if c.get('ref') and str(c.get('tier', 'A')).upper() != 'C'}
    add('build_split_148_refs', len(build_refs) == EXPECTED_BUILD_REFS
        and build_refs.issubset(set(T['split']['build_refs'])),
        n_refs=len(build_refs), n_cards=len(bank_build.by_id))
    add('build_split_keeps_C', (not has_c) or bank_build.tier_counts.get('C', 0) == c_total,
        build_tiers=dict(bank_build.tier_counts), all_tiers=dict(bank.tier_counts))

    # ------------------------------------------------------------------
    # 2) الاسترجاع لكل نوع: 3–5 بطاقات + حقول + تنويع + مطابقة أقرب
    # ------------------------------------------------------------------
    base_results = {}
    for ut, q in BASE_QUERIES.items():
        r = lib.retrieve(q)
        base_results[ut] = r
        groups = r.get('groups') or []
        cs = groups[0]['candidates'] if groups else []
        ok_schema = (r.get('status') == 'ok' and len(groups) == 1 and groups[0].get('unit_type') == ut
                     and 3 <= len(cs) <= 5 and r.get('n_candidates') == len(cs)
                     and all(all(k in c for k in REQUIRED_CARD_KEYS) for c in cs)
                     and all(c['why'] and c['adjust'] and c['adaptation_handles'] for c in cs)
                     and all(c['tier'] in ('A', 'B', 'C') for c in cs)
                     and all(0.0 <= c['score'] <= 1.0 for c in cs))
        add(f'retrieve_{ut}_schema', ok_schema, n=len(cs), n_eligible=groups[0].get('n_eligible') if groups else None)

        refs = [c.get('ref') for c in cs]
        distinct_refs = len(set(refs))
        if ut == 'breath':
            div_ok = distinct_refs >= 3
        else:
            div_ok = distinct_refs == len(cs)
        if ut == 'rhythm_template':
            tmpls = [tuple(c['features'].get('template') or []) for c in cs]
            div_ok = div_ok and len(set(tmpls)) == len(tmpls)
        add(f'retrieve_{ut}_diversity', div_ok, distinct_refs=distinct_refs, n=len(cs))

    r_phrase = base_results['phrase']
    ph_cs = r_phrase['groups'][0]['candidates']
    ph_budget = r_phrase['groups'][0].get('phrase_budget')
    ph_texts = []
    for c in ph_cs:
        ph_texts.extend(c.get('adjust') or [])
        ph_texts.extend(c.get('adaptation_handles') or [])
    ph_no_cap_text = all('1–3' not in t and '1-3' not in t for t in ph_texts)
    ph_new_handle = all(
        any('اقتبس المقتطف وحدةً كاملة بلا حد عددي للسكور' in h
            for h in (c.get('adaptation_handles') or []))
        for c in ph_cs)
    add('retrieve_phrase_no_budget_cap', ph_budget is None
        and r_phrase['groups'][0].get('used_phrase_count') == 0
        and ph_no_cap_text and ph_new_handle,
        budget=ph_budget, no_cap_text=ph_no_cap_text, new_handle=ph_new_handle)
    # المقتطفات C المعطوبة (بلا حركات أو عدّ المقاطع=الكلمات) لا تُرجع افتراضيًا وتظهر بـtiers=C
    def _broken_c(c):
        if str(c.get('tier')).upper() != 'C':
            return False
        txt = c.get('text') or ''
        has_marks = any('\u064b' <= ch <= '\u0652' or ch == '\u0670' for ch in txt)
        nw, ns = c.get('n_words'), c.get('n_syllables')
        return (not has_marks) or (isinstance(nw, int) and isinstance(ns, int) and nw > 1 and nw == ns)
    add('phrase_default_excludes_broken_C',
        not any(_broken_c(c) for c in ph_cs), ids=[c['id'] for c in ph_cs])
    r_c_inspect = lib.retrieve({'type': 'phrase', 'role': 'verse', 'n_syllables': 12, 'tiers': 'C'})
    c_inspect = r_c_inspect['groups'][0]['candidates']
    add('phrase_explicit_C_includes_all',
        bool(c_inspect) and all(str(c['tier']).upper() == 'C' for c in c_inspect),
        ids=[c['id'] for c in c_inspect])

    # مطابقة أقرب لا تامة: مقتطف بسطرين ومطلوب 12 مقطعًا إجماليًا (المقتطف فيه ~22–26)
    r_near = lib.retrieve({'type': 'phrase', 'role': 'verse', 'n_syllables': 12, 'n_lines': 2, 'tiers': 'A'})
    near_cs = r_near['groups'][0]['candidates']
    near_top = near_cs[0]
    add('near_match_not_exact',
        near_top['fit_score'] < 0.9
        and any('أعد توزيع 12' in a for a in near_top['adjust']),
        top=near_top['id'], fit=near_top['fit_score'], adjust=near_top['adjust'][:2])

    # exact_len: rhythm_template يطابق line_notes و contour يطابق n_notes، ويرفض الناقص.
    r_rex = lib.retrieve({'type': 'rhythm_template', 'n_syllables': 8,
                          'line_notes': 8, 'exact_len': True, 'top': 5})
    rex_g = r_rex['groups'][0]
    rex_ok = bool(rex_g['candidates']) and all(
        (c['features'].get('n_notes') or len(c['features'].get('template') or [])) == 8
        for c in rex_g['candidates'])
    add('exact_len_rhythm_only_matches', rex_ok,
        n=len(rex_g['candidates']), lengths=[c['features'].get('n_notes') for c in rex_g['candidates']])
    r_cex = lib.retrieve({'type': 'contour', 'n_notes': 8, 'exact_len': True, 'top': 4})
    cex_cs = r_cex['groups'][0]['candidates']
    cex_ok = bool(cex_cs) and all((c['features'].get('n_notes') or (len(c['features'].get('steps') or []) + 1)) == 8
                                  for c in cex_cs)
    add('exact_len_contour_only_matches', cex_ok,
        n=len(cex_cs), lengths=[c['features'].get('n_notes') for c in cex_cs])
    bad_exact = False
    try:
        lib.retrieve({'type': 'rhythm_template', 'n_syllables': 8, 'exact_len': True})
    except R.NeedError:
        bad_exact = True
    add('exact_len_needs_line_notes', bad_exact)

    # خط (سطر): حصص rhythm + contour معًا = top، وكلاهما يذكر المقاطع
    r_line = lib.retrieve({'type': 'line', 'role': 'peak', 'energy': 0.8, 'n_syllables': 14})
    line_types = [g['unit_type'] for g in r_line['groups']]
    line_ok = (r_line.get('n_candidates') == 4 and line_types == ['rhythm_template', 'contour']
               and all(len(g['candidates']) == 2 for g in r_line['groups'])
               and any('14' in ' '.join(c['adjust']) for c in r_line['groups'][0]['candidates']))
    add('line_combined_rhythm_contour', line_ok, n=r_line.get('n_candidates'), groups=line_types)

    # batch: 4 role requests together, varied rhythm templates and unique cards across the batch.
    batch_needs = [
        {'type': 'line', 'role': role, 'energy': 0.55, 'n_syllables': 11, 'entry': 'offbeat', 'shape': shape}
        for role, shape in [('peak', 'arch'), ('verse', 'falling'), ('closing', 'falling'), ('opening', 'rising')]
    ]
    r_batch = lib.retrieve({'type': 'batch', 'needs': batch_needs, 'top': 4})
    batch_ids = []
    for item in r_batch.get('results') or []:
        batch_ids.extend(_ids(item.get('response') or {}))
    batch_tmpls = r_batch.get('distinct_rhythm_templates') or []
    add('batch_four_roles_varied',
        r_batch.get('status') == 'ok' and len(r_batch.get('results') or []) == 4
        and r_batch.get('n_candidates') == 16
        and r_batch.get('n_distinct_rhythm_templates', 0) >= 3
        and len(set(batch_ids)) == len(batch_ids),
        n_results=len(r_batch.get('results') or []),
        n_candidates=r_batch.get('n_candidates'),
        n_distinct_templates=r_batch.get('n_distinct_rhythm_templates'),
        templates=batch_tmpls)

    # seen: cards shown before and not chosen get lower weight.
    q_seen = {'type': 'line', 'role': 'verse', 'energy': 0.55, 'n_syllables': 11,
              'entry': 'offbeat', 'shape': 'falling', 'top': 4}
    r_seen1 = lib.retrieve(q_seen)
    seen_ids = _ids(r_seen1)
    r_seen2 = lib.retrieve(dict(q_seen, seen=seen_ids))
    seen_overlap = set(seen_ids) & set(_ids(r_seen2))
    seen_info = bank.used_info([seen_ids[0]])
    seen_card = bank.by_id.get(seen_ids[0])
    pen_seen, flags_seen = lib._reuse_penalty(seen_card, 'rhythm_template',
                                              {'_seen_info': seen_info}, bank.used_info([]))
    add('seen_penalty_and_avoidance',
        not seen_overlap and pen_seen >= 0.45
        and ('card_seen' in flags_seen or 'template_seen' in flags_seen)
        and (r_seen2.get('query') or {}).get('seen_count') == len(seen_ids),
        overlap=sorted(seen_overlap), penalty=pen_seen, flags=flags_seen,
        query=(r_seen2.get('query') or {}).get('seen_count'))

    r_line_inc = lib.retrieve({'type': 'line', 'role': 'peak', 'energy': 0.8, 'n_syllables': 14,
                               'include': ['phrase', 'motif'], 'top': 5})
    inc_types = [g['unit_type'] for g in r_line_inc['groups']]
    inc_ok = (inc_types == ['rhythm_template', 'contour', 'phrase', 'motif']
              and r_line_inc.get('n_candidates') == 5
              and all(len({c['id'] for c in g['candidates']}) == len(g['candidates']) for g in r_line_inc['groups']))
    add('line_include_phrase_motif', inc_ok, groups=inc_types, n=r_line_inc.get('n_candidates'))

    # ------------------------------------------------------------------
    # 3) top يُحصر 3–5 + العقوبات + لا حد للمقتطفات
    # ------------------------------------------------------------------
    r3 = lib.retrieve({'type': 'motif', 'n_notes': 4}, top_override=3)
    r5 = lib.retrieve({'type': 'motif', 'n_notes': 4}, top_override=5)
    r1 = lib.retrieve({'type': 'motif', 'n_notes': 4}, top_override=1)
    r99 = lib.retrieve({'type': 'motif', 'n_notes': 4}, top_override=99)
    add('top_clamped_3_5',
        r3['n_candidates'] == 3 and r5['n_candidates'] == 5
        and r1['n_candidates'] == 3 and r99['n_candidates'] == 5
        and any('3–5' in n or '3-5' in n for n in r99['notes']),
        counts=[r1['n_candidates'], r3['n_candidates'], r5['n_candidates'], r99['n_candidates']],
        notes_99=r99['notes'])

    # عقوبة البطاقة/القالب المستعمل
    q_rt = dict(BASE_QUERIES['rhythm_template'])
    rt1 = lib.retrieve(q_rt, top_override=5)
    rt_ids = _ids(rt1)
    rt_tmpls = [tuple(c['features'].get('template') or []) for g in rt1['groups'] for c in g['candidates']]
    rt_used = lib.retrieve(dict(q_rt, used=rt_ids), top_override=5)
    rt_used_ids = _ids(rt_used)
    add('penalty_used_cards', rt_used['n_candidates'] == 5 and not (set(rt_ids) & set(rt_used_ids)),
        used=rt_ids, new=rt_used_ids)

    # قائمة used كبيرة: النتيجة صحيحة وسريعة (المجموعات تُبنى مرة واحدة لا لكل مرشح).
    big_used = [c['id'] for c in list(bank.by_id.values())[:1200]]
    _t0 = time.monotonic()
    r_big = lib.retrieve(dict(q_rt, used=big_used), top_override=5)
    big_elapsed = round(time.monotonic() - _t0, 3)
    u_big = bank.used_info(big_used)
    add('used_list_large_result_and_cache',
        r_big['n_candidates'] == 5 and isinstance(u_big.get('card_ids'), set)
        and len(u_big['card_ids']) == len(u_big['cards']) and big_elapsed < 5.0,
        elapsed_s=big_elapsed, used=len(big_used))
    if rt_ids:
        pen_known = lib._reuse_penalty(bank.by_id[rt_ids[0]], 'rhythm_template', q_rt,
                                       bank.used_info([rt_ids[0]]))
        add('used_list_large_flags_card_used',
            'card_used' in pen_known[1] and pen_known[0] >= 0.6,
            card=rt_ids[0], penalty=pen_known[0], flags=pen_known[1])

    rt_avoid = lib.retrieve(dict(q_rt, used_templates=[list(rt_tmpls[0])]), top_override=5)
    rt_avoid_tmpls = [tuple(c['features'].get('template') or []) for g in rt_avoid['groups'] for c in g['candidates']]
    add('penalty_used_template', rt_avoid['n_candidates'] == 5 and rt_tmpls[0] not in rt_avoid_tmpls,
        avoided=list(rt_tmpls[0]), returned=[list(t) for t in rt_avoid_tmpls])

    # البطاقة المستعملة تُعطي reuse_flags إن ظهرت (مصدر مستعمل فقط → عقوبة أخف)
    q_ct = dict(BASE_QUERIES['contour'])
    ct1 = lib.retrieve(q_ct, top_override=4)
    ct1_cs = ct1['groups'][0]['candidates']
    src_ref = ct1_cs[0]['ref']
    # استعمل بطاقة أخرى من نفس المرجع (إن وُجدت) لاختبار عقوبة المصدر دون حظر البطاقة نفسها
    other_same_ref = next((c for c in bank.by_type['contour']
                           if c.get('ref') == src_ref and c['id'] != ct1_cs[0]['id']), None)
    if other_same_ref is not None:
        r_src = lib.retrieve({**q_ct, 'used': [other_same_ref['id']]}, top_override=5)
        # نتحقق من آلية العقوبة مباشرة أيضًا
        pen_info = lib._reuse_penalty(other_same_ref, 'contour', q_ct, bank.used_info([other_same_ref['id']]))
        # البطاقة نفسها مستعملة → card_used
        flags_self = pen_info[1]
        add('penalty_used_card_flag', 'card_used' in flags_self and pen_info[0] >= 0.6,
            id=other_same_ref['id'], penalty=pen_info[0], flags=flags_self)
    else:
        add('penalty_used_card_flag', False, reason='no other card from same ref')

    # v0.6.0: المقتطف وحدة أساسية بلا حد لكل سكور
    phrase_ids = [c['id'] for c in bank.by_type['phrase'][:3]]
    r_ph_full = lib.retrieve({'type': 'phrase', 'role': 'verse', 'n_syllables': 12, 'used': phrase_ids})
    g_full = r_ph_full['groups'][0]
    add('phrase_no_cap_after_three_used',
        r_ph_full['n_candidates'] > 0 and g_full.get('phrase_budget') is None
        and g_full.get('used_phrase_count', 0) >= 3,
        n=r_ph_full['n_candidates'], note=g_full.get('note'))

    r_ph_one = lib.retrieve({'type': 'phrase', 'role': 'verse', 'n_syllables': 12, 'used': [phrase_ids[0]]})
    g_one = r_ph_one['groups'][0]
    one_ok = (r_ph_one['n_candidates'] > 0 and phrase_ids[0] not in _ids(r_ph_one)
              and g_one.get('phrase_budget') is None)
    add('phrase_one_used_still_returns', one_ok, n=r_ph_one['n_candidates'], note=g_one.get('note'))

    # طلب line مع مقتطف يستعمل used ولا يحذف المقتطف
    r_line_full = lib.retrieve({'type': 'line', 'role': 'verse', 'n_syllables': 11, 'energy': 0.5,
                                'include': ['phrase', 'motif'], 'used': phrase_ids, 'top': 4})
    lf_types = [g['unit_type'] for g in r_line_full['groups']]
    lf_ok = ('phrase' in lf_types and 'motif' in lf_types
             and any(c['unit_type'] == 'phrase' for g in r_line_full['groups'] for c in g['candidates']))
    add('line_includes_phrase_without_cap', lf_ok, groups=lf_types, n=r_line_full['n_candidates'], notes=r_line_full['notes'])

    # ------------------------------------------------------------------
    # 4) سياسة الطبقات (دالة + بنك مصغّر)
    # ------------------------------------------------------------------
    tier_cases = [
        ('blueprint', 'A', {}, True), ('blueprint', 'B', {}, False), ('blueprint', 'C', {}, False),
        ('phrase', 'A', {}, True), ('phrase', 'B', {}, True),
        ('phrase', 'C', {}, False),
        ('phrase', 'C', {'lyrics_trusted': True,
                         'text': 'مُحَمَّدٌ', 'n_words': 1, 'n_syllables': 3}, True),
        ('phrase', 'C', {'synced_lyrics': True,
                         'text': 'كِتَابٌ جَدِيدٌ', 'n_words': 2, 'n_syllables': 5}, True),
        ('phrase', 'C', {'lyrics_trusted': True,
                         'text': 'كتاب جديد', 'n_words': 2, 'n_syllables': 2}, False),
        ('contour', 'A', {}, True), ('contour', 'B', {}, True), ('contour', 'C', {}, False),
        ('rhythm_template', 'C', {}, True), ('motif', 'C', {}, True),
        ('cadence', 'C', {}, True), ('melisma', 'C', {}, True),
        ('breath', 'A', {}, True), ('breath', 'B', {}, True), ('breath', 'C', {}, False),
    ]
    bad_cases = [c for c in tier_cases if R.tier_allowed(c[0], c[1], c[2]) != c[3]]
    add('tier_policy_function', not bad_cases, bad=[list(x) for x in bad_cases])

    mini_dir = _write_mini_bank(bank, tmp_dir / 'bank')
    mini = R.Bank(mini_dir, thresholds_doc=T, split='all')
    mini_lib = R.Librarian(mini)
    bp_src = bank.by_type['blueprint'][0]['features']
    m_bp = mini_lib.retrieve({'type': 'blueprint', 'n_lines': bp_src.get('n_lines'),
                              'n_sections': bp_src.get('n_sections'), 'top': 3})
    m_ph = mini_lib.retrieve({'type': 'phrase', 'role': BASE_QUERIES['phrase']['role'],
                              'n_syllables': BASE_QUERIES['phrase']['n_syllables'], 'top': 3})
    m_ct = mini_lib.retrieve({'type': 'contour', 'role': BASE_QUERIES['contour']['role'],
                              'shape': BASE_QUERIES['contour']['shape'], 'top': 3})
    mt_f = bank.by_type['motif'][0]['features']
    m_mt = mini_lib.retrieve({'type': 'motif', 'n_notes': mt_f.get('n_notes'), 'top': 3})
    ph_ids_mini = set(_ids(m_ph))
    add('tier_mini_blueprint_A_only', _ids(m_bp) == ['bp:testA'] and 'bp:testB' not in _ids(m_bp),
        ids=_ids(m_bp))
    add('tier_mini_phrase_C_needs_trusted',
        'ph:testC_unt' not in ph_ids_mini and 'ph:testC_tru' in ph_ids_mini and 'ph:testA' in ph_ids_mini,
        ids=sorted(ph_ids_mini))
    add('tier_mini_contour_no_C', _ids(m_ct) == ['ct:testA'] and 'ct:testC' not in _ids(m_ct),
        ids=_ids(m_ct))
    add('tier_mini_motif_C_allowed', 'mt:testC' in _ids(m_mt), ids=_ids(m_mt))

    # C cards in separate cards_c.jsonl + tiers filter + lyric_group_id grouping
    cdir = tmp_dir / 'bank_c'
    cdir.mkdir(parents=True, exist_ok=True)
    def mk_a(unit_type, cid):
        c = copy.deepcopy(bank.by_type[unit_type][0])
        c['id'] = cid
        c['tier'] = 'A'
        return c
    bp_a, ct_a, mt_a, ph_a = (mk_a('blueprint', 'bp:testA'), mk_a('contour', 'ct:testA'),
                              mk_a('motif', 'mt:testA'), mk_a('phrase', 'ph:testA'))
    ph_c_unt = mk_a('phrase', 'ph:testC_unt'); ph_c_unt['tier'] = 'C'
    ph_c_tru = mk_a('phrase', 'ph:testC_tru'); ph_c_tru['tier'] = 'C'
    ph_c_tru['features']['lyrics_trusted'] = True
    a_cards = [bp_a, ct_a, mt_a, ph_a]
    with (cdir / 'cards.jsonl').open('w', encoding='utf-8') as fh:
        for c in a_cards:
            fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    with (cdir / 'blueprints.jsonl').open('w', encoding='utf-8') as fh:
        for bp in bank.by_type['blueprint'][:1]:
            fh.write(json.dumps(bp, ensure_ascii=False) + '\n')
    def mk_c(unit_type, cid, ref='yt_v1'):
        src = bank.by_type[unit_type][0]
        c = copy.deepcopy(src)
        c['id'] = cid
        c['tier'] = 'C'
        c['ref'] = ref
        c['lyric_group_id'] = ref
        c['source_track_id'] = 'YT500/t/' + ref
        return c
    c_cards = [mk_c('motif', 'yt_mt:1', 'yt_v1'), mk_c('motif', 'yt_mt:2', 'yt_v2'),
               mk_c('cadence', 'yt_cd:1', 'yt_v1'), mk_c('rhythm_template', 'yt_rt:1', 'yt_v1')]
    with (cdir / 'cards_c.jsonl').open('w', encoding='utf-8') as fh:
        for c in c_cards:
            fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    cb = R.Bank(cdir, thresholds_doc=T, split='all')
    clib = R.Librarian(cb)
    add('bank_c_loaded_and_grouped', cb.tier_counts.get('C') == 4
        and cb.ref_group.get('yt_v1') == 'yt_v1' and cb.ref_group.get('yt_v2') == 'yt_v2',
        tiers=dict(cb.tier_counts), groups={k: cb.ref_group.get(k) for k in ('yt_v1', 'yt_v2')})
    r_only_c = clib.retrieve({'type': 'motif', 'n_notes': 4, 'top': 4, 'tiers': 'C'})
    add('tiers_filter_C_only', _ids(r_only_c) and all(i.startswith('yt_') for i in _ids(r_only_c)),
        ids=_ids(r_only_c))
    r_only_a = clib.retrieve({'type': 'motif', 'n_notes': 4, 'top': 4, 'tiers': 'A'})
    add('tiers_filter_A_only', _ids(r_only_a) == ['mt:testA'], ids=_ids(r_only_a))
    r_bad_tier = clib.retrieve({'type': 'motif', 'n_notes': 4, 'tiers': 'Z'}) if False else None
    try:
        clib.retrieve({'type': 'motif', 'n_notes': 4, 'tiers': 'Z'})
        bad_tier_ok = False
    except Exception as exc:  # noqa: BLE001
        bad_tier_ok = 'tiers' in str(exc)
    add('tiers_invalid_rejected', bad_tier_ok)
    r_no_c_for_contour = clib.retrieve({'type': 'contour', 'tiers': 'C'})
    add('tiers_never_C_for_contour', _ids(r_no_c_for_contour) == [], ids=_ids(r_no_c_for_contour))
    c_build = R.Bank(cdir, thresholds_doc=T, split='build')
    add('split_build_keeps_cards_c', c_build.tier_counts.get('C') == 4,
        build_tiers=dict(c_build.tier_counts))

    # ------------------------------------------------------------------
    # 4b) بطاقة تجريبية: استرجاع واعٍ بالنمط + خمسة مرشحين متنوعين بلا درجات رقمية
    sample_cts = bank.by_type['contour'][:20]
    full5 = 0
    distinct_ok = True
    unranked_ok = True
    reason_ok = True
    for ct in sample_cts:
        txt = ct.get('text') or ''
        pat = ''.join('L' if abclib.syllable_weight(t) == 'long' else 'S'
                      for t in abclib.syllabify_tokens(txt))
        nsyl = len(abclib.syllabify_tokens(txt))
        resp = lib.retrieve({'type': 'contour', 'n_syllables': nsyl, 'pattern': pat,
                             'top': 5, 'diverse': True})
        cs = resp['groups'][0]['candidates']
        if len(cs) == 5:
            full5 += 1
        attrs = {(c.get('pattern'), c.get('features', {}).get('entry'),
                  c.get('features', {}).get('shape'), c.get('ref')) for c in cs}
        if len(attrs) != len(cs):
            distinct_ok = False
        if any('score' in c or 'fit_score' in c for c in cs):
            unranked_ok = False
        if any(not c.get('reason') for c in cs):
            reason_ok = False
    add('poetry_search_five_diverse_for_most_lines', full5 >= 16, full5=full5, n=20)
    add('poetry_search_candidates_distinct', distinct_ok)
    add('poetry_search_unranked_no_numeric_score', unranked_ok)
    add('poetry_search_has_reason', reason_ok)
    r_default_ct = lib.retrieve({'type': 'contour', 'n_syllables': 10, 'top': 4})
    add('poetry_search_default_leaves_scores',
        all('score' in c and 'fit_score' in c for c in r_default_ct['groups'][0]['candidates']))

    # 5) الإصلاح: خريطة 16 كودًا، حدود الرد، تعديلات السياق
    # ------------------------------------------------------------------
    all_codes = ['rhythm_top3_dominant', 'rhythm_top1_dominant', 'rhythm_template_run',
                 'line_starts_downbeat_share', 'line_starts_downbeat_run', 'range_narrow',
                 'leap_gt4_high', 'leap_none', 'rest_share_low', 'rest_share_high',
                 'no_barline_ties', 'no_interline_breath', 'line_register_flat',
                 'cadence_same_degree', 'adjacent_same_opening', 'motif_repeat_unchanged',
                 'line_start_pattern_dominant', 'melisma_end_dominant']
    add('repair_map_covers_18_codes',
        set(all_codes) == set(R.REPAIR_MAP) and all(v for v in R.REPAIR_MAP.values()),
        codes=sorted(R.REPAIR_MAP))

    bad_rep = []
    for code in all_codes:
        rr = lib.retrieve({'type': 'repair', 'warnings': [{'code': code}], 'role': 'verse'}, top_override=3)
        gg = rr['groups'][0] if rr.get('groups') else {}
        expect_type = R.REPAIR_MAP[code][0]
        if not (rr.get('status') == 'ok' and rr.get('repair') is True and len(rr['groups']) == 1
                and gg.get('target_type') == expect_type and code in (gg.get('warning_codes') or [])
                and 3 <= rr['n_candidates'] <= 3
                and all(c['unit_type'] == expect_type for c in gg.get('candidates', []))):
            bad_rep.append({'code': code, 'target': gg.get('target_type'), 'n': rr.get('n_candidates')})
    add('repair_each_code_maps', not bad_rep, bad=bad_rep)

    # تعديلات السياق
    r_breath = lib.retrieve({'type': 'repair', 'warnings': ['no_interline_breath'], 'role': 'verse'}, top_override=3)
    cats = [c['features'].get('category') for c in r_breath['groups'][0]['candidates']]
    add('repair_no_interline_breath_positive_gap', len(cats) == 3 and all(c != 'legato' for c in cats), cats=cats)

    r_cad = lib.retrieve({'type': 'repair', 'warnings': ['cadence_same_degree'], 'role': 'closing'}, top_override=3)
    ends = [R._norm_end_dir(c['features'].get('end_move')) for c in r_cad['groups'][0]['candidates']]
    add('repair_cadence_avoids_same', len(ends) == 3 and all(e != 'same' for e in ends), ends=ends)

    r_db = lib.retrieve({'type': 'repair', 'warnings': ['line_starts_downbeat_share'], 'role': 'verse'}, top_override=3)
    off_shares = [c['features'].get('offbeat_onset_share') for c in r_db['groups'][0]['candidates']]
    add('repair_downbeat_shifts_offbeat',
        len(off_shares) == 3 and all((x or 0) >= 0.5 for x in off_shares), offbeat_onset_share=off_shares)

    # عدة تحذيرات: الرد كله ≤ top (4) والحصص تُوزع
    multi_codes = ['no_interline_breath', 'cadence_same_degree', 'no_barline_ties']
    r_multi = lib.retrieve({'type': 'repair', 'warnings': multi_codes, 'role': 'verse', 'top': 4})
    quotas = {g['target_type']: g.get('quota') for g in r_multi['groups']}
    multi_ok = (r_multi['n_candidates'] == 4 and len(r_multi['groups']) == 3
                and sum(quotas.values()) == 4
                and all(len(g['candidates']) == g.get('quota') for g in r_multi['groups'])
                and set(quotas) == {'breath', 'cadence', 'rhythm_template'}
                and (r_multi.get('query') or {}).get('total_top') == 4
                and 'quotas_by_type' in (r_multi.get('query') or {}))
    add('repair_multi_warnings_bounded', multi_ok, n=r_multi['n_candidates'], quotas=quotas)

    # السياق يُدمج ويُطبَّع (role + used)
    RT_used = _ids(rt1)[:2]
    r_ctx = lib.retrieve({'type': 'repair', 'warnings': ['no_barline_ties'],
                          'context': {'role': 'peak', 'used': RT_used}}, top_override=3)
    ctx_ids = _ids(r_ctx)
    ctx_ok = ((r_ctx.get('query') or {}).get('role') == 'peak'
              and (r_ctx.get('query') or {}).get('used_count') == len(RT_used)
              and r_ctx['n_candidates'] == 3
              and not (set(ctx_ids) & set(RT_used)))
    add('repair_context_merged_and_used_penalized', ctx_ok,
        query=r_ctx.get('query'), ids=ctx_ids)

    # مواضع الإصلاح تُقبل وتُعاد في الرد والمجموعات والاستعلام
    locs = [{'line': 3, 'bar': 5}, {'line': 7, 'bar': 12}]
    r_loc = lib.retrieve({'type': 'repair', 'warnings': ['no_interline_breath'],
                          'context': {'role': 'verse'}, 'locations': locs, 'top': 3})
    loc_ok = (r_loc.get('locations') == locs
              and (r_loc.get('query') or {}).get('locations') == locs
              and all(g.get('locations') == locs for g in r_loc.get('groups') or []))
    add('repair_locations_echoed', loc_ok,
        locations=r_loc.get('locations'),
        group_locations=[g.get('locations') for g in r_loc.get('groups') or []],
        query_locations=(r_loc.get('query') or {}).get('locations'))

    # كود مجهول وحده → NeedError؛ مع كود معروف → ملاحظة فقط
    try:
        lib.retrieve({'type': 'repair', 'warnings': ['bogus_code']})
        unk_alone = False
    except R.NeedError:
        unk_alone = True
    add('repair_unknown_code_alone_raises', unk_alone)

    r_mix = lib.retrieve({'type': 'repair', 'warnings': ['bogus_code', 'no_interline_breath'], 'role': 'verse'},
                         top_override=3)
    add('repair_unknown_code_mixed_notes',
        r_mix['n_candidates'] == 3 and any('bogus_code' in n for n in r_mix['notes']),
        notes=r_mix['notes'])

    # ------------------------------------------------------------------
    # 6) المقام/المزاج: ملاحظة فقط ولا يغيّران الاختيار
    # ------------------------------------------------------------------
    q_base = {'type': 'line', 'role': 'verse', 'energy': 0.5, 'n_syllables': 10}
    r_plain = lib.retrieve(q_base)
    r_maq = lib.retrieve({**q_base, 'maqam': 'hijaz', 'mood': 'حزين وهادئ'})
    add('maqam_mood_do_not_change_candidates',
        _strip_notes(r_plain) == _strip_notes(r_maq)
        and all('maqam' not in (c.get('features') or {}) for g in r_maq['groups'] for c in g['candidates'])
        and any('المقام غير مفهرس' in n for n in r_maq['notes'])
        and any('المزاج' in n for n in r_maq['notes']),
        notes=r_maq['notes'])

    # split=build عبر الحقل
    r_build = R.retrieve({'type': 'blueprint', 'n_lines': 20, 'n_sections': 5, 'split': 'build'}, bank_build)
    test_refs = set(T['split']['test_refs'])
    b_refs = {c.get('ref') for g in r_build['groups'] for c in g['candidates']}
    add('split_build_retrieval_no_test_refs',
        r_build['n_candidates'] == 4 and b_refs.issubset(build_refs) and not (b_refs & test_refs)
        and any('مجموعة البناء' in n for n in r_build['notes']),
        refs=sorted(b_refs), notes=r_build['notes'])

    # ------------------------------------------------------------------
    # 7) CLI
    # ------------------------------------------------------------------
    cli_tests = []

    def add_cli(name: str, cond: bool, **detail):
        cli_tests.append({'name': name, 'pass': bool(cond), **detail})

    rc, j, out, err = _run_cli(['--need', json.dumps(BASE_QUERIES['phrase'], ensure_ascii=False), '--compact'])
    add_cli('need_compact',
            rc == 0 and isinstance(j, dict) and j.get('status') == 'ok' and j.get('n_candidates') == 4
            and out.count('\n') == 1 and ': ' not in out.splitlines()[0][:20],
            rc=rc, n=(j or {}).get('n_candidates'), stderr=err)

    need_file = tmp_dir / 'need.json'
    tmp_dir.mkdir(parents=True, exist_ok=True)
    need_file.write_text(json.dumps({'type': 'motif', 'n_notes': 4, 'role': 'peak'}), encoding='utf-8')
    rc, j, out, err = _run_cli(['--need-file', str(need_file), '--compact'])
    add_cli('need_file', rc == 0 and isinstance(j, dict) and j.get('status') == 'ok' and j.get('n_candidates') == 4,
            rc=rc, n=(j or {}).get('n_candidates'), stderr=err)

    batch_cli_need = {'type': 'batch', 'top': 3, 'needs': [
        {'type': 'line', 'role': 'peak', 'energy': 0.8, 'n_syllables': 12},
        {'type': 'line', 'role': 'verse', 'energy': 0.5, 'n_syllables': 10},
    ]}
    rc, j, out, err = _run_cli(['--need', json.dumps(batch_cli_need), '--compact'])
    add_cli('batch_cli',
            rc == 0 and isinstance(j, dict) and j.get('status') == 'ok'
            and len(j.get('results') or []) == 2
            and j.get('n_distinct_rhythm_templates', 0) >= 2,
            rc=rc, n=(j or {}).get('n_candidates'),
            templates=(j or {}).get('n_distinct_rhythm_templates'), stderr=err)

    rc, j, out, err = _run_cli(['--need', '-', '--compact'],
                               stdin_text=json.dumps({'type': 'breath', 'category': 'pause'}))
    add_cli('need_stdin', rc == 0 and isinstance(j, dict) and j.get('status') == 'ok' and j.get('n_candidates') == 4,
            rc=rc, n=(j or {}).get('n_candidates'), stderr=err)

    rc, j, out, err = _run_cli(['--need', '{not json', '--compact'])
    add_cli('invalid_json_exit2',
            rc == 2 and isinstance(j, dict) and j.get('status') == 'error'
            and (j.get('error') or {}).get('code') == 'invalid_need',
            rc=rc, error=(j or {}).get('error'), stderr=err)

    rc, j, out, err = _run_cli(['--need', '{"type":"nope"}', '--compact'])
    add_cli('unknown_type_exit2', rc == 2 and isinstance(j, dict) and j.get('status') == 'error', rc=rc,
            error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need', '{"type":"repair"}', '--compact'])
    add_cli('repair_without_warnings_exit2', rc == 2 and isinstance(j, dict) and j.get('status') == 'error', rc=rc,
            error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need', json.dumps({'type': 'motif', 'n_notes': 4}), '--top', '99', '--compact'])
    add_cli('top_clamped_cli', rc == 0 and isinstance(j, dict) and j.get('n_candidates') == 5
            and any('3–5' in n or '3-5' in n for n in j.get('notes', [])),
            rc=rc, n=(j or {}).get('n_candidates'), notes=(j or {}).get('notes'))

    rc, j, out, err = _run_cli(['--need', '{"type":"motif"}', '--top', 'abc', '--compact'])
    add_cli('bad_top_exit2_json', rc == 2 and isinstance(j, dict) and j.get('status') == 'error', rc=rc,
            error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need', '{"type":"blueprint","n_lines":20,"n_sections":5}',
                                '--split', 'build', '--compact'])
    refs_cli = {c.get('ref') for g in (j or {}).get('groups', []) for c in g.get('candidates', [])}
    add_cli('split_build_cli',
            rc == 0 and isinstance(j, dict) and j.get('status') == 'ok' and j.get('n_candidates') == 4
            and refs_cli.issubset(build_refs) and not (refs_cli & test_refs),
            rc=rc, refs=sorted(refs_cli), stderr=err)

    rc, j, out, err = _run_cli(['--need', '{"type":"motif"}', '--split', 'nope', '--compact'])
    add_cli('bad_split_exit2_json', rc == 2 and isinstance(j, dict) and j.get('status') == 'error', rc=rc,
            error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need', '{"type":"motif"}', '--bank', str(tmp_dir / 'no_such_bank'), '--compact'])
    add_cli('missing_bank_exit2_json',
            rc == 2 and isinstance(j, dict) and j.get('status') == 'error'
            and (j.get('error') or {}).get('code') == 'bank_unavailable',
            rc=rc, error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need', '{"type":"motif"}', '--split', 'build',
                                '--thresholds', str(tmp_dir / 'no_such_thresholds.json'), '--compact'])
    add_cli('build_without_thresholds_exit2_json', rc == 2 and isinstance(j, dict) and j.get('status') == 'error',
            rc=rc, error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need-file', str(tmp_dir / 'no_such_need.json'), '--compact'])
    add_cli('missing_need_file_exit2_json',
            rc == 2 and isinstance(j, dict) and (j.get('error') or {}).get('code') == 'invalid_need',
            rc=rc, error=(j or {}).get('error'))

    out_file = tmp_dir / 'response.json'
    rc, j, out, err = _run_cli(['--need', '{"type":"cadence","role":"closing"}', '--compact', '--out', str(out_file)])
    add_cli('out_file_matches_stdout',
            rc == 0 and out_file.exists() and out_file.read_text(encoding='utf-8').strip() == out.strip()
            and isinstance(j, dict) and j.get('status') == 'ok',
            rc=rc, out_exists=out_file.exists())

    line_need = {'type': 'line', 'role': 'verse', 'energy': 0.55, 'n_syllables': 11,
                 'shape': 'falling', 'entry': 'offbeat', 'top': 3}
    rc_full, j_full, out_full, err_full = _run_cli(['--need', json.dumps(line_need), '--compact'])
    brief_out = tmp_dir / 'brief_response.json'
    rc_b, j_b, out_b, err_b = _run_cli(['--need', json.dumps(line_need), '--compact',
                                        '--brief', '--out', str(brief_out)])
    full_ids = [c.get('id') for g in (j_full or {}).get('groups', []) for c in g.get('candidates', [])]
    brief_rows = [c for g in (j_b or {}).get('groups', []) for c in g.get('candidates', [])]
    brief_ids = [c.get('id') for c in brief_rows]
    brief_ok = (rc_b == 0 and (j_b or {}).get('brief') is True
                and brief_ids == full_ids and bool(brief_rows)
                and all({'id', 'type', 'score', 'why', 'handle', 'summary'} <= set(c) for c in brief_rows)
                and all('features' not in c and 'adaptation_handles' not in c for c in brief_rows)
                and 'policy' not in (j_b or {}) and len(out_b) < len(out_full)
                and brief_out.exists() and brief_out.read_text(encoding='utf-8').strip() == out_b.strip())
    add_cli('brief_line', brief_ok, rc=rc_b, n=len(brief_ids),
            full_len=len(out_full), brief_len=len(out_b), stderr=err_b)

    rc_bf, j_bf, out_bf, err_bf = _run_cli(['--need', json.dumps(batch_cli_need), '--compact'])
    rc_bb, j_bb, out_bb, err_bb = _run_cli(['--need', json.dumps(batch_cli_need), '--compact', '--brief'])
    nested = (j_bb or {}).get('results') or []
    brief_batch_ok = (rc_bb == 0 and (j_bb or {}).get('brief') is True
                      and len(nested) == 2
                      and all((r.get('response') or {}).get('brief') is True for r in nested)
                      and all('policy' not in (r.get('response') or {}) for r in nested)
                      and len(out_bb) < len(out_bf))
    add_cli('brief_batch', brief_batch_ok, rc=rc_bb, full_len=len(out_bf),
            brief_len=len(out_bb), stderr=err_bb)

    # needs-file one-load batch + brief/out separation + independent seen + pool-top
    needs_jsonl = tmp_dir / 'needs_batch.jsonl'
    needs_jsonl.write_text(
        json.dumps({'type': 'motif', 'n_notes': 4, 'role': 'peak'}) + '\n'
        + json.dumps({'type': 'cadence', 'role': 'closing'}) + '\n',
        encoding='utf-8')
    rc, j, out, err = _run_cli(['--needs-file', str(needs_jsonl), '--compact', '--brief'])
    ok_nf_brief = (rc == 0 and isinstance(j, dict) and j.get('status') == 'ok'
                   and j.get('mode') == 'needs_file' and j.get('n_needs') == 2
                   and len(j.get('results') or []) == 2
                   and all((r.get('response') or {}).get('brief') is True for r in j.get('results') or []))
    add_cli('needs_file_jsonl_brief', ok_nf_brief, rc=rc, n=(j or {}).get('n_needs'), stderr=err)

    needs_arr = tmp_dir / 'needs_batch.json'
    needs_arr.write_text(json.dumps([
        {'type': 'motif', 'n_notes': 4, 'role': 'peak'},
        {'type': 'cadence', 'role': 'closing'},
    ], ensure_ascii=False), encoding='utf-8')
    nf_out = tmp_dir / 'needs_out.json'
    rc, j, out, err = _run_cli(['--needs-file', str(needs_arr), '--compact', '--brief',
                                '--out', str(nf_out)])
    out_doc = json.loads(nf_out.read_text(encoding='utf-8')) if nf_out.exists() else {}
    full_nested = out_doc.get('results') or []
    ok_nf_out = (rc == 0 and isinstance(j, dict) and j.get('brief') is True
                 and out_doc.get('brief') is False and len(full_nested) == 2
                 and all('features' in c
                         for r in full_nested
                         for g in ((r.get('response') or {}).get('groups') or [])
                         for c in g.get('candidates') or [])
                 and len(out) < len(json.dumps(out_doc, ensure_ascii=False)))
    add_cli('needs_file_array_out_full', ok_nf_out, rc=rc, out_exists=nf_out.exists(), stderr=err)

    same_need = json.dumps({'type': 'motif', 'n_notes': 4})
    same_file = tmp_dir / 'needs_same.jsonl'
    same_file.write_text(same_need + '\n' + same_need + '\n', encoding='utf-8')
    rc_a, j_a, out_a, err_a = _run_cli(['--needs-file', str(same_file), '--compact', '--brief'])
    rc_i, j_i, out_i, err_i = _run_cli(['--needs-file', str(same_file), '--compact', '--brief',
                                        '--independent'])
    seen_a = [((r.get('response') or {}).get('query') or {}).get('seen_count', 0)
              for r in (j_a or {}).get('results') or []]
    seen_i = [((r.get('response') or {}).get('query') or {}).get('seen_count', 0)
              for r in (j_i or {}).get('results') or []]
    add_cli('needs_file_seen_accumulation',
            rc_a == 0 and rc_i == 0 and len(seen_a) == 2 and len(seen_i) == 2
            and seen_a[1] > 0 and all(x == 0 for x in seen_i),
            rc_a=rc_a, rc_i=rc_i, seen_accum=seen_a, seen_independent=seen_i,
            stderr=(err_a or err_i))

    rc, j, out, err = _run_cli(['--need', same_need, '--brief', '--compact', '--pool-top', '7'])
    add_cli('pool_top_ok',
            rc == 0 and isinstance(j, dict) and j.get('status') == 'ok'
            and j.get('n_candidates') == 7 and (j.get('query') or {}).get('top') == 7,
            rc=rc, n=(j or {}).get('n_candidates'), stderr=err)

    rc, j, out, err = _run_cli(['--need', same_need, '--pool-top', '7', '--compact'])
    add_cli('pool_top_requires_brief',
            rc == 2 and isinstance(j, dict) and j.get('status') == 'error'
            and (j.get('error') or {}).get('code') == 'invalid_need',
            rc=rc, error=(j or {}).get('error'))

    rc, j, out, err = _run_cli(['--need', same_need, '--brief', '--pool-top', '20', '--compact'])
    add_cli('pool_top_bad_range',
            rc == 2 and isinstance(j, dict) and j.get('status') == 'error'
            and (j.get('error') or {}).get('code') == 'invalid_need',
            rc=rc, error=(j or {}).get('error'))

    bad_needs = tmp_dir / 'bad_needs.jsonl'
    bad_needs.write_text('{not json}\n', encoding='utf-8')
    rc, j, out, err = _run_cli(['--needs-file', str(bad_needs), '--compact'])
    add_cli('needs_file_bad_jsonl_exit2',
            rc == 2 and isinstance(j, dict) and j.get('status') == 'error'
            and (j.get('error') or {}).get('code') == 'invalid_need',
            rc=rc, error=(j or {}).get('error'))

    # One Bank construction for a multi-need file (instrumented in-process).
    import contextlib
    import io
    from unittest import mock
    buf = io.StringIO()
    with mock.patch.object(R, 'Bank', wraps=R.Bank) as bank_cls:
        with contextlib.redirect_stdout(buf):
            rc_main = R.main(['--needs-file', str(needs_jsonl), '--compact', '--brief',
                              '--bank', str(bank_dir), '--thresholds', str(thresholds_path)])
    add_cli('needs_file_single_bank_load',
            rc_main == 0 and bank_cls.call_count == 1,
            rc=rc_main, bank_calls=bank_cls.call_count)

    add('cli_all', all(t['pass'] for t in cli_tests), n=len(cli_tests))

    # ------------------------------------------------------------------
    # 8) بطاقات الآلة (instrument_phrase) — تحميل عند الطلب واسترجاع اختياري
    # ------------------------------------------------------------------
    fresh = R.Bank(bank_dir, thresholds_doc=T, split='all')
    lib_fresh = R.Librarian(fresh)
    r_vocal = lib_fresh.retrieve(BASE_QUERIES['phrase'])
    add('instrument_not_loaded_for_vocal_default',
        fresh._instrument_loaded is False and 'instrument_phrase' not in fresh.by_type,
        loaded=fresh._instrument_loaded, types=list(fresh.by_type.keys()))
    r_inst = lib_fresh.retrieve({'type': 'instrument', 'role': 'intro', 'tiers': 'A', 'top': 4})
    g_inst = (r_inst.get('groups') or [{}])[0]
    cs_inst = g_inst.get('candidates') or []
    add('instrument_lazy_loaded_on_request',
        fresh._instrument_loaded is True
        and len(fresh.by_type.get('instrument_phrase', [])) > 0
        and r_inst.get('status') == 'ok'
        and g_inst.get('unit_type') == 'instrument_phrase'
        and 3 <= len(cs_inst) <= 4,
        n=len(cs_inst), n_eligible=g_inst.get('n_eligible'),
        types=list(fresh.by_type.keys()))
    add('instrument_cards_schema_and_role_tier',
        bool(cs_inst)
        and all(all(k in c for k in REQUIRED_CARD_KEYS) for c in cs_inst)
        and all(c['tier'] == 'A' and c['features'].get('role') == 'intro' for c in cs_inst)
        and all(c['why'] and c['adjust'] and c['adaptation_handles'] for c in cs_inst)
        and all('w:' not in (c.get('excerpt') or '') and '"' not in (c.get('excerpt') or '')
                for c in cs_inst),
        ids=[c['id'] for c in cs_inst])
    r_inst_c = lib_fresh.retrieve({'type': 'instrument', 'role': 'outro', 'tiers': 'C', 'top': 3})
    cs_inst_c = (r_inst_c.get('groups') or [{}])[0].get('candidates') or []
    add('instrument_tiers_c_filter',
        bool(cs_inst_c) and all(str(c['tier']).upper() == 'C' for c in cs_inst_c),
        ids=[c['id'] for c in cs_inst_c])
    r_inst_len = lib_fresh.retrieve({'type': 'instrument', 'role': 'interlude', 'n_bars': 2,
                                 'max_bars': 2, 'top': 3})
    cs_inst_len = (r_inst_len.get('groups') or [{}])[0].get('candidates') or []
    add('instrument_n_bars_filter',
        bool(cs_inst_len) and all(c['features'].get('n_bars') == 2 for c in cs_inst_len),
        ids=[c['id'] for c in cs_inst_len])
    r_inst_feat = lib_fresh.retrieve({'type': 'instrument', 'role': 'intro', 'key': 'Cm',
                                  'register': 'mid', 'energy': 0.5, 'tiers': 'A'})
    add('instrument_optional_feature_fields',
        r_inst_feat.get('status') == 'ok'
        and (r_inst_feat.get('groups') or [{}])[0].get('unit_type') == 'instrument_phrase',
        q=(r_inst_feat.get('query') or {}))
    brief_inst = R.brief_report(r_inst)
    b_cards = [c for g in brief_inst.get('groups') or [] for c in g.get('candidates') or []]
    add('instrument_brief_preview_and_summary',
        bool(b_cards) and all(c.get('preview') and c.get('summary', {}).get('role') == 'intro'
                              for c in b_cards),
        preview=(b_cards[0].get('preview') if b_cards else None))
    bad_role_rc, bad_role_j, _, _ = _run_cli(
        ['--need', '{"type":"instrument","role":"banana"}', '--compact'])
    bad_tier_rc, bad_tier_j, _, _ = _run_cli(
        ['--need', '{"type":"instrument","role":"intro","tiers":"B"}', '--compact'])
    ok_inst_rc, ok_inst_j, _, _ = _run_cli(
        ['--need', '{"type":"instrument","role":"intro","top":3}', '--brief', '--compact'])
    add('instrument_cli_valid_and_errors',
        bad_role_rc == 2 and (bad_role_j or {}).get('error', {}).get('code') == 'invalid_need'
        and bad_tier_rc == 2 and (bad_tier_j or {}).get('error', {}).get('code') == 'invalid_need'
        and ok_inst_rc == 0 and (ok_inst_j or {}).get('status') == 'ok'
        and (ok_inst_j or {}).get('groups', [{}])[0].get('unit_type') == 'instrument_phrase',
        bad_role_rc=bad_role_rc, bad_tier_rc=bad_tier_rc, ok_rc=ok_inst_rc)
    # الرد الغنائي في البنك الجديد لا يتغير بعد تحميل بطاقات الآلة (عدا ملاحظة عدد المراجع)
    r_vocal2 = lib_fresh.retrieve(BASE_QUERIES['phrase'])
    add('instrument_does_not_change_vocal_response',
        json.dumps(_strip_notes(r_vocal), ensure_ascii=False, sort_keys=True)
        == json.dumps(_strip_notes(r_vocal2), ensure_ascii=False, sort_keys=True),
        n1=r_vocal.get('n_candidates'), n2=r_vocal2.get('n_candidates'))

    # ------------------------------------------------------------------
    # التقرير
    # ------------------------------------------------------------------
    cats = Counter()
    cats_ok = Counter()
    for t in tests:
        cat = t['name'].split('_')[0]
        cats[cat] += 1
        cats_ok[cat] += 1 if t['pass'] else 0
    acceptance = {f'{cat}_all': cats_ok[cat] == cats[cat] for cat in sorted(cats)}
    acceptance['cli_tests_all'] = all(x['pass'] for x in cli_tests)
    rep = {
        'version': VERSION, 'generator': 'scripts/test_retrieve.py',
        'bank': str(bank_dir), 'thresholds': str(thresholds_path),
        'summary': {
            'n_cards': len(bank.by_id), 'unit_counts': a_counts, 'n_refs': len(bank.ref_group),
            'n_build_refs': len(build_refs), 'n_cards_build': len(bank_build.by_id),
            'n_tests': len(tests),
        },
        'tests': tests,
        'cli': {'tests': cli_tests, 'all_pass': all(x['pass'] for x in cli_tests)},
        'acceptance': acceptance,
        'pass': all(t['pass'] for t in tests) and all(x['pass'] for x in cli_tests),
    }
    out_path = Path(args.out)
    out_path.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    n_ok = sum(1 for t in tests if t['pass'])
    print(f'[test_retrieve] البنك: {len(bank.by_id)} بطاقة، {len(bank.ref_group)} مرجعًا، '
          f'build={len(build_refs)} مرجعًا/{len(bank_build.by_id)} بطاقة')
    print(f'[test_retrieve] الاختبارات: {n_ok}/{len(tests)} ناجحة')
    print('[test_retrieve] CLI: ' + '، '.join(
        f"{x['name']}={'✓' if x['pass'] else '✗'}" for x in cli_tests))
    print(f"[test_retrieve] النتيجة: {'PASS' if rep['pass'] else 'FAIL'} — كُتب {out_path}")
    if not rep['pass']:
        bad = [t['name'] for t in tests if not t['pass']] + [f"cli:{x['name']}" for x in cli_tests if not x['pass']]
        print('[test_retrieve] فشل: ' + '، '.join(bad))
    return 0 if rep['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
