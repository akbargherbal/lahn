#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lyrics_align.py — محاذاة الكلمات مع اللحن (Lyrics ↔ Vocal melody alignment)

الفكرة:
  • الكلمات: من ملف lyrics الناتج مع الأغنية (فيه وسوم [Intro] / [Verse 1] ... وأسطر الشعر المشكولة).
  • اللحن: نوتات الغناء (493 نوتة) من قاعدة البيانات (vocal notes: onset, offset, pitch).
  • نقسّم نوتات الغناء إلى «مقاطع غنائية» عبر السكتات الطويلة (> 5 ثواني).
  • نوزّع مقاطع الكلمات على المقاطع الغنائية بالترتيب (DP يوازن نسبة النوتات/المقاطع).
  • داخل كل مقطع: DP يحدّد حدود الأسطر (يفضّل السكتات الكبيرة بينها).
  • داخل كل سطر: DP يوزّع المقاطع الصوتية (syllables) على النوتات (نوتة أو أكثر لكل مقطع صوتي = melisma)،
    ويحترم السكتات عند حدود الكلمات.
  • النتيجة: وقت بداية/نهاية لكل سطر، كلمة، ومقطع صوتي — مع anchors على أرقام النوتات.

الاستخدام:
    python3 db/lyrics_align.py                 # يقرأ lyrics من مجلد التراك، يحدّث القاعدة ويصدّر الملفات
    python3 db/lyrics_align.py --no-db         # بدون قاعدة (يحتاج --notes-json)
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

VOWELS = set('\u064e\u064f\u0650\u064b\u064c\u064d')            # fatha damma kasra tanween
MARKS = VOWELS | {'\u0651', '\u0652', '\u0670'}                  # + shadda sukun dagger-alif
MADDA = '\u0622'                                                 # آ (مقطع طويل قائم بذاته)
SECTION_WORDS = ('intro', 'verse', 'chorus', 'pre-chorus', 'prechorus', 'bridge', 'outro',
                 'hook', 'break', 'solo', 'refrain', 'tag')

# إعدادات خوارزمية التقسيم (مضبوطة على تراك kurd_antara_mullaq وتشتغل كافتراضي للغير)
W_R_LINE = 0.45     # وزن انحراف عدد نوتات السطر عن المتوقع (نوتات/مقطع صوتي)
W_GAP_LINE = 7.0    # مكافأة وضع حدّ السطر عند سكتة (تتناسب مع طول السكتة، بحد أقصى 1.6s)
PEN_LEGATO = 2.0    # غرامة وضع حدّ سطر في منتصف نغمة موصولة (gap < 0.05s)
W_SYL = 1.0         # وزن انحراف عدد نوتات المقطع الصوتي عن المتوسط داخل السطر
W_SYL_FINAL = 0.3   # وزن أخف للمقطع الأخير في السطر (يستوعب الإطالة/الميلزما الختامية)
GAP_BIG, GAP_MID = 0.5, 0.2
BONUS_BIG, BONUS_MID = 3.0, 1.0   # مكافأة بداية كلمة عند سكتة
PEN_BIG, PEN_MID = 6.0, 2.0       # غرامة كسر كلمة عند سكتة
BLOCK_GAP_S = 5.0                 # فجوة > 5 ثواني = انفصال مقطع غنائي


# ------------------------------------------------------------------ الكلمات
def syllabify(word: str) -> list[str]:
    """تقطيع الكلمة المشكولة إلى مقاطع صوتية (وحدة = حرف + حركاته التابعة).
    الحروف الساكنة/حروف المدّ تلتصق بالمقطع، وحروف الوصل في بداية الكلمة (الـ / اشـ...)
    تنضم لأول مقطع متحرّك داخل الكلمة نفسها — فيساوي عدد المقاطع عدد الحركات (+ آ).
    مثال: وَمُحَلِّمٌ → ['وَ','مُ','حَ','لِّ','مٌ']  (5 مقاطع)، الْأَدْهَمِ → ['الْأَدْ','هَ','مِ'] (3)."""
    units, i = [], 0
    while i < len(word):
        j = i + 1
        while j < len(word) and word[j] in MARKS:
            j += 1
        units.append(word[i:j])
        i = j
    syls, cur, cur_has_vowel = [], '', False
    for u in units:
        has_vowel = any(c in VOWELS for c in u) or u.startswith(MADDA)
        if has_vowel:
            if cur_has_vowel:        # مقطع جديد
                syls.append(cur)
                cur = u
            else:                    # حروف ساكنة في بداية الكلمة تنضم لأول مقطع متحرّك
                cur += u
                cur_has_vowel = True
        else:
            cur += u                 # حرف مدّ/سكون يلتصق بالمقطع الحالي
    if cur:
        syls.append(cur)
    return syls


