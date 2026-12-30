#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""retrieve.py — «المكتبي»: يسترجع 3–5 بطاقات من بنك «لحن» لكل حاجة كتابة.

الفكرة (docs/منهج-التكييف-والبنك.md):
- الوكيل لا يرى البنك كله؛ يسأل بحاجته (قوس/سطر/مقتطف/موتيف/قفلة/نَفَس/إصلاح)
  فيرجع 3–5 بطاقات فقط، لكل واحدة: ليش طابقت + وش تعدّل + مقابض التكييف.
- الفهرس بالمزايا (إيقاع، كنتور، مقاطع، دور، طاقة، مدخل، قفلة) لا بوسم المقام.
- مطابقة أقرب لا تامة، مع تنويع إلزامي داخل الاستجابة، وعقوبة للبطاقات/القوالب
  المستعملة في السكور الحالي.
- الطبقات: الأقواس A فقط؛ C للموتيفات/القفلات/المليسما/الخلايا (والخلايا الإيقاعية)،
  ومقتطفات C فقط إن كانت كلماتها موثوقة (features.lyrics_trusted/synced_lyrics).
  B يوسّع المقتطفات/القوالب/الكنتور/الموتيفات. لا تُستخدم B/C في الأقواس ولا العتبات.

الاستعمال:
  python3 scripts/retrieve.py --need '{"type":"line","role":"peak","energy":0.8,"n_syllables":14}'
  python3 scripts/retrieve.py --need-file need.json
  python3 scripts/retrieve.py --needs-file needs.jsonl --brief
  cat need.json | python3 scripts/retrieve.py --need -
  python3 scripts/retrieve.py --need '{"type":"repair","warnings":[{"code":"no_interline_breath"}],"role":"verse"}'

رموز الخروج: 0 نجاح (حتى لو مجموعات المقتطفات ممتلئة/فارغة بسبب الحد)، 2 مدخل غير صالح
أو بنك/ملف مراجع غير متاح. التقرير JSON على stdout دائمًا.

صيغة الحاجة (كل الحقول غير `type` اختيارية):
  type: blueprint|line|phrase|rhythm_template|contour|motif|cadence|melisma|breath|repair|batch
        (وأسماء عربية: قوس/سطر/مقتطف/إيقاع/كنتور/موتيف/قفلة/مليسما/نفس/إصلاح/دفعة)
  role, end_role, energy(0..1), shape|direction(arch/rising/falling/valley/wave/flat),
  n_lines, n_sections, n_syllables, n_notes, bar_notes (قالب/مازورة), n_melisma,
  melisma_rate, n_melisma_end, entry(downbeat/offbeat), gap_before_16, gap_beats,
  meter, bpm, peak_position, calm_position, position(initial/internal/final),
  category(legato/short_breath/breath/pause/break), next_entry, end_move(same/up/down),
  final_long(bool), melisma_end(bool), steps([...]) للكنتور إن أردت، has_leap(bool),
  repeated(bool), used([ids]), seen([ids]) بطاقات عُرضت سابقًا بلا اختيار,
  avoid_templates([[2,2,1],...]) لقوالب إيقاع مستعملة,
  include([phrase|motif|cadence|melisma|breath]) مع line,
  top (يُحصر 3..5؛ مجموع بطاقات الرد ≤ top في line وrepair),
  needs([...]) مع batch: عدة حاجات سطر تُستجاب معًا بتنويع عبر الطلب,
  split(all|build), exclude_refs, exclude_groups,
  exact_len(bool) مع rhythm_template(line_notes) أو contour(n_notes) لإرجاع المطابق طوله فقط,
  warnings([{code,...}] أو ["code"]) مع repair، locations([{line,bar},...]) مع repair
  (تُعاد في الرد)، context({...}) سياق إضافي للإصلاح.

ملاحظة: `maqam` يُتجاهل هنا عمدًا (ليس فهرسًا)؛ المقام ملاحظة ناعمة في check.py.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import os
import pickle
import random
import re
import sys
import tempfile
from collections import Counter, OrderedDict, defaultdict
from pathlib import Path

import abclib  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
import tool_trace  # noqa: E402
VERSION = 1

UNIT_TYPES = ('blueprint', 'rhythm_template', 'contour', 'phrase', 'motif', 'cadence', 'melisma', 'breath', 'instrument_phrase')
TOP_MIN, TOP_MAX, TOP_DEFAULT = 3, 5, 4
POOL_TOP_MIN, POOL_TOP_MAX = 6, 12
PHRASE_LIMIT_PER_SCORE = None  # v0.6.0: phrase cards are the main unit; no per-score cap

# سياسة الطبقات: A أساس الكل؛ B يوسّع؛ C مفردات/خلايا ولا يدخل الأقواس/العتبات.
ALLOWED_TIERS = {
    'blueprint': {'A'},
    'phrase': {'A', 'B', 'C'},
    'rhythm_template': {'A', 'B', 'C'},
    'contour': {'A', 'B'},
    'motif': {'A', 'B', 'C'},
    'cadence': {'A', 'B', 'C'},
    'melisma': {'A', 'B', 'C'},
    'breath': {'A', 'B'},
    'instrument_phrase': {'A', 'C'},
}

# احتياطي فقط إن لم يوجد thresholds.json؛ القيم الرسمية من الملف.
DEFAULT_THRESHOLDS = {
    'top3_rhythm_share': {'warn_high': 0.35},
    'top1_rhythm_share': {'warn_high': 0.19},
    'range_semitones': {'warn_low': 10.1},
    'leap_gt4_share': {'warn_high': 0.10, 'warn_low_ie': 0.0},
    'rest_share': {'warn_low': 0.15, 'warn_high': 0.50},
    'barline_ties': {'min_bars': 20, 'max_count': 0},
    'line_mean_spread': {'warn_low': 10.5},
}

TYPE_ALIASES = {
    'blueprint': 'blueprint', 'structure': 'blueprint', 'arc': 'blueprint',
    'قوس': 'blueprint', 'هيكل': 'blueprint', 'قوس_الأغنية': 'blueprint',
    'line': 'line', 'shatr': 'line', 'bayt': 'line', 'سطر': 'line', 'شطر': 'line', 'بيت': 'line',
    'rhythm_template': 'rhythm_template', 'rhythm': 'rhythm_template', 'template': 'rhythm_template',
    'إيقاع': 'rhythm_template', 'قالب_إيقاع': 'rhythm_template', 'قالب': 'rhythm_template',
    'contour': 'contour', 'كنتور': 'contour', 'خط_اللحن': 'contour',
    'phrase': 'phrase', 'excerpt': 'phrase', 'مقتطف': 'phrase', 'جملة': 'phrase', 'مقطع_لحني': 'phrase',
    'motif': 'motif', 'موتيف': 'motif', 'فكرة': 'motif',
    'cadence': 'cadence', 'قفلة': 'cadence', 'قفله': 'cadence',
    'melisma': 'melisma', 'مليسما': 'melisma', 'زخرفة': 'melisma', 'مليسما_غنائية': 'melisma',
    'breath': 'breath', 'نفس': 'breath', 'نَفَس': 'breath', 'تنفس': 'breath', 'فجوة': 'breath',
    'instrument': 'instrument', 'instrument_phrase': 'instrument', 'instrumental': 'instrument',
    'آلة': 'instrument', 'الة': 'instrument', 'خط_آلة': 'instrument', 'جملة_آلية': 'instrument',
    'موسيقى': 'instrument', 'instrument_phrase_card': 'instrument',
    'repair': 'repair', 'إصلاح': 'repair', 'اصلاح': 'repair', 'fix': 'repair',
    'batch': 'batch', 'دفعة': 'batch', 'batch_lines': 'batch',
}

ROLE_ALIASES = {
    'opening': 'opening', 'intro': 'opening', 'بداية': 'opening', 'افتتاح': 'opening', 'افتتاحية': 'opening',
    'calm': 'calm', 'هادئ': 'calm', 'هدوء': 'calm', 'هادئة': 'calm',
    'verse': 'verse', 'مقطع': 'verse', 'بيت': 'verse', 'بيت_شعر': 'verse',
    'build': 'build', 'بناء': 'build', 'تصاعد': 'build', 'صعود': 'build',
    'hook': 'hook', 'لازمة': 'hook', 'لازمة_الأغنية': 'hook', 'كورس': 'hook', 'chorus': 'hook',
    'peak': 'peak', 'ذروة': 'peak', 'قمة': 'peak', 'climax': 'peak',
    'release': 'release', 'خفوت': 'release', 'إفراج': 'release', 'release_': 'release',
    'closing': 'closing', 'outro': 'closing', 'ختام': 'closing', 'خاتمة': 'closing', 'نهاية': 'closing',
    'bridge': 'bridge', 'جسر': 'bridge',
    'interlude': 'interlude', 'فاصل': 'interlude', 'فاصلة': 'interlude',
}
ROLE_AR = {
    'opening': 'بداية', 'calm': 'هدوء', 'verse': 'بيت/مقطع', 'build': 'بناء', 'hook': 'لازمة',
    'peak': 'ذروة', 'release': 'خفوت', 'closing': 'ختام', 'bridge': 'جسر', 'interlude': 'فاصل',
}
ROLE_FAMILIES = {
    'opening': {'opening', 'verse', 'calm', 'interlude'},
    'calm': {'calm', 'verse', 'release', 'opening', 'closing', 'interlude'},
    'verse': {'verse', 'opening', 'build', 'calm', 'release', 'hook'},
    'build': {'build', 'verse', 'hook', 'peak', 'release'},
    'hook': {'hook', 'build', 'peak', 'verse', 'release'},
    'peak': {'peak', 'hook', 'build', 'release'},
    'release': {'release', 'calm', 'verse', 'closing', 'peak', 'hook'},
    'closing': {'closing', 'calm', 'release', 'verse'},
    'bridge': {'bridge', 'build', 'verse', 'interlude'},
    'interlude': {'interlude', 'calm', 'opening', 'bridge'},
}

INSTRUMENT_ROLES = ('intro', 'interlude', 'outro', 'answer')
INSTRUMENT_ROLE_ALIASES = {
    'intro': 'intro', 'opening': 'intro', 'مقدمة': 'intro', 'مدخل': 'intro', 'افتتاحية': 'intro',
    'interlude': 'interlude', 'فاصل': 'interlude', 'فاصلة': 'interlude', 'جسر': 'interlude',
    'outro': 'outro', 'closing': 'outro', 'خاتمة': 'outro', 'نهاية': 'outro', 'ختام': 'outro',
    'answer': 'answer', 'fill': 'answer', 'رد': 'answer', 'ردّ': 'answer', 'جواب': 'answer',
    'رد_قصير': 'answer', 'ملء': 'answer',
}
INSTRUMENT_ROLE_AR = {'intro': 'مقدمة', 'interlude': 'فاصل', 'outro': 'خاتمة', 'answer': 'ردّ'}


def norm_instrument_role(value):
    if value is None:
        return None
    s = str(value).strip().lower().replace(' ', '_').replace('-', '_')
    if s in INSTRUMENT_ROLE_ALIASES:
        return INSTRUMENT_ROLE_ALIASES[s]
    s2 = s.replace('ال', '', 1) if s.startswith('ال') else s
    return INSTRUMENT_ROLE_ALIASES.get(s2)


def norm_register(value):
    if value is None:
        return None
    s = str(value).strip().lower().replace(' ', '_').replace('-', '_')
    aliases = {
        'low': 'low', 'bass': 'low', 'منخفض': 'low', 'منخفضة': 'low', 'قرار': 'low',
        'mid': 'mid', 'middle': 'mid', 'medium': 'mid', 'متوسط': 'mid', 'متوسطة': 'mid', 'وسط': 'mid',
        'high': 'high', 'treble': 'high', 'مرتفع': 'high', 'مرتفعة': 'high', 'جواب': 'high',
    }
    return aliases.get(s)


SHAPE_ALIASES = {
    'arch': 'arch', 'قوس': 'arch', 'صعود_وهبوط': 'arch', 'up_then_down': 'arch',
    'valley': 'valley', 'وادي': 'valley', 'هبوط_وصعود': 'valley', 'down_then_up': 'valley',
    'rising': 'rising', 'up': 'rising', 'صاعد': 'rising', 'صعودي': 'rising', 'فوق': 'rising',
    'falling': 'falling', 'down': 'falling', 'هابط': 'falling', 'هبوطي': 'falling', 'تحت': 'falling',
    'wave': 'wave', 'متموج': 'wave', 'موجة': 'wave', 'flat': 'flat', 'مسطح': 'flat', 'ثابت': 'flat',
}
SHAPE_AR = {'arch': 'قوس', 'valley': 'وادٍ', 'rising': 'صاعد', 'falling': 'هابط', 'wave': 'متموج', 'flat': 'مسطح'}

ENTRY_ALIASES = {
    'downbeat': 'downbeat', 'onbeat': 'downbeat', 'on_beat': 'downbeat', 'strong': 'downbeat',
    'أول_المازورة': 'downbeat', 'على_الضربة': 'downbeat', 'ضربة': 'downbeat',
    'offbeat': 'offbeat', 'off_beat': 'offbeat', 'خارج_الضربة': 'offbeat', 'خارجها': 'offbeat',
}
ENTRY_AR = {'downbeat': 'على أول المازورة', 'offbeat': 'خارج الضربة'}

POSITION_ALIASES = {
    'initial': 'initial', 'start': 'initial', 'بداية': 'initial', 'أولي': 'initial',
    'internal': 'internal', 'middle': 'internal', 'وسط': 'internal', 'داخلي': 'internal',
    'final': 'final', 'end': 'final', 'نهاية': 'final', 'ختامي': 'final',
}
POSITION_AR = {'initial': 'أولية', 'internal': 'داخلية', 'final': 'ختامية'}

CATEGORY_ALIASES = {
    'legato': 'legato', 'ملتصق': 'legato', 'بلا_فجوة': 'legato',
    'short_breath': 'short_breath', 'short': 'short_breath', 'نفس_قصير': 'short_breath', 'نَفَس_قصير': 'short_breath',
    'breath': 'breath', 'نفس': 'breath', 'نَفَس': 'breath',
    'pause': 'pause', 'وقفة': 'pause', 'سكتة': 'pause',
    'break': 'break', 'فاصل': 'break', 'انقطاع': 'break',
}
CATEGORY_AR = {'legato': 'ملتصق بلا فجوة', 'short_breath': 'نَفَس قصير', 'breath': 'نَفَس', 'pause': 'وقفة', 'break': 'فاصل طويل'}

# خريطة إصلاح: كود تحذير check.py ← أنواع البطاقات المقترحة (الأول هو الأساس)
REPAIR_MAP = {
    'rhythm_top3_dominant': ['rhythm_template'],
    'rhythm_top1_dominant': ['rhythm_template'],
    'rhythm_template_run': ['rhythm_template', 'breath'],
    'line_starts_downbeat_share': ['rhythm_template', 'contour'],
    'line_starts_downbeat_run': ['rhythm_template', 'contour'],
    'range_narrow': ['contour', 'phrase'],
    'leap_gt4_high': ['contour', 'motif'],
    'leap_none': ['contour'],
    'rest_share_low': ['rhythm_template', 'breath'],
    'rest_share_high': ['rhythm_template', 'breath'],
    'no_barline_ties': ['rhythm_template', 'phrase'],
    'no_interline_breath': ['breath'],
    'line_register_flat': ['contour', 'phrase'],
    'cadence_same_degree': ['cadence'],
    'adjacent_same_opening': ['contour', 'rhythm_template'],
    'motif_repeat_unchanged': ['motif'],
    'line_start_pattern_dominant': ['rhythm_template', 'contour'],
    'melisma_end_dominant': ['melisma', 'cadence'],
}
REPAIR_PRIMARY = {code: types[0] for code, types in REPAIR_MAP.items()}
REPAIR_AR = {
    'rhythm_top3_dominant': 'قالب الإيقاع مسيطر', 'rhythm_top1_dominant': 'قالب واحد مسيطر',
    'rhythm_template_run': 'سلسلة مازورات بنفس القالب', 'line_starts_downbeat_share': 'بدايات كثيرة على أول المازورة',
    'line_starts_downbeat_run': 'أسطر متجاورة تبدأ على أول المازورة', 'range_narrow': 'المدى الصوتي ضيق',
    'leap_gt4_high': 'قفزات كبيرة كثيرة', 'leap_none': 'لا قفزات (لحن مسطّح)', 'rest_share_low': 'سكتات قليلة',
    'rest_share_high': 'سكتات كثيرة', 'no_barline_ties': 'لا أربطة عبر المازورات',
    'no_interline_breath': 'لا نَفَس بين الأسطر', 'line_register_flat': 'طبقات الأسطر مسطحة',
    'cadence_same_degree': 'قفلات على درجة واحدة', 'adjacent_same_opening': 'افتتاحيات متجاورة متشابهة',
    'motif_repeat_unchanged': 'موتيف حرفي مكرر بلا تغيير',
    'line_start_pattern_dominant': 'كل الأسطر تبدأ بنفس موضع السكتة/الدخول',
    'melisma_end_dominant': 'أغلب الأسطر تنتهي بمليسما',
}

