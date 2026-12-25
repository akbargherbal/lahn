#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""phase4b_ab_score.py — يفكّ عمى إجابات A/B ويحسب نتيجة المرحلة 5.

الاستعمال:
  cp scores/phase4b/ab/answers_template.json scores/phase4b/ab/answers.json   # املأه أولًا
  python3 scripts/phase4b_ab_score.py --answers scores/phase4b/ab/answers.json
  python3 scripts/phase4b_ab_score.py --answers ... --out scores/phase4b/ab/result.json

قواعد القراءة:
- preferred: A أو B (أو a/b/أ/ب) أو «لا فرق»/tie؛ الفارغ = لم يُجب.
- would_replay: نعم/yes/true/1 أو لا/no/false/0 (أو أي نص يبدأ بنعم/لا).
- الخريطة: blind_map.json تحدد أي حرف = new (الجديدة) وأي حرف = old (القديم).
- معيار النجاح: تفضيل الجديدة في ≥4 من 5، وأن يقول «نعم» لإعادة سماع المفضلة الجديدة في ≥4 منها.
رموز الخروج: 0 نتيجة مقروءة (حتى لو فشل المعيار)، 2 ملف مفقود/غير صالح.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def norm_pref(v) -> str | None:
    if v is None:
        return None
    s = str(v).strip().lower()
    if s in ('', 'none', 'null', '-'):
        return None
    if s in ('a', 'أ', 'ا', '1'):
        return 'A'
    if s in ('b', 'ب', '2'):
        return 'B'
    if s in ('tie', 'same', 'equal', 'لا فرق', 'لا فرق ', 'ما فرق', 'نفس', 'متعادل', 'both', 'كلاهما'):
        return 'tie'
    if s.startswith('a'):
        return 'A'
    if s.startswith('b'):
        return 'B'
    return 'unknown:' + s


def norm_yes(v) -> bool | None:
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s == '':
        return None
    if s in ('1', 'true', 'yes', 'y', 'نعم', 'أيوه', 'ايوه', 'أكيد', 'اكيد', 'نعم بالتأكيد'):
        return True
    if s.startswith('نعم') or s.startswith('أيوه') or s.startswith('ايوه'):
        return True
    if s in ('0', 'false', 'no', 'n', 'لا', 'لأ', 'ما', 'مب', 'ما أظن', 'لا أظن'):
        return False
    if s.startswith('لا') or s.startswith('لأ'):
        return False
    return None


def score(answers: dict, bmap: dict) -> dict:
    poems_map = bmap.get('poems') or {}
    rows = []
    for r in answers.get('responses') or []:
        slug = r.get('slug')
        pm = poems_map.get(slug) or {}
        pref = norm_pref(r.get('preferred'))
        replay_letter = r.get('would_replay_letter')  # اختياري: لو المستخدم يحدد هل يعيد سماع A أو B
        replay_raw = r.get('would_replay')
        replay = norm_yes(replay_raw)
        pref_version = None
        if pref in ('A', 'B'):
            pref_version = pm.get(pref)
        elif pref == 'tie':
            pref_version = 'tie'
        elif pref and pref.startswith('unknown:'):
            pref_version = pref
        replay_version = None
        if replay_letter in ('A', 'B'):
            replay_version = pm.get(replay_letter)
        rows.append({
            'slug': slug, 'title': r.get('title') or pm.get('title'),
            'preferred_raw': r.get('preferred'), 'preferred_letter': pref if pref in ('A', 'B', 'tie') else pref,
            'preferred_version': pref_version,
            'A_version': pm.get('A'), 'B_version': pm.get('B'),
            'would_replay_raw': replay_raw, 'would_replay': replay,
            'would_replay_version': replay_version,
            'confidence_1to5': r.get('confidence_1to5'),
            'comment': r.get('comment', ''),
        })
    n = len(rows)
    n_new = sum(1 for r in rows if r['preferred_version'] == 'new')
    n_old = sum(1 for r in rows if r['preferred_version'] == 'old')
    n_tie = sum(1 for r in rows if r['preferred_version'] == 'tie')
    n_invalid = sum(1 for r in rows if r['preferred_version'] is None or str(r['preferred_version']).startswith('unknown:'))
    # «نعم» لإعادة السماع محسوبة للنسخة الجديدة إن كانت هي المفضلة، أو إن حدد المستمع حرفًا صريحًا لها
    replay_new_yes = 0
    for r in rows:
        if r['preferred_version'] == 'new' and r['would_replay'] is True:
            replay_new_yes += 1
        elif r['would_replay_version'] == 'new' and r['would_replay'] is True:
            replay_new_yes += 1
    success_4of5 = n_new >= 4
    replay_ok = replay_new_yes >= 4
    return {
        'listener': answers.get('listener', ''), 'date': answers.get('date', ''),
        'n_poems': n, 'n_preferred_new': n_new, 'n_preferred_old': n_old, 'n_tie': n_tie,
        'n_invalid_or_missing': n_invalid,
        'replay_yes_for_new_preferred': replay_new_yes,
        'criterion_preferred_new_ge_4of5': success_4of5,
        'criterion_replay_new_ge_4of5': replay_ok,
        'pass': bool(success_4of5 and replay_ok),
        'rows': rows,
        'overall_notes': (answers.get('overall') or {}).get('notes', ''),
        'note': ('النجاح = تفضيل الجديدة في ≥4/5 وأن يقول المستمع «نعم» لإعادة سماع المفضلة الجديدة في ≥4 منها. '
                 'هذه النتيجة آلية؛ الحكم النهائي للمستخدم.'),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--answers', default=str(ROOT / 'scores' / 'phase4b' / 'ab' / 'answers.json'))
    ap.add_argument('--map', dest='map_path', default=str(ROOT / 'scores' / 'phase4b' / 'ab' / 'blind_map.json'))
    ap.add_argument('--out', default=None)
    args = ap.parse_args(argv)
    try:
        answers = json.loads(Path(args.answers).read_text(encoding='utf-8'))
        bmap = json.loads(Path(args.map_path).read_text(encoding='utf-8'))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({'status': 'error', 'error': f'{type(exc).__name__}: {exc}'}, ensure_ascii=False))
        return 2
    if not isinstance(answers, dict) or not isinstance(bmap, dict):
        print(json.dumps({'status': 'error', 'error': 'answers/map must be JSON objects'}, ensure_ascii=False))
        return 2
    rep = score(answers, bmap)
    rep['status'] = 'ok'
    txt = json.dumps(rep, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(txt + '\n', encoding='utf-8')
    print(txt)
    print(f"[phase4b_ab] الجديدة مفضّلة في {rep['n_preferred_new']}/{rep['n_poems']} · "
          f"إعادة سماع الجديدة: {rep['replay_yes_for_new_preferred']} · النتيجة: {'PASS' if rep['pass'] else 'FAIL'}",
          file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