def count_syllables(word: str) -> int:
    """عدد المقاطع = عدد الحركات (فتحة/ضمة/كسرة/تنوين) + عدد حروف المدّ (آ)."""
    return sum(1 for ch in word if ch in VOWELS) + word.count(MADDA)


def parse_lyrics(path: str | Path) -> dict:
    """يقرأ ملف الأغنية (وصف Suno + [Lyrics] + وسوم المقاطع + الأسطر)."""
    text = Path(path).read_text(encoding='utf-8')
    header, sections, cur = [], [], None
    for raw in text.split('\n'):
        s = raw.strip()
        if not s:
            continue
        m = re.fullmatch(r'\[(.+?)\]', s)
        if m:
            tag = m.group(1).strip()
            if tag.lower() == 'lyrics':
                continue
            head = tag.split('|')[0].strip()
            if any(head.lower().startswith(w) for w in SECTION_WORDS):
                cur = {'tag': tag, 'label': head, 'note': '|'.join(tag.split('|')[1:]).strip(),
                       'inline_notes': [], 'lines': []}
                sections.append(cur)
            elif cur is not None:            # وسم إنتاجي داخل المقطع (مثل [distorted guitar swell])
                cur['inline_notes'].append(tag)
            continue
        if cur is None:                       # سطر الوصف (prompt) قبل [Lyrics]
            header.append(s)
            continue
        line = s.rstrip('.…').strip()
        if not line:
            continue
        words = [{'text': w, 'n_syllables': count_syllables(w)} for w in line.split()]
        cur['lines'].append({'text': line, 'words': words,
                             'n_syllables': sum(w['n_syllables'] for w in words)})
    return {'header': header, 'sections': sections}


# ------------------------------------------------------------------ هيكل اللحن
def find_blocks(notes, gap_s: float = BLOCK_GAP_S):
    """يقسم نوتات الغناء إلى كتل (مقاطع غنائية) بفجوات > gap_s. يرجع [(start, end_exclusive)]."""
    blocks, start = [], 0
    for i in range(1, len(notes)):
        if notes[i][0] - notes[i - 1][1] > gap_s:
            blocks.append((start, i))
            start = i
    if notes:
        blocks.append((start, len(notes)))
    return blocks


def group_sections_to_blocks(section_syllables: list[int], block_sizes: list[int]):
    """توزيع مقاطع الكلمات (بالترتيب) على الكتل الغنائية: كل كتلة تأخذ مجموعة أقسام متتالية.
    يحافظ على الترتيب ويقلّل تباين نسبة (نوتات/مقاطع صوتية) بين الكتل."""
    nS, nB = len(section_syllables), len(block_sizes)
    if nS == 0 or nB == 0:
        return []
    if nB > nS:
        raise ValueError('عدد الكتل الغنائية أكبر من عدد أقسام الكلمات — ما تنقسم تلقائيًا')
    best = [None]

    def rec(i, b, acc):
        if b == nB - 1:
            if i < nS:
                comp = acc + [(i, nS - 1)]
                ratios = [block_sizes[k] / sum(section_syllables[a:z + 1]) for k, (a, z) in enumerate(comp)]
                mean = sum(ratios) / len(ratios)
                cost = sum((r - mean) ** 2 for r in ratios)
                if best[0] is None or cost < best[0][0]:
                    best[0] = (cost, comp, ratios)
            return
        for j in range(i, nS - (nB - 1 - b)):
            rec(j + 1, b + 1, acc + [(i, j)])

    rec(0, 0, [])
    return best[0][1], best[0][2], best[0][0]