FEATURE_KEYS = {
    'blueprint': ['n_sections', 'n_lines', 'n_notes', 'n_syllables', 'bpm', 'meters', 'range_semitones',
                  'top3_rhythm_share', 'downbeat_line_starts', 'rest_share', 'barline_tie_share',
                  'leap_gt4_share', 'offbeat_share', 'melisma_share', 'notes_per_syllable',
                  'peak_position_frac', 'calm_position_frac', 'section_roles', 'median_interline_gap16'],
    'rhythm_template': ['meter', 'template', 'n_notes', 'total_note_units_16', 'count', 'n_refs',
                        'offbeat_onset_share', 'typical_rest_patterns', 'first_rest_mode_16',
                        'example_syllables', 'example_melisma'],
    'contour': ['n_notes', 'n_words', 'n_syllables', 'n_melisma', 'steps', 'shape', 'net_contour',
                'range_semitones', 'first_pitch', 'last_pitch', 'mean_pitch', 'peak_position', 'leaps_gt4',
                'leap_gt4_share', 'largest_leap', 'entry', 'entry_offset_16', 'gap_before_16',
                'dur_median_16', 'first_dur_16', 'last_dur_16', 'last_dur_ratio', 'melisma_rate',
                'energy', 'role', 'section_type', 'cadence_steps', 'end_move'],
    'phrase': ['n_lines', 'n_notes', 'n_syllables', 'n_words', 'n_melisma', 'range_semitones',
               'leap_gt4_share', 'net_contour', 'peak_position', 'shape', 'n_unique_dur16',
               'n_barline_ties', 'entry', 'entry_offset_16', 'gap_before_16', 'role', 'end_role',
               'energy', 'melisma_rate', 'gaps_capped'],
    'motif': ['n_notes', 'steps', 'durs16', 'count', 'n_refs', 'range_semitones', 'net_contour', 'shape',
              'has_leap_gt4', 'has_repeated_note', 'example_starts_at_line_start_share',
              'example_ends_at_line_end_share', 'example_roles'],
    'cadence': ['n_notes', 'steps', 'durs16', 'count', 'n_refs', 'final_dur16', 'end_move', 'shape',
                'example_final_long_share', 'example_melisma_end_share', 'example_roles'],
    'melisma': ['n_notes', 'steps', 'durs16', 'position', 'count', 'n_refs', 'range_semitones',
                'net_contour', 'shape', 'example_syllables', 'example_roles'],
    'breath': ['category', 'next_entry', 'count', 'n_refs', 'gap_beats_median', 'gap_beats_q25',
               'gap_beats_q75', 'gap_beats_min', 'gap_beats_max'],
    'instrument_phrase': ['role', 'n_bars', 'meter', 'key', 'bpm', 'n_notes', 'start_midi',
                          'end_midi', 'min_midi', 'max_midi', 'mean_midi', 'range_semitones',
                          'net_contour', 'shape', 'rest_share', 'entry', 'entry_offset_ticks',
                          'energy', 'tier'],
}


class NeedError(ValueError):
    """حاجة غير صالحة (يرجع CLI الرمز 2)."""


# ---------------------------------------------------------------------------
# 1) أدوات تطبيع/تشابه
# ---------------------------------------------------------------------------
def _clamp01(x) -> float:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return 0.0
    if x < 0:
        return 0.0
    if x > 1:
        return 1.0
    return x


def _num(v):
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if (math.isnan(f) or math.isinf(f)) else f


def _int(v):
    f = _num(v)
    return None if f is None else int(round(f))


def _rel(a, b, frac=0.35):
    """تشابه نسبي حول الهدف b (الفرق المسموح frac×b)."""
    if a is None or b is None:
        return 0.0
    a, b = float(a), float(b)
    return _clamp01(1.0 - abs(a - b) / (abs(b) * frac + 1e-9))


def _abssim(a, b, scale):
    if a is None or b is None:
        return 0.0
    return _clamp01(1.0 - abs(float(a) - float(b)) / max(1e-9, float(scale)))


@functools.lru_cache(maxsize=512)
def _norm_role(v):
    if v is None:
        return None
    s = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    return ROLE_ALIASES.get(s, s if s in ROLE_AR else None)


@functools.lru_cache(maxsize=1024)
def _role_sim(actual, target):
    actual, target = _norm_role(actual), _norm_role(target)
    if not actual or not target:
        return 0.0
    if actual == target:
        return 1.0
    if actual in ROLE_FAMILIES.get(target, set()):
        return 0.55
    if target in ROLE_FAMILIES.get(actual, set()):
        return 0.50
    return 0.20


@functools.lru_cache(maxsize=512)
def _norm_shape(v):
    if v is None:
        return None
    s = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    if s in SHAPE_ALIASES:
        return SHAPE_ALIASES[s]
    s2 = s.replace('_', '')
    for k, val in SHAPE_ALIASES.items():
        if k.replace('_', '') == s2:
            return val
    return None


@functools.lru_cache(maxsize=1024)
def _shape_sim(actual, target):
    if not actual or not target:
        return 0.0
    if actual == target:
        return 1.0
    pairs = {
        ('wave', 'arch'): 0.58, ('arch', 'wave'): 0.58,
        ('wave', 'valley'): 0.58, ('valley', 'wave'): 0.58,
        ('arch', 'rising'): 0.42, ('rising', 'arch'): 0.42,
        ('arch', 'falling'): 0.42, ('falling', 'arch'): 0.42,
        ('valley', 'rising'): 0.38, ('rising', 'valley'): 0.38,
        ('valley', 'falling'): 0.38, ('falling', 'valley'): 0.38,
        ('wave', 'rising'): 0.45, ('rising', 'wave'): 0.45,
        ('wave', 'falling'): 0.45, ('falling', 'wave'): 0.45,
        ('flat', 'wave'): 0.22, ('wave', 'flat'): 0.22,
    }
    return pairs.get((actual, target), 0.15)


@functools.lru_cache(maxsize=512)
def _norm_entry(v):
    if v is None:
        return None
    s = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    return ENTRY_ALIASES.get(s)


def _norm_position(v):
    if v is None:
        return None
    s = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    return POSITION_ALIASES.get(s)


def _norm_category(v):
    if v is None:
        return None
    s = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    return CATEGORY_ALIASES.get(s)


def _norm_end_dir(v):
    """same/up/down من end_move (step_down/leap_up/...) أو من اختصار المستخدم."""
    if v is None:
        return None
    s = str(v).strip().lower()
    if s in ('same', 'ثابت', 'نفس', 'نفسه'):
        return 'same'
    if s in ('up', 'صعود', 'أعلى', 'اعلى') or s.endswith('_up') or s.startswith('up'):
        return 'up'
    if s in ('down', 'هبوط', 'أسفل', 'اسفل') or s.endswith('_down') or s.startswith('down'):
        return 'down'
    return None


def _norm_need_type(v):
    if v is None:
        raise NeedError('الحاجة تحتاج حقل type (مثل line / blueprint / motif / repair).')
    s = str(v).strip().lower().replace(' ', '_').replace('-', '_')
    if s in TYPE_ALIASES:
        return TYPE_ALIASES[s]
    s2 = s.replace('ال', '', 1) if s.startswith('ال') else s
    if s2 in TYPE_ALIASES:
        return TYPE_ALIASES[s2]
    raise NeedError(f'نوع طلب غير معروف: {v!r}. الأنواع: blueprint/line/phrase/rhythm_template/contour/motif/cadence/melisma/breath/instrument/repair/batch')


def _norm_used(need) -> list[str]:
    raw = need.get('used')
    if raw is None:
        raw = need.get('used_ids') or need.get('used_cards') or []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        raise NeedError('used يجب أن تكون قائمة معرّفات بطاقات.')
    out = []
    for x in raw:
        if isinstance(x, dict):
            x = x.get('id') or x.get('card')
        if x is None:
            continue
        out.append(str(x))
    # حافظ على الترتيب بلا تكرار
    seen = set()
    return [x for x in out if not (x in seen or seen.add(x))]


def _clamp_top(v, default=TOP_DEFAULT, top_max=TOP_MAX):
    if v is None:
        return default, False
    try:
        n = int(round(float(v)))
    except (TypeError, ValueError):
        raise NeedError('top يجب أن يكون رقمًا.')
    c = max(TOP_MIN, min(top_max, n))
    return c, (c != n)


def _has_arabic_vowel_marks(text) -> bool:
    if not isinstance(text, str):
        return False
    return any('\u064b' <= ch <= '\u0652' or ch == '\u0670' for ch in text)


def tier_allowed(unit_type: str, tier, features: dict | None = None,
                 card: dict | None = None, strict_c: bool = True) -> bool:
    """سياسة الطبقات: A أساس، B توسيع، C لمفردات/خلايا فقط وشروط المقتطف."""
    t = str(tier or 'A').strip().upper()
    if t not in ALLOWED_TIERS.get(unit_type, {'A'}):
        return False
    f = features or {}
    if unit_type == 'phrase' and t == 'C':
        # مقتطف C لا يُقبل إلا إذا كانت كلماته موثوقة/متزامنة (عقد البناء)
        if not bool(f.get('lyrics_trusted') or f.get('synced_lyrics')):
            return False
        if strict_c:
            # استبعاد المقتطفات المعطوبة: بلا حركات (الكلمة=مقطع) أو عدّ المقاطع=عدّ الكلمات
            c = card or {}
            text = c.get('text', f.get('text'))
            n_words = c.get('n_words', f.get('n_words'))
            n_syllables = c.get('n_syllables', f.get('n_syllables'))
            if not _has_arabic_vowel_marks(text):
                return False
            if isinstance(n_words, int) and isinstance(n_syllables, int) \
                    and n_words > 1 and n_syllables == n_words:
                return False
        return True
    return True


def _has_any_role(actual_roles, target):
    target = _norm_role(target)
    if not target or not actual_roles:
        return 0.0
    norm = {_norm_role(r) for r in actual_roles}
    if target in norm:
        return 1.0
    # أدوار قريبة (مثل hook/peak) تُحسب جزئيًا
    if any(target in ROLE_FAMILIES.get(r, set()) for r in norm):
        return 0.35
    return 0.18


def _tier_label(t):
    return {'A': 'A (قدوة)', 'B': 'B (توسعة)', 'C': 'C (مفردات/خلايا)'}.get(str(t).upper(), str(t))


# ---------------------------------------------------------------------------
# 2) حسبة الحيوية (نفس عتبات check.py، للترتيب فقط)
# ---------------------------------------------------------------------------
class _Acc:
    """مجمّع معايير: متوسط مرجّح + أسباب للمطابقة."""

    def __init__(self):
        self.parts: list[tuple[float, float]] = []
        self.good: list[tuple[float, str]] = []
        self.fallback: list[tuple[float, str]] = []

    def add(self, w, sim, reason_ok=None, reason_fallback=None, ok_at=0.62):
        w = float(w)
        sim = _clamp01(sim)
        self.parts.append((w, sim))
        if reason_ok:
            if sim >= ok_at:
                self.good.append((w * sim, reason_ok))
            if reason_fallback:
                self.fallback.append((w * sim, reason_fallback))
            elif sim < ok_at:
                self.fallback.append((w * sim, reason_ok))

    def score(self) -> float:
        tot = sum(w for w, _ in self.parts)
        if tot <= 0:
            return 0.0
        return sum(w * s for w, s in self.parts) / tot

    def why(self, limit=4) -> list[str]:
        reasons = self.good[:]
        if not reasons and self.fallback:
            reasons = self.fallback[:]
        reasons.sort(key=lambda x: -x[0])
        out = []
        for _, text in reasons:
            if text and text not in out:
                out.append(text)
            if len(out) >= limit:
                break
        return out


class _FastAcc:
    """Same weighted average as _Acc without building reason strings."""
    __slots__ = ('parts',)

    def __init__(self):
        self.parts: list[tuple[float, float]] = []

    def add(self, w, sim):
        self.parts.append((float(w), _clamp01(sim)))

    def score(self) -> float:
        tot = sum(w for w, _ in self.parts)
        if tot <= 0:
            return 0.0
        return sum(w * s for w, s in self.parts) / tot


class _Live:
    """مقادير مساعدة من عتبات check (كلها 0..1)."""

    def __init__(self, thr: dict):
        self.thr = thr

    def top3(self, x):
        if x is None:
            return 0.0
        wh = float(self.thr.get('top3_rhythm_share', {}).get('warn_high', 0.35))
        return _clamp01(1.0 - (float(x) - wh * 0.68) / (wh * 1.45 - wh * 0.68)) if x is not None else 0.0

    def downbeat(self, x):
        if x is None:
            return 0.0
        wh = float(self.thr.get('downbeat_line_starts', {}).get('warn_high', 0.40))
        return _clamp01(1.0 - (float(x) - 0.06) / max(1e-9, wh * 1.25 - 0.06))

    def range(self, x):
        if x is None:
            return 0.0
        wl = float(self.thr.get('range_semitones', {}).get('warn_low', 10.1))
        return _clamp01((float(x) - max(0.0, wl - 4.5)) / 4.5)

    def leap(self, x):
        if x is None:
            return 0.0
        hi = float(self.thr.get('leap_gt4_share', {}).get('warn_high', 0.10))
        lo_good = max(0.025, float(self.thr.get('leap_gt4_share', {}).get('warn_low_ie', 0.0)) + 0.025)
        mid, half = (lo_good + hi) / 2.0, (hi - lo_good) / 2.0 + 1e-9
        if x <= lo_good:
            return _clamp01((float(x) - 0.0) / lo_good)
        if x <= hi:
            return _clamp01(1.0 - max(0.0, abs(float(x) - mid) - half * 0.5) / (half * 0.5 + 1e-9))
        return _clamp01(1.0 - (float(x) - hi) / 0.09)

    def rest(self, x):
        if x is None:
            return 0.0
        lo = float(self.thr.get('rest_share', {}).get('warn_low', 0.15))
        hi = float(self.thr.get('rest_share', {}).get('warn_high', 0.50))
        x = float(x)
        if lo <= x <= hi:
            return 1.0
        if x < lo:
            return _clamp01((x - max(0.0, lo - 0.14)) / 0.14)
        return _clamp01(1.0 - (x - hi) / 0.15)

    def melisma(self, x):
        if x is None:
            return 0.0
        x = float(x)
        if 0.08 <= x <= 0.36:
            return 1.0
        if x < 0.08:
            return _clamp01(x / 0.08)
        return _clamp01(1.0 - (x - 0.36) / 0.20)

    def tie(self, x):
        return 1.0 if (x is not None and float(x) > 0) else 0.0

    def durs(self, n_unique):
        if n_unique is None:
            return 0.0
        return _clamp01((float(n_unique) - 1.0) / 3.0)

    def top3_text(self, f):
        return (f"حيوية القوس: مدى {f.get('range_semitones')} نصف تون، "
                f"أكثر 3 قوالب إيقاعية {float(f.get('top3_rhythm_share', 0) or 0) * 100:.0f}%، "
                f"بدايات على أول المازورة {float(f.get('downbeat_line_starts', 0) or 0) * 100:.0f}%، "
                f"أربطة عبر المازورات {float(f.get('barline_tie_share', 0) or 0) * 100:.1f}%")

    def blue_live(self, f):
        acc = _Acc()
        acc.add(0.20, self.top3(f.get('top3_rhythm_share')))
        acc.add(0.15, self.downbeat(f.get('downbeat_line_starts')))
        acc.add(0.15, self.rest(f.get('rest_share')))
        acc.add(0.15, self.range(f.get('range_semitones')))
        acc.add(0.15, self.leap(f.get('leap_gt4_share')))
        acc.add(0.10, self.tie(f.get('barline_tie_share')))
        acc.add(0.10, self.melisma(f.get('melisma_share')))
        return acc.score()

    def phrase_live(self, f):
        acc = _Acc()
        acc.add(0.32, self.range(f.get('range_semitones')))
        acc.add(0.28, self.leap(f.get('leap_gt4_share')))
        acc.add(0.18, self.tie(f.get('n_barline_ties')))
        acc.add(0.12, self.durs(f.get('n_unique_dur16')))
        acc.add(0.10, self.melisma(f.get('melisma_rate')))
        return acc.score()

    def contour_live(self, f):
        acc = _Acc()
        acc.add(0.45, self.range(f.get('range_semitones')))
        acc.add(0.40, self.leap(f.get('leap_gt4_share')))
        acc.add(0.15, self.melisma(f.get('melisma_rate')))
        return acc.score()


# ---------------------------------------------------------------------------
# 3) البنك المفهرس (قراءة cards + خرائط المصدر)
# ---------------------------------------------------------------------------
def default_thresholds() -> dict:
    return dict(DEFAULT_THRESHOLDS)


def load_thresholds(path) -> dict | None:
    p = Path(path)
    if not p.exists():
        return None
    try:
        doc = json.loads(p.read_text(encoding='utf-8'))
    except Exception as exc:  # noqa: BLE001
        raise NeedError(f'تعذّر قراءة ملف العتبات {p}: {exc}') from exc
    return doc if isinstance(doc, dict) else None


_BANK_CACHE_VERSION = 2


def _bank_cache_dir() -> Path:
    env = os.environ.get('LAHN_CACHE_DIR')
    if env:
        return Path(env)
    xdg = os.environ.get('XDG_CACHE_HOME')
    base = Path(xdg) if xdg else Path.home() / '.cache'
    return base / 'lahn'


def _bank_cache_enabled(files: list[Path]) -> bool:
    flag = os.environ.get('LAHN_BANK_CACHE', '').strip().lower()
    if flag in ('0', 'false', 'no', 'off'):
        return False
    if os.environ.get('LAHN_CACHE_DIR'):
        return True
    try:
        return sum(abclib.data_file_size(p) for p in files) >= 1_000_000
    except OSError:
        return False


