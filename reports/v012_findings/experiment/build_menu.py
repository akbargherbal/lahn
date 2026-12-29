#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a small experimental 'living worksheet' for the Antara poem.

Only builds a presentation menu; it does not write choices.
"""
from __future__ import annotations
import json, re, sys
from collections import defaultdict
from pathlib import Path

# Paths are resolved from this file's location inside the repository so the
# experiment can be re-run from the committed package.
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'scripts'))
import abclib
import plan_compile as PC

OUT = HERE
POEM = HERE / 'poem.txt'
TARGET_KEY = 'D Kurd'
V2 = '--v2' in sys.argv

ROLE_AR = {
    'opening': 'افتتاح', 'verse': 'سرد/بيت', 'hook': 'لازمة تعود',
    'peak': 'ذروة', 'calm': 'هدوء/تأمل', 'build': 'صعود وبناء',
    'release': 'انفراج', 'closing': 'خاتمة', 'interlude': 'فاصل',
}
SHAPE_AR = {
    'arch': 'يصعد ثم ينزل', 'valley': 'ينزل ثم يصعد', 'rising': 'صاعد',
    'falling': 'هابط', 'wave': 'متموّج', 'flat': 'مستقر',
}

def lines_from_poem():
    out = []
    for raw in POEM.read_text(encoding='utf-8').splitlines():
        s = raw.strip()
        if s and not s.startswith('[') and re.search(r'[\u0600-\u06FF]', s):
            out.append(s)
    return out

def mapped_segment(seg):
    key = seg.get('source_key') or ''
    m, info = abclib.map_pitches_to_scale(seg['pitches'], key, TARGET_KEY)
    if m is None:
        return None
    return m

def phrase_metrics(card, segs):
    pitches = []
    durs = []
    starts = []
    for s in segs:
        m = mapped_segment(s)
        if not m or min(m) < 40 or max(m) > 96:
            return None
        pitches += m
        durs += s['durs_16']
        starts.append(m[0])
    ivs = [b - a for a, b in zip(pitches, pitches[1:])]
    active = sum(durs) / 4.0
    if not active:
        return None
    neigh = sum(1 for a, b in zip(ivs, ivs[1:]) if b == -a and a != 0) / len(ivs) if ivs else 0
    f = card.get('features') or {}
    return {
        'n_notes': [s['n_notes'] for s in segs],
        'src_syl': [sum(1 for t in s['source_tokens'] if t != '_') for s in segs],
        'starts': starts,
        'density': len(pitches) / active,
        'neigh': neigh,
        'energy': float(f.get('energy') or 0),
        'melisma': float(f.get('melisma_rate') or 0),
        'shape': f.get('shape') or 'flat',
        'role': card.get('role') or 'verse',
        'track': card.get('source_track_id'),
        'n_unique': len(set(durs)),
        'entry': f.get('entry'),
    }

def load_answers():
    ins = [json.loads(l) for l in (REPO / 'bank/instrument_cards.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    ans = defaultdict(list)
    for c in ins:
        f = c.get('features') or {}
        if f.get('role') != 'answer':
            continue
        if str(f.get('meter')) != '4/4':
            continue
        card = dict(c)
        card['_natural'] = None
        try:
            parsed = abclib.read_abc(card['excerpt'], strict=True, require_lyrics=False)
            if not parsed.get('ok'):
                continue
            events = parsed.get('events') or []
            mids = [int(e['midi']) for e in events]
            m, _ = abclib.map_pitches_to_scale(mids, str(parsed.get('initial_key') or f.get('key') or ''), TARGET_KEY)
            if not m or min(m) < 40 or max(m) > 96:
                continue
            card['_natural'] = int(m[0])
            card['_mapped_min'] = min(m)
            card['_mapped_max'] = max(m)
        except Exception:
            continue
        ans[card['source_track_id']].append(card)
    return ans

def pick_answer(cards):
    def key(c):
        f = c['features']
        bars = int(f.get('n_bars') or 0)
        return (0 if 1 <= bars <= 4 else 1,
                0 if float(f.get('rest_share') or 0) >= 0.08 else 1,
                abs(bars - 2),
                -int(f.get('n_notes') or 0),
                c['id'])
    return sorted(cards, key=key)[0]

def role_fit(m, extra, role):
    spacious = m['density'] <= 1.8
    ornament = m['neigh'] >= 0.15
    both = spacious and ornament
    varied = m['n_unique'] >= 3
    e = m['energy']
    if role in ('calm', 'closing'):
        energy_fit = 2 if e <= 0.42 else 0
        pref = 2 if spacious else 0
    elif role in ('peak', 'build'):
        energy_fit = 2 if e >= 0.5 else 0
        pref = 2 if ornament else 0
    elif role == 'hook':
        energy_fit = 2 if 0.3 <= e <= 0.82 else 0
        pref = 2 if spacious else 0
    elif role == 'release':
        energy_fit = 2 if e <= 0.52 else 0
        pref = 2 if spacious else 0
    elif role == 'opening':
        energy_fit = 2 if e <= 0.45 else 0
        pref = 2 if spacious else 0
    else:  # verse
        energy_fit = 2 if 0.28 <= e <= 0.68 else 0
        pref = 2 if spacious else 0
    mel = m['melisma']
    mel_fit = 1 if 0.12 <= mel <= 0.38 else 0
    return (4 * both + 2 * spacious + 2 * ornament + 2 * energy_fit + pref
            + (1 if varied else 0) + mel_fit - 0.15 * (sum(extra) / len(extra)))

def build():
    lines = lines_from_poem()
    syl = [len(abclib.syllabify_tokens(x)) for x in lines]
    assert len(lines) == 28, len(lines)
    answers = load_answers()
    phrases = [json.loads(l) for l in (REPO / 'bank/phrases.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]

    scenes = [
        # id, start(0-based), n_lines, role options, title, note
        ('A', 0, 2, ['opening', 'hook', 'calm', 'build'], 'الفاتحة (الأسطر 1–2)',
         'الكلمتان تعودان حرفيًا في الأسطر 3–4؛ إعادة البطاقة نفسها كاملة هناك تجعلها فاتحة/لازمة طبيعية.'),
        ('B', 4, 4, ['verse', 'hook', 'build', 'calm'], 'البيت الأول (الأسطر 5–8)', ''),
        ('C', 8, 4, ['verse', 'hook', 'build', 'release'], 'البيت الأول، تتمة (الأسطر 9–12)', ''),
        ('D', 12, 4, ['verse', 'build', 'hook', 'peak'], 'البيت الثاني (الأسطر 13–16)', ''),
        ('E', 16, 4, ['verse', 'build', 'hook', 'peak'], 'البيت الثاني، تتمة (الأسطر 17–20)', ''),
        ('F', 20, 4, ['peak', 'build', 'hook', 'release'], 'البيت الثالث والصعود (الأسطر 21–24)',
         'السطر 24 هو الذروة المقترحة في الخطة.'),
        ('G', 24, 2, ['closing', 'calm', 'release', 'hook'], 'الخاتمة (الأسطر 25–26)',
         'الكلمتان تعودان حرفيًا في الأسطر 27–28؛ إعادة البطاقة نفسها كاملة هناك خاتمة طبيعية.'),
    ]
    used_tracks = set()
    used_cards = set()
    out_scenes = []
    for sid, start, nl, roles, title, note in scenes:
        tgt_syl = syl[start:start + nl]
        cands = []
        for c in phrases:
            if (c.get('features') or {}).get('n_lines') != nl:
                continue
            if c.get('source_track_id') not in answers:
                continue
            segs = PC._phrase_segments(c)
            if len(segs) != nl:
                continue
            extras = []
            ok = True
            for s, t in zip(segs, tgt_syl):
                ns = sum(1 for x in s['source_tokens'] if x != '_')
                if s['n_notes'] < t or abs(ns - t) > 2:
                    ok = False; break
                e = s['n_notes'] - t
                if e > 8 or e < 0:
                    ok = False; break
                extras.append(e)
            if not ok:
                continue
            m = phrase_metrics(c, segs)
            if not m:
                continue
            cands.append((c, segs, m, extras))
        local_tracks = set()
        options = []
        role_choices = roles
        for role in role_choices:
            base_ok = lambda x: (x[2]['track'] not in local_tracks and
                                 x[2]['track'] not in used_tracks and
                                 x[0]['id'] not in used_cards)
            pool = [x for x in cands if x[2]['role'] == role and base_ok(x)]
            if not pool:
                pool = [x for x in cands if base_ok(x)]
            if not pool:
                pool = [x for x in cands if x[2]['role'] == role
                        and x[2]['track'] not in local_tracks]
            if not pool:
                pool = [x for x in cands if x[2]['track'] not in local_tracks]
            if not pool:
                continue
            pool.sort(key=lambda x: (-role_fit(x[2], x[3], role), x[0]['id']))
            chosen = pool[0]
            c, segs, m, extras = chosen
            local_tracks.add(m['track'])
            used_tracks.add(m['track'])
            used_cards.add(c['id'])
            ans = pick_answer(answers[m['track']])
            options.append({'card': c, 'segs': segs, 'm': m, 'extra': extras, 'role_q': role, 'answer': ans})
        out_scenes.append({'id': sid, 'start': start, 'n_lines': nl, 'title': title,
                           'note': note, 'target_syl': tgt_syl, 'lines': lines[start:start+nl],
                           'options': options})
    return lines, syl, out_scenes

def label_bits(m):
    dense = m['density']
    dlabel = 'فسيح فيه نَفَس' if dense <= 1.8 else ('متوسط الحركة' if dense <= 2.4 else 'مزدحم/سريع النَفَس')
    olabel = 'فيه التفات وزخرفة حول النغمة' if m['neigh'] >= 0.15 else 'خط قريب من المستقيم'
    mel = m['melisma']
    mlabel = 'مليسما كثيرة' if mel >= 0.25 else ('بعض الميليسما' if mel >= 0.12 else 'مقاطع واضحة قليلة الميليسما')
    e = m['energy']
    elabel = 'قوية' if e >= 0.66 else ('متوسطة' if e >= 0.34 else 'هادئة')
    return dlabel, olabel, mlabel, elabel

def write_sheet(lines, syl, scenes):
    md = []
    md.append('# ورقة الحياة — تجربة صغيرة\n')
    if V2:
        md.append('هذه ورقة عرض تجريبية لقصيدة واحدة. **لا تحسب ولا تطارد أرقامًا.** '
                  'اقرأ وصف البطاقة واختر ما يخدم المعنى والسمع. كل بطاقة تغطي أسطر اللوح كاملة بالترتيب، '
                  'ومعها جواب آلي من نفس الأغنية يأتي بعد آخر سطر في اللوح.\n')
    else:
        md.append('هذه ورقة عرض تجريبية لقصيدة واحدة. **لا تحسب ولا تطارد أرقامًا.** '
                  'اقرأ وصف البطاقة واختر ما يخدم المعنى والسمع. كل بطاقة تغطي أسطر اللوح كاملة بالترتيب، '
                  'ومعها جواب آلي من نفس الأغنية إن أردت حوارًا.\n')
    md.append('## كيف تقرأ الورقة\n')
    if V2:
        md.append('- لكل لوح أربع بطاقات كاملة من **أربع أغانٍ مختلفة** (أو أربع بطاقات للوح المكرر). '
                  'اختر واحدة تغطيه كله؛ لا تقسّم البطاقة ولا تقلب مقاطعها.\n'
                  '- الوصف يقول ما تسمعه: فسيح/مزدحم، فيه التفات أم لا، طاقة، شكل، ميلسما. '
                  'نوتات كل سطر وعدد مواضع الميليسما المطلوب مذكورة فقط للتنفيذ.\n'
                  '- **السجل الطبيعي** هو أول نغمة في البطاقة بعد تحويلها إلى مقام القصيدة. '
                  'ابدأ منها لكل سطر لتحفظ سجل البطاقة؛ وإن أردت صوتًا أعمق أو أعلى فغيّره بحرية.\n')
        md.append('- **الجواب الآلي جزء من اللوحة:** كل بطاقة من البطاقات الأربعة معاها جواب آلي من نفس أغنية البطاقة. '
                  'لو اخترت بطاقة، ضيف جوابها بعد آخر سطر في اللوحة في `instrument`؛ ده الوضع الافتراضي. '
                  'ينفع تمسحه أو تغيّره لو عندك سبب موسيقي.\n')
        md.append('- **الملفات المكررة:** الأسطر 1–2 تعود حرفيًا في 3–4، والأسطر 25–26 تعود في 27–28. '
                  'إعادة البطاقة كاملة في موضع العودة هي الطريق الأسهل للعودة/الخاتمة، ويمكنك بدلًا منها اختيار بطاقة أخرى من بطاقات اللوح نفسه.\n')
    else:
        md.append('- لكل لوح أربع بطاقات كاملة من **أربع أغانٍ مختلفة** (أو أربع بطاقات للوح المكرر). '
                  'اختر واحدة تغطيه كله؛ لا تقسّم البطاقة ولا تقلب مقاطعها.\n'
                  '- الوصف يقول ما تسمعه: فسيح/مزدحم، فيه التفات أم لا، طاقة، شكل، ميلسما. '
                  'نوتات كل سطر وعدد مواضع الميليسما المطلوب مذكورة فقط للتنفيذ.\n'
                  '- **السجل الطبيعي** هو أول نغمة في البطاقة بعد تحويلها إلى مقام القصيدة. '
                  'ابدأ منها لكل سطر لتحفظ سجل البطاقة؛ وإن أردت صوتًا أعمق أو أعلى فغيّره بحرية.\n'
                  '- **الجواب الآلي** اختياري من نفس أغنية البطاقة. إن أردت حوارًا، ضعه بعد آخر سطر في اللوح '
                  'في `instrument` (أو ضع أكثر من جواب إن خدم الحوار). وإن لم ترد آلة فاتركها؛ السكتات خيار صحيح.\n'
                  '- **الملفات المكررة:** الأسطر 1–2 تعود حرفيًا في 3–4، والأسطر 25–26 تعود في 27–28. '
                  'إعادة البطاقة كاملة في موضع العودة هي الطريق الأسهل للعودة/الخاتمة، ويمكنك بدلًا منها اختيار بطاقة أخرى من بطاقات اللوح نفسه.\n')
    md.append('## مفاتيح الستايل (ليست أوامر نوتات)\n')
    md.append('- «tarab / melismatic / emotive» → التفتفات وميليسما أكثر.\n'
              '- «call and response» → جواب الآلة المرفق بالبطاقة من نفس الأغنية.\n'
              '- «operatic / powerful / symphonic metal» → طاقة أعلى وتلوين أقوى، لا أن تصنع آلات جديدة.\n'
              '- «heroic / tragic / defiant» → قوس يصعد ثم ينزل أو يتموّج بقوة.\n'
              '- «microtonal ornaments» → غير ممثلة في 12-TET؛ نختار أقرب التفات وزخرفة متاحة.\n')
    md.append('## خريطة القصيدة المقترحة (للقراءة، لا إلزام)\n')
    md.append('| الأسطر | مكانها من الوسوم | اقتراح القراءة |\n|---|---|---|\n'
              '| 1–4 | Intro ثم Verse 1 | فاتحة ثم عودتها؛ تصلح كلازمة خفيفة |\n'
              '| 5–12 | Verse 1 | سرد يبني القصة |\n'
              '| 13–20 | Verse 2 | يزيد التوتر والاندفاع |\n'
              '| 21–24 | Verse 3 | صعود إلى الذروة عند السطر 24 |\n'
              '| 25–28 | Verse 3 ثم Outro | انفراج وخاتمة تعيد البيت الأخير |\n')
    md.append('## البطاقات\n')
    for sc in scenes:
        md.append(f"### {sc['title']} — {sc['id']}\n")
        if sc['note']:
            md.append(f"_{sc['note']}_\n")
        for idx, opt in enumerate(sc['options'], 1):
            c = opt['card']; m = opt['m']; segs = opt['segs']; extra = opt['extra']; ans = opt['answer']
            dlabel, olabel, mlabel, elabel = label_bits(m)
            shape = SHAPE_AR.get(m['shape'], m['shape'])
            role_q = ROLE_AR.get(opt['role_q'], opt['role_q'])
            entry = ' · يبدأ قبل الضربة' if m['entry'] == 'offbeat' else ''
            md.append(f"{idx}. **`{c['id']}`** — **{role_q}** · شكل {shape} · طاقة {elabel} · {dlabel} · {olabel} · {mlabel}{entry}  ")
            notes_txt = '/'.join(str(x) for x in m['n_notes'])
            extra_txt = '/'.join(str(x) for x in extra)
            starts_txt = '/'.join(str(x) for x in m['starts'])
            md.append(f"   نوتات الأسطر: {notes_txt} (مواضع `_` المطلوبة لكل سطر: {extra_txt}) · "
                      f"السجل الطبيعي لكل سطر: {starts_txt}  ")
            af = ans['features']
            ashape = SHAPE_AR.get(str(af.get('shape') or ''), af.get('shape') or '')
            ans_prefix = 'جواب آلي مرفق بالبطاقة، بعد آخر سطر في اللوح' if V2 else 'جواب آلي من نفس الأغنية'
            md.append(f"   {ans_prefix}: `{ans['id']}` — {af.get('n_bars')} مازورات، "
                      f"{af.get('n_notes')} نوتة، سكوت {round(100*float(af.get('rest_share') or 0))}%، شكل {ashape}، "
                      f"طاقة {round(100*float(af.get('energy') or 0))}%، سجل طبيعي {ans['_natural']}\n")
        md.append('\n')
    md.append('## الكتابة في `choices.json` (اليدوية)\n')
    md.append('لكل سطر من أسطر البطاقة التي اخترتها (مثل بطاقة من 4 أسطر تبدأ من السطر 5):\n')
    md.append('```json\n'
              '{"line": 5, "phrase": {"card": "CARD_ID", "segment": 0, "start_midi": 63}, '
              '"melisma": {"positions": [3, 4, 7]}, "entry_rest_16": 0}\n'
              '```\n')
    md.append('- `segment` يأخذ 0 ثم 1 ثم 2 ثم 3 بالترتيب لبطاقة الأربعة أسطر، و0 ثم 1 لبطاقة السطرين.\n'
              '- عدد `melisma.positions` لكل سطر يساوي العدد المذكور في سطر «مواضع `_` المطلوبة»؛ اختر أماكنها بحسب المعنى. '
              'وإذا أعدت بطاقة كاملة في موضع مكرر فأعد استخدامها بنفس البطاقة والمقاطع 0..n-1.\n'
              '- `start_midi` ابدأ من «السجل الطبيعي» المذكور للسطر؛ عدّله إن أردت طبقة أخرى.\n'
              '- `entry_rest_16` اختياري: ضع 2 أو 4 إذا أردت نَفَسًا قبل دخول السطر، أو اتركه 0. '
              'هذه الأداة تعرض الخيار، والقرار لك.\n'
              '- في رأس `choices.json` يمكنك إضافة `plan.mood` و`provenance` كما في المهارة الأصلية.\n')
    md.append('### الآلة في `choices.json`\n')
    if V2:
        md.append('أضف في رأس `choices.json` جواب كل بطاقة اخترتها في `instrument` بعد آخر سطر في لوحتها:\n'
                  '```json\n"instrument": [\n'
                  '  {"role": "answer", "after_line": 4, "card": "ip:...", "start_midi": 63},\n'
                  '  {"role": "answer", "after_line": 8, "card": "ip:...", "start_midi": 63}\n'
                  ']\n```\n'
                  'كرّر ذلك لكل لوحة اخترتها (المواضع الافتراضية: 4، 8، 12، 16، 20، 24، 28) واستخدم '
                  '`start_midi` المذكور مع جواب البطاقة (أو عدّله لطبقة أنسب). '
                  'لو مش عايز جواب لوحة معينة احذفه؛ السكتات خيار صحيح. '
                  'تجنّب وضع كتلتين في نفس الموضع.\n')
    else:
        md.append('إن اخترت جوابًا آليًا، أضف في رأس `choices.json`:\n'
                  '```json\n"instrument": [{"role": "answer", "after_line": 4, "card": "ip:...", "start_midi": 63}]\n```\n'
                  'ويمكن أن تضيف أكثر من جواب بعد لوحات مختلفة، أو تضع `before_line` بدل `after_line` إن أردت. '
                  'تجنّب وضع كتلتين في نفس الموضع. إن لم تختر آلة فلا تضف `instrument` أصلًا.\n')
    return '\n'.join(md)

def write_meta(lines, syl, scenes):
    meta = {'lines': [], 'scenes': [], 'options': {}}
    for sc in scenes:
        meta['scenes'].append({'id': sc['id'], 'start': sc['start']+1, 'n_lines': sc['n_lines'],
                               'title': sc['title'], 'target_syl': sc['target_syl'],
                               'option_ids': [o['card']['id'] for o in sc['options']],
                               'option_roles': [o['role_q'] for o in sc['options']],
                               'answers': [o['answer']['id'] for o in sc['options']]})
        for o in sc['options']:
            c=o['card']; m=o['m']
            meta['options'][c['id']] = {
                'scene': sc['id'], 'n_lines': sc['n_lines'], 'role_q': o['role_q'],
                'role_actual': m['role'], 'density': round(m['density'], 3),
                'neigh': round(m['neigh'], 3), 'energy': round(m['energy'], 3),
                'melisma': round(m['melisma'], 3), 'starts': m['starts'],
                'extra': o['extra'], 'n_notes': m['n_notes'],
                'shape': m['shape'], 'answer': o['answer']['id'],
                'answer_start': o['answer']['_natural'],
                'answer_bars': o['answer']['features'].get('n_bars'),
                'answer_notes': o['answer']['features'].get('n_notes'),
                'source_track': m['track'],
            }
    meta['lines'] = [{'line': i+1, 'syllables': syl[i], 'text': lines[i]} for i in range(len(lines))]
    return meta

if __name__ == '__main__':
    V2 = '--v2' in sys.argv
    lines, syl, scenes = build()
    sheet = write_sheet(lines, syl, scenes)
    sheet_name = 'worksheet_lively_v2.md' if V2 else 'worksheet_lively.md'
    (OUT / sheet_name).write_text(sheet, encoding='utf-8')
    if not V2:
        meta = write_meta(lines, syl, scenes)
        (OUT / 'menu_meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print('wrote', OUT / sheet_name, len(sheet), 'chars')
    for sc in scenes:
        ids = [o['card']['id'] for o in sc['options']]
        print(sc['id'], sc['start']+1, sc['n_lines'], [o['role_q'] for o in sc['options']], ids)