# ------------------------------------------------------------------ DP: حدود الأسطر داخل كتلة
def split_lines_into_notes(ons, offs, line_syllables, r=None,
                           w_r=W_R_LINE, w_gap=W_GAP_LINE):
    """يرجع [(start,end_exclusive)] لكل سطر داخل الكتلة."""
    N, L = len(ons), len(line_syllables)
    if r is None:
        r = N / sum(line_syllables)
    INF = 1e18
    dp = [[INF] * (N + 1) for _ in range(L + 1)]
    back = [[0] * (N + 1) for _ in range(L + 1)]
    dp[0][0] = 0.0
    for l in range(1, L + 1):
        exp = r * line_syllables[l - 1]
        for i in range(l, N - (L - l) + 1):
            best, bj = INF, 0
            for j in range(l - 1, i):
                if dp[l - 1][j] >= INF:
                    continue
                c = w_r * (i - j - exp) ** 2
                if j > 0:                        # حدّ السطر عند النوتة j
                    g = ons[j] - offs[j - 1]
                    c -= w_gap * min(g, 1.6)     # مكافأة السكتة
                    if g < 0.05:
                        c += PEN_LEGATO           # قطع لنغمة موصولة
                v = dp[l - 1][j] + c
                if v < best:
                    best, bj = v, j
            dp[l][i], back[l][i] = best, bj
    spans, i = [], N
    for l in range(L, 0, -1):
        j = back[l][i]
        spans.append((j, i))
        i = j
    return spans[::-1]


# ------------------------------------------------------------------ DP: توزيع المقاطع الصوتية على النوتات
def align_syllables_to_notes(ons, offs, words, r=None):
    """words: [{'text','syllables':[str,...]}]  →  [(note_start, note_end_exclusive)] لكل مقطع صوتي."""
    flat = []   # (word_idx, syl_in_word, text, is_word_start)
    for wi, w in enumerate(words):
        for si, s in enumerate(w['syllables']):
            flat.append((wi, si, s, si == 0))
    S, N = len(flat), len(ons)
    if r is None:
        r = N / S
    INF = 1e18
    dp = [[INF] * (N + 1) for _ in range(S + 1)]
    back = [[0] * (N + 1) for _ in range(S + 1)]
    dp[0][0] = 0.0
    for a in range(1, S + 1):
        _, _, _, is_word_start = flat[a - 1]
        for i in range(a, N - (S - a) + 1):
            best, bj = INF, 0
            for j in range(a - 1, i):
                if dp[a - 1][j] >= INF:
                    continue
                k = i - j
                c = (W_SYL if a < S else W_SYL_FINAL) * (k - r) ** 2
                if j > 0:                        # بداية المقطع الصوتي عند النوتة j
                    g = ons[j] - offs[j - 1]
                    if g > GAP_BIG:
                        c += -BONUS_BIG if is_word_start else PEN_BIG
                    elif g > GAP_MID:
                        c += -BONUS_MID if is_word_start else PEN_MID
                v = dp[a - 1][j] + c
                if v < best:
                    best, bj = v, j
            dp[a][i], back[a][i] = best, bj
    if dp[S][N] >= INF:
        raise ValueError('تعذّرت المحاذاة: عدد النوتات أقل من عدد المقاطع الصوتية')
    spans, i = [], N
    for a in range(S, 0, -1):
        j = back[a][i]
        spans.append((j, i))
        i = j
    return spans[::-1]


# ------------------------------------------------------------------ تنقيح حدود الأسطر المكرّرة
def build_line_words(line: dict):
    """يقسم كلمات السطر إلى مقاطع صوتية (كل كلمة لحالها — ما نخلط حدود الكلمات)."""
    return [{'text': w['text'], 'syllables': [{'text': p} for p in syllabify(w['text'])]}
            for w in line['words']]


def _normalize_line(text: str) -> str:
    return re.sub(r'[\u064b-\u0652\u0670\u0640]', '', text).strip()