class Bank:
    """فهرس البطاقات للاسترجاع (لا يغيّر البنك ولا يكتب شيئًا)."""

    def __init__(self, bank_dir=ROOT / 'bank', thresholds_doc: dict | None = None, split: str = 'all'):
        self.bank_dir = Path(bank_dir)
        self.split = split
        if split not in ('all', 'build'):
            raise NeedError("split يجب أن يكون all أو build.")
        self.thresholds_doc = thresholds_doc if isinstance(thresholds_doc, dict) else None
        thr = dict(DEFAULT_THRESHOLDS)
        if self.thresholds_doc:
            for k, v in (self.thresholds_doc.get('thresholds') or {}).items():
                if isinstance(v, dict):
                    thr.setdefault(k, {}).update(v)
                else:
                    thr[k] = v
        self.thr = thr
        self.live = _Live(thr)
        self.by_type: dict[str, list[dict]] = defaultdict(list)
        self.by_id: dict[str, dict] = {}
        self.ref_group: dict[str, str] = {}
        self.blueprint_sections: dict[str, list[dict]] = {}
        self.tier_counts: Counter = Counter()
        self._pattern_cache: dict[str, str] = {}
        self._instrument_loaded = False
        self._allowed_refs = None

        allowed_refs = None
        if split == 'build':
            if not self.thresholds_doc or 'split' not in self.thresholds_doc:
                raise NeedError("split=build يحتاج thresholds.json كاملًا لمعرفة مجموعة البناء.")
            allowed_refs = set(self.thresholds_doc['split']['build_refs'])
        self._allowed_refs = allowed_refs

        bp_file = self.bank_dir / 'blueprints.jsonl'
        cards_file = self.bank_dir / 'cards.jsonl'
        if not abclib.data_file_exists(cards_file):
            raise FileNotFoundError(f'ملف البطاقات غير موجود: {cards_file}')
        card_files = [cards_file]
        cards_c = self.bank_dir / 'cards_c.jsonl'
        if abclib.data_file_exists(cards_c):
            card_files.append(cards_c)
        fingerprint_paths = card_files + ([bp_file] if abclib.data_file_exists(bp_file) else [])
        cache_path = None
        fp_extra = ''
        if allowed_refs is not None:
            fp_extra = hashlib.sha256(
                json.dumps(sorted(allowed_refs), ensure_ascii=False).encode('utf-8')).hexdigest()
        if _bank_cache_enabled(fingerprint_paths):
            h = hashlib.sha256()
            h.update(f'v{_BANK_CACHE_VERSION}|{split}|{fp_extra}|{self.bank_dir.resolve()}'.encode('utf-8'))
            for p in fingerprint_paths:
                fstat = abclib.data_file_fingerprint(p)
                if fstat is not None:
                    h.update(f'|{fstat[0]}:{fstat[1]}:{fstat[2]}'.encode('utf-8'))
            cache_path = _bank_cache_dir() / f'bank-v{_BANK_CACHE_VERSION}-{h.hexdigest()}.pkl'
            fp = h.hexdigest()
            try:
                with cache_path.open('rb') as fh:
                    payload = pickle.load(fh)
                if isinstance(payload, dict) and payload.get('version') == _BANK_CACHE_VERSION \
                        and payload.get('fingerprint') == fp:
                    self.by_type = defaultdict(list, payload['by_type'])
                    self.by_id = payload['by_id']
                    self.ref_group = payload['ref_group']
                    self.blueprint_sections = payload['blueprint_sections']
                    self.tier_counts = Counter(payload['tier_counts'])
                    return
            except Exception:  # noqa: BLE001 - stale/corrupt cache falls back to parsing
                pass

        if abclib.data_file_exists(bp_file):
            with abclib.open_data_text(bp_file) as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    u = json.loads(line)
                    if allowed_refs is not None and u.get('ref') not in allowed_refs:
                        continue
                    if u.get('ref') and u.get('lyric_group_id'):
                        self.ref_group[u['ref']] = u['lyric_group_id']
                    if u.get('id'):
                        self.blueprint_sections[u['id']] = [
                            {'type': s.get('type'), 'role': s.get('role'), 'n_lines': s.get('n_lines'),
                             'n_notes': s.get('n_notes'), 'mean_pitch': s.get('mean_pitch'),
                             'range_semitones': s.get('range_semitones'), 'shape': s.get('shape'),
                             'energy': s.get('energy'), 'rest_share': s.get('rest_share')}
                            for s in (u.get('sections') or [])
                        ]

        for cf in card_files:
            with abclib.open_data_text(cf) as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    c = json.loads(line)
                    if c.get('unit_type') not in UNIT_TYPES:
                        continue
                    tier = str(c.get('tier', 'A')).upper()
                    if allowed_refs is not None and tier != 'C' and c.get('ref') not in allowed_refs:
                        continue
                    if c.get('id') in self.by_id:
                        continue
                    self.by_id[c['id']] = c
                    self.by_type[c['unit_type']].append(c)
                    self.tier_counts[tier] += 1
                    if c.get('ref') and c.get('lyric_group_id') and c['ref'] not in self.ref_group:
                        self.ref_group[c['ref']] = c['lyric_group_id']

        if cache_path is not None:
            try:
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                payload = {
                    'version': _BANK_CACHE_VERSION,
                    'fingerprint': fp,
                    'by_type': dict(self.by_type),
                    'by_id': self.by_id,
                    'ref_group': self.ref_group,
                    'blueprint_sections': self.blueprint_sections,
                    'tier_counts': dict(self.tier_counts),
                }
                fd, tmp_name = tempfile.mkstemp(prefix='.bank-cache-', dir=str(cache_path.parent))
                try:
                    with os.fdopen(fd, 'wb') as fh:
                        pickle.dump(payload, fh, protocol=pickle.HIGHEST_PROTOCOL)
                    os.replace(tmp_name, cache_path)
                finally:
                    if os.path.exists(tmp_name):
                        os.unlink(tmp_name)
            except Exception:  # noqa: BLE001 - cache is optional
                pass

    def ensure_instrument_cards(self) -> None:
        """تحميل بطاقات الآلة عند الطلب فقط (ملف اختياري في البنك)."""
        if self._instrument_loaded:
            return
        self._instrument_loaded = True
        path = self.bank_dir / 'instrument_cards.jsonl'
        if not abclib.data_file_exists(path):
            return
        with abclib.open_data_text(path) as fh:
            for line in fh:
                if not line.strip():
                    continue
                c = json.loads(line)
                if c.get('unit_type') != 'instrument_phrase':
                    continue
                tier = str(c.get('tier', 'A')).upper()
                if self._allowed_refs is not None and tier != 'C' \
                        and c.get('ref') not in self._allowed_refs:
                    continue
                if c.get('id') in self.by_id:
                    continue
                self.by_id[c['id']] = c
                self.by_type['instrument_phrase'].append(c)
                self.tier_counts[tier] += 1

    def pattern_for(self, card: dict) -> str:
        """نمط طويل/قصير تقريبي من نص البطاقة (كاش لكل بطاقة)."""
        cid = card.get('id')
        if cid in self._pattern_cache:
            return self._pattern_cache[cid]
        text = card.get('text') or ''
        pat = ''
        if isinstance(text, str) and text.strip():
            for tok in abclib.syllabify_tokens(text):
                w = abclib.syllable_weight(tok)
                if w == 'long':
                    pat += 'L'
                elif w == 'short':
                    pat += 'S'
        if cid is not None:
            self._pattern_cache[cid] = pat
        return pat

    def used_info(self, used_ids: list[str]) -> dict:
        cards = [self.by_id[i] for i in used_ids if i in self.by_id]
        refs = {c.get('ref') for c in cards if c.get('ref')}
        groups = {self.ref_group.get(c.get('ref')) for c in cards if self.ref_group.get(c.get('ref'))}
        templates = set()
        phrase_ids = []
        card_ids = set()
        for c in cards:
            card_ids.add(c.get('id'))
            if c['unit_type'] == 'rhythm_template':
                t = (c.get('features') or {}).get('template')
                if t:
                    templates.add(tuple(t))
            if c['unit_type'] == 'phrase':
                phrase_ids.append(c['id'])
        return {
            'cards': cards, 'card_ids': card_ids, 'refs': refs, 'groups': groups,
            'templates': templates, 'phrase_ids': phrase_ids,
            'unknown': [i for i in used_ids if i not in self.by_id],
        }


# ---------------------------------------------------------------------------
# 4) تطبيع الحاجة
# ---------------------------------------------------------------------------
def normalize_need(need: dict, top_override=None, top_max=TOP_MAX) -> dict:
    if not isinstance(need, dict):
        raise NeedError('الحاجة يجب أن تكون كائن JSON (dict).')
    n = dict(need)
    # سياق الإصلاح (context) يُدمج قبل التطبيع حتى تُطبَّع حقوله مثل role/used/energy
    ctx = n.get('context')
    if isinstance(ctx, dict):
        for k, v in ctx.items():
            if k not in n or n[k] in (None, [], ''):
                n[k] = v
    n['_orig_type'] = _norm_need_type(n.get('type') if n.get('type') is not None else n.get('request'))
    n['type'] = n['_orig_type']
    top, clamped = _clamp_top(top_override if top_override is not None else n.get('top'), top_max=top_max)
    n['top'] = top
    n['_top_clamped'] = clamped
    n['_top_orig'] = top_override if top_override is not None else n.get('top')

    raw_role = n.get('role')
    if n['type'] == 'instrument':
        if raw_role is not None and str(raw_role).strip():
            r = norm_instrument_role(raw_role)
            if r is None:
                raise NeedError(f"دور الآلة غير معروف: {raw_role!r}. الأدوار: intro/interlude/outro/answer")
            n['role'] = r
        else:
            n['role'] = None
    else:
        n['role'] = _norm_role(raw_role)
    n['end_role'] = _norm_role(n.get('end_role'))
    n['shape'] = _norm_shape(n.get('shape') or n.get('direction') or n.get('contour_shape'))
    n['entry'] = _norm_entry(n.get('entry'))
    n['next_entry'] = _norm_entry(n.get('next_entry'))
    n['position'] = _norm_position(n.get('position'))
    n['category'] = _norm_category(n.get('category'))
    n['end_move'] = _norm_end_dir(n.get('end_move'))
    n['split'] = str(n.get('split') or 'all').strip().lower()
    if n['split'] not in ('all', 'build'):
        raise NeedError("split يجب أن يكون all أو build.")
    raw_tiers = n.get('tiers')
    if raw_tiers is None or raw_tiers == '':
        n['tiers'] = None
    else:
        vals = raw_tiers if isinstance(raw_tiers, (list, tuple)) else str(raw_tiers).split(',')
        tiers = []
        for x in vals:
            t = str(x).strip().upper()
            if not t:
                continue
            if t not in ('A', 'B', 'C'):
                raise NeedError("tiers يجب أن تكون من A/B/C.")
            if t not in tiers:
                tiers.append(t)
        n['tiers'] = tiers or None
    raw_pat = n.get('pattern') or n.get('syllable_pattern')
    if isinstance(raw_pat, (list, tuple)):
        raw_pat = ''.join(str(x) for x in raw_pat)
    if raw_pat is not None:
        pat = str(raw_pat).strip().upper()
        pat = pat.replace('طويل', 'L').replace('قصير', 'S')
        pat = ''.join(ch for ch in pat if ch in 'LS')
        n['pattern'] = pat or None
    else:
        n['pattern'] = None
    mode = str(n.get('candidate_mode') or '').strip().lower()
    n['diverse'] = bool(n.get('diverse')) or mode in ('diverse', 'unranked', 'five')
    led = n.get('ledger')
    if led is None:
        led = n.get('usage_ledger')
    if led is not None:
        led = str(led).strip()
    n['ledger'] = led or None
    n['used'] = _norm_used(n)
    seen_raw = n.get('seen')
    n['seen'] = _norm_used({'used': seen_raw}) if seen_raw is not None else []
    for k in ('exclude_refs', 'exclude_groups'):
        v = n.get(k) or []
        if isinstance(v, str):
            v = [v]
        n[k] = [str(x) for x in v]
        n['_' + k] = set(n[k])
    # include لأنواع الطلب المركّب line
    inc = n.get('include') or []
    if isinstance(inc, str):
        inc = [inc]
    inc_out = []
    for x in inc:
        t = _norm_need_type(x)
        if t in ('phrase', 'motif', 'cadence', 'melisma', 'breath') and t not in inc_out:
            inc_out.append(t)
    n['include'] = inc_out
    # أرقام اختيارية
    for k in ('energy', 'gap_before_16', 'gap_beats', 'bpm', 'melisma_rate', 'peak_position', 'calm_position',
              'leap_gt4_share', 'range_semitones', 'top3_rhythm_share'):
        v = _num(n.get(k))
        if v is not None:
            n[k] = v
    for k in ('n_lines', 'n_sections', 'n_syllables', 'n_notes', 'bar_notes', 'line_notes',
              'n_melisma', 'n_melisma_end'):
        v = _int(n.get(k))
        if v is not None:
            n[k] = v
    for k in ('final_long', 'melisma_end', 'has_leap', 'repeated', 'avoid_same_end', 'positive_gap_only',
              'exact_len'):
        if k in n and n[k] is not None:
            n[k] = bool(n[k]) if not isinstance(n[k], str) else n[k].strip().lower() in ('1', 'true', 'yes', 'نعم', 'صح')
    extra_tmpl = n.get('avoid_templates') or n.get('used_templates') or []
    n['_avoid_template_set'] = (
        {tuple(x) for x in extra_tmpl if isinstance(x, (list, tuple))}
        if isinstance(extra_tmpl, list) else set())
    # n_notes لطلب الإيقاع المنفرد يعني عدد نوتات المازورة
    if n['type'] == 'rhythm_template' and 'bar_notes' not in n and 'n_notes' in n:
        n['bar_notes'] = n['n_notes']
    if n.get('exact_len'):
        if n['type'] == 'rhythm_template' and n.get('line_notes') is None:
            raise NeedError('exact_len مع rhythm_template يحتاج line_notes (عدد نوتات الشطر).')
        if n['type'] == 'contour' and n.get('n_notes') is None:
            raise NeedError('exact_len مع contour يحتاج n_notes.')
    if n['type'] == 'instrument':
        for k in ('n_bars', 'max_bars'):
            if n.get(k) is not None:
                v = _int(n.get(k))
                if v is None or v < 1 or v > 4:
                    raise NeedError(f'{k} لطلب instrument يجب أن يكون عددًا صحيحًا بين 1 و4.')
                n[k] = v
        if n.get('n_bars') is not None and n.get('max_bars') is not None \
                and n['n_bars'] > n['max_bars']:
            raise NeedError('n_bars يجب أن يكون <= max_bars.')
        if n.get('key') is not None:
            k = str(n.get('key')).strip()
            if k:
                n['key'] = k
            else:
                n.pop('key', None)
        if n.get('register') is not None:
            reg = norm_register(n.get('register'))
            if reg is None:
                raise NeedError(f"register غير معروف: {n.get('register')!r}. استخدم low/mid/high.")
            n['register'] = reg
        if n.get('meter') is not None:
            m = str(n.get('meter')).strip().replace(' ', '')
            if m:
                n['meter'] = m
            else:
                n.pop('meter', None)
        if n.get('tiers') and any(t not in ('A', 'C') for t in n['tiers']):
            raise NeedError('tiers لطلب instrument يجب أن تكون A أو C فقط.')
    # warnings للإصلاح
    if n['type'] == 'repair':
        raw = n.get('warnings')
        if raw is None and isinstance(n.get('warning'), (str, dict)):
            raw = [n['warning']]
        if not isinstance(raw, list) or not raw:
            raise NeedError('طلب repair يحتاج warnings (قائمة أكواد/كائنات تحذير من check.py).')
        wcodes = []
        for w in raw:
            code = w.get('code') if isinstance(w, dict) else str(w)
            if not code:
                continue
            code = str(code)
            if code not in wcodes:
                wcodes.append(code)
        n['warnings'] = raw
        n['warning_codes'] = wcodes
        locs = n.get('locations')
        if locs is None:
            locs = []
        if not isinstance(locs, list):
            raise NeedError('locations يجب أن تكون قائمة (أرقام أسطر أو كائنات {line, bar}).')
        n['locations'] = locs
    if n['type'] == 'batch':
        needs = n.get('needs')
        if not isinstance(needs, list) or not needs:
            raise NeedError('طلب batch يحتاج needs (قائمة حاجات أسطر/وحدات).')
        if any(not isinstance(x, dict) for x in needs):
            raise NeedError('كل عنصر في batch.needs يجب أن يكون كائن حاجة (dict).')
        n['needs'] = needs
    return n


# ---------------------------------------------------------------------------
# 5) درجات المطابقة حسب النوع (0..1) + أسباب + «وش تعدّل»
# ---------------------------------------------------------------------------
def _pattern_similarity(have: str, want: str) -> float:
    if not have or not want:
        return 0.0
    m = min(len(have), len(want))
    same = sum(1 for i in range(m) if have[i] == want[i])
    len_pen = abs(len(have) - len(want)) / max(len(have), len(want))
    return _clamp01((same / max(1, m)) * (1.0 - 0.5 * len_pen))