def _melody_seq_score(notes, A: list[int], B: list[int]) -> float:
    """تشابه تسلسل نغمتين (قائمة مؤشرات نوتات) عبر محاذاة تسلسلية: تطابق طبقة +2،
    اختلاف -1، فجوة -1، ومكافأة صغيرة لتطابق الإيقاع (مدة النوتة)."""
    n, m = len(A), len(B)
    if not n or not m:
        return -1e9
    pa = [notes[i][2] for i in A]
    pb = [notes[j][2] for j in B]
    da = [round(notes[i][1] - notes[i][0], 2) for i in A]
    db = [round(notes[j][1] - notes[j][0], 2) for j in B]
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = -float(i)
    for j in range(1, m + 1):
        dp[0][j] = -float(j)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = (2.0 if pa[i - 1] == pb[j - 1] else -1.0) + (0.3 if da[i - 1] == db[j - 1] else 0.0)
            dp[i][j] = max(dp[i - 1][j - 1] + s, dp[i - 1][j] - 1.0, dp[i][j - 1] - 1.0)
    return dp[n][m]


def refine_repeated_lines(pending: list[dict], notes, min_gain: float = 2.5) -> list[dict]:
    """إذا تكرّر سطر كلمات حرفيًا داخل نفس الكتلة الغنائية (مثل إعادة المطلع في الـ Outro)
    نستخدم التشابه اللحني مع ظهوره الأول لضبط حدّ بدايته (ونهاية السطر الذي قبله) إذا كانت
    إزاحة الحدّ تعطي تطابقًا لحنيًا أفضل بوضوح. يعدّل pending في مكانه ويرجع قائمة التعديلات."""
    changes = []
    for r in range(1, len(pending)):
        cur = pending[r]
        prev = pending[r - 1]
        if cur['block_idx'] != prev['block_idx']:
            continue
        norm = _normalize_line(cur['line']['text'])
        p = next((q for q in range(r - 1, -1, -1)
                  if pending[q]['block_idx'] == cur['block_idx']
                  and _normalize_line(pending[q]['line']['text']) == norm), None)
        if p is None:
            continue
        ref = pending[p]
        lo = prev['first_note'] + prev['n_syllables']          # أقل عدد نوتات ممكن للسطر السابق
        hi = cur['last_note'] - cur['n_syllables'] + 1         # أقل عدد نوتات ممكن للسطر الحالي
        if hi < lo:
            continue
        ref_idx = list(range(ref['first_note'], ref['last_note'] + 1))

        def score(st):
            return _melody_seq_score(notes, ref_idx, list(range(st, cur['last_note'] + 1)))

        old_start = cur['first_note']
        best_start, best_score = old_start, score(old_start)
        for st in range(max(lo, old_start - 8), min(hi, old_start + 8) + 1):
            sc = score(st)
            if sc > best_score:
                best_start, best_score = st, sc
        if best_start != old_start and best_score - score(old_start) >= min_gain:
            prev['last_note'] = best_start - 1
            cur['first_note'] = best_start
            changes.append({'line_idx': r, 'ref_idx': p, 'old_start_note': old_start,
                            'new_start_note': best_start, 'gain': round(best_score - score(old_start), 2)})
    return changes


def _flat_syllables(line: dict):
    flat = []
    for wi, w in enumerate(line['words']):
        for si, s in enumerate(w['syllables']):
            flat.append((wi, si, s))
    return flat


def _set_line_spans(line: dict, notes, rel_spans: list[tuple[int, int]]):
    """يعيد بناء أوقات/نوتات الكلمات والمقاطع من قائمة (بداية، نهاية) نسبية لنوتات السطر."""
    a = line['first_note']
    z = line['last_note'] + 1
    lons = [notes[k][0] for k in range(a, z)]
    loffs = [notes[k][1] for k in range(a, z)]
    flat = _flat_syllables(line)
    assert len(flat) == len(rel_spans)
    for (wi, si, s), (rs, re) in zip(flat, rel_spans):
        s['first_note'] = a + rs
        s['last_note'] = a + re
        s['n_notes'] = re - rs + 1
        s['start_s'] = round(lons[rs], 3)
        s['end_s'] = round(loffs[re], 3)
        s['pitches'] = [notes[a + q][2] for q in range(rs, re + 1)]
    for w in line['words']:
        syls = w['syllables']
        w['first_note'] = syls[0]['first_note']
        w['last_note'] = syls[-1]['last_note']
        w['start_s'] = syls[0]['start_s']
        w['end_s'] = syls[-1]['end_s']


def apply_repeated_rhythm_mapping(lines: list[dict], notes, min_prefix_ratio: float = 0.7) -> list[dict]:
    """إذا تكرّر سطر كلمات بنفس عدد المقاطع وبنفس اللحن تقريبًا (بادئة نغمية متطابقة ≥ 70%
    من أقصر السطرين) ننقل توقيت مقاطع السطر الأول إلى السطر المكرر (لأن الغناء غالبًا يعيد
    نفس الإيقاع)، ثم نوزّع المقاطع المتبقية على النوتات المتبقية بـ DP. يرجع قائمة بالتعديلات."""
    maps = []
    for r in range(1, len(lines)):
        cur = lines[r]
        cands = [p for p in range(r - 1, -1, -1)
                 if lines[p]['block_idx'] == cur['block_idx']
                 and lines[p]['n_syllables'] == cur['n_syllables']
                 and _normalize_line(lines[p]['text']) == _normalize_line(cur['text'])]
        if not cands:
            continue
        ref_idx = cands[0]
        ref = lines[ref_idx]
        a0, a1 = ref['first_note'], ref['last_note']
        b0, b1 = cur['first_note'], cur['last_note']
        len_a, len_b = a1 - a0 + 1, b1 - b0 + 1
        min_len = min(len_a, len_b)
        k = 0
        while k < min_len and notes[a0 + k][2] == notes[b0 + k][2]:
            k += 1
        if k < 8 or k < min_prefix_ratio * min_len:
            continue
        ref_spans = [(s['first_note'] - a0, s['last_note'] - a0) for _, _, s in _flat_syllables(ref)]
        flat_cur = _flat_syllables(cur)
        # المقاطع التي تقع كاملًا داخل البادئة النغمية المتطابقة
        rel_spans = [None] * len(flat_cur)
        m = -1
        for si, (rs, re) in enumerate(ref_spans):
            if re < k and re < len_b:
                rel_spans[si] = (rs, re)
                m = si
            else:
                break
        tail_start = (rel_spans[m][1] + 1) if m >= 0 else 0
        tail_syls = flat_cur[m + 1:]
        if tail_syls:
            # بناء كلمات الذيل (لتطبيق مكافآت حدود الكلمات في DP)
            tail_words = []
            for wi, si, s in tail_syls:
                if not tail_words or tail_words[-1]['_wi'] != wi:
                    tail_words.append({'_wi': wi, 'text': cur['words'][wi]['text'], 'syllables': []})
                tail_words[-1]['syllables'].append({'text': s['text']})
            tail_notes = list(range(tail_start, len_b))
            if len(tail_notes) < len(tail_syls):
                continue
            t_ons = [notes[b0 + q][0] for q in tail_notes]
            t_offs = [notes[b0 + q][1] for q in tail_notes]
            t_spans = align_syllables_to_notes(t_ons, t_offs, tail_words)
            for idx, (ns, ne) in enumerate(t_spans):
                rel_spans[m + 1 + idx] = (tail_start + ns, tail_start + ne - 1)
        if any(x is None for x in rel_spans):
            continue
        old_first = cur['first_note']
        _set_line_spans(cur, notes, rel_spans)
        maps.append({'line_idx': r, 'ref_idx': ref_idx, 'prefix_pitch_match': k,
                     'ref_len': len_a, 'cur_len': len_b,
                     'old_word_starts': [w['start_s'] for w in cur['words']],
                     'new_word_starts': [w['start_s'] for w in cur['words']]})
    return maps