class Scorer:
    def __init__(self, bank: Bank):
        self.bank = bank
        self.live = bank.live
        self._live_phrase_cache: dict[str, float] = {}
        self._live_contour_cache: dict[str, float] = {}

    # ---- قوس ----
    def blueprint(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        if need.get('n_lines') is not None:
            t = need['n_lines']
            a = _int(f.get('n_lines'))
            sim = _rel(a, t, 0.35)
            acc.add(0.30, sim, f"عدد الأسطر {a} قريب من {t}", f"عدد الأسطر {a} والمطلوب {t}")
            if a != t:
                adj.append(f"أعد توزيع/حذف/تكرار أسطر الأقسام لتناسب {t} سطرًا (القوس مبني على {a}).")
        if need.get('n_sections') is not None:
            t = need['n_sections']
            a = _int(f.get('n_sections'))
            sim = _abssim(a, t, 2.5)
            acc.add(0.15, sim, f"عدد الأقسام {a} قريب من {t}", f"عدد الأقسام {a} والمطلوب {t}")
            if a != t:
                adj.append(f"ادمج/كرّر قسمًا ليصير عدد الأقسام {t} بدل {a}.")
        peak_t = need.get('peak_position')
        if peak_t is None:
            peak_t = 0.70
        a = _num(f.get('peak_position_frac'))
        sim = _abssim(a, peak_t, 0.35)
        acc.add(0.15, sim, f"موضع الذروة {a:.2f} من القوس (المطلوب ~{peak_t:.2f})",
                f"موضع الذروة {a:.2f} والمطلوب ~{peak_t:.2f}")
        if a is None or abs(a - peak_t) > 0.12:
            adj.append(f"أزح الذروة من ~{a:.2f} إلى ~{peak_t:.2f} من القوس حسب البيت الأقوى.")
        calm_t = need.get('calm_position')
        if calm_t is None:
            calm_t = 0.20
        a = _num(f.get('calm_position_frac'))
        sim = _abssim(a, calm_t, 0.35)
        acc.add(0.10, sim, f"موضع الهدوء {a:.2f} من القوس (قريب من ~{calm_t:.2f})",
                f"موضع الهدوء {a:.2f} والمطلوب ~{calm_t:.2f}")
        if a is None or abs(a - calm_t) > 0.16:
            adj.append(f"أزح الهدوء من ~{a:.2f} إلى ~{calm_t:.2f} من القوس.")
        if need.get('bpm'):
            a = _num(f.get('bpm'))
            sim = _rel(a, need['bpm'], 0.25)
            acc.add(0.08, sim, f"السرعة {a:.0f} BPM قريبة من {need['bpm']:.0f}",
                    f"السرعة {a:.0f} BPM والمطلوب {need['bpm']:.0f}")
            if a and abs(a - need['bpm']) > 0.15 * need['bpm']:
                adj.append(f"اضبط السرعة من {a:.0f} إلى ~{need['bpm']:.0f} BPM.")
        live = self.live.blue_live(f)
        acc.add(0.45, live, self.live.top3_text(f), f"حيوية القوس: {live * 100:.0f}% (مدى {f.get('range_semitones')})")
        adj.append(f"وزّع قصيدتك على {f.get('n_sections')} أقسام بأدوار {(' ← '.join(ROLE_AR.get(r, str(r)) for r in (f.get('section_roles') or [])))}، واحتفظ بذروة واحدة.")
        return acc.score(), acc.why(), adj[:4], tuple(f.get('section_roles') or [])

    # ---- قالب إيقاع ----
    def rhythm_template(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        tmpl = f.get('template') or []
        meter = f.get('meter')
        if need.get('meter'):
            want = str(need['meter'])
            sim = 1.0 if str(meter) == want else 0.25
            acc.add(0.20, sim, f"الوزن {meter} مطابق", f"الوزن {meter} والمطلوب {want}")
            if str(meter) != want:
                adj.append(f"القالب على وزن {meter}؛ أعِد تقسيم المازورة إلى {want} عند التطبيق.")
        bn = need.get('bar_notes')
        if bn is not None:
            sim = _rel(f.get('n_notes'), bn, 0.5)
            acc.add(0.22, sim, f"عدد نوتات المازورة {f.get('n_notes')} قريب من {bn}",
                    f"عدد نوتات المازورة {f.get('n_notes')} والمطلوب {bn}")
            if f.get('n_notes') != bn:
                adj.append(f"ادمج/قسّم نوتات القالب ليصير {bn} في المازورة (القالب {tmpl}).")
        entry = need.get('entry')
        off = _num(f.get('offbeat_onset_share')) or 0.0
        if entry:
            if entry == 'offbeat':
                sim = _clamp01(off / 0.65)
                ok = f"ميول الدخول خارج الضربة ({off * 100:.0f}% من الأمثلة)"
            else:
                sim = _clamp01(1.0 - off)
                ok = f"ميول الدخول على الضربة ({(1 - off) * 100:.0f}%)"
            acc.add(0.20, sim, ok, f"نسبة الدخول خارج الضربة {off * 100:.0f}%")
            if sim < 0.62:
                adj.append(f"أزح أول سكتة/نوتة في القالب نحو الدخول {ENTRY_AR.get(entry, entry)}.")
        # حيوية القالب: ثراء + توازن سنكوب + عدم شيوع مفرط
        n_notes = _int(f.get('n_notes')) or len(tmpl) or 1
        n_uniq = len(set(tmpl))
        richness = _clamp01(n_notes / 5.0) * (0.5 + 0.5 * _clamp01(n_uniq / 2.0))
        q_off = _clamp01(1.0 - abs(off - 0.58) / 0.50)
        cnt = _num(f.get('count')) or 1.0
        q_freq = _clamp01(1.0 - math.log1p(cnt) / math.log1p(600.0))
        live = 0.50 * richness + 0.32 * q_off + 0.18 * q_freq
        acc.add(0.48, live,
                f"قالب حيوي: {n_notes} نوتات {tmpl}، {len(set(tmpl))} مدد مختلفة، دخول خارج الضربة {off * 100:.0f}%",
                f"القالب {tmpl} ({n_notes} نوتات، خارج الضربة {off * 100:.0f}%)")
        if n_notes <= 1:
            adj.append("القالب من نوتة واحدة في المازورة؛ كرّره/أضف نوتات لملء الشطر إن كان أطول.")
        n_syl = need.get('n_syllables')
        if n_syl:
            adj.append(f"وزّع {n_syl} مقطعًا على قالب [{', '.join(map(str, tmpl))}] مع إعادة ترتيب/تمديد النوتات.")
        else:
            adj.append("أعد ترتيب النوتات/السكتات داخل القالب، وأضف أو أزل ربطًا حسب موضع الشطر.")
        return acc.score(), acc.why(), adj[:4], tuple(tmpl)

    # ---- جملة آلية ----
    def instrument_phrase(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        # مرجع ثابت بلا ترتيب جمالي خفي: كل بطاقة كاملة تبدأ بنفس الوزن قليلًا
        acc.add(0.05, 1.0, 'جملة آلية كاملة المازورات من البنك', 'جملة آلية كاملة')
        role = need.get('role')
        if role:
            a = f.get('role')
            sim = 1.0 if a == role else 0.10
            acc.add(0.34, sim,
                    f"الدور {INSTRUMENT_ROLE_AR.get(a, a)} مطابق للمطلوب {INSTRUMENT_ROLE_AR.get(role, role)}",
                    f"الدور {INSTRUMENT_ROLE_AR.get(a, a)} والمطلوب {INSTRUMENT_ROLE_AR.get(role, role)}")
            if sim < 0.7:
                adj.append(f"اختر جملة بدور {INSTRUMENT_ROLE_AR.get(role, role)} أو أعد توظيف الجملة في موضع آخر.")
        if need.get('key'):
            want = str(need['key']).strip().lower()
            have = str(f.get('key') or '').strip().lower()
            sim = 1.0 if have == want else (0.45 if have.rstrip('m') == want.rstrip('m') else 0.15)
            acc.add(0.22, sim, f'المفتاح {f.get("key")} مطابق', f'المفتاح {f.get("key")} والمطلوب {need["key"]}')
            if sim < 0.7:
                adj.append(f"بدّل مفتاح الجملة من {f.get('key')} إلى ~{need['key']} مع حفظ المازورات والمدد.")
        if need.get('meter'):
            want = str(need['meter'])
            have = str(f.get('meter') or '')
            sim = 1.0 if have == want else 0.2
            acc.add(0.16, sim, f'الوزن {have} مطابق', f'الوزن {have} والمطلوب {want}')
            if sim < 0.7:
                adj.append(f'أعد تقسيم الجملة من وزن {have} إلى {want} أو اختر وزنًا مطابقًا.')
        if need.get('register'):
            reg = need['register']
            mean = _num(f.get('mean_midi'))
            if mean is not None:
                if reg == 'low':
                    sim = _clamp01((72.0 - mean) / 12.0)
                elif reg == 'mid':
                    sim = _clamp01(1.0 - abs(mean - 64.0) / 12.0)
                else:
                    sim = _clamp01((mean - 60.0) / 12.0)
                acc.add(0.14, sim,
                        f"الطبقة {int(round(mean))} MIDI تناسب نطاق {reg}",
                        f"متوسط الطبقة {int(round(mean))} MIDI والمطلوب نطاق {reg}")
                if sim < 0.62:
                    adj.append('انقل الجملة أوكتافًا/طبقة لتناسب النطاق المطلوب.')
        if need.get('energy') is not None:
            a = _num(f.get('energy'))
            sim = _abssim(a, need['energy'], 0.35)
            acc.add(0.12, sim, f"الطاقة {a:.2f} قريبة من {need['energy']:.2f}",
                    f"الطاقة {a:.2f} والمطلوب {need['energy']:.2f}")
            if sim < 0.62:
                adj.append(f'ارفع/اخفض طبقة الجملة لتقترب من الطاقة ~{need["energy"]:.2f}.')
        if not adj:
            adj.append('استعمل الجملة وحدةً كاملة في موضع بين الأسطر (مقدمة/فاصل/خاتمة/ردّ) وكيّف طبقتها إن لزم.')
        div_key = (f.get('role'), f.get('n_bars'), f.get('key'), f.get('shape'))
        return acc.score(), acc.why(), adj[:4], div_key

    # ---- كنتور سطر ----
    def contour(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        role = need.get('role')
        if role:
            sim = _role_sim(f.get('role'), role)
            acc.add(0.25, sim, f"الدور {ROLE_AR.get(f.get('role'), f.get('role'))} مطابق للمطلوب",
                    f"الدور {ROLE_AR.get(f.get('role'), f.get('role'))} والمطلوب {ROLE_AR.get(role, role)}")
            if sim < 0.7:
                adj.append(f"انقل الكنتور من دور {ROLE_AR.get(f.get('role'), f.get('role'))} إلى {ROLE_AR.get(role, role)} وغيّر طاقته/قفلته.")
        if need.get('energy') is not None:
            a = _num(f.get('energy'))
            sim = _abssim(a, need['energy'], 0.35)
            acc.add(0.12, sim, f"الطاقة {a:.2f} قريبة من {need['energy']:.2f}", f"الطاقة {a:.2f} والمطلوب {need['energy']:.2f}")
            if sim < 0.62:
                adj.append(f"ارفع/اخفض طاقة الكنتور من {a:.2f} إلى ~{need['energy']:.2f} (طبقة/قمة أعلى أو أدنى).")
        shape = need.get('shape')
        if shape:
            sim = _shape_sim(f.get('shape'), shape)
            acc.add(0.22, sim, f"شكل الكنتور {SHAPE_AR.get(f.get('shape'), f.get('shape'))} قريب من {SHAPE_AR.get(shape, shape)}",
                    f"شكل الكنتور {SHAPE_AR.get(f.get('shape'), f.get('shape'))} والمطلوب {SHAPE_AR.get(shape, shape)}")
            if sim < 0.7:
                adj.append(f"اعكس/بدّل بعض القفزات ليصير شكل الكنتور {SHAPE_AR.get(shape, shape)}.")
        if need.get('n_syllables') is not None:
            t = need['n_syllables']; a = _int(f.get('n_syllables'))
            sim = _rel(a, t, 0.35)
            acc.add(0.22, sim, f"عدد المقاطع {a} قريب من {t}", f"عدد المقاطع {a} والمطلوب {t}")
            if a != t:
                adj.append(f"أعد توزيع {t} مقطعًا على خطوات الكنتور (في الكنتور {a} مقطعًا).")
        elif need.get('n_notes') is not None:
            t = need['n_notes']; a = _int(f.get('n_notes'))
            sim = _rel(a, t, 0.35)
            acc.add(0.18, sim, f"عدد النوتات {a} قريب من {t}", f"عدد النوتات {a} والمطلوب {t}")
            if a != t:
                adj.append(f"أضف/احذف/ادمج نوتات ليصير العدد {t} بدل {a}.")
        if need.get('n_melisma') is not None:
            t = need['n_melisma']; a = _int(f.get('n_melisma'))
            sim = _rel(a, t, 0.55)
            acc.add(0.08, sim, f"المليسما {a} قريبة من {t}", f"المليسما {a} والمطلوب {t}")
            if a != t:
                adj.append(f"أدخل/أخرج مليسما ليصير عددها {t} (حاليًا {a}).")
        if need.get('pattern'):
            have_pat = self.bank.pattern_for(c)
            sim = _pattern_similarity(have_pat, need['pattern'])
            acc.add(0.15, sim, f"نمط الطويل/القصير التقريبي يوافق المطلوب ({sim * 100:.0f}%)",
                    f"نمط الطويل/القصير التقريبي {have_pat[:16]}… لا يوافق المطلوب إلا {sim * 100:.0f}%")
            if sim < 0.6:
                adj.append("أعد توزيع المقاطع الطويلة/القصيرة على خطوات الكنتور بحسب النبر.")
        if need.get('entry'):
            want = need['entry']; sim = 1.0 if f.get('entry') == want else 0.2
            acc.add(0.10, sim, f"الدخول {ENTRY_AR.get(want, want)} مطابق", f"الدخول {ENTRY_AR.get(f.get('entry'), f.get('entry'))} والمطلوب {ENTRY_AR.get(want, want)}")
            if sim < 0.62:
                adj.append(f"أزح أول نوتة لتكون {ENTRY_AR.get(want, want)} (الحالية {ENTRY_AR.get(f.get('entry'), f.get('entry'))}).")
        if need.get('gap_before_16') is not None:
            t = need['gap_before_16']; a = _num(f.get('gap_before_16'))
            sim = _abssim(a, t, 6.0)
            acc.add(0.06, sim, f"الفجوة قبل السطر {a:.0f}/16 قريبة من {t:.0f}/16", f"الفجوة قبل السطر {a:.0f}/16 والمطلوب {t:.0f}/16")
            if sim < 0.62:
                adj.append(f"أضف/أزل سكتة قبل السطر لتصير الفجوة ~{t:.0f}/16.")
        if need.get('steps'):
            # تطابق اتجاه الخطوات (بعد التطبيع) — اختياري
            want_steps = [int(x) for x in need['steps'] if _int(x) is not None]
            have = list(f.get('steps') or [])
            if want_steps and have:
                m = min(len(want_steps), len(have))
                a = sum(1 for i in range(m) if (want_steps[i] > 0) == (have[i] > 0))
                sim = a / max(1, len(want_steps))
                acc.add(0.12, sim, f"اتجاه الخطوات يوافق النمط المطلوب ({a}/{len(want_steps)})", f"اتجاه الخطوات يوافق {a}/{len(want_steps)}")
        if need.get('leap_gt4_share') is not None:
            t = need['leap_gt4_share']; a = _num(f.get('leap_gt4_share'))
            sim = _abssim(a, t, 0.06)
            acc.add(0.12, sim, f"نسبة القفزات الكبيرة {a * 100:.0f}% قريبة من {t * 100:.0f}%", f"نسبة القفزات الكبيرة {a * 100:.0f}% والمطلوب {t * 100:.0f}%")
            if sim < 0.62:
                adj.append(f"عدّل القفزات الكبيرة لتقترب من {t * 100:.0f}% (حاليًا {a * 100:.0f}%).")
        if need.get('range_semitones') is not None:
            t = need['range_semitones']; a = _num(f.get('range_semitones'))
            sim = _rel(a, t, 0.30)
            acc.add(0.14, sim, f"المدى {a} نصف تون قريب من {t}", f"المدى {a} نصف تون والمطلوب {t}")
            if sim < 0.62:
                adj.append(f"وسّع/اضبط المدى من {a} إلى ~{t} نصف تون برفع القمة أو خفض القاع.")
        live = self.live.contour_live(f)
        acc.add(0.25, live, f"حيوية الكنتور: مدى {f.get('range_semitones')} نصف تون، قفزات >4 {float(f.get('leap_gt4_share', 0) or 0) * 100:.0f}%",
                f"حيوية الكنتور {live * 100:.0f}% (مدى {f.get('range_semitones')})")
        if live < 0.6:
            adj.append("وسّع المدى أو أضف قفزة/نزولًا واضحًا لتفادي الكنتور المسطّح.")
        lead = f"MIDI {f.get('first_pitch')}→{f.get('last_pitch')}، {f.get('n_notes')} نوتة، شكل {SHAPE_AR.get(f.get('shape'), f.get('shape'))}"
        acc.add(0.04, 1.0, lead, lead)  # سطر وصفي يظهر عند الحاجة
        adj.append("انقله إلى طبقة/مفتاح مناسب لصوتك، ثم بدّل القفلة (آخر 3 نوتات) حسب نهاية الشطر.")
        return acc.score(), acc.why(), adj[:4], (f.get('shape'), f.get('entry'))

    # ---- مقتطف جملة ----
    def phrase(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        role = need.get('role')
        if role:
            sim = _role_sim(f.get('role'), role)
            acc.add(0.20, sim, f"دور المقتطف {ROLE_AR.get(f.get('role'), f.get('role'))} مطابق",
                    f"دور المقتطف {ROLE_AR.get(f.get('role'), f.get('role'))} والمطلوب {ROLE_AR.get(role, role)}")
            if sim < 0.7:
                adj.append(f"انقل المقتطف من دور {ROLE_AR.get(f.get('role'), f.get('role'))} إلى {ROLE_AR.get(role, role)}.")
            end_role = need.get('end_role') or role
            sim = _role_sim(f.get('end_role'), end_role)
            acc.add(0.10, sim, f"نهايته بدور {ROLE_AR.get(f.get('end_role'), f.get('end_role'))}",
                    f"نهايته بدور {ROLE_AR.get(f.get('end_role'), f.get('end_role'))} والمطلوب {ROLE_AR.get(end_role, end_role)}")
            if sim < 0.7:
                adj.append(f"بدّل قفلة المقتطف لتنتهي بدور {ROLE_AR.get(end_role, end_role)}.")
        if need.get('energy') is not None:
            a = _num(f.get('energy')); t = need['energy']; sim = _abssim(a, t, 0.35)
            acc.add(0.12, sim, f"الطاقة {a:.2f} قريبة من {t:.2f}", f"الطاقة {a:.2f} والمطلوب {t:.2f}")
            if sim < 0.62:
                adj.append(f"عدّل الطاقة من {a:.2f} إلى ~{t:.2f} برفع/خفض الطبقة أو القفلة.")
        shape = need.get('shape')
        if shape:
            sim = _shape_sim(f.get('shape'), shape)
            acc.add(0.16, sim, f"شكل المقتطف {SHAPE_AR.get(f.get('shape'), f.get('shape'))} قريب من {SHAPE_AR.get(shape, shape)}",
                    f"شكل المقتطف {SHAPE_AR.get(f.get('shape'), f.get('shape'))} والمطلوب {SHAPE_AR.get(shape, shape)}")
            if sim < 0.7:
                adj.append(f"عدّل القفزات/قمة المقتطف ليصير شكله {SHAPE_AR.get(shape, shape)}.")
        # ملاحظة دلالية: n_syllables في المقتطف إجمالي كل أسطره. إن حدّد الوكيل n_lines
        # فالمطلوب إجمالي لتلك الأسطر؛ وإن لم يحدّده فالمطلوب لكل سطر (نقارن المتوسط).
        if need.get('n_syllables') is not None:
            total = _int(f.get('n_syllables')) or 0
            nlines_actual = max(1, _int(f.get('n_lines')) or 1)
            t = need['n_syllables']
            if need.get('n_lines') is not None:
                a_eff = total
                unit = 'إجمالي'
                reason_ok = f"إجمالي المقاطع {a_eff} قريب من {t}"
                reason_fb = f"إجمالي المقاطع {a_eff} والمطلوب {t}"
                adj_txt = f"أعد توزيع {t} مقطعًا على {max(1, need['n_lines'])} أسطر من لحمة المقتطف ({a_eff} مقطعًا) بدل نسخ توزيعه."
            else:
                a_eff = total / nlines_actual
                unit = 'لكل سطر'
                reason_ok = f"متوسط المقاطع {a_eff:.1f}/سطر قريب من {t}"
                reason_fb = f"متوسط المقاطع {a_eff:.1f}/سطر والمطلوب {t}"
                adj_txt = (f"أعد توزيع {t} مقطعًا في السطر على لحمة المقتطف "
                           f"(متوسطه {a_eff:.1f}/سطر، إجماليه {total} على {nlines_actual} أسطر) بدل نسخ توزيعه.")
            sim = _rel(a_eff, t, 0.35)
            acc.add(0.22, sim, reason_ok, reason_fb)
            if abs(a_eff - t) > 0.5:
                adj.append(adj_txt)
        if need.get('n_lines') is not None:
            t = need['n_lines']; a = _int(f.get('n_lines')); sim = _abssim(a, t, 2.0)
            acc.add(0.07, sim, f"عدد الأسطر {a} قريب من {t}", f"عدد الأسطر {a} والمطلوب {t}")
            if a != t:
                adj.append(f"خذ منه {t} أسطر فقط/أضف سطرًا من المقتطف المجاور (المقتطف {a} أسطر).")
        if need.get('entry'):
            want = need['entry']; sim = 1.0 if f.get('entry') == want else 0.2
            acc.add(0.06, sim, f"دخوله {ENTRY_AR.get(want, want)}", f"دخوله {ENTRY_AR.get(f.get('entry'), f.get('entry'))} والمطلوب {ENTRY_AR.get(want, want)}")
            if sim < 0.62:
                adj.append(f"أزح بداية المقتطف لتكون {ENTRY_AR.get(want, want)}.")
        if need.get('gap_before_16') is not None:
            t = need['gap_before_16']; a = _num(f.get('gap_before_16')); sim = _abssim(a, t, 8.0)
            acc.add(0.05, sim, f"الفجوة قبله {a:.0f}/16 قريبة من {t:.0f}/16", f"الفجوة قبله {a:.0f}/16 والمطلوب {t:.0f}/16")
            if sim < 0.62:
                adj.append(f"أضف/أزل سكتة قبل المقتطف لتصير الفجوة ~{t:.0f}/16.")
        if need.get('n_melisma') is not None:
            t = need['n_melisma']; a = _int(f.get('n_melisma')); sim = _rel(a, t, 0.55)
            acc.add(0.07, sim, f"المليسما {a} قريبة من {t}", f"المليسما {a} والمطلوب {t}")
            if a != t:
                adj.append(f"أدخل/أخرج مليسما ليصير عددها {t} (حاليًا {a}).")
        if need.get('pattern'):
            have_pat = self.bank.pattern_for(c)
            sim = _pattern_similarity(have_pat, need['pattern'])
            acc.add(0.15, sim, f"نمط الطويل/القصير التقريبي يوافق المطلوب ({sim * 100:.0f}%)",
                    f"نمط الطويل/القصير التقريبي لا يوافق المطلوب إلا {sim * 100:.0f}%")
            if sim < 0.6:
                adj.append("أعد توزيع المقاطع الطويلة/القصيرة على لحمة المقتطف بحسب النبر.")
        live = self.live.phrase_live(f)
        acc.add(0.22, live, f"حيوية المقتطف: مدى {f.get('range_semitones')} نصف تون، قفزات >4 {float(f.get('leap_gt4_share', 0) or 0) * 100:.0f}%، أربطة مازورة {f.get('n_barline_ties')}",
                f"حيوية المقتطف {live * 100:.0f}% (مدى {f.get('range_semitones')})")
        if live < 0.6:
            adj.append("أضف ربطًا عبر المازورة/وسّع المدى قليلًا بعد التكييف.")
        adj.append("غيّر الطبقة/المفتاح والكلمات لتناسب شطرك، ولا تستعمل المقتطف حرفيًا؛ المقتطف وحدة كاملة بلا حد لكل سكور، والنسخ يُفحص بعد الكتابة.")
        return acc.score(), acc.why(), adj[:4], (f.get('role'), f.get('end_role'), f.get('entry'))

    # ---- موتيف ----
    def motif(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        if need.get('n_notes') is not None:
            t = need['n_notes']; a = _int(f.get('n_notes'))
            sim = 1.0 if a == t else (0.5 if abs((a or 0) - t) == 1 else 0.15)
            acc.add(0.28, sim, f"عدد النوتات {a} مطابق", f"عدد النوتات {a} والمطلوب {t}")
            if a != t:
                adj.append(f"أضف/احذف خطوة ليصير الموتيف {t} نوتات (الموتيف {a} نوتات).")
        shape = need.get('shape')
        if shape:
            sim = _shape_sim(f.get('shape'), shape)
            acc.add(0.20, sim, f"شكل الحركة {SHAPE_AR.get(f.get('shape'), f.get('shape'))} قريب من {SHAPE_AR.get(shape, shape)}",
                    f"شكل الحركة {SHAPE_AR.get(f.get('shape'), f.get('shape'))} والمطلوب {SHAPE_AR.get(shape, shape)}")
            if sim < 0.7:
                adj.append(f"اعكس/بدّل خطوة أو الخاتمة ليصير شكل الحركة {SHAPE_AR.get(shape, shape)}.")
        if need.get('has_leap') is not None:
            want = bool(need['has_leap']); has = bool(f.get('has_leap_gt4'))
            sim = 1.0 if want == has else 0.15
            acc.add(0.12, sim, ("فيه قفزة >4" if has else "بلا قفزة >4") + " كما طلبت", f"القفزة الكبيرة: {'نعم' if has else 'لا'} والمطلوب {'نعم' if want else 'لا'}")
            if want != has:
                adj.append("أضف قفزة >4" if want else "استبدل القفزة الكبيرة بخطوة/خطوتين")
        if need.get('repeated') is not None:
            want = bool(need['repeated']); has = bool(f.get('has_repeated_note'))
            sim = 1.0 if want == has else 0.2
            acc.add(0.08, sim, ("فيه نوتة مكررة" if has else "بلا تكرار نغمة") + " كما طلبت", f"تكرار النغمة: {'نعم' if has else 'لا'}")
            if want != has:
                adj.append("كرّر نغمة" if want else "اجعل كل خطوة مختلفة عن سابقتها")
        role = need.get('role')
        if role:
            sim = _has_any_role(f.get('example_roles'), role)
            acc.add(0.15, sim, f"ظهر في دور {ROLE_AR.get(role, role)} (أمثلة البطاقة)", f"أمثلته في أدوار أخرى؛ المطلوب {ROLE_AR.get(role, role)}")
            if sim < 0.7:
                adj.append(f"أعد إدخاله في دور {ROLE_AR.get(role, role)} مع تغيير الدخول/الطبقة.")
        cnt = _num(f.get('count')) or 0.0; nrefs = _num(f.get('n_refs')) or 0.0
        robust = 0.5 * _clamp01(nrefs / 30.0) + 0.5 * _clamp01(cnt / 30.0)
        acc.add(0.12, 0.55 + 0.45 * robust, f"متكرر طبيعيًا: {int(cnt)} مرة في {int(nrefs)} مرجعًا", f"تكراره {int(cnt)} في {int(nrefs)} مرجعًا")
        lead = f"MIDI {f.get('example_midi', '')} خطوات {f.get('steps')} مدد {f.get('durs16')}"
        if f.get('steps'):
            lead = f"خطوات {f.get('steps')} ومدد 1/16 {f.get('durs16')}"
        acc.add(0.05, 1.0, lead, lead)
        adj.append("أعد إدخاله لاحقًا بدخول أو طبقة أو خاتمة مختلفة (لا تكرره حرفيًا).")
        return acc.score(), acc.why(), adj[:4], (f.get('shape'), f.get('has_leap_gt4'))

    # ---- قفلة ----
    def cadence(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        t = need.get('n_notes') if need.get('n_notes') is not None else 3
        a = _int(f.get('n_notes'))
        sim = 1.0 if a == t else (0.5 if abs((a or 0) - t) == 1 else 0.15)
        acc.add(0.15, sim, f"عدد نوتات القفلة {a} مطابق", f"عدد نوتات القفلة {a} والمطلوب {t}")
        if a != t:
            adj.append(f"أضف/احذف نوتة لتكتمل القفلة {t} نوتات.")
        if need.get('end_move'):
            want = need['end_move']; have = _norm_end_dir(f.get('end_move'))
            sim = 1.0 if want == have else 0.15
            acc.add(0.25, sim, f"اتجاه الخاتمة {have or f.get('end_move')} مطابق",
                    f"اتجاه الخاتمة {have or f.get('end_move')} والمطلوب {want}")
            if sim < 0.7:
                adj.append(f"بدّل الدرجة الأخيرة لتنزل/تصعد ({ {'up': 'صعود', 'down': 'هبوط', 'same': 'ثبات'}.get(want, want) }) كما تريد.")
        if need.get('final_long') is not None:
            want = bool(need['final_long']); a = _num(f.get('example_final_long_share')) or 0.0
            sim = a if want else 1.0 - a
            acc.add(0.12, sim, f"نسبة إطالة النوتة الأخيرة {a * 100:.0f}%" + (" كما تريد" if want else ""),
                    f"إطالة النوتة الأخيرة {a * 100:.0f}% والمطلوب {'إطالة' if want else 'عدم إطالة'}")
            if sim < 0.62:
                adj.append("أطل النوتة الأخيرة (≥1.5× وسيط السطر)" if want else "قصّر النوتة الأخيرة")
        if need.get('melisma_end') is not None:
            want = bool(need['melisma_end']); a = _num(f.get('example_melisma_end_share')) or 0.0
            sim = a if want else 1.0 - a
            acc.add(0.10, sim, f"نهاية مليسما في {a * 100:.0f}% من الأمثلة" + (" كما تريد" if want else ""),
                    f"نهاية المليسما {a * 100:.0f}% والمطلوب {'مليسما' if want else 'بلا مليسما'}")
            if sim < 0.62:
                adj.append("حوّل النهاية إلى مليسما" if want else "افصل النهاية إلى نوتات/مقطع واحد")
        if need.get('role'):
            sim = _has_any_role(f.get('example_roles'), need['role'])
            acc.add(0.20, sim, f"تظهر في دور {ROLE_AR.get(need['role'], need['role'])}", f"أمثلتها في أدوار أخرى؛ المطلوب {ROLE_AR.get(need['role'], need['role'])}")
            if sim < 0.7:
                adj.append(f"استعملها في دور {ROLE_AR.get(need['role'], need['role'])} مع ضبط طول النوتة الأخيرة.")
        steps = f.get('steps') or []
        settle = 1.0 if (steps and any(int(s) != 0 for s in steps)) else 0.45
        acc.add(0.08, settle, f"خطوات القفلة {steps} (فيها حركة/استقرار)", f"خطوات القفلة {steps}")
        cnt = _num(f.get('count')) or 0.0; nrefs = _num(f.get('n_refs')) or 0.0
        robust = 0.5 * _clamp01(nrefs / 30.0) + 0.5 * _clamp01(cnt / 40.0)
        acc.add(0.10, 0.55 + 0.45 * robust, f"قفلة متكررة طبيعيًا: {int(cnt)} مرة في {int(nrefs)} مرجعًا", f"تكرارها {int(cnt)} في {int(nrefs)} مرجعًا")
        adj.append("بدّل الدرجة الأخيرة أو أطلها/قصّرها حسب موضع السطر، ولا تجعل كل القفلات على درجة واحدة.")
        return acc.score(), acc.why(), adj[:4], tuple(steps)

    # ---- مليسما ----
    def melisma(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        pos = need.get('position')
        if pos:
            have = _norm_position(f.get('position'))
            sim = 1.0 if have == pos else 0.15
            acc.add(0.25, sim, f"الموضع {POSITION_AR.get(have, have)} مطابق", f"الموضع {POSITION_AR.get(have, have)} والمطلوب {POSITION_AR.get(pos, pos)}")
            if sim < 0.7:
                adj.append(f"انقل المليسما من موضع {POSITION_AR.get(have, have)} إلى {POSITION_AR.get(pos, pos)}.")
        if need.get('n_notes') is not None:
            t = need['n_notes']; a = _int(f.get('n_notes'))
            sim = 1.0 if a == t else (0.5 if abs((a or 0) - t) == 1 else 0.15)
            acc.add(0.20, sim, f"عدد نوتات المليسما {a} مطابق", f"عدد نوتات المليسما {a} والمطلوب {t}")
            if a != t:
                adj.append(f"قصّر/مدّد الزخرفة لتصير {t} نوتات (حاليًا {a}).")
        shape = need.get('shape')
        if shape:
            sim = _shape_sim(f.get('shape'), shape)
            acc.add(0.20, sim, f"شكل الزخرفة {SHAPE_AR.get(f.get('shape'), f.get('shape'))} قريب من {SHAPE_AR.get(shape, shape)}",
                    f"شكل الزخرفة {SHAPE_AR.get(f.get('shape'), f.get('shape'))} والمطلوب {SHAPE_AR.get(shape, shape)}")
            if sim < 0.7:
                adj.append(f"غيّر اتجاه الزخرفة ليصير {SHAPE_AR.get(shape, shape)}.")
        if need.get('role'):
            sim = _has_any_role(f.get('example_roles'), need['role'])
            acc.add(0.15, sim, f"تظهر في دور {ROLE_AR.get(need['role'], need['role'])}", f"أمثلتها في أدوار أخرى؛ المطلوب {ROLE_AR.get(need['role'], need['role'])}")
            if sim < 0.7:
                adj.append(f"استعملها في دور {ROLE_AR.get(need['role'], need['role'])} مع تغيير المقطع الحامل.")
        rng = _num(f.get('range_semitones')) or 0.0
        acc.add(0.08, _clamp01(rng / 6.0), f"مدى الزخرفة {rng} نصف تون (زخرفة واضحة)", f"مدى الزخرفة {rng} نصف تون")
        cnt = _num(f.get('count')) or 0.0; nrefs = _num(f.get('n_refs')) or 0.0
        robust = 0.5 * _clamp01(nrefs / 30.0) + 0.5 * _clamp01(cnt / 30.0)
        acc.add(0.12, 0.55 + 0.45 * robust, f"زخرفة متكررة طبيعيًا: {int(cnt)} مرة في {int(nrefs)} مرجعًا", f"تكرارها {int(cnt)} في {int(nrefs)} مرجعًا")
        lead = f"مليسما {POSITION_AR.get(f.get('position'), f.get('position'))} خطوات {f.get('steps')} مدد {f.get('durs16')}"
        acc.add(0.04, 1.0, lead, lead)
        adj.append("بدّل المقطع الحامل وموضع الزخرفة داخل الجملة، وأبقِها حيث يخدم المدّ المعنى.")
        return acc.score(), acc.why(), adj[:4], (f.get('position'), f.get('shape'))

    # ---- نَفَس ----
    def breath(self, c, need):
        f = c.get('features') or {}
        acc = _Acc()
        adj = []
        cat = _norm_category(f.get('category'))
        if need.get('category'):
            want = need['category']; sim = 1.0 if cat == want else 0.15
            acc.add(0.35, sim, f"الفئة {CATEGORY_AR.get(cat, cat)} مطابقة", f"الفئة {CATEGORY_AR.get(cat, cat)} والمطلوب {CATEGORY_AR.get(want, want)}")
            if sim < 0.7:
                adj.append(f"عدّل طول السكتة لتصير {CATEGORY_AR.get(want, want)} (البطاقة {CATEGORY_AR.get(cat, cat)}).")
        if need.get('gap_beats') is not None:
            t = need['gap_beats']; a = _num(f.get('gap_beats_median')) or 0.0
            sim = _abssim(a, t, max(0.5, t * 0.75))
            acc.add(0.30, sim, f"وسيط الفجوة {a} ضربة قريب من {t}", f"وسيط الفجوة {a} ضربة والمطلوب {t}")
            if sim < 0.62:
                adj.append(f"أطل/قصّر الفجوة بين الجملتين لتقترب من {t} ضربة (الوسيط {a}).")
        if need.get('next_entry'):
            want = need['next_entry']; have = _norm_entry(f.get('next_entry'))
            sim = 1.0 if have == want else 0.2
            acc.add(0.15, sim, f"الجملة التالية تدخل {ENTRY_AR.get(want, want)}", f"مدخل الجملة التالية {ENTRY_AR.get(have, have)} والمطلوب {ENTRY_AR.get(want, want)}")
            if sim < 0.62:
                adj.append(f"أزح مطلع الجملة التالية ليكون {ENTRY_AR.get(want, want)}.")
        if need.get('role'):
            # بطاقات النَّفَس المجمّعة لا تحمل الأدوار؛ نعطي درجة محايدة بدل ادعاء تطابق
            acc.add(0.08, 0.5, None, f"دور الجملة التالية: {ROLE_AR.get(need['role'], need['role'])} (اختر الموضع المناسب بنفسك).")
        cnt = _num(f.get('count')) or 0.0; nrefs = _num(f.get('n_refs')) or 0.0
        robust = 0.5 * _clamp01(nrefs / 60.0) + 0.5 * _clamp01(cnt / 250.0)
        acc.add(0.10, 0.45 + 0.55 * robust, f"نمط شائع طبيعيًا: {int(cnt)} مرة في {int(nrefs)} مرجعًا", f"تكراره {int(cnt)} في {int(nrefs)} مرجعًا")
        acc.add(0.05, 1.0, f"الفجوة: وسيط {f.get('gap_beats_median')} ضربة (المدى {f.get('gap_beats_min')}–{f.get('gap_beats_max')})",
                f"الفجوة: وسيط {f.get('gap_beats_median')} ضربة")
        if cat == 'legato':
            adj.append("الفجوة صفرية (legato)؛ التصق بالجملة التالية أو أضف سكتة قصيرة إن أردت نَفَسًا.")
        elif cat == 'break':
            adj.append("فجوة طويلة (فاصل)؛ قصّرها إذا كان المعنى يريد وصل الجملتين.")
        else:
            adj.append("أطل/قصّر الفجوة حسب المعنى، وأزح مطلع الجملة التالية إن تكرر على أول المازورة.")
        return acc.score(), acc.why(), adj[:4], cat

    # ---- fast numeric paths (same weights/order as full scorers; no strings) ----
    def rhythm_template_fast(self, c, need):
        f = c.get('features') or {}
        acc = _FastAcc()
        tmpl = f.get('template') or []
        meter = f.get('meter')
        if need.get('meter'):
            want = str(need['meter'])
            sim = 1.0 if str(meter) == want else 0.25
            acc.add(0.20, sim)
        bn = need.get('bar_notes')
        if bn is not None:
            sim = _rel(f.get('n_notes'), bn, 0.5)
            acc.add(0.22, sim)
        entry = need.get('entry')
        off = _num(f.get('offbeat_onset_share')) or 0.0
        if entry:
            if entry == 'offbeat':
                sim = _clamp01(off / 0.65)
            else:
                sim = _clamp01(1.0 - off)
            acc.add(0.20, sim)
        n_notes = _int(f.get('n_notes')) or len(tmpl) or 1
        n_uniq = len(set(tmpl))
        richness = _clamp01(n_notes / 5.0) * (0.5 + 0.5 * _clamp01(n_uniq / 2.0))
        q_off = _clamp01(1.0 - abs(off - 0.58) / 0.50)
        cnt = _num(f.get('count')) or 1.0
        q_freq = _clamp01(1.0 - math.log1p(cnt) / math.log1p(600.0))
        live = 0.50 * richness + 0.32 * q_off + 0.18 * q_freq
        acc.add(0.48, live)
        return acc.score(), tuple(tmpl)

    def contour_fast(self, c, need):
        f = c.get('features') or {}
        acc = _FastAcc()
        role = need.get('role')
        if role:
            acc.add(0.25, _role_sim(f.get('role'), role))
        if need.get('energy') is not None:
            a = _num(f.get('energy'))
            acc.add(0.12, _abssim(a, need['energy'], 0.35))
        shape = need.get('shape')
        if shape:
            acc.add(0.22, _shape_sim(f.get('shape'), shape))
        if need.get('n_syllables') is not None:
            sim = _rel(_int(f.get('n_syllables')), need['n_syllables'], 0.35)
            acc.add(0.22, sim)
        elif need.get('n_notes') is not None:
            sim = _rel(_int(f.get('n_notes')), need['n_notes'], 0.35)
            acc.add(0.18, sim)
        if need.get('n_melisma') is not None:
            sim = _rel(_int(f.get('n_melisma')), need['n_melisma'], 0.55)
            acc.add(0.08, sim)
        if need.get('pattern'):
            have_pat = self.bank.pattern_for(c)
            acc.add(0.15, _pattern_similarity(have_pat, need['pattern']))
        if need.get('entry'):
            want = need['entry']
            sim = 1.0 if f.get('entry') == want else 0.2
            acc.add(0.10, sim)
        if need.get('gap_before_16') is not None:
            t = need['gap_before_16']
            a = _num(f.get('gap_before_16'))
            acc.add(0.06, _abssim(a, t, 6.0))
        if need.get('steps'):
            want_steps = [int(x) for x in need['steps'] if _int(x) is not None]
            have = list(f.get('steps') or [])
            if want_steps and have:
                m = min(len(want_steps), len(have))
                a = sum(1 for i in range(m) if (want_steps[i] > 0) == (have[i] > 0))
                acc.add(0.12, a / max(1, len(want_steps)))
        if need.get('leap_gt4_share') is not None:
            t = need['leap_gt4_share']
            a = _num(f.get('leap_gt4_share'))
            acc.add(0.12, _abssim(a, t, 0.06))
        if need.get('range_semitones') is not None:
            t = need['range_semitones']
            a = _num(f.get('range_semitones'))
            acc.add(0.14, _rel(a, t, 0.30))
        cid = c.get('id')
        live = self._live_contour_cache.get(cid) if cid is not None else None
        if live is None:
            live = self.live.contour_live(f)
            if cid is not None:
                self._live_contour_cache[cid] = live
        acc.add(0.25, live)
        acc.add(0.04, 1.0)
        return acc.score(), (f.get('shape'), f.get('entry'))

    def phrase_fast(self, c, need):
        f = c.get('features') or {}
        acc = _FastAcc()
        role = need.get('role')
        if role:
            acc.add(0.20, _role_sim(f.get('role'), role))
            end_role = need.get('end_role') or role
            acc.add(0.10, _role_sim(f.get('end_role'), end_role))
        if need.get('energy') is not None:
            a = _num(f.get('energy'))
            acc.add(0.12, _abssim(a, need['energy'], 0.35))
        shape = need.get('shape')
        if shape:
            acc.add(0.16, _shape_sim(f.get('shape'), shape))
        if need.get('n_syllables') is not None:
            total = _int(f.get('n_syllables')) or 0
            nlines_actual = max(1, _int(f.get('n_lines')) or 1)
            t = need['n_syllables']
            a_eff = total if need.get('n_lines') is not None else total / nlines_actual
            acc.add(0.22, _rel(a_eff, t, 0.35))
        if need.get('n_lines') is not None:
            t = need['n_lines']
            a = _int(f.get('n_lines'))
            acc.add(0.07, _abssim(a, t, 2.0))
        if need.get('entry'):
            want = need['entry']
            sim = 1.0 if f.get('entry') == want else 0.2
            acc.add(0.06, sim)
        if need.get('gap_before_16') is not None:
            t = need['gap_before_16']
            a = _num(f.get('gap_before_16'))
            acc.add(0.05, _abssim(a, t, 8.0))
        if need.get('n_melisma') is not None:
            t = need['n_melisma']
            a = _int(f.get('n_melisma'))
            acc.add(0.07, _rel(a, t, 0.55))
        if need.get('pattern'):
            have_pat = self.bank.pattern_for(c)
            acc.add(0.15, _pattern_similarity(have_pat, need['pattern']))
        cid = c.get('id')
        live = self._live_phrase_cache.get(cid) if cid is not None else None
        if live is None:
            live = self.live.phrase_live(f)
            if cid is not None:
                self._live_phrase_cache[cid] = live
        acc.add(0.22, live)
        return acc.score(), (f.get('role'), f.get('end_role'), f.get('entry'))

    def cadence_fast(self, c, need):
        f = c.get('features') or {}
        acc = _FastAcc()
        t = need.get('n_notes') if need.get('n_notes') is not None else 3
        a = _int(f.get('n_notes'))
        sim = 1.0 if a == t else (0.5 if abs((a or 0) - t) == 1 else 0.15)
        acc.add(0.15, sim)
        if need.get('end_move'):
            want = need['end_move']
            have = _norm_end_dir(f.get('end_move'))
            sim = 1.0 if want == have else 0.15
            acc.add(0.25, sim)
        if need.get('final_long') is not None:
            want = bool(need['final_long'])
            a = _num(f.get('example_final_long_share')) or 0.0
            sim = a if want else 1.0 - a
            acc.add(0.12, sim)
        if need.get('melisma_end') is not None:
            want = bool(need['melisma_end'])
            a = _num(f.get('example_melisma_end_share')) or 0.0
            sim = a if want else 1.0 - a
            acc.add(0.10, sim)
        if need.get('role'):
            sim = _has_any_role(f.get('example_roles'), need['role'])
            acc.add(0.20, sim)
        steps = f.get('steps') or []
        settle = 1.0 if (steps and any(int(s) != 0 for s in steps)) else 0.45
        acc.add(0.08, settle)
        cnt = _num(f.get('count')) or 0.0
        nrefs = _num(f.get('n_refs')) or 0.0
        robust = 0.5 * _clamp01(nrefs / 30.0) + 0.5 * _clamp01(cnt / 40.0)
        acc.add(0.10, 0.55 + 0.45 * robust)
        return acc.score(), tuple(steps)


# ---------------------------------------------------------------------------
# 6) الاسترجاع: فلترة، عقوبات، تنويع، اختيار
# ---------------------------------------------------------------------------
_SCORE_SKIP_KEYS = {
    'used', 'seen', 'top', 'split', 'exact_len', 'tiers', 'exclude_refs', 'exclude_groups',
    'avoid_templates', 'ledger', 'score_id', 'include', 'maqam', 'mood', 'diverse',
    'avoid_same_end', 'positive_gap_only', 'pool_top', 'context', 'warnings', 'locations',
}


def _freeze_need_value(v):
    if isinstance(v, dict):
        return tuple(sorted((str(k), _freeze_need_value(x)) for k, x in v.items()))
    if isinstance(v, (list, tuple)):
        return tuple(_freeze_need_value(x) for x in v)
    if isinstance(v, set):
        return tuple(sorted((_freeze_need_value(x) for x in v), key=repr))
    return v


def _need_score_signature(need: dict):
    return tuple(sorted(
        (str(k), _freeze_need_value(v))
        for k, v in need.items()
        if not str(k).startswith('_') and k not in _SCORE_SKIP_KEYS
    ))


class Librarian:
    def __init__(self, bank: Bank):
        self.bank = bank
        self.scorer = Scorer(bank)
        self._tier_ok_cache: dict[tuple, bool] = {}
        self._score_cache: OrderedDict = OrderedDict()

    def _excluded(self, c, need, used_info) -> bool:
        ref = c.get('ref')
        group = self.bank.ref_group.get(ref)
        if ref in (need.get('_exclude_refs') if need.get('_exclude_refs') is not None
                   else set(need.get('exclude_refs') or [])):
            return True
        if group and group in (need.get('_exclude_groups') if need.get('_exclude_groups') is not None
                               else set(need.get('exclude_groups') or [])):
            return True
        return False

    def _hard_filter(self, c, unit_type, need) -> bool:
        f = c.get('features') or {}
        allowed_tiers = need.get('tiers')
        strict_c = not (allowed_tiers and 'C' in allowed_tiers)
        ck = (unit_type, c.get('id') or id(c), strict_c)
        ok = self._tier_ok_cache.get(ck)
        if ok is None:
            ok = tier_allowed(unit_type, c.get('tier'), f, card=c, strict_c=strict_c)
            self._tier_ok_cache[ck] = ok
        if not ok:
            return False
        if allowed_tiers and str(c.get('tier', 'A')).upper() not in allowed_tiers:
            return False
        if need.get('exact_len'):
            if unit_type == 'rhythm_template' and need.get('line_notes') is not None:
                actual = _int(f.get('n_notes'))
                if actual is None:
                    actual = len(f.get('template') or [])
                if actual != need['line_notes']:
                    return False
            elif unit_type == 'contour' and need.get('n_notes') is not None:
                actual = _int(f.get('n_notes'))
                if actual is None:
                    actual = len(f.get('steps') or []) + 1
                if actual != need['n_notes']:
                    return False
        if unit_type == 'cadence' and need.get('avoid_same_end') and _norm_end_dir(f.get('end_move')) == 'same':
            return False
        if unit_type == 'breath' and need.get('positive_gap_only') and _norm_category(f.get('category')) == 'legato':
            return False
        if unit_type == 'instrument_phrase':
            if need.get('n_bars') is not None and _int(f.get('n_bars')) != need['n_bars']:
                return False
            if need.get('max_bars') is not None and (_int(f.get('n_bars')) or 0) > need['max_bars']:
                return False
        return True

    def _score_card(self, c, unit_type, need):
        fn = getattr(self.scorer, unit_type)
        base, why, adjust, div_key = fn(c, need)
        return _clamp01(base), list(why), list(adjust), div_key

    def _score_card_fast(self, c, unit_type, need):
        fn = getattr(self.scorer, f'{unit_type}_fast', None)
        if fn is None:
            return self._score_card(c, unit_type, need) + (False,)
        base, div_key = fn(c, need)
        return _clamp01(base), [], [], div_key, True

    def _reuse_penalty(self, c, unit_type, need, used_info):
        f = c.get('features') or {}
        ref = c.get('ref')
        group = self.bank.ref_group.get(ref)
        cid = c.get('id')
        pen = 0.0
        flags = []
        seen_info = need.get('_seen_info') or {}
        seen_ids = seen_info.get('card_ids')
        if seen_ids is None:
            seen_ids = {x.get('id') for x in seen_info.get('cards', [])}
        used_ids = used_info.get('card_ids')
        if used_ids is None:
            used_ids = {x.get('id') for x in used_info['cards']}
        if cid in used_ids:
            pen += 0.60
            flags.append('card_used')
        else:
            if cid in seen_ids:
                pen += 0.45
                flags.append('card_seen')
            elif ref and ref in used_info['refs']:
                pen += 0.12
                flags.append('source_used')
            elif group and group in used_info['groups']:
                pen += 0.07
                flags.append('poem_group_used')
        if cid in (need.get('_ledger_ids') or set()) and 'card_used' not in flags:
            pen += 0.35
            if 'ledger_used' not in flags:
                flags.append('ledger_used')
        if unit_type == 'rhythm_template':
            tmpl = f.get('template')
            if tmpl and tuple(tmpl) in used_info['templates']:
                pen += 0.40
                if 'template_used' not in flags:
                    flags.append('template_used')
            if tmpl and tuple(tmpl) in (seen_info.get('templates') or set()):
                pen += 0.40
                if 'template_used' not in flags and 'template_seen' not in flags:
                    flags.append('template_seen')
        # قوالب إضافية يمرّرها الوكيل صراحة (تُحضّر مرة واحدة في التطبيع)
        if unit_type == 'rhythm_template':
            extra_set = need.get('_avoid_template_set') or set()
            tt = tuple(f.get('template') or [])
            if tt in extra_set:
                pen += 0.40
                if 'template_used' not in flags:
                    flags.append('template_used')
        return pen, flags

    def _select(self, candidates, k, unit_type, selected_ids):
        """اختيار جشع مع عقوبة تنويع داخل الاستجابة (مصدر/مجموعة/قالب)."""
        selected = []
        remaining = list(candidates)
        # عقوبات التنويع حسب النوع (قالب الإيقاع أهمها)
        key_w = {'rhythm_template': 0.13, 'cadence': 0.10, 'breath': 0.14, 'phrase': 0.06,
                 'contour': 0.05, 'motif': 0.06, 'melisma': 0.08, 'blueprint': 0.08}.get(unit_type, 0.07)
        while remaining and len(selected) < k:
            best_i = None
            best_key = None
            for i, cand in enumerate(remaining):
                div_pen = 0.0
                for s in selected:
                    if cand['_ref'] and cand['_ref'] == s['_ref']:
                        div_pen += 0.10
                    elif cand['_group'] and cand['_group'] == s['_group']:
                        div_pen += 0.07
                    if cand['_div_key'] == s['_div_key']:
                        div_pen += key_w
                final = cand['_adjusted'] - div_pen
                key = (final, -cand['_order'])
                if best_key is None or key > best_key:
                    best_key = key
                    best_i = i
            cand = remaining.pop(best_i)
            # احسب العقوبة النهائية للعرض
            div_pen = 0.0
            for s in selected:
                if cand['_ref'] and cand['_ref'] == s['_ref']:
                    div_pen += 0.10
                elif cand['_group'] and cand['_group'] == s['_group']:
                    div_pen += 0.07
                if cand['_div_key'] == s['_div_key']:
                    div_pen += key_w
            cand['_div_penalty'] = round(div_pen, 4)
            cand['score'] = round(max(0.0, cand['_adjusted'] - div_pen), 3)
            selected.append(cand)
        return selected

    def _select_diverse(self, pool, k: int) -> list[dict]:
        """اختيار بلا ترتيب درجات: يفضّل الأقوى ثم يباعد بين المرشحين في النمط/الدخول/الشكل/المصدر."""
        def attrs(p):
            c = p['_card']
            f = c.get('features') or {}
            return (p.get('_pattern') or self.bank.pattern_for(c),
                    str(f.get('entry') or ''), str(f.get('shape') or ''),
                    str(c.get('ref') or ''))
        def dist(a, b):
            return sum(1 for x, y in zip(attrs(a), attrs(b)) if x != y)
        selected = []
        remaining = sorted(pool, key=lambda p: (-p['_adjusted'], p['_order']))
        while remaining and len(selected) < k:
            if not selected:
                pick = remaining.pop(0)
            else:
                scored = []
                for i, cand in enumerate(remaining):
                    mind = min(dist(cand, s) for s in selected)
                    scored.append((mind, cand['_adjusted'] - cand['_order'] * 1e-9, -i, i, cand))
                best = max(scored, key=lambda x: (x[0] >= 2, x[0], x[1]))
                if best[0] == 0:
                    # لا يوجد مرشح مختلف فعلًا: لا نكرر الشكل نفسه
                    break
                pick = remaining.pop(best[3])
            selected.append(pick)
        return selected

    def group(self, unit_type: str, need: dict, top: int, used_info: dict, query_index: int = 0) -> dict:
        if unit_type == 'instrument_phrase':
            self.bank.ensure_instrument_cards()
        used_ids = used_info.get('card_ids') or {x.get('id') for x in used_info['cards']}
        group = {
            'unit_type': unit_type,
            'target_count': top,
            'candidates': [],
        }
        if unit_type == 'phrase':
            # v0.6.0: no per-score phrase cap; phrases are the main plan unit.
            used_cnt = len(used_info['phrase_ids'])
            group['used_phrase_count'] = used_cnt
        pool = []
        order = 0
        score_cache = None
        if unit_type in ('rhythm_template', 'contour'):
            cache_key = (unit_type, _need_score_signature(need))
            score_cache = self._score_cache.get(cache_key)
            if score_cache is None:
                score_cache = {}
                self._score_cache[cache_key] = score_cache
                self._score_cache.move_to_end(cache_key)
                while len(self._score_cache) > 8:
                    self._score_cache.popitem(last=False)
            else:
                self._score_cache.move_to_end(cache_key)
        cards = self.bank.by_type.get(unit_type, [])
        if need.get('_seed') is not None:
            cards = list(cards)
            random.Random(str(need.get('_seed'))).shuffle(cards)
        for c in cards:
            if self._excluded(c, need, used_info) or not self._hard_filter(c, unit_type, need):
                continue
            cid = c.get('id')
            cached = score_cache.get(cid) if (score_cache is not None and cid is not None) else None
            if cached is not None:
                base, div_key = cached
                why, adjust, is_fast = [], [], True
            else:
                base, why, adjust, div_key, is_fast = self._score_card_fast(c, unit_type, need)
                if score_cache is not None and cid is not None:
                    score_cache[cid] = (base, div_key)
            pen, flags = self._reuse_penalty(c, unit_type, need, used_info)
            adjusted = base - pen
            if flags and not is_fast:
                # وضّح سبب خفض الوزن في الأسباب
                if 'template_used' in flags:
                    why.append('قالب الإيقاع مستعمل سابقًا في السكور — خُفّض وزنه')
                elif 'template_seen' in flags:
                    why.append('قالب الإيقاع ظهر في طلب سابق — خُفّض وزنه')
                elif 'card_used' in flags:
                    why.append('البطاقة مستعملة سابقًا — خُفّض وزنها')
                elif 'card_seen' in flags:
                    why.append('البطاقة عُرضت سابقًا — خُفّض وزنها')
                elif 'source_used' in flags:
                    why.append('من نفس المرجع المستعمل — خُفّض وزنه قليلًا')
                elif 'poem_group_used' in flags:
                    why.append('من نفس القصيدة المستعملة — خُفّض وزنه قليلًا')
                if 'ledger_used' in flags:
                    why.append('البطاقة مستعملة في جلسة سابقة (السجل المحلي) — خُفّض وزنها')
            pool.append({
                '_card': c, '_base': base, '_adjusted': adjusted, '_penalty': pen, '_flags': flags,
                '_ref': c.get('ref'), '_group': self.bank.ref_group.get(c.get('ref')),
                '_div_key': div_key, '_why': why, '_adjust': adjust, '_order': order,
                '_fast': is_fast,
            })
            order += 1
        if not pool:
            group['note'] = 'لا توجد بطاقات مطابقة للشروط في البنك الحالي.'
            return group
        k = min(top, len(pool))
        if need.get('diverse') and unit_type in ('contour', 'phrase'):
            picked = self._select_diverse(pool, k)
            group['mode'] = 'diverse_unranked'
        else:
            picked = self._select(pool, k, unit_type, None)
        out = []
        for p in picked:
            c = p['_card']
            if p.get('_fast'):
                # Full reasons are needed only for the displayed shortlist.
                # Recompute them with the original scorer; keep fast score/order.
                _base2, why, adjust, _div2 = self._score_card(c, unit_type, need)
                p['_why'] = why
                p['_adjust'] = adjust
                flags = p.get('_flags') or []
                if flags:
                    if 'template_used' in flags:
                        p['_why'].append('قالب الإيقاع مستعمل سابقًا في السكور — خُفّض وزنه')
                    elif 'template_seen' in flags:
                        p['_why'].append('قالب الإيقاع ظهر في طلب سابق — خُفّض وزنه')
                    elif 'card_used' in flags:
                        p['_why'].append('البطاقة مستعملة سابقًا — خُفّض وزنها')
                    elif 'card_seen' in flags:
                        p['_why'].append('البطاقة عُرضت سابقًا — خُفّض وزنها')
                    elif 'source_used' in flags:
                        p['_why'].append('من نفس المرجع المستعمل — خُفّض وزنه قليلًا')
                    elif 'poem_group_used' in flags:
                        p['_why'].append('من نفس القصيدة المستعملة — خُفّض وزنه قليلًا')
                    if 'ledger_used' in flags:
                        p['_why'].append('البطاقة مستعملة في جلسة سابقة (السجل المحلي) — خُفّض وزنها')
            cand = self._public_card(c, p, unit_type, need)
            if need.get('diverse') and unit_type in ('contour', 'phrase'):
                why_txt = '؛ '.join(cand.get('why') or [])[:220]
                cand.pop('score', None)
                cand.pop('fit_score', None)
                cand['reason'] = why_txt or 'مرشح مختلف في النمط/الدخول/الشكل/المصدر.'
                cand['pattern'] = self.bank.pattern_for(c)
            out.append(cand)
        group['candidates'] = out
        group['n_eligible'] = len(pool)
        if len(out) < top:
            group['note'] = f'المتاح بعد الشروط {len(out)} بطاقات فقط (المطلوب {top}).'
        if unit_type == 'phrase':
            group['note'] = (group.get('note', '') + ' المقتطف وحدة أساسية: كيّفه وأعد كتابة كلماته بأمانة، والنسخ يُفحص بعد الكتابة.').strip()
        return group

    def _public_card(self, c, p, unit_type, need) -> dict:
        f = c.get('features') or {}
        pub_f = {}
        for key in FEATURE_KEYS.get(unit_type, []):
            if key in f:
                val = f[key]
                if unit_type == 'rhythm_template' and key == 'typical_rest_patterns' and isinstance(val, list):
                    val = val[:2]
                pub_f[key] = val
        if unit_type == 'blueprint':
            secs = self.bank.blueprint_sections.get(c.get('id'))
            if secs:
                pub_f['sections'] = secs
        if unit_type in ('motif', 'cadence', 'melisma') and 'example_roles' in pub_f and isinstance(pub_f['example_roles'], list):
            pub_f['example_roles'] = pub_f['example_roles'][:8]
        why = list(p['_why'])[:4]
        # أضف المصدر/الطبقة في سبب واحد قصير إن لم يكن موجودًا
        tier = str(c.get('tier', 'A')).upper()
        out = {
            'id': c.get('id'),
            'unit_type': unit_type,
            'tier': tier,
            'tier_label': _tier_label(tier),
            'ref': c.get('ref'),
            'pkl_row': c.get('pkl_row'),
            'lines': c.get('lines'),
            'score': round(max(0.0, p['_adjusted']), 3),
            'fit_score': round(p['_base'], 3),
            'why': why,
            'adjust': p['_adjust'][:4],
            'adaptation_handles': list(c.get('adaptation_handles') or []),
            'features': pub_f,
            'excerpt': c.get('excerpt'),
            'used_before': bool(p['_flags']),
            'reuse_flags': list(p['_flags']),
            'reuse_penalty': round(p['_penalty'], 3),
        }
        if unit_type == 'instrument_phrase':
            out['video_id'] = c.get('video_id')
            out['sources'] = c.get('sources')
        return out

    def _need_uses_instrument(self, n: dict) -> bool:
        if n.get('type') == 'instrument':
            return True
        if n.get('type') == 'batch':
            for item in n.get('needs') or []:
                if isinstance(item, dict):
                    try:
                        if _norm_need_type(item.get('type') or 'line') == 'instrument':
                            return True
                    except NeedError:
                        pass
        for key in ('used', 'seen'):
            for x in n.get(key) or []:
                if str(x).startswith('ip:'):
                    return True
        return False

    def retrieve(self, need: dict, top_override=None, top_max=TOP_MAX) -> dict:
        n = normalize_need(need, top_override=top_override, top_max=top_max)
        split = n['split']
        if split != self.bank.split:
            raise NeedError(f'البنك محمّل على split={self.bank.split} والطلب split={split}.')
        top = n['top']
        if self._need_uses_instrument(n):
            self.bank.ensure_instrument_cards()
        used_info = self.bank.used_info(n['used'])
        n['_seen_info'] = self.bank.used_info(n.get('seen') or [])
        used_cnt = len(used_info['phrase_ids'])
        notes = []
        n['_ledger_ids'] = set()
        if n.get('ledger'):
            try:
                import usage_log  # noqa: E402
                entries = usage_log.load_ledger(n['ledger'])
                n['_ledger_ids'] = usage_log.recent_card_ids(
                    entries, exclude_score=n.get('score_id'))
                notes.append(f"السجل المحلي {n['ledger']}: {len(entries)} سجل؛ "
                             f"{len(n['_ledger_ids'])} بطاقة مستعملة سابقًا خُفّض وزنها.")
            except OSError as exc:
                notes.append(f'تعذّر قراءة السجل المحلي: {exc}')
        if n.get('maqam'):
            notes.append('المقام غير مفهرس في البنك (الفهرس بالمزايا فقط)؛ استخدم check.py --maqam للملاحظة الناعمة.')
        if n.get('mood') is not None:
            notes.append('المزاج يُترجم إلى role/energy/entry هنا ولا يُفهرس كعمود مستقل.')
        if n['_top_clamped']:
            label = f'{TOP_MIN}–{top_max}' if top_max != TOP_MAX else f'{TOP_MIN}–{TOP_MAX}'
            notes.append(f"حُصر top في {label} (طُلب {n.get('_top_orig')}).")
        if split == 'build':
            notes.append('الاسترجاع من مجموعة البناء فقط (بدون المراجع المحجوزة).')
        if used_info['unknown']:
            notes.append(f"معرّفات مستعملة غير موجودة في البنك (تُجوهلت): {used_info['unknown'][:5]}.")

        req = n['type']
        if req == 'batch':
            return self._retrieve_batch(n, used_info, notes)
        result_groups = []
        if req == 'repair':
            return self._retrieve_repair(n, used_info, notes, top_override=top_override)
        if req == 'line':
            include = list(n.get('include') or [])
            extras = include[:max(0, top - 2)]
            quotas: Counter = Counter()
            if extras:
                quotas['rhythm_template'] = 1
                quotas['contour'] = 1
                for x in extras:
                    quotas[x] += 1
                fill = ['rhythm_template', 'contour']
                i = 0
                while sum(quotas.values()) < top:
                    quotas[fill[i % 2]] += 1
                    i += 1
            else:
                quotas['rhythm_template'] = (top + 1) // 2
                quotas['contour'] = top - quotas['rhythm_template']
            # رتّب المجموعات: rhythm ثم contour ثم الإضافات
            order = ['rhythm_template', 'contour'] + [x for x in extras if x not in ('rhythm_template', 'contour')]
            need_for_groups = dict(n)
            if 'phrase' in extras:
                need_for_groups['_line_with_include'] = True
            for ut in order:
                k = int(quotas.get(ut, 0))
                if k <= 0:
                    continue
                g = self.group(ut, need_for_groups, k, used_info)
                g['role_in_request'] = 'أساسي' if ut in ('rhythm_template', 'contour') else 'إضافة'
                result_groups.append(g)
            if 'phrase' in extras:
                notes.append('المقتطف وحدة أساسية ضمن طلب السطر؛ كيّفه وأعد صياغة كلماته.')
        elif req == 'instrument':
            g = self.group('instrument_phrase', n, top, used_info)
            result_groups.append(g)
            notes.append('بطاقات الآلة خط أحادي اختياري بين الأسطر (مقدمة/فاصل/خاتمة/ردّ)؛ لا مصاحبة متزامنة ولا إلزام، والسكتات تبقى خيارًا صحيحًا.')
        else:
            g = self.group(req, n, top, used_info)
            result_groups.append(g)
            if req == 'phrase':
                pass  # budget داخل المجموعة
        n_cards = sum(len(g.get('candidates') or []) for g in result_groups)
        return self._response(n, result_groups, notes, 'ok', n_cards, used_info)

    def _retrieve_batch(self, n: dict, used_info: dict, notes: list[str]) -> dict:
        accum_seen: list[str] = list(n.get('seen') or [])
        accum_used: list[str] = list(n.get('used') or [])
        results = []
        for idx, raw in enumerate(n.get('needs') or []):
            item = dict(raw)
            if item.get('type') is None:
                item['type'] = 'line'
            if str(item.get('type')).strip().lower() in ('batch', 'دفعة'):
                raise NeedError(f'batch.needs[{idx}]: لا يُسمح بطلب batch متداخل.')
            item['split'] = n['split']
            merged_used = list(accum_used) + list(item.get('used') or [])
            seen = set()
            item['used'] = [x for x in merged_used if not (x in seen or seen.add(x))]
            merged_seen = list(item.get('seen') or []) + accum_seen
            seen2 = set()
            item['seen'] = [x for x in merged_seen if not (x in seen2 or seen2.add(x))]
            if 'top' not in item:
                item['top'] = n['top']
            try:
                resp = self.retrieve(item)
            except NeedError as exc:
                raise NeedError(f'batch.needs[{idx}]: {exc}') from exc
            results.append({'index': idx, 'need': item, 'response': resp})
            for g in resp.get('groups') or []:
                for c in g.get('candidates') or []:
                    cid = c.get('id')
                    if cid and cid not in accum_seen:
                        accum_seen.append(cid)
        rhythm_templates = []
        for r in results:
            for g in r['response'].get('groups') or []:
                if g.get('unit_type') != 'rhythm_template':
                    continue
                for c in g.get('candidates') or []:
                    t = (c.get('features') or {}).get('template')
                    if t is not None and list(t) not in rhythm_templates:
                        rhythm_templates.append(list(t))
        n_cards = sum(r['response'].get('n_candidates') or 0 for r in results)
        resp = self._response(n, [], notes, 'ok', n_cards, used_info)
        resp['query'] = {
            'type': 'batch', 'needs_count': len(results), 'top': n['top'], 'split': n['split'],
            'used_count': len(n.get('used') or []), 'seen_count': len(n.get('seen') or []),
        }
        resp['results'] = results
        resp['distinct_rhythm_templates'] = rhythm_templates
        resp['n_distinct_rhythm_templates'] = len(rhythm_templates)
        return resp

    def _retrieve_repair(self, n: dict, used_info: dict, notes: list[str], top_override=None) -> dict:
        codes = list(n.get('warning_codes') or [])
        mapped = [c for c in codes if c in REPAIR_MAP]
        unmapped = [c for c in codes if c not in REPAIR_MAP]
        if unmapped:
            notes.append('تحذيرات غير معروفة للمكتبي (تُركت للوكيل): ' + '، '.join(unmapped))
        if not mapped:
            raise NeedError('لا توجد أكواد تحذير معروفة في warnings (انظر REPAIR_MAP في retrieve.py).')
        # اجمع حسب النوع الأساسي، ثم وزّع سعة الرد (3–5 بطاقات لكل سؤال) على المجموعات.
        # لتحصل على 3–5 بدائل لتحذير واحد أرسل التحذير وحده؛ عند عدة تحذيرات نتقاسم السعة.
        by_type: dict[str, list[str]] = {}
        for code in mapped:
            by_type.setdefault(REPAIR_PRIMARY[code], []).append(code)
        top = n['top']
        order = sorted(by_type.keys(), key=lambda ut: (-len(by_type[ut]), list(by_type).index(ut)))
        if len(order) > top:
            dropped = order[top:]
            notes.append('تحذيرات تجاوزت سعة الرد (3–5)؛ أعد سؤالها في طلب منفصل: '
                         + '، '.join(REPAIR_AR.get(c, c) for ut in dropped for c in by_type[ut]))
            order = order[:top]
        quotas = {ut: 1 for ut in order}
        left = top - len(order)
        i = 0
        while left > 0 and order:
            quotas[order[i % len(order)]] += 1
            left -= 1
            i += 1
        groups = []
        for ut in order:
            wcodes = by_type[ut]
            ctx = dict(n)
            # طبّق تعديلات الحاجة حسب التحذيرات
            for code in wcodes:
                if code in ('line_starts_downbeat_share', 'line_starts_downbeat_run', 'adjacent_same_opening'):
                    ctx['entry'] = 'offbeat'
                if code == 'line_start_pattern_dominant':
                    ctx['entry'] = 'downbeat'
                if code == 'range_narrow':
                    ctx.setdefault('range_semitones', 16.0)
                if code == 'leap_none':
                    ctx['leap_gt4_share'] = 0.06
                if code == 'leap_gt4_high':
                    ctx['leap_gt4_share'] = 0.05
                if code == 'no_interline_breath':
                    ctx['positive_gap_only'] = True
                if code == 'cadence_same_degree':
                    ctx['avoid_same_end'] = True
                if code == 'melisma_end_dominant':
                    ctx['position'] = 'internal'
            ctx['type'] = ut
            ctx['_line_with_include'] = False
            g = self.group(ut, ctx, quotas[ut], used_info)
            g['target_type'] = ut
            g['quota'] = quotas[ut]
            g['warning_codes'] = wcodes
            g['warning_labels'] = [REPAIR_AR.get(c, c) for c in wcodes]
            g['locations'] = list(n.get('locations') or [])
            groups.append(g)
        n_cards = sum(len(g.get('candidates') or []) for g in groups)
        resp = self._response(n, groups, notes, 'ok', n_cards, used_info,
                              per_group_top=None, repair_quotas=quotas)
        resp['repair'] = True
        resp['warning_codes_all'] = codes
        resp['locations'] = list(n.get('locations') or [])
        return resp

    def _response(self, n: dict, groups: list[dict], notes: list[str], status: str, n_cards: int,
                  used_info: dict, per_group_top: int | None = None,
                  repair_quotas: dict | None = None) -> dict:
        req = n['type']
        notes = list(notes)
        n_refs_avail = len({c.get('ref') for c in self.bank.by_id.values()
                            if c.get('ref') and c.get('unit_type') != 'instrument_phrase'})
        if n['split'] == 'all':
            notes.append(f'الاسترجاع من كل المراجع المتاحة في البنك ({n_refs_avail} مرجعًا؛ A افتراضيًا)؛ للاختبار المحجوز استخدم split=build.')
        if req == 'repair':
            notes.append('أعد سؤال المكتبي في المواضع المعلَّمة فقط، ثم أعد الفحص (حتى 3 محاولات).')
        q = {
            'type': req,
            'role': n.get('role'), 'end_role': n.get('end_role'), 'energy': n.get('energy'),
            'shape': n.get('shape'), 'entry': n.get('entry'),
            'n_syllables': n.get('n_syllables'), 'n_notes': n.get('n_notes'), 'n_lines': n.get('n_lines'),
            'line_notes': n.get('line_notes'), 'exact_len': bool(n.get('exact_len')),
            'top': n['top'], 'split': n['split'],
            'used_count': len(n['used']), 'used_phrase_count': len(used_info['phrase_ids']),
            'seen_count': len(n.get('seen') or []),
        }
        if req == 'line':
            q['include'] = n.get('include') or []
        if req == 'instrument':
            for k in ('n_bars', 'max_bars', 'key', 'register', 'meter', 'tiers'):
                if n.get(k) is not None:
                    q[k] = n[k]
        if req == 'repair':
            q['warning_codes'] = n.get('warning_codes') or []
            q['locations'] = n.get('locations') or []
            q['total_top'] = n['top']
            if repair_quotas is not None:
                q['quotas_by_type'] = repair_quotas
        return {
            'version': VERSION,
            'librarian': 'scripts/retrieve.py',
            'status': status,
            'query': q,
            'policy': {
                'max_cards_per_request': '3–5 بطاقات لكل سؤال (مجموع الرد ≤ top في line وrepair معًا)',
                'index': 'بالمزايا فقط: دور، طاقة، إيقاع، كنتور، مقاطع، مدخل، قفلة — لا مقام ولا mood',
                'tiers': 'الأقواس A فقط؛ B/C حسب سياسة النوع؛ المقتطف C لا يُقبل إلا بكلمات موثوقة',
                'phrase_limit_per_score': PHRASE_LIMIT_PER_SCORE,  # None = بلا حد منذ v0.6.0
                'reuse': 'عقوبة للبطاقة/القالب/المصدر المستعمل + تنويع داخل الاستجابة (مصدر/قصيدة/قالب)',
            },
            'notes': notes,
            'groups': groups,
            'n_candidates': n_cards,
        }


# ---------------------------------------------------------------------------
# 7) واجهة سهلة + CLI
# ---------------------------------------------------------------------------
def retrieve(need: dict, bank: Bank, top_override=None, top_max=TOP_MAX) -> dict:
    """واجهة برمجية: تمرير حاجة (dict) وبنك محمّل، وإرجاع استجابة JSON (dict)."""
    return Librarian(bank).retrieve(need, top_override=top_override, top_max=top_max)


def _error_report(code: str, message: str) -> dict:
    return {
        'version': VERSION, 'librarian': 'scripts/retrieve.py', 'status': 'error',
        'exit_code': 2, 'error': {'code': code, 'message': message},
        'query': None, 'groups': [], 'n_candidates': 0,
    }


def _read_need(args) -> dict:
    raw = None
    try:
        if args.need_file:
            raw = Path(args.need_file).read_text(encoding='utf-8')
        elif args.need is not None:
            if args.need == '-':
                raw = sys.stdin.read()
            elif args.need.startswith('@'):
                raw = Path(args.need[1:]).read_text(encoding='utf-8')
            else:
                raw = args.need
        elif not sys.stdin.isatty():
            raw = sys.stdin.read()
    except OSError as exc:
        raise NeedError(f'تعذّر قراءة الحاجة: {exc}') from exc
    if raw is None or not str(raw).strip():
        raise NeedError('مرّر الحاجة عبر --need JSON أو --need-file أو stdin.')
    try:
        doc = json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        raise NeedError(f'JSON غير صالح: {exc}') from exc
    if not isinstance(doc, dict):
        raise NeedError('الحاجة يجب أن تكون كائن JSON (dict).')
    return doc


def _read_needs_file(path: str) -> list[dict]:
    """اقرأ ملف حاجات: قائمة JSON أو JSONL (كائن لكل سطر)."""
    try:
        text = Path(path).read_text(encoding='utf-8')
    except OSError as exc:
        raise NeedError(f'تعذّر قراءة ملف الحاجات: {exc}') from exc
    if not text.strip():
        raise NeedError('ملف الحاجات فارغ.')
    try:
        doc = json.loads(text)
    except Exception:
        doc = None
    if doc is not None:
        if isinstance(doc, dict):
            needs = [doc]
        elif isinstance(doc, list):
            needs = doc
        else:
            raise NeedError('ملف الحاجات يجب أن يكون قائمة/كائن JSON أو JSONL.')
    else:
        needs = []
        for i, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except Exception as exc:  # noqa: BLE001
                raise NeedError(f'سطر JSONL {i} غير صالح: {exc}') from exc
            needs.append(item)
    if not needs:
        raise NeedError('ملف الحاجات لا يحوي أي حاجة.')
    if any(not isinstance(x, dict) for x in needs):
        raise NeedError('كل عنصر في ملف الحاجات يجب أن يكون كائن JSON (dict).')
    return needs


def _run_needs_file(lib: "Librarian", needs: list[dict], *, top_override=None,
                    top_max=TOP_MAX, independent: bool = False) -> list[dict]:
    results = []
    accum_seen: list[str] = []
    accum_used: list[str] = []
    for idx, raw in enumerate(needs):
        item = dict(raw)
        output_need = dict(raw)
        if not independent:
            merged_used = list(accum_used) + list(item.get('used') or [])
            seen_set = set()
            item['used'] = [x for x in merged_used if not (x in seen_set or seen_set.add(x))]
            merged_seen = list(item.get('seen') or []) + accum_seen
            seen2 = set()
            item['seen'] = [x for x in merged_seen if not (x in seen2 or seen2.add(x))]
        try:
            resp = lib.retrieve(item, top_override=top_override, top_max=top_max)
        except NeedError as exc:
            raise NeedError(f'needs[{idx}]: {exc}') from exc
        results.append({'index': idx, 'need': output_need, 'response': resp})
        if not independent:
            for g in resp.get('groups') or []:
                for c in g.get('candidates') or []:
                    cid = c.get('id')
                    if cid and cid not in accum_seen:
                        accum_seen.append(cid)
    return results


def _needs_file_report(results: list[dict], *, brief: bool = False,
                       independent: bool = False) -> dict:
    rows = results
    if brief:
        rows = [
            {'index': r.get('index'), 'need': r.get('need'),
             'response': brief_report(r.get('response') or {})}
            for r in results
        ]
    return {
        'version': VERSION, 'librarian': 'scripts/retrieve.py', 'status': 'ok',
        'mode': 'needs_file', 'brief': bool(brief),
        'n_needs': len(results), 'independent': bool(independent), 'results': rows,
    }


BRIEF_SUMMARY_KEYS = {
    'blueprint': ('n_lines', 'n_sections', 'peak_position_frac', 'calm_position_frac',
                  'bpm', 'meters', 'section_roles'),
    'rhythm_template': ('meter', 'template', 'n_notes', 'total_note_units_16',
                        'first_rest_mode_16', 'offbeat_onset_share'),
    'contour': ('n_notes', 'steps', 'shape', 'range_semitones', 'first_pitch',
                'last_pitch', 'mean_pitch', 'role', 'entry'),
    'phrase': ('n_lines', 'n_notes', 'n_syllables', 'shape', 'entry', 'energy'),
    'motif': ('n_notes', 'steps', 'durs16', 'shape', 'range_semitones'),
    'cadence': ('n_notes', 'steps', 'durs16', 'end_move', 'shape'),
    'melisma': ('n_notes', 'steps', 'durs16', 'position', 'shape'),
    'breath': ('category', 'gap_beats_median', 'next_entry'),
    'instrument_phrase': ('role', 'n_bars', 'meter', 'key', 'bpm', 'n_notes', 'range_semitones',
                          'shape', 'entry', 'rest_share', 'energy', 'tier'),
}


def _brief_candidate(c: dict) -> dict:
    why = c.get('why') or []
    if isinstance(why, list):
        why = why[0] if why else ''
    why = str(why).replace('\n', ' ').strip()
    if len(why) > 220:
        why = why[:217] + '...'
    handles = c.get('adaptation_handles') or []
    handle = str(handles[0]) if handles else ''
    feat = c.get('features') or {}
    keys = BRIEF_SUMMARY_KEYS.get(c.get('unit_type'), ())
    summary = {k: feat[k] for k in keys if k in feat}
    row = {
        'id': c.get('id'), 'type': c.get('unit_type'), 'score': c.get('score'),
        'why': why, 'handle': handle, 'summary': summary,
    }
    if c.get('unit_type') in ('phrase', 'blueprint', 'instrument_phrase') and c.get('excerpt'):
        prev = ' '.join(str(c['excerpt']).split())
        row['preview'] = prev[:180] + ('...' if len(prev) > 180 else '')
    return row


def _brief_group(g: dict) -> dict:
    out = {k: v for k, v in g.items() if k != 'candidates'}
    out['candidates'] = [_brief_candidate(c) for c in g.get('candidates') or []]
    return out


def brief_report(rep: dict) -> dict:
    """Reduce a librarian response to compact choice rows; keep full data modal."""
    if not isinstance(rep, dict):
        return rep
    if rep.get('status') != 'ok' or 'groups' not in rep:
        out = {k: rep[k] for k in ('version', 'status', 'error', 'notes') if k in rep}
        out['brief'] = True
        return out
    out: dict = {'version': rep.get('version'), 'status': rep.get('status'), 'brief': True}
    q = rep.get('query') or {}
    if q:
        keep_q = {}
        for k in ('type', 'role', 'n_syllables', 'n_bars', 'max_bars', 'key', 'register',
                  'meter', 'top', 'split', 'used_count', 'used_phrase_count', 'seen_count', 'tiers'):
            if k in q and q.get(k) is not None:
                keep_q[k] = q[k]
        if keep_q:
            out['query'] = keep_q
    for k in ('notes', 'n_candidates', 'repair', 'warning_codes_all', 'locations',
              'distinct_rhythm_templates', 'n_distinct_rhythm_templates'):
        if k in rep:
            out[k] = rep[k]
    out['groups'] = [_brief_group(g) for g in rep.get('groups') or []]
    if 'results' in rep:
        out['results'] = [
            {'index': r.get('index'), 'need': r.get('need'),
             'response': brief_report(r.get('response') or {})}
            for r in rep.get('results') or []
        ]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='المكتبي: استرجاع 3–5 بطاقات من بنك «لحن» لكل حاجة (بالمزايا لا بالمقام).',
        epilog='مثال: python3 scripts/retrieve.py --need \'{"type":"line","role":"peak","energy":0.8,"n_syllables":14}\'',
    )
    ap.add_argument('--need', help='JSON الحاجة (نص أو @ملف أو - لـstdin)')
    ap.add_argument('--need-file', help='ملف JSON فيه الحاجة')
    ap.add_argument('--needs-file', help='ملف فيه عدة حاجات (قائمة JSON أو JSONL) تُعالج بتحميل بنك واحد')
    ap.add_argument('--independent', action='store_true',
                    help='مع --needs-file: لا تورّث seen بين الحاجات')
    ap.add_argument('--pool-top', default=None,
                    help='مع --brief: عدد مرشحين للتخطيط 6–12 بدل 3–5 (اختياري)')
    ap.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك (cards.jsonl + blueprints.jsonl)')
    ap.add_argument('--thresholds', default=str(ROOT / 'thresholds.json'), help='ملف thresholds.json (للترتيب/الحيوية وsplit=build)')
    ap.add_argument('--split', default=None, help='all: كل المراجع المتاحة؛ build: مجموعة البناء فقط')
    ap.add_argument('--tiers', default=None, help='فلتر طبقات البطاقات: A أو B أو C أو قائمة بفواصل (A,B,C)')
    ap.add_argument('--ledger', default=None, help='مسار سجل استخدام محلي اختياري (JSONL) لخفض البطاقات المستعملة سابقًا')
    ap.add_argument('--top', default=None, help='عدد البطاقات (3–5؛ يُحصر خارج ذلك)')
    ap.add_argument('--out', default=None, help='اكتب الاستجابة JSON هنا أيضًا')
    ap.add_argument('--compact', action='store_true', help='JSON مضغوط')
    ap.add_argument('--brief', action='store_true',
                    help='صف مختصر لكل بطاقة (id/type/score/why/handle/summary) بدل الحمولة الكاملة')
    args = ap.parse_args(argv)

    def _dump(report: dict) -> str:
        return json.dumps(report, ensure_ascii=False,
                          separators=(',', ':') if args.compact else None,
                          indent=None if args.compact else 1)

    def _emit(report: dict, code: int) -> int:
        if args.brief:
            report = brief_report(report)
        txt = _dump(report)
        if args.out:
            abclib.atomic_write_text(args.out, txt + '\n')
        print(txt)
        return code

    try:
        pool_top = None
        if args.pool_top is not None:
            if not args.brief:
                raise NeedError('--pool-top يحتاج --brief (وإلا تُطبع حمولات ضخمة).')
            try:
                pool_top = int(args.pool_top)
            except (TypeError, ValueError) as exc:
                raise NeedError('--pool-top يجب أن يكون رقمًا صحيحًا 6–12.') from exc
            if not (POOL_TOP_MIN <= pool_top <= POOL_TOP_MAX):
                raise NeedError(f'--pool-top يجب أن يكون بين {POOL_TOP_MIN} و{POOL_TOP_MAX}.')
        if args.needs_file:
            if args.need is not None or args.need_file:
                raise NeedError('استعمل --needs-file وحده بدل --need/--need-file.')
            needs = _read_needs_file(args.needs_file)
            if args.split is not None:
                needs = [dict(x, split=args.split) for x in needs]
            if args.tiers is not None:
                needs = [dict(x, tiers=args.tiers) for x in needs]
            if args.ledger is not None:
                needs = [dict(x, ledger=args.ledger) for x in needs]
            splits = {str(x.get('split') or 'all').strip().lower() for x in needs}
            if len(splits) > 1:
                raise NeedError('كل حاجات الملف يجب أن تستعمل نفس split.')
            split = next(iter(splits))
            if split not in ('all', 'build'):
                raise NeedError('split يجب أن يكون all أو build.')
            tdoc = load_thresholds(args.thresholds)
            if tdoc is None and split == 'build':
                raise NeedError('split=build يحتاج thresholds.json (غير موجود أو غير مقروء).')
            bank = Bank(args.bank, thresholds_doc=tdoc, split=split)
            lib = Librarian(bank)
            top_max = POOL_TOP_MAX if pool_top is not None else TOP_MAX
            results = _run_needs_file(lib, needs, top_override=pool_top,
                                      top_max=top_max, independent=args.independent)
            full = _needs_file_report(results, brief=False, independent=args.independent)
            stdout_rep = _needs_file_report(results, brief=args.brief,
                                            independent=args.independent)
            if args.out:
                abclib.atomic_write_text(args.out, _dump(full) + '\n')
            print(_dump(stdout_rep))
            return 0
        need = _read_need(args)
        if args.split is not None:
            need = dict(need)
            need['split'] = args.split
        if args.tiers is not None:
            need = dict(need)
            need['tiers'] = args.tiers
        if args.ledger is not None:
            need = dict(need)
            need['ledger'] = args.ledger
        split = str(need.get('split') or 'all').strip().lower()
        if split not in ('all', 'build'):
            raise NeedError('split يجب أن يكون all أو build.')
        tdoc = load_thresholds(args.thresholds)
        if tdoc is None and split == 'build':
            raise NeedError('split=build يحتاج thresholds.json (غير موجود أو غير مقروء).')
        bank = Bank(args.bank, thresholds_doc=tdoc, split=split)
        top_max = POOL_TOP_MAX if pool_top is not None else TOP_MAX
        rep = retrieve(need, bank, top_override=(pool_top if pool_top is not None else args.top),
                       top_max=top_max)
    except NeedError as exc:
        return _emit(_error_report('invalid_need', str(exc)), 2)
    except Exception as exc:  # noqa: BLE001
        return _emit(_error_report('bank_unavailable', f'{type(exc).__name__}: {exc}'), 2)
    return _emit(rep, 0)


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