# ------------------------------------------------------------------ المحاذاة الكاملة
def align_track(notes, lyrics: dict, block_map=None, require_equal: bool = True,
                refine_repeats: bool = True) -> dict:
    """notes: [(onset_s, offset_s, pitch)] لنوتات الغناء مرتبة زمنيًا.
    lyrics: ناتج parse_lyrics.  block_map: [(section_start, section_end)] اختياري."""
    blocks = find_blocks(notes)
    secs = lyrics['sections']
    if block_map is None:
        comp, ratios, cost = group_sections_to_blocks([sum(l['n_syllables'] for l in s['lines']) for s in secs],
                                                       [z - a for a, z in blocks])
    else:
        comp = block_map
        ratios = [ (blocks[k][1]-blocks[k][0]) / sum(secs[i]['lines'][q]['n_syllables'] for i in range(a,z+1) for q in range(len(secs[i]['lines']))) for k,(a,z) in enumerate(comp)]
        cost = None

    # 1) حدود الأسطر الأولية داخل كل كتلة (إحداثيات نوتات عامة)
    pending = []
    for b, ((i0, j0), (a, z)) in enumerate(zip(comp, blocks)):
        ons = [notes[k][0] for k in range(a, z)]
        offs = [notes[k][1] for k in range(a, z)]
        meta = [(secs[k]['label'], li, l) for k in range(i0, j0 + 1) for li, l in enumerate(secs[k]['lines'])]
        rel_spans = split_lines_into_notes(ons, offs, [l['n_syllables'] for _, _, l in meta])
        for (la, lz), (label, li, l) in zip(rel_spans, meta):
            pending.append({'block_idx': b, 'label': label, 'line_in_sec': li + 1, 'line': l,
                            'first_note': a + la, 'last_note': a + lz - 1,
                            'n_syllables': l['n_syllables']})

    # 2) تنقيح حدود الأسطر المكرّرة بالاستعانة باللحن
    refinements = refine_repeated_lines(pending, notes) if refine_repeats else []

    # 3) توزيع المقاطع الصوتية على النوتات لكل سطر
    out_lines = []
    for x in pending:
        a, z = x['first_note'], x['last_note'] + 1
        l = x['line']
        lons = [notes[k][0] for k in range(a, z)]
        loffs = [notes[k][1] for k in range(a, z)]
        words = build_line_words(l)
        got = sum(len(w['syllables']) for w in words)
        if require_equal and got != l['n_syllables']:
            raise ValueError(f"syllable count mismatch: {got} != {l['n_syllables']} in {l['text']}")
        s_spans = align_syllables_to_notes(lons, loffs, words)
        w_out, acc = [], 0
        for w in words:
            s0, s1 = acc, acc + len(w['syllables'])
            acc = s1
            syl_out = []
            for k in range(s0, s1):
                ns, ne = s_spans[k]
                syl_out.append({'text': w['syllables'][k - s0]['text'],
                                'start_s': round(lons[ns], 3), 'end_s': round(loffs[ne - 1], 3),
                                'first_note': a + ns, 'last_note': a + ne - 1, 'n_notes': ne - ns,
                                'pitches': [notes[a + q][2] for q in range(ns, ne)]})
            w_out.append({'text': w['text'], 'n_syllables': len(w['syllables']),
                          'start_s': round(lons[s_spans[s0][0]], 3),
                          'end_s': round(loffs[s_spans[s1 - 1][1] - 1], 3),
                          'first_note': a + s_spans[s0][0],
                          'last_note': a + s_spans[s1 - 1][1] - 1,
                          'syllables': syl_out})
        out_lines.append({
            'idx': len(out_lines), 'block_idx': x['block_idx'], 'section_label': x['label'],
            'line_in_section': x['line_in_sec'],
            'text': l['text'], 'n_words': len(words), 'n_syllables': l['n_syllables'],
            'n_notes': z - a, 'start_s': round(lons[0], 3), 'end_s': round(loffs[-1], 3),
            'first_note': a, 'last_note': z - 1,
            'words': w_out})
    rhythm_maps = apply_repeated_rhythm_mapping(out_lines, notes) if refine_repeats else []
    return {'track_id': None, 'blocks': [{'block_idx': b, 'start_note': a, 'end_note': z - 1, 'n_notes': z - a,
                                          'start_s': round(notes[a][0], 3), 'end_s': round(notes[z - 1][1], 3),
                                          'sections': [secs[k]['label'] for k in range(i0, j0 + 1)],
                                          'notes_per_syllable': round(ratios[b], 3)}
                                         for b, ((a, z), (i0, j0)) in enumerate(zip(blocks, comp))],
            'repeated_line_refinements': refinements,
            'repeated_rhythm_mappings': rhythm_maps,
            'lines': out_lines}


# ------------------------------------------------------------------ التصدير
def _ts_srt(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def _ts_lrc(t):
    return f"[{int(t // 60):02d}:{t % 60:05.2f}]"


def export_outputs(result: dict, outdir: Path, track_id: str | None = None):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    tid = track_id or result.get('track_id') or 'track'

    # 1) JSON كامل
    (outdir / f'{tid}.lyrics_alignment.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')

    # 2) TSV: كلمة في كل سطر + مقاطعها الصوتية
    rows = ['line_idx\tsection\tline_in_section\tword_idx\tword\tstart_s\tend_s\tn_syllables\tn_notes\tfirst_note\tlast_note\tsyllables_ar\tsyllable_times']
    for l in result['lines']:
        for wi, w in enumerate(l['words']):
            syl_txt = ' | '.join(s['text'] for s in w['syllables'])
            syl_t = ' | '.join(f"{s['start_s']:.2f}-{s['end_s']:.2f}" for s in w['syllables'])
            rows.append('\t'.join(map(str, [l['idx'], l['section_label'], l['line_in_section'], wi, w['text'],
                                            w['start_s'], w['end_s'], w['n_syllables'], w['last_note'] - w['first_note'] + 1,
                                            w['first_note'], w['last_note'], syl_txt, syl_t])))
    (outdir / f'{tid}.lyrics_words.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8')

    # 3) SRT: سطر كلمات في كل توقيت (للمشغّلات)
    srt = []
    for n, l in enumerate(result['lines'], 1):
        srt += [str(n), f"{_ts_srt(l['start_s'])} --> {_ts_srt(l['end_s'])}", l['text'], '']
    (outdir / f'{tid}.lyrics_lines.srt').write_text('\n'.join(srt), encoding='utf-8')

    # 4) LRC: سطر لكل بيت (صدر+عجز) مع وسم المقطع
    lrc = [f"[ti:{tid}]"]
    for l in result['lines']:
        if l['line_in_section'] == 1:
            lrc.append(f"[{l['section_label']}]")
        lrc.append(f"{_ts_lrc(l['start_s'])}{l['text']}")
    (outdir / f'{tid}.lyrics_lines.lrc').write_text('\n'.join(lrc) + '\n', encoding='utf-8')


def insert_into_db(con: sqlite3.Connection, track_id: str, result: dict, lyrics: dict):
    cur = con.cursor()
    for t in ('lyric_syllables', 'lyric_words', 'lyric_lines', 'lyrics_sections'):
        cur.execute(f'DELETE FROM {t} WHERE track_id = ?', (track_id,))
    # أقسام الكلمات
    for si, s in enumerate(lyrics['sections']):
        nsyl = sum(l['n_syllables'] for l in s['lines'])
        cur.execute("INSERT INTO lyrics_sections (track_id, idx, label, tag, note, n_lines, n_syllables, inline_notes) "
                    "VALUES (?,?,?,?,?,?,?,?)",
                    (track_id, si, s['label'], s['tag'], s.get('note', ''), len(s['lines']), nsyl,
                     ' | '.join(s.get('inline_notes', []))))
    for l in result['lines']:
        cur.execute("""INSERT INTO lyric_lines (track_id, idx, section_label, line_in_section, text, n_words, n_syllables,
                        start_s, end_s, n_notes, first_note_idx, last_note_idx, block_idx)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (track_id, l['idx'], l['section_label'], l['line_in_section'], l['text'], l['n_words'],
                     l['n_syllables'], l['start_s'], l['end_s'], l['n_notes'], l['first_note'], l['last_note'],
                     l['block_idx']))
        for wi, w in enumerate(l['words']):
            cur.execute("""INSERT INTO lyric_words (track_id, line_idx, word_idx, text, n_syllables, start_s, end_s,
                            first_note_idx, last_note_idx) VALUES (?,?,?,?,?,?,?,?,?)""",
                        (track_id, l['idx'], wi, w['text'], w['n_syllables'], w['start_s'], w['end_s'],
                         w['first_note'], w['last_note']))
            for k, s in enumerate(w['syllables']):
                cur.execute("""INSERT INTO lyric_syllables (track_id, line_idx, word_idx, syl_idx, text, start_s, end_s,
                                n_notes, first_note_idx, last_note_idx, pitches) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                            (track_id, l['idx'], wi, k, s['text'], s['start_s'], s['end_s'], s['n_notes'],
                             s['first_note'], s['last_note'], json.dumps(s['pitches'])))
    con.commit()


def find_lyrics_file(track_dir: Path):
    cands = sorted(track_dir.glob('*.txt')) + sorted((track_dir / 'lyrics').glob('*.txt'))
    cands = [p for p in cands if p.name.lower() not in ('tokens.txt',)]
    for p in cands:
        try:
            head = p.read_text(encoding='utf-8', errors='ignore')[:4000]
        except Exception:
            continue
        if '[Lyrics]' in head or re.search(r'^\[(intro|verse|chorus|bridge|outro)', head, re.I | re.M):
            return p
    return None


def align_from_db(db_path: str, track_id: str, lyrics_path: str | None = None, outdir: str | None = None,
                  write_db: bool = True):
    con = sqlite3.connect(db_path)
    notes = con.execute("SELECT onset_s, offset_s, pitch FROM notes WHERE track_id=? AND voice='vocal' "
                        "ORDER BY onset_s, idx", (track_id,)).fetchall()
    if not notes:
        raise SystemExit('ما فيه نوتات غناء لهذا التراك في القاعدة')
    if lyrics_path is None:
        row = con.execute("SELECT rel_path FROM files WHERE track_id=? AND role='lyrics' LIMIT 1", (track_id,)).fetchone()
        if row:
            lyrics_path = str(Path(db_path).resolve().parent.parent / row[0])
    if lyrics_path is None or not Path(lyrics_path).exists():
        raise SystemExit('ما لقيت ملف الكلمات (حدّده بـ --lyrics)')
    lyrics = parse_lyrics(lyrics_path)
    result = align_track(notes, lyrics)
    result['track_id'] = track_id
    result['lyrics_file'] = str(lyrics_path)
    result['n_vocal_notes'] = len(notes)
    if write_db:
        insert_into_db(con, track_id, result, lyrics)
    if outdir:
        export_outputs(result, Path(outdir), track_id)
    con.close()
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--db', default=str(HERE / 'music.db'))
    ap.add_argument('--track', default=None)
    ap.add_argument('--lyrics', default=None)
    ap.add_argument('--outdir', default=str(HERE / 'out'))
    ap.add_argument('--no-db', action='store_true', help='لا تكتب في القاعدة (تصدير فقط)')
    args = ap.parse_args()
    con = sqlite3.connect(args.db)
    track_id = args.track or con.execute('SELECT track_id FROM tracks LIMIT 1').fetchone()[0]
    con.close()
    res = align_from_db(args.db, track_id, args.lyrics, args.outdir, write_db=not args.no_db)
    print(f"aligned: {len(res['lines'])} lines, {sum(len(l['words']) for l in res['lines'])} words, "
          f"{sum(l['n_syllables'] for l in res['lines'])} syllables, {res['n_vocal_notes']} vocal notes")
    for l in res['lines']:
        print(f"{l['idx']:2d} {l['start_s']:7.2f}-{l['end_s']:7.2f}  {l['section_label']:8s} L{l['line_in_section']}  "
              f"{l['n_notes']:2d} notes/{l['n_syllables']:2d} syl  {l['text']}")


if __name__ == '__main__':
    main()
