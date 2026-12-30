#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""abclib.py — مكتبة «لحن» لقراءة ABC الغنائي وتفكيك الكلمات والمقاطع.

هذه المكتبة مشتركة بين intake / bank / stats / check / retrieve:
  • تقطيع الكلمات العربية المشكولة إلى مقاطع صوتية.
  • كتابة نغمات MIDI بصيغة ABC (بإشارات صريحة حسب المفتاح) وقراءتها.
  • قارئ ABC غنائي: مازورات، مدد، أربطة، مقامات/أوزان داخلية، w: ومجموعات الأسطر.
  • استخراج صوت Vocal من ABC_SCORE (ملف الـpkl) ودمج الأربطة.
  • توزيع النوتات على أسطر المحاذاة (DP) وتوزيع المقاطع على النوتات (DP).
  • حساب مزايا الحيوية المشتركة (نفس التعريف في refs/intake/stats/check).

الاصطلاحات:
  tick = 1/32 من النغمة الكاملة (whole note).
  L:1/16 -> الوحدة = 2 ticks | L:1/32 -> الوحدة = 1 tick.
  MIDI: C4 = 60.  الأربطة تُدمج إلى «حدث نغمة» واحد، وعليه يُحسب w:.
"""
from __future__ import annotations

import bisect
import fnmatch
import gzip
import json
import math
import os
import re
import statistics
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

def atomic_write_text(path: str | Path, text: str, encoding: str = 'utf-8') -> None:
    """Write text atomically: temp file in the same directory, then os.replace."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f'.{target.name}.', suffix='.tmp',
                                   dir=str(target.parent))
    try:
        with os.fdopen(fd, 'w', encoding=encoding, newline='') as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------
# 0) قراءة ملفات التشغيل: العادي أولًا ثم المضغوط (.gz / refs.jsonl.gz)
# ---------------------------------------------------------------------------
def resolve_data_file(path: str | Path) -> Path:
    """Return the actual runtime file for a logical path; a plain file wins."""
    p = Path(path)
    if p.is_file():
        return p
    if not p.name.endswith('.gz'):
        gz = p.with_name(p.name + '.gz')
        if gz.is_file():
            return gz
    return p


def data_file_exists(path: str | Path) -> bool:
    return resolve_data_file(path).is_file()


def open_data_text(path: str | Path, encoding: str = 'utf-8'):
    """Open a logical runtime file as text; plain wins, otherwise read .gz directly."""
    actual = resolve_data_file(path)
    if actual.name.endswith('.gz') and actual.is_file():
        return gzip.open(actual, 'rt', encoding=encoding)
    return actual.open('r', encoding=encoding)


def read_data_text(path: str | Path, encoding: str = 'utf-8') -> str:
    with open_data_text(path, encoding=encoding) as fh:
        return fh.read()


def data_file_fingerprint(path: str | Path) -> tuple[str, int, int] | None:
    actual = resolve_data_file(path)
    try:
        if not actual.is_file():
            return None
        st = actual.stat()
    except OSError:
        return None
    return (actual.name, int(st.st_size), int(st.st_mtime_ns))


def data_file_size(path: str | Path) -> int:
    fp = data_file_fingerprint(path)
    return fp[1] if fp else 0


def _resolve_refs_source(refs_dir: str | Path) -> tuple[str, Path]:
    p = Path(refs_dir)
    if p.is_dir():
        return 'dir', p
    if p.is_file():
        return 'bundle', p
    sibling = p.with_name(p.name + '.jsonl.gz')
    if sibling.is_file():
        return 'bundle', sibling
    return 'dir', p


_REF_BUNDLE_CACHE: dict[tuple, dict[str, str]] = {}


def _load_refs_bundle(path: Path) -> dict[str, str]:
    try:
        st = path.stat()
    except OSError as exc:
        raise OSError(f'تعذّر قراءة مراجع مضغوطة {path}: {exc}') from exc
    ckey = ('bundle', str(path.resolve()), int(st.st_size), int(st.st_mtime_ns))
    cached = _REF_BUNDLE_CACHE.get(ckey)
    if cached is not None:
        return cached
    entries: dict[str, str] = {}
    try:
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            for line in fh:
                if not line.strip():
                    continue
                obj = json.loads(line)
                if not isinstance(obj, dict):
                    raise ValueError('سطر مراجع ليس كائنًا')
                name = obj.get('name')
                text = obj.get('text')
                if not isinstance(name, str) or not isinstance(text, str):
                    raise ValueError('حقول name/text غير صالحة في سطر مراجع')
                if '/' in name or '\\' in name or name.startswith('.') or name in entries:
                    raise ValueError(f'اسم مرجع غير صالح أو مكرر: {name!r}')
                entries[name] = text
    except (OSError, ValueError, EOFError) as exc:
        raise OSError(f'تعذّر قراءة مراجع مضغوطة {path}: {exc}') from exc
    _REF_BUNDLE_CACHE[ckey] = entries
    return entries


class RefReader:
    """Read runtime refs from a plain directory or sibling refs.jsonl.gz; plain wins."""

    def __init__(self, refs_dir: str | Path):
        self.requested = Path(refs_dir)
        self.kind, self.path = _resolve_refs_source(self.requested)
        self._entries: dict[str, str] | None = None

    def __enter__(self):
        if self.kind == 'bundle':
            self._entries = _load_refs_bundle(self.path)
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def _get_entries(self) -> dict[str, str]:
        if self._entries is None:
            self._entries = _load_refs_bundle(self.path)
        return self._entries

    def names(self, pattern: str = '*') -> list[str]:
        if self.kind == 'dir':
            if not self.path.is_dir():
                return []
            return sorted(p.name for p in self.path.glob(pattern) if p.is_file())
        return sorted(n for n in self._get_entries()
                      if fnmatch.fnmatchcase(n, pattern))

    def read_text(self, name: str, encoding: str = 'utf-8') -> str:
        name = str(name)
        if self.kind == 'dir':
            return (self.path / name).read_text(encoding=encoding)
        entries = self._get_entries()
        if name not in entries:
            raise FileNotFoundError(f'لا يوجد {name} في {self.path}')
        return entries[name]

    def fingerprint(self, name: str):
        name = str(name)
        if self.kind == 'dir':
            p = self.path / name
            try:
                if not p.is_file():
                    return None
                st = p.stat()
            except OSError:
                return None
            return ('dir', str(p), int(st.st_size), int(st.st_mtime_ns))
        try:
            st = self.path.stat()
            entries = self._get_entries()
        except OSError:
            return None
        if name not in entries:
            return None
        return ('bundle', str(self.path), int(st.st_size), int(st.st_mtime_ns),
                name, len(entries[name].encode('utf-8')))


# ---------------------------------------------------------------------------
# 1) الكلمات العربية والمقاطع
# ---------------------------------------------------------------------------
VOWELS = set('\u064e\u064f\u0650\u064b\u064c\u064d')  # فتحة ضمة كسرة تنوين
SHADDA, SUKUN, DAGGER, MADDA = '\u0651', '\u0652', '\u0670', '\u0622'
MARKS = VOWELS | {SHADDA, SUKUN, DAGGER}


def syllabify(word: str) -> list[str]:
    """تقطيع كلمة مشكولة إلى مقاطع صوتية (نفس منطق db/lyrics_align.py).

    الوحدة = حرف + حركاته التابعة. حروف المدّ/السكون تلتصق بالمقطع، وحروف
    الوصل في أول الكلمة تنضم لأول مقطع متحرك. العدد = الحركات + آ.
    """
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
            if cur_has_vowel:
                syls.append(cur)
                cur = u
            else:
                cur += u
                cur_has_vowel = True
        else:
            cur += u
    if cur:
        syls.append(cur)
    return syls


def syllabify_tokens(text: str) -> list[str]:
    """تقطيع نص حر (سطر أو أكثر) إلى رموز مقاطع بلا فراغات، جاهزة لسطر `w:`.

    يقسم النص على الفراغات ثم يستدعي `syllabify` لكل كلمة؛ لا يعيد أي عنصر
    يحوي فراغًا، بخلاف تمرير سطر كامل إلى `syllabify` (المخصّصة لكلمة واحدة).
    """
    tokens: list[str] = []
    for word in str(text or '').split():
        tokens.extend(syllabify(word))
    return tokens


_LONG_VOWEL_LETTERS = set('اوىآي')


def syllable_weight(token: str | None) -> str | None:
    """تقدير تقريبي لثقل المقطع: long أو short (أو None لرمز المليسما `_`).

    heuristic فقط للتقرير الاسترشادي: المقطع طويل إن احتوى حرف مدّ ساكنًا
    (ا/و/ي/ى/آ بلا حركة) أو سكونًا/شدة. ليس تحليل عروض دقيقًا ولا بوابة.
    """
    if token is None:
        return None
    s = str(token).strip()
    if not s or s == '_':
        return None
    units: list[str] = []
    i = 0
    while i < len(s):
        j = i + 1
        while j < len(s) and s[j] in MARKS:
            j += 1
        units.append(s[i:j])
        i = j
    for u in units:
        if len(u) == 1 and u in _LONG_VOWEL_LETTERS:
            return 'long'
    if any('\u0652' in u or '\u0651' in u for u in units):
        return 'long'
    return 'short'


def count_syllables(word: str) -> int:
    """عدد المقاطع = الحركات (فتحة/ضمة/كسرة/تنوين) + حروف المدّ (آ)."""
    return sum(1 for ch in word if ch in VOWELS) + word.count(MADDA)


def line_syllables(words: list[dict]) -> list[str]:
    """قائمة مقاطع أسطر من كلمات فيها {'word': ...} بالترتيب."""
    out = []
    for w in words:
        out.extend(syllabify(w['word']))
    return out


# ---------------------------------------------------------------------------
# 2) المفاتيح والنغمات: MIDI <-> ABC
# ---------------------------------------------------------------------------
BASE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
LETTERS = 'CDEFGAB'
_MAJOR_FIFTHS = {'C': 0, 'G': 1, 'D': 2, 'A': 3, 'E': 4, 'B': 5,
                 'F#': 6, 'C#': 7, 'F': -1, 'Bb': -2, 'Eb': -3, 'Ab': -4,
                 'Db': -5, 'Gb': -6, 'Cb': -7}
_PC_TO_NAMES = {0: ['C'], 1: ['C#', 'Db'], 2: ['D'], 3: ['D#', 'Eb'],
                4: ['E'], 5: ['F'], 6: ['F#', 'Gb'], 7: ['G'],
                8: ['G#', 'Ab'], 9: ['A'], 10: ['A#', 'Bb'], 11: ['B']}
_MAJOR_INTERVALS = [0, 2, 4, 5, 7, 9, 11]
_KEY_RE = re.compile(
    r'^([A-Ga-g])([#b]?)(m|min|minor|maj|major|kurd|nahawand|hijaz|ajam|phr|phrygian)?$',
    re.I)


def key_alternations(key: str) -> dict[str, int]:
    """إشارات المفتاح لكل حرف: {'B': -1, ...} لـ Dm/Gm/Fm/Bbm/D#m أو D Kurd/Dphr."""
    info = parse_key_scale(key)
    if not info:
        return {}
    pc = info['tonic_pc']
    is_major = info.get('intervals') == _MAJOR_INTERVALS
    major_pc = pc if is_major else (pc + 3) % 12
    n = 0
    for nm in _PC_TO_NAMES.get(major_pc, []):
        if nm in _MAJOR_FIFTHS:
            n = _MAJOR_FIFTHS[nm]
            break
    alt: dict[str, int] = {}
    if n > 0:
        for ch in 'FCGDAEB'[:n]:
            alt[ch] = 1
    elif n < 0:
        for ch in 'BEADGCF'[:-n]:
            alt[ch] = -1
    return alt


def key_is_sharp(key: str) -> bool:
    alt = key_alternations(key)
    return sum(1 for v in alt.values() if v > 0) > sum(1 for v in alt.values() if v < 0)


_SCALE_MODES = {
    '': [0, 2, 4, 5, 7, 9, 11],
    'maj': [0, 2, 4, 5, 7, 9, 11],
    'major': [0, 2, 4, 5, 7, 9, 11],
    'ajam': [0, 2, 4, 5, 7, 9, 11],
    'عجم': [0, 2, 4, 5, 7, 9, 11],
    'm': [0, 2, 3, 5, 7, 8, 10],
    'min': [0, 2, 3, 5, 7, 8, 10],
    'minor': [0, 2, 3, 5, 7, 8, 10],
    'nahawand': [0, 2, 3, 5, 7, 8, 10],
    'نهاوند': [0, 2, 3, 5, 7, 8, 10],
    'hijaz': [0, 1, 4, 5, 7, 8, 10],
    'حجاز': [0, 1, 4, 5, 7, 8, 10],
    'kurd': [0, 1, 3, 5, 7, 8, 10],
    'كرد': [0, 1, 3, 5, 7, 8, 10],
    'phr': [0, 1, 3, 5, 7, 8, 10],
    'phrygian': [0, 1, 3, 5, 7, 8, 10],
    'فريجي': [0, 1, 3, 5, 7, 8, 10],
}
_MODE_CANON = {'phr': 'kurd', 'phrygian': 'kurd', 'فريجي': 'kurd'}
_KEY_TOKEN_RE = re.compile(r'^([A-Ga-g])([#b]?)$')


def _key_parts(raw) -> tuple[str, str, list[str]] | None:
    """Split a key field into (tonic, suffix, rest-tokens), ignoring K:/punctuation."""
    s = str(raw or '').strip()
    if not s:
        return None
    s = re.sub(r'^K\s*:\s*', '', s, flags=re.I).strip()
    if not s:
        return None
    s = s.replace('_', ' ')
    tokens = s.split()
    if not tokens:
        return None
    first = tokens[0].strip(':,;.()[]{}')
    m = re.match(r'^([A-Ga-g])([#b]?)(.*)$', first)
    if not m:
        return None
    root = m.group(1).upper()
    acc = m.group(2) or ''
    suffix = (m.group(3) or '').strip(':,;.()[]{}').strip().lower()
    rest = []
    for tok in tokens[1:]:
        t = tok.strip(':,;.()[]{}').strip().lower()
        if t:
            rest.append(t)
    return root + acc, suffix, rest


def parse_key_scale(key: str | None) -> dict | None:
    """Parse standard or modal keys like D, Dm, F#m, D major, D Ajam, D Kurd, Dphr.

    Returns {'key', 'tonic', 'tonic_pc', 'mode', 'intervals', 'pitch_classes'} or None.
    """
    if not key:
        return None
    raw = str(key).strip()
    if not raw:
        return None
    parts = _key_parts(raw)
    if parts is None:
        return None
    tonic_tok, suffix, rest = parts
    candidates = ([suffix] if suffix else []) + rest
    if not candidates:
        mode_key = ''
    else:
        mode_key = None
        for cand in candidates:
            norm = _MODE_CANON.get(cand, cand)
            if norm in _SCALE_MODES:
                mode_key = norm
                break
        if mode_key is None:
            return None
    m = _KEY_TOKEN_RE.match(tonic_tok)
    if not m:
        return None
    pc = (BASE[m.group(1)] + (1 if m.group(2) == '#' else -1 if m.group(2) == 'b' else 0)) % 12
    ivs = _SCALE_MODES[mode_key]
    return {
        'key': raw, 'tonic': tonic_tok, 'tonic_pc': pc,
        'mode': mode_key or 'major',
        'intervals': list(ivs),
        'pitch_classes': sorted({(pc + iv) % 12 for iv in ivs}),
    }


def normalize_key_field(raw) -> str:
    """Return a clean ABC K: value, preserving modal mode tokens but dropping noise."""
    s = str(raw or '').strip()
    if not s:
        return 'C'
    s = re.sub(r'^K\s*:\s*', '', s, flags=re.I).strip()
    if not s:
        return 'C'
    if parse_key_scale(s) is not None:
        s = ' '.join(s.split())
        s = re.sub(r'\s*[:,;]+\s*$', '', s)
        return s or 'C'
    # Fall back to the first token for fields with extra ABC attributes (e.g. clef=).
    tok = s.replace('_', ' ').split()[0].strip(':,;.()[]{}')
    return tok or 'C'


def target_scale_pcs(key: str | None) -> set[int] | None:
    info = parse_key_scale(key)
    return set(info['pitch_classes']) if info else None


def map_pitches_to_scale(pitches: list[int], source_key: str | None,
                         target_key: str | None) -> tuple[list[int] | None, dict]:
    """Map source-scale pitches to the same scale degrees in target_key.

    Degree-preserving: each pitch's nearest source-scale degree is played on the
    same degree of the target scale, keeping the octave relative to the tonic.
    Pitches already in the source scale are never snapped.
    """
    src = parse_key_scale(source_key)
    tgt = parse_key_scale(target_key)
    base_info = {
        'mode': 'diatonic',
        'source_key': source_key, 'target_key': target_key,
        'source_ok': bool(src), 'target_ok': bool(tgt),
        'mapped_notes': 0, 'snapped_notes': 0, 'snap_details': [],
    }
    if not src or not tgt:
        base_info['mode'] = 'none'
        return None, base_info
    out: list[int] = []
    snapped = 0
    details = []
    for p in pitches:
        p = int(p)
        best = None
        for di, iv in enumerate(src['intervals']):
            # nearest pitch of this degree around p
            k = round((p - (src['tonic_pc'] + iv)) / 12.0)
            src_pitch = src['tonic_pc'] + 12 * int(k) + iv
            diff = abs(src_pitch - p)
            cand_key = (diff, src_pitch, di)
            if best is None or cand_key < best[0]:
                best = (cand_key, di, int(k), src_pitch)
        _, di, k, src_pitch = best
        target_pitch = tgt['tonic_pc'] + 12 * k + tgt['intervals'][di]
        if src_pitch != p:
            snapped += 1
            details.append({'midi': p, 'snapped_to': src_pitch, 'degree': di + 1,
                            'mapped_midi': target_pitch})
        out.append(int(target_pitch))
    base_info.update({
        'mode': 'diatonic',
        'mapped_notes': len(out),
        'snapped_notes': snapped,
        'snap_details': details[:20],
    })
    return out, base_info


def map_steps_to_scale(steps: list[int], first_pitch: int | None = 60,
                       source_key: str | None = None,
                       target_key: str | None = None,
                       anchor_midi: int | None = None) -> tuple[list[int] | None, dict]:
    """Map a relative step sequence through source/target scale degree mapping.

    Returns mapped semitone steps relative to the first mapped pitch. When
    anchor_midi is given, the mapped pitches are shifted by whole octaves so the
    first mapped pitch is nearest to the requested register anchor.
    """
    try:
        fp = int(round(float(first_pitch))) if first_pitch is not None else 60
    except (TypeError, ValueError):
        fp = 60
    src_pitches = [fp]
    for st in steps:
        src_pitches.append(src_pitches[-1] + int(st))
    mapped, info = map_pitches_to_scale(src_pitches, source_key, target_key)
    if mapped is None:
        return None, info
    if anchor_midi is not None:
        try:
            anchor = int(round(float(anchor_midi)))
            k = int(round((anchor - mapped[0]) / 12.0))
            if k:
                mapped = [m + 12 * k for m in mapped]
                info['octave_align'] = k
        except (TypeError, ValueError):
            pass
    mapped_steps = [b - a for a, b in zip(mapped, mapped[1:])]
    info['first_pitch_used'] = fp
    info['mapped_first_pitch'] = mapped[0]
    info['mapped_start_midi'] = mapped[0]
    info['mapped_last_pitch'] = mapped[-1]
    info['mapped_steps'] = mapped_steps
    return mapped_steps, info


_REF_SOURCE_KEY_CACHE: dict[tuple, str | None] = {}


def clear_source_key_cache() -> None:
    _REF_SOURCE_KEY_CACHE.clear()


def card_source_key(card: dict, refs_dir: str | Path | None = None) -> str | None:
    """Source key of a bank card: explicit key, phrase ABC K:, or refs/ref_NNN.json."""
    if not isinstance(card, dict):
        return None
    if card.get('key'):
        return str(card['key']).strip()
    if card.get('unit_type') == 'phrase':
        excerpt = card.get('excerpt') or ''
        m = re.search(r'^K:\s*([^\r\n]+)', str(excerpt), re.M)
        if m:
            return normalize_key_field(m.group(1))
    ref = card.get('ref')
    if ref and refs_dir:
        name = f'{ref}.json'
        try:
            with RefReader(refs_dir) as refs:
                ckey = refs.fingerprint(name)
                if ckey is None:
                    return None
                if ckey in _REF_SOURCE_KEY_CACHE:
                    return _REF_SOURCE_KEY_CACHE[ckey]
                doc = json.loads(refs.read_text(name, encoding='utf-8'))
                key = str(doc['key']).strip() if doc.get('key') else None
                _REF_SOURCE_KEY_CACHE[ckey] = key
                return key
        except (OSError, ValueError):
            pass
    return None


def meter_ticks(meter: str) -> int:
    """طول المازورة بالتكات (1/32 من النغمة الكاملة) لوزن مثل 4/4 أو 3/8."""
    a, b = meter.strip().split('/')
    return int(a) * 32 // int(b)


def _octave_marks(midi: int) -> tuple[str, int]:
    """يرجع (نمط الحروف: كبير/صغير, عدد الفواصل/الشرطات) لأخذ الحرف الأساسي."""
    octv = midi // 12 - 5          # C4=60 -> 0 ; C5=72 -> 1
    if octv <= 0:
        return 'upper', -octv
    return 'lower', octv - 1


def spell_midi(midi: int, key: str = 'C') -> tuple[str, int, str, int]:
    """تهجئة MIDI إلى (letter, octave_ticks, accidental_string, alteration).

    letter حرف كبير A-G، alteration بين -2..2، accidental أحد '', '^','_','=','^^','__'.
    """
    midi = int(round(midi))
    alt_key = key_alternations(key)
    pc = midi % 12
    prefer_sharp = key_is_sharp(key) if alt_key else False
    best = None
    for letter, nat in BASE.items():
        diff = (midi - nat) % 12
        if diff > 6:
            diff -= 12
        if abs(diff) > 2:
            continue
        base = midi - diff
        octv = (base - nat) // 12 - 5
        # 1) بلا إشارة صريحة أفضل؛ 2) الإشارة المفردة قبل المزدوجة؛ 3) جهة المفتاح؛
        # 4) الحرف المطابق لطبقة الصوت (B لـ 11)؛ 5) ترتيب الحروف
        needs_acc = 0 if diff == alt_key.get(letter, 0) else 1
        dir_pen = 0 if (diff == 0 or (diff > 0) == prefer_sharp) else 1
        cand = (needs_acc, abs(diff) if needs_acc else 0, dir_pen,
                0 if pc == nat else 1, LETTERS.index(letter))
        if best is None or cand < best[0]:
            acc_str = {0: '', 1: '^', -1: '_', 2: '^^', -2: '__'}[diff]
            best = (cand, letter, octv, diff, acc_str)
    _, letter, octv_base, alteration, acc_str = best
    octv_abc = midi // 12 - 5
    marks = ',' * (-octv_abc) if octv_abc <= 0 else "'" * (octv_abc - 1)
    return letter, octv_base, acc_str, alteration


def format_abc_note(midi: int, key: str, acc_state: dict | None = None,
                    unit_ticks: int = 2, dur_ticks: int | None = None,
                    tie: bool = False) -> str:
    """كتابة نغمة ABC مع إشارة صريحة عند الحاجة فقط (وتحديث acc_state).

    acc_state: حالة الإشارات العرضية داخل المازورة: (letter, octv) -> alteration.
    """
    letter, octv_abc, acc_str, alt = spell_midi(midi, key)
    if acc_state is not None:
        effective = acc_state.get((letter, octv_abc))
        if effective is None:
            effective = key_alternations(key).get(letter, 0)
        if alt == effective:
            prefix = ''
        elif alt == 0:
            prefix = '='
        elif alt == 1:
            prefix = '^'
        elif alt == -1:
            prefix = '_'
        elif alt == 2:
            prefix = '^^'
        else:
            prefix = '__'
        acc_state[(letter, octv_abc)] = alt
    else:
        prefix = acc_str
    if octv_abc <= 0:
        base = letter + ',' * (-octv_abc)
    else:
        base = letter.lower() + "'" * (octv_abc - 1)
    s = prefix + base
    if dur_ticks is not None:
        units = dur_ticks / unit_ticks
        if abs(units - round(units)) > 1e-9:
            raise ValueError(f'duration {dur_ticks} not multiple of unit {unit_ticks}')
        units = int(round(units))
        if units != 1:
            s += str(units)
    if tie:
        s += '-'
    return s


def abc_note_midi(letter: str, octv: int, accidental_value: int | None,
                  key: str) -> int:
    """MIDI من حرف ABC (كبير=أوكتاف 0، صغير=1) وإشارة عرضية/مفتاح."""
    if accidental_value is None:
        accidental_value = key_alternations(key).get(letter, 0)
    return 12 * (octv + 5) + BASE[letter] + accidental_value


# ---------------------------------------------------------------------------
# 3) أدوات عامة
# ---------------------------------------------------------------------------
def _r(x, n=4):
    if x is None:
        return None
    return round(float(x), n)


def percentile(values, q):
    """مئين خطي بسيط (بدون numpy) ليعمل في أي بيئة."""
    if not values:
        return None
    xs = sorted(values)
    if len(xs) == 1:
        return float(xs[0])
    pos = (len(xs) - 1) * q / 100.0
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(xs) - 1)
    w = pos - lo
    return float(xs[lo] * (1 - w) + xs[hi] * w)


def find_bar(bars: list[dict], tick: int) -> int:
    """فهرس المازورة التي تحتوي tick (آخر مازورة تبدأ <= tick)."""
    starts = [b['start'] for b in bars]
    i = bisect.bisect_right(starts, tick) - 1
    return max(0, min(i, len(bars) - 1)) if bars else -1


# ---------------------------------------------------------------------------
# 4) قارئ ABC الغنائي (refs / سكورات الوكيل)
# ---------------------------------------------------------------------------
def _parse_duration(s: str, i: int) -> tuple[float, int]:
    """يقرأ مدة ABC (رقم اختياري، ثم / أو كسور) ويعيد (وحدات، الفهرس)."""
    n = 0
    start = i
    while i < len(s) and s[i].isdigit():
        n = n * 10 + int(s[i])
        i += 1
    if i == start:
        n = 1
    denom = 1
    if i < len(s) and s[i] == '/':
        i += 1
        if i < len(s) and s[i].isdigit():
            d = 0
            while i < len(s) and s[i].isdigit():
                d = d * 10 + int(s[i])
                i += 1
            denom = max(d, 1)
        else:
            denom = 2
            while i < len(s) and s[i] == '/':
                denom *= 2
                i += 1
    return n / denom, i


def read_abc(text: str, voice: str | None = None, strict: bool = True,
             require_lyrics: bool | None = None) -> dict:
    """قارئ ABC غنائي واحد (أو صوت محدد بـvoice).

    يرجع dict فيه: ok, errors, warnings, bars, events, lyric_groups, key_events,
    Lden, unit_ticks, bpm, initial_meter, initial_key, meters, total_ticks.
    الأربطة تُدمج لحدث نغمة واحد، وw: يُحاذى على الأحداث المدموجة (حدث = رمز مقطع).
    """
    if require_lyrics is None:
        require_lyrics = strict
    errors: list[str] = []
    warnings: list[str] = []
    Lden = 16
    unit_ticks = 2
    meter = '4/4'
    key = 'C'
    bpm = None
    tempo_raw = None
    title = ''
    cur_voice = None
    xref = None
    initial_meter = None
    initial_key = None

    bars: list[dict] = []
    raw_notes: list[dict] = []
    key_events: list[tuple[int, str]] = []
    w_raw: list[dict] = []
    tick = 0
    bar_buf: list = []
    bar_start_tick: int | None = None
    bar_meter: str | None = None
    bar_first_line = 0
    acc_state: dict = {}
    last_line_no = 0

    def err(msg):
        errors.append(f'سطر {last_line_no}: {msg}' if last_line_no else msg)

    def close_bar():
        nonlocal tick, bar_buf, bar_start_tick, bar_meter, acc_state
        if not bar_buf:
            return
        if len(bar_buf) == 1 and bar_buf[0].get('kind') == 'zmulti':
            n = bar_buf[0]['n']
            mt = meter_ticks(bar_meter or meter)
            for _ in range(n):
                bars.append({'index': len(bars), 'start': tick, 'len': mt,
                             'meter': bar_meter or meter, 'kind': 'silent', 'tokens': [],
                             'line': bar_first_line})
                tick += mt
            bar_buf = []
            bar_start_tick = None
            bar_meter = None
            acc_state = {}
            return
        if any(t.get('kind') == 'zmulti' for t in bar_buf):
            err('Z متعدد المازورات مختلط بنغمات في نفس المازورة')
        total = sum(t['dur'] for t in bar_buf)
        exp = meter_ticks(bar_meter or meter)
        if total != exp:
            err(f'طول مازورة خاطئ: {total} tick بدل {exp} ({bar_meter})')
        bar_idx = len(bars)
        has_notes = any(t['kind'] == 'note' for t in bar_buf)
        for t in bar_buf:
            if t['kind'] == 'note':
                t['bar'] = bar_idx
        bars.append({'index': bar_idx, 'start': tick - total, 'len': total,
                     'meter': bar_meter or meter,
                     'kind': 'notes' if has_notes else 'rest', 'tokens': bar_buf,
                     'line': bar_first_line})
        # tick وصلت نهاية المازورة أثناء قراءة الرموز؛ لا نضيفها مرة ثانية
        bar_buf = []
        bar_start_tick = None
        bar_meter = None
        acc_state = {}

    def start_bar_if_needed(tok):
        nonlocal bar_start_tick, bar_meter, bar_first_line
        if bar_start_tick is None:
            bar_start_tick = tick
            bar_meter = meter
            bar_first_line = last_line_no

    for raw_line in text.split('\n'):
        last_line_no += 1
        s = raw_line.strip()
        if not s:
            continue
        # ---- معلومات (fields) ----
        if s.startswith('w:'):
            # عند قراءة صوت غير صوت الغناء (مثل Ins) لا تُقرأ كلمات أصوات أخرى.
            if voice is not None and voice != 'Vocal':
                continue
            toks = s[2:].strip().split()
            if toks:
                w_raw.append({'tokens': toks, 'line': last_line_no})
            continue
        if s.startswith(('W:', 'H:', 'N:', 'R:', 'B:', 'D:', 'F:', 'G:', 'I:', 'S:', 'O:', 'r:')):
            continue
        if re.match(r'^[A-Za-z]:', s):
            tag = s[0]
            val = s[2:].strip()
            if tag == 'V':
                cur_voice = val.split()[0] if val else ''
                continue
            # حقول مكرّرة لصوت آخر في ABC متعدد الأصوات: لا تغيّر إعدادات صوتنا المختار
            if (tag in 'KMLQ' and voice is not None and cur_voice is not None
                    and cur_voice != voice and (bars or bar_buf)):
                continue
            if tag == 'L':
                m = re.match(r'\d+/\s*(\d+)', val)
                if not m:
                    err(f'L: غير مفهوم: {val}')
                else:
                    Lden = int(m.group(1))
                    if Lden <= 0 or 32 % Lden != 0:
                        err(f'L:1/{Lden} غير مدعوم (المدعوم 1/16 أو 1/32 أو 1/8...)')
                        unit_ticks = max(1, 32 // max(Lden, 1))
                    else:
                        unit_ticks = 32 // Lden
                continue
            if tag == 'M':
                if bar_buf:
                    err('تغيير M: في منتصف مازورة')
                meter = val.split()[0] if val else '4/4'
                if initial_meter is None:
                    initial_meter = meter
                continue
            if tag == 'K':
                if bar_buf:
                    # مفتاح جديد داخل مازورة عبر حقل مستقل: مسموح نظريًا لكن ننبه
                    warnings.append(f'سطر {last_line_no}: K: تغيّر بعد نغمات في نفس المازورة')
                key = normalize_key_field(val)
                key_events.append((tick, key))
                acc_state = {}
                if initial_key is None:
                    initial_key = key
                continue
            if tag == 'Q':
                tempo_raw = val
                m = re.search(r'=\s*([0-9]+(?:\.[0-9]+)?)', val) or re.search(r'([0-9]+(?:\.[0-9]+)?)\s*$', val)
                if m:
                    bpm = float(m.group(1))
                continue
            if tag == 'X':
                xref = val
                continue
            if tag == 'T':
                title = (title + ' ' + val).strip() if title else val
                continue
            # حقول أخرى نتجاهلها
            continue
        # ---- سطر موسيقي ----
        if voice is not None and cur_voice != voice:
            continue
        # إزالة تعليق النهاية
        if '%' in s:
            s = s.split('%', 1)[0].strip()
            if not s:
                continue
        i = 0
        while i < len(s):
            ch = s[i]
            if ch.isspace():
                i += 1
                continue
            if ch == '|':
                close_bar()
                i += 1
                continue
            if ch == '[':
                j = s.find(']', i)
                if j < 0:
                    err('قوس [ بلا إغلاق ]')
                    break
                ins = s[i + 1:j].strip()
                i = j + 1
                if ins.startswith('K:'):
                    key = normalize_key_field(ins[2:])
                    key_events.append((tick, key))
                    acc_state = {}
                    if initial_key is None:
                        initial_key = key
                elif ins.startswith('M:'):
                    if bar_buf:
                        err('تغيير [M:] داخل مازورة')
                    meter = ins[2:].strip().split()[0]
                    if initial_meter is None:
                        initial_meter = meter
                elif ins.startswith('L:'):
                    m = re.match(r'\d+/\s*(\d+)', ins[2:].strip())
                    if m and 32 % int(m.group(1)) == 0:
                        Lden = int(m.group(1))
                        unit_ticks = 32 // Lden
                elif ins.startswith('Q:'):
                    tempo_raw = ins[2:].strip()
                    mm = re.search(r'=\s*([0-9]+(?:\.[0-9]+)?)', tempo_raw)
                    if mm:
                        bpm = float(mm.group(1))
                elif ins:
                    warnings.append(f'سطر {last_line_no}: عنصر [..] غير مدعوم في الغناء: {ins[:20]}')
                continue
            if ch == '^':
                # قد تكون [K:...]? لا، هنا إشارة عرضية
                pass
            if ch in 'ABCDEFGabcdefg^_=':
                # إشارة عرضية + حرف + أوكتاف + مدة + ربط
                acc = ''
                while i < len(s) and s[i] in '^_=':
                    acc += s[i]
                    i += 1
                if i >= len(s) or s[i] not in 'ABCDEFGabcdefg':
                    err(f'إشارة عرضية بلا حرف نغمة عند {s[i:i+12]!r}')
                    continue
                c = s[i]
                i += 1
                letter = c.upper()
                octv = 1 if c.islower() else 0
                while i < len(s) and s[i] in ",'":
                    octv += 1 if s[i] == "'" else -1
                    i += 1
                units, i = _parse_duration(s, i)
                dur = units * unit_ticks
                if abs(dur - round(dur)) > 1e-6 or round(dur) <= 0:
                    err(f'مدة غير مضبوطة على الشبكة: {units} وحدة')
                    dur = max(1, int(round(dur)))
                dur = int(round(dur))
                tie = False
                if i < len(s) and s[i] == '-':
                    tie = True
                    i += 1
                if acc:
                    if '=' in acc:
                        val = 0
                    else:
                        val = acc.count('^') - acc.count('_')
                    acc_state[(letter, octv)] = val
                else:
                    val = acc_state.get((letter, octv))
                    if val is None:
                        val = key_alternations(key).get(letter, 0)
                midi = abc_note_midi(letter, octv, val, key)
                start_bar_if_needed(None)
                tok = {'kind': 'note', 'tick': tick, 'dur': dur, 'midi': midi,
                       'letter': letter, 'octv': octv, 'tie': tie,
                       'bar': None, 'line': last_line_no}
                bar_buf.append(tok)
                raw_notes.append(tok)
                tick += dur
                continue
            if ch == 'z':
                i += 1
                units, i = _parse_duration(s, i)
                dur = units * unit_ticks
                if abs(dur - round(dur)) > 1e-6 or round(dur) <= 0:
                    err(f'مدة سكتة غير مضبوطة: {units}')
                    dur = max(1, int(round(dur)))
                dur = int(round(dur))
                start_bar_if_needed(None)
                bar_buf.append({'kind': 'rest', 'tick': tick, 'dur': dur})
                tick += dur
                continue
            if ch == 'Z':
                i += 1
                num = 0
                while i < len(s) and s[i].isdigit():
                    num = num * 10 + int(s[i])
                    i += 1
                n = num or 1
                if bar_buf:
                    err('Z داخل مازورة فيها عناصر')
                else:
                    bar_start_tick = tick
                    bar_meter = meter
                    bar_first_line = last_line_no
                    bar_buf.append({'kind': 'zmulti', 'n': n})
                continue
            if ch in '><xXyY':
                # زخارف/أربطة مرنة غير مدعومة في هذه النسخة
                err(f'رمز ABC غير مدعوم: {ch!r}')
                i += 1
                continue
            if ch == '-':
                err('شرطة ربط في غير موضع')
                i += 1
                continue
            if ch in '(){}':
                warnings.append(f'سطر {last_line_no}: قوس زخرفة/سلور {ch!r} تم تجاهله')
                i += 1
                continue
            err(f'رمز غير معروف {ch!r} في السطر الموسيقي')
            i += 1
    if bar_buf:
        err('مازورة غير مغلقة بخط عمودي | في نهاية الملف')
        close_bar()

    if initial_key is None:
        initial_key = key
    if initial_meter is None:
        initial_meter = meter

    # ---- دمج الأربطة وتجميع النوتات ----
    events: list[dict] = []
    pending = None
    open_tie_rest = False
    for bar in bars:
        if bar['kind'] == 'silent':
            if pending is not None:
                err('ربطة مفتوحة تعبرها مازورة صامتة')
                events.append(pending)
                pending = None
            continue
        for tok in bar['tokens']:
            if tok['kind'] == 'rest':
                if pending is not None and not open_tie_rest:
                    err('ربطة مفتوحة تقطعها سكتة')
                    open_tie_rest = True
                continue
            if pending is None:
                ev = {'idx': len(events), 'start': tok['tick'], 'dur': tok['dur'],
                      'midi': tok['midi'], 'tokens': [tok],
                      'bars': [tok['bar']], 'crosses_bar': False, 'lyric': None,
                      'tie_from_prev': False}
                if tok['tie']:
                    pending = ev
                else:
                    events.append(ev)
            else:
                if tok['midi'] != pending['midi']:
                    warnings.append(f'سطر {tok["line"]}: ربطة بين نغمتين مختلفتين ({pending["midi"]}→{tok["midi"]}) — أخذنا الأولى')
                pending['dur'] += tok['dur']
                pending['tokens'].append(tok)
                if tok['bar'] not in pending['bars']:
                    pending['bars'].append(tok['bar'])
                pending['crosses_bar'] = pending['crosses_bar'] or (tok['bar'] != pending['bars'][0])
                if not tok['tie']:
                    events.append(pending)
                    pending = None
                    open_tie_rest = False
    if pending is not None:
        err('ربطة مفتوحة بلا نغمة تالية في نهاية الملف')
        events.append(pending)
        pending = None
    # ---- محاذاة w: على أحداث النوتات (ربطة = حدث واحد) ----
    lyric_groups: list[dict] = []
    pos = 0
    flat = []
    for g in w_raw:
        toks = g['tokens']
        start = pos
        end = pos + len(toks)
        if end > len(events):
            err(f'سطر {g["line"]}: w: فيه {len(toks)} مقطعًا لكن بقي {len(events)-pos} نغمة فقط')
            end = len(events)
            toks_use = toks[:max(0, end - start)]
        else:
            toks_use = toks
        lyric_groups.append({'idx': len(lyric_groups), 'tokens': toks,
                             'event_start': start, 'event_end': min(end, len(events)),
                             'line': g['line']})
        for k, ev in enumerate(events[start:min(end, len(events))]):
            ev['lyric'] = toks[k]
        flat.extend(toks)
        pos = end
    if require_lyrics:
        if len(w_raw) == 0:
            err('لا توجد أسطر w: في السكور')
        elif len(flat) != len(events):
            err(f'عدد رموز w: ({len(flat)}) != عدد النوتات المدموجة ({len(events)})')
    elif flat and len(flat) > len(events):
        err('w: أطول من النوتات')
    for k, ev in enumerate(events):
        ev['idx'] = k
        ev['end'] = ev['start'] + ev['dur']

    return {'ok': len(errors) == 0, 'errors': errors, 'warnings': warnings,
            'title': title, 'xref': xref, 'Lden': Lden, 'unit_ticks': unit_ticks,
            'bpm': bpm, 'tempo_raw': tempo_raw,
            'initial_meter': initial_meter, 'initial_key': initial_key,
            'bars': bars, 'events': events, 'lyric_groups': lyric_groups,
            'key_events': key_events, 'total_ticks': tick,
            'meters': [b['meter'] for b in bars], 'n_notes': len(events),
            'raw_notes': len(raw_notes), 'lyric_tokens_total': len(flat)}


# ---------------------------------------------------------------------------
# 5) استخراج صوت الغناء من ABC_SCORE (pkl) + توزيع الأسطر والمقاطع
# ---------------------------------------------------------------------------
def extract_source_vocal(abc_score: str, pkl_notes: list | None = None) -> dict:
    """يقرأ ABC_SCORE (فيه Vocal + Ins) ويستخرج خط Vocal فقط.

    إن مُرّر pkl_notes = score_melody_vocal [[onset,offset,midi],...] نأخذ
    النغمات منه بالترتيب (بعد التحقق أن عدد الأحداث المدموجة يطابقه).
    """
    p = read_abc(abc_score, voice='Vocal', strict=False, require_lyrics=False)
    ok = not p['errors']
    if pkl_notes is not None:
        evs = p['events']
        if len(evs) != len(pkl_notes):
            p['errors'].append(f'عدد نغمات ABC المدموجة ({len(evs)}) != pkl ({len(pkl_notes)})')
            ok = False
        else:
            for ev, pn in zip(evs, pkl_notes):
                ev['midi'] = int(pn[2])
                ev['onset_s'] = float(pn[0])
                ev['offset_s'] = float(pn[1])
                ev['center_s'] = (float(pn[0]) + float(pn[1])) / 2.0
    # توحيد أحداث المفتاح حسب tick (آخر حدث يفوز)
    ke = {}
    for t, k in p['key_events']:
        ke[t] = k
    p['key_events'] = sorted(ke.items())
    p['ok'] = ok
    return p


def assign_notes_to_lines(centers: list[float], line_spans: list[tuple[float, float]],
                          syll_counts: list[int], alpha: float = 0.0):
    """توزيع النوتات على أسطر الكلمات (DP): كل سطر يأخذ نوتات متتالية >= عدد مقاطعه.

    centers: وقت مركز كل نوتة (ثانية). line_spans: (بداية، نهاية) لكل سطر.
    التكلفة = مربع المسافة من مركز النوتة إلى مدى السطر. يرجع (ranges, cost) أو (None, inf).
    """
    N = len(centers)
    L = len(syll_counts)
    if L == 0:
        return [], 0.0
    if sum(syll_counts) > N:
        return None, float('inf')
    suffix = [0] * (L + 1)
    for i in range(L - 1, -1, -1):
        suffix[i] = suffix[i + 1] + syll_counts[i]
    prefix_s = 0
    dp_prev = None
    backs = []
    INF = 1e100
    for i in range(L):
        a, b = line_spans[i]
        pref = [0.0] * (N + 1)
        for j in range(N):
            t = centers[j]
            if t < a:
                d = a - t
            elif t > b:
                d = t - b
            else:
                d = 0.0
            pref[j + 1] = pref[j] + d * d
        s = syll_counts[i]
        prefix_s += s
        maxk = N - suffix[i + 1]
        dp_cur = [INF] * (N + 1)
        bk = [-1] * (N + 1)
        if i == 0:
            for k in range(s, maxk + 1):
                dp_cur[k] = pref[k]
                bk[k] = 0
        else:
            best = INF
            bestj = -1
            for k in range(0, maxk + 1):
                j = k - s
                if j >= 0 and dp_prev[j] < INF / 2:
                    val = dp_prev[j] - pref[j]
                    if alpha and j > 0:
                        gap = centers[j] - centers[j - 1]
                        val -= alpha * min(max(gap, 0.0), 0.8)
                    if val < best:
                        best = val
                        bestj = j
                if k >= prefix_s and best < INF / 2:
                    dp_cur[k] = pref[k] + best
                    bk[k] = bestj
        dp_prev = dp_cur
        backs.append(bk)
    if dp_prev is None or dp_prev[N] >= INF / 2:
        return None, float('inf')
    k = N
    ranges = [(0, 0)] * L
    for i in range(L - 1, -1, -1):
        j = backs[i][k]
        ranges[i] = (j, k)
        k = j
    return ranges, dp_prev[N]


def align_line_syllables(note_onsets: list[float], words: list[dict]) -> dict | None:
    """توزيع مقاطع كلمات سطر على نوتاته (DP): كل مقطع على نوتة، والزائد مليسما _.

    note_onsets: أوقات بداية النوتات بالترتيب. words: [{'word','start','end'}].
    النغمة الأولى تحمل أول مقطع دائمًا؛ النوتات الزائدة بعد آخر مقطع تأخذ _.
    """
    syllables: list[str] = []
    expected: list[float] = []
    for w in words:
        syl = syllabify(w['word'])
        k = len(syl)
        if k == 0:
            continue
        a, b = float(w.get('start', 0.0)), float(w.get('end', 0.0))
        for r, s in enumerate(syl):
            syllables.append(s)
            expected.append(a + (b - a) * (r + 0.5) / k)
    S, N = len(syllables), len(note_onsets)
    if S == 0 or N < S or N == 0:
        return None
    INF = 1e100
    # dp[j] لأول مقطع: مثبت على النوتة 0
    dp_prev = [INF] * N
    dp_prev[0] = (note_onsets[0] - expected[0]) ** 2
    backs = [[-1] * N for _ in range(S)]
    for a in range(1, S):
        dp_cur = [INF] * N
        best = INF
        bestj = -1
        # يجب إبقاء نوتات كافية للمقاطع المتبقية: j <= N - (S - a)
        jmax = N - S + a  # أقصى فهرس للنوتة a (شاملًا)
        for j in range(a, jmax + 1):
            k = j - 1
            if dp_prev[k] < best:
                best = dp_prev[k]
                bestj = k
            if best < INF / 2:
                dp_cur[j] = best + (note_onsets[j] - expected[a]) ** 2
                backs[a][j] = bestj
        dp_prev = dp_cur
    # آخر مقطع: أي نوتة من S-1 حتى النهاية (الباقي مليسما)
    bestj = min(range(S - 1, N), key=lambda j: dp_prev[j])
    if dp_prev[bestj] >= INF / 2:
        return None
    js = [0] * S
    js[S - 1] = bestj
    for a in range(S - 1, 0, -1):
        js[a - 1] = backs[a][js[a]]
    tokens = ['_'] * N
    for a, j in enumerate(js):
        tokens[j] = syllables[a]
    return {'tokens': tokens, 'syllables': syllables, 'note_indices': js,
            'cost': dp_prev[bestj]}


# ---------------------------------------------------------------------------
# 6) مزايا الحيوية (تعريف واحد مشترك للجميع)
# ---------------------------------------------------------------------------
def bar_rhythm_template(bar: dict) -> tuple:
    """قالب إيقاع مازورة: مدد النوتات فقط بوحدات 1/16 (جولة، حد أدنى 1)، بلا سكتات."""
    ds = []
    for t in bar.get('tokens', []):
        if isinstance(t, dict) and t.get('kind') == 'note':
            ds.append(max(1, int(round(t['dur'] / 2.0))))
    return tuple(ds)


def _is_melisma_token(tok) -> bool:
    return tok in ('_', '*')


def score_features(parsed: dict) -> dict:
    """مزايا الحيوية لسكور مقروء (read_abc). نفس التعريف تُستخدم في refs/stats/check."""
    events = parsed.get('events', [])
    bars = parsed.get('bars', [])
    groups = parsed.get('lyric_groups', [])
    N = len(events)
    out: dict = {'n_notes': N, 'n_bars': len(bars),
                 'n_lyric_groups': len(groups), 'n_lyric_tokens': 0}
    if N == 0:
        return out
    pitches = [e['midi'] for e in events]
    p05, p95 = percentile(pitches, 5), percentile(pitches, 95)
    out['range_semitones'] = _r(p95 - p05)
    out['midi_min'] = min(pitches)
    out['midi_max'] = max(pitches)
    # قوالب الإيقاع (على مستوى المازورات ذات النوتات)
    tmpls = [bar_rhythm_template(b) for b in bars if b.get('kind') == 'notes']
    tmpls = [t for t in tmpls if t]
    if tmpls:
        c = Counter(tmpls)
        tot = len(tmpls)
        top = c.most_common(3)
        out['top3_rhythm_share'] = _r(sum(v for _, v in top) / tot)
        out['top1_rhythm_share'] = _r(top[0][1] / tot)
        out['n_unique_rhythm_templates'] = len(c)
        out['rhythm_top3'] = [{'template': list(k), 'share': _r(v / tot)} for k, v in top]
    # بداية كل سطر: أول نوتة من مجموعته على أول المازورة؟
    bar_starts = {b['start'] for b in bars if b.get('start') is not None}
    gstarts = []
    for g in groups:
        a, b = g.get('event_start', 0), g.get('event_end', 0)
        if b > a and a < N:
            gstarts.append(events[a]['start'])
    if gstarts:
        out['downbeat_line_starts'] = _r(sum(1 for t in gstarts if t in bar_starts) / len(gstarts))
        out['n_lines_with_notes'] = len(gstarts)
    # السكتات داخل المدى الغنائي النشط
    first_start = events[0]['start']
    last_end = max(e['start'] + e['dur'] for e in events)
    span = last_end - first_start
    if span > 0:
        note_time = sum(e['dur'] for e in events)
        out['rest_share'] = _r(max(0.0, min(1.0, 1.0 - note_time / span)))
    # أربطة تعبر خطوط المازورات
    out['barline_tie_share'] = _r(sum(1 for e in events if e.get('crosses_bar')) / N)
    # القفزات > 4 أنصاف تون
    if N > 1:
        leaps = sum(1 for a, b in zip(pitches, pitches[1:]) if abs(a - b) > 4)
        out['leap_gt4_share'] = _r(leaps / (N - 1))
        out['leap_gt4_count'] = leaps
    # بدايات خارج الضربة (ربع النغمة = 8 ticks)
    if bars:
        starts = [b['start'] for b in bars]  # تصاعدية
        off = 0
        for e in events:
            i = bisect.bisect_right(starts, e['start']) - 1
            bi = max(0, min(i, len(bars) - 1))
            loc = e['start'] - bars[bi]['start']
            if loc % 8 != 0:
                off += 1
        out['offbeat_share'] = _r(off / N)
    # المليسما/المقاطع من رموز w:
    flat = [e.get('lyric') for e in events if e.get('lyric') is not None]
    if flat:
        S = sum(1 for t in flat if not _is_melisma_token(t))
        out['n_lyric_tokens'] = len(flat)
        out['n_syllables'] = S
        out['melisma_share'] = _r((N - S) / N) if N else None
        out['notes_per_syllable'] = _r(N / S, 3) if S else None
    # إحصاءات طول الأسطر
    lens = [g['event_end'] - g['event_start'] for g in groups if g.get('event_end', 0) > g.get('event_start', 0)]
    if lens:
        out['line_len_median'] = statistics.median(lens)
        out['line_len_min'] = min(lens)
        out['line_len_max'] = max(lens)
    return out


def features_from_events(events: list[dict], bars: list[dict], groups: list[dict]) -> dict:
    """نسخة مختصرة: score_features على dict مفاتيحه events/bars/lyric_groups."""
    return score_features({'events': events, 'bars': bars, 'lyric_groups': groups})


# === APPEND ===


# ---------------------------------------------------------------------------
# 6) مقاييس الحيوية/الرتابة على مستوى السكور (مشتركة بين stats.py و check.py)
# ---------------------------------------------------------------------------

def _q16(dur_ticks: float) -> int:
    """تكميم المدة إلى وحدات 1/16 (tick=1/32) بحد أدنى وحدة واحدة."""
    return max(1, int(round(float(dur_ticks) / 2.0)))


def _line_events(events: list[dict], group: dict) -> list[dict]:
    a = int(group.get('event_start', 0))
    b = int(group.get('event_end', 0))
    if a < 0 or b <= a or a >= len(events):
        return []
    return events[a:min(b, len(events))]


def _max_exact_motif_repeat(line_evs: list[list[dict]], k: int) -> int:
    c = Counter()
    for es in line_evs:
        for i in range(len(es) - k + 1):
            sig = tuple((int(e['midi']), _q16(e['dur'])) for e in es[i:i + k])
            c[sig] += 1
    return max(c.values()) if c else 0


def liveliness_metrics(parsed: dict) -> dict:
    """مقاييس الحيوية/الرتابة لسكور مقروء بـ read_abc.

    التعريفات هنا هي المرجع الوحيد الذي تستعمله stats.py (للتوزيعات) و check.py
    (للتحذيرات) حتى لا تختلف العتبات عن القياس.
    """
    events = parsed.get('events', [])
    bars = parsed.get('bars', [])
    groups = parsed.get('lyric_groups', [])
    N = len(events)
    out: dict = {
        'n_notes': N, 'n_bars': len(bars), 'n_lines': len(groups),
        'n_notes_out_of_vocal_range': None,
    }
    if N == 0:
        return out
    pitches = [int(e['midi']) for e in events]
    out['midi_min'] = min(pitches)
    out['midi_max'] = max(pitches)
    out['range_semitones'] = _r(percentile(pitches, 95) - percentile(pitches, 5))

    # ---- قوالب الإيقاع على مستوى المازورة (المازورات ذات النوتات فقط) ----
    tmpls = []
    same_run_max = 0
    run = 0
    prev_t = None
    for b in bars:
        if b.get('kind') != 'notes':
            run = 0
            prev_t = None
            continue
        t = tuple(bar_rhythm_template(b))
        if not t:
            run = 0
            prev_t = None
            continue
        tmpls.append(t)
        if t == prev_t:
            run += 1
        else:
            run = 1
            prev_t = t
        same_run_max = max(same_run_max, run)
    out['n_rhythm_bars'] = len(tmpls)
    out['same_template_run_max'] = same_run_max
    if tmpls:
        c = Counter(tmpls)
        tot = len(tmpls)
        top = c.most_common(3)
        out['top1_rhythm_share'] = _r(top[0][1] / tot)
        out['top3_rhythm_share'] = _r(sum(v for _, v in top) / tot)
        out['n_unique_rhythm_templates'] = len(c)
        out['rhythm_top1_template'] = list(top[0][0])
        out['rhythm_top3'] = [{'template': list(k), 'share': _r(v / tot)} for k, v in top]

    # ---- الأسطر: مواضع البداية، الكنتور، القفلات ----
    line_evs: list[list[dict]] = []
    line_tokens: list[list[str]] = []
    gstarts: list[int] = []
    for g in groups:
        es = _line_events(events, g)
        if not es:
            continue
        line_evs.append(es)
        gstarts.append(int(es[0]['start']))
        toks = [str(x) for x in (g.get('tokens') or g.get('lyric_groups') or []) if x is not None]
        if not toks:
            toks = [str(e.get('lyric')) for e in es if e.get('lyric') is not None]
        line_tokens.append(toks)
    bar_starts = {int(b['start']) for b in bars}
    if gstarts:
        flags = [t in bar_starts for t in gstarts]
        out['downbeat_line_starts'] = _r(sum(flags) / len(flags))
        out['downbeat_line_count'] = sum(flags)
        out['downbeat_line_indices'] = [i for i, f in enumerate(flags) if f]
        cur = 0
        best = 0
        best_end = -1
        for i, f in enumerate(flags):
            cur = cur + 1 if f else 0
            if cur > best:
                best = cur
                best_end = i
        out['max_consecutive_downbeat_starts'] = best
        out['max_consecutive_downbeat_start_at'] = (best_end - best + 1) if best else None
        # Same entry/rest offset from bar start on most lines (safe repeated habit).
        if bars:
            sorted_starts = sorted(int(b['start']) for b in bars)
            sigs = []
            for t in gstarts:
                i = max(0, min(bisect.bisect_right(sorted_starts, t) - 1, len(sorted_starts) - 1))
                loc = t - sorted_starts[i]
                sigs.append(max(0, int(round(loc / 2.0))))
            if sigs:
                c = Counter(sigs)
                mode, count = c.most_common(1)[0]
                out['line_start_pattern_share'] = _r(count / len(sigs))
                out['line_start_pattern_mode_16'] = mode
                out['line_start_pattern_line_indices'] = [i for i, s in enumerate(sigs) if s == mode]
    out['n_lines_with_notes'] = len(line_evs)

    # ---- المليسما على مستوى السطر (وجودها / في نهاية السطر) ----
    if line_tokens:
        any_flags = []
        end_flags = []
        for toks in line_tokens:
            if not toks:
                continue
            any_flags.append(any(_is_melisma_token(t) for t in toks))
            end_flags.append(_is_melisma_token(toks[-1]))
        if any_flags:
            out['melisma_line_share'] = _r(sum(any_flags) / len(any_flags))
            out['melisma_end_line_share'] = _r(sum(end_flags) / len(end_flags))
            out['melisma_end_line_indices'] = [i for i, f in enumerate(end_flags) if f]

    # ---- السكتات داخل المدى الغنائي النشط ----
    first_start = min(int(e['start']) for e in events)
    last_end = max(int(e['start']) + int(e['dur']) for e in events)
    span = last_end - first_start
    if span > 0:
        note_time = sum(int(e['dur']) for e in events)
        out['rest_share'] = _r(max(0.0, min(1.0, 1.0 - note_time / span)))
    # ---- حشو آخر المازورة: سكتة نهاية السطر حتى ختام مازورته ----
    total_ticks = int(parsed.get('total_ticks') or 0)
    if total_ticks > 0:
        pad_ticks = 0
        for g in groups:
            es = _line_events(events, g)
            if not es:
                continue
            last = es[-1]
            b_idxs = last.get('bars') or []
            if not b_idxs:
                continue
            bi = max(0, min(int(b_idxs[-1]), len(bars) - 1))
            b = bars[bi]
            bar_end = int(b['start']) + int(b['len'])
            pad_ticks += max(0, bar_end - int(last['end']))
        out['trailing_padding_ticks_32'] = pad_ticks
        out['trailing_padding_share'] = _r(pad_ticks / total_ticks)

    # ---- الأربطة العابرة لخطوط المازورات ----
    n_ties = sum(1 for e in events if e.get('crosses_bar'))
    out['barline_tie_count'] = n_ties
    out['barline_tie_share'] = _r(n_ties / N)

    # ---- القفزات > 4 أنصاف تون ----
    if N > 1:
        leaps = sum(1 for a, b in zip(pitches, pitches[1:]) if abs(a - b) > 4)
        out['leap_gt4_count'] = leaps
        out['leap_gt4_share'] = _r(leaps / (N - 1))

    # ---- بدايات النوتات خارج ضربة الربع (8 ticks) داخل المازورة ----
    if bars:
        starts = [int(b['start']) for b in bars]
        off = 0
        for e in events:
            i = bisect.bisect_right(starts, int(e['start'])) - 1
            bi = max(0, min(i, len(bars) - 1))
            if (int(e['start']) - starts[bi]) % 8 != 0:
                off += 1
        out['offbeat_share'] = _r(off / N)

    # ---- المليسما ----
    flat = [e.get('lyric') for e in events if e.get('lyric') is not None]
    if flat:
        S = sum(1 for t in flat if not _is_melisma_token(t))
        out['n_syllables'] = S
        out['melisma_share'] = _r((N - S) / N) if N else None
        out['notes_per_syllable'] = _r(N / S, 3) if S else None

    # ---- توزيع الطبقات بين الأسطر وقفلاتها ----
    if line_evs:
        means = [statistics.mean(int(e['midi']) for e in es) for es in line_evs]
        out['line_mean_min'] = _r(min(means), 2)
        out['line_mean_max'] = _r(max(means), 2)
        out['line_mean_spread'] = _r(max(means) - min(means), 2)
        finals = [int(es[-1]['midi']) for es in line_evs]
        pcs = [p % 12 for p in finals]
        c_pc = Counter(pcs)
        c_exact = Counter(finals)
        out['cadence_same_pc_share'] = _r(max(c_pc.values()) / len(pcs))
        out['cadence_dominant_pc'] = c_pc.most_common(1)[0][0]
        out['cadence_same_pitch_share'] = _r(max(c_exact.values()) / len(finals))

    # ---- تشابه افتتاحيات الأسطر المتجاورة (أول 3 نوتات: خطوات + مدد 1/16) ----
    sigs: list = []
    for es in line_evs:
        if len(es) >= 3:
            seg = es[:3]
            steps = tuple(int(seg[i + 1]['midi']) - int(seg[i]['midi']) for i in range(2))
            durs = tuple(_q16(e['dur']) for e in seg)
            sigs.append((steps, durs))
        else:
            sigs.append(None)
    if len(sigs) >= 2:
        n_adj = sum(1 for a, b in zip(sigs, sigs[1:]) if a is not None and a == b)
        out['adjacent_same_opening_count'] = n_adj
        out['adjacent_same_opening_share'] = _r(n_adj / (len(sigs) - 1))

    # ---- تكرار موتيف حرفي (MIDI + مدة 1/16) 4 أو 5 نوتات داخل السطور ----
    out['exact3_max_repeat'] = _max_exact_motif_repeat(line_evs, 3)
    out['exact4_max_repeat'] = _max_exact_motif_repeat(line_evs, 4)
    out['exact5_max_repeat'] = _max_exact_motif_repeat(line_evs, 5)

    # ---- النَّفَس بين الأسطر المتجاورة ----
    if len(line_evs) >= 2:
        gaps = []
        for prev, cur in zip(line_evs, line_evs[1:]):
            prev_end = int(prev[-1]['start']) + int(prev[-1]['dur'])
            gaps.append(int(cur[0]['start']) - prev_end)
        n_pos = sum(1 for g in gaps if g > 0)
        out['interline_pairs'] = len(gaps)
        out['positive_breaths'] = n_pos
        out['interline_breath_share'] = _r(n_pos / len(gaps))
        out['interline_gap_max_beats'] = _r(max(gaps) / 8.0, 3)
    return out


def pct_summary(values: list[float]) -> dict:
    """ملخص توزيع: n، أدنى/أعلى، متوسط، ومئينات 5/25/50/75/95."""
    vals = [float(v) for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if not vals:
        return {'n': 0}
    vals_s = sorted(vals)
    return {
        'n': len(vals),
        'mean': _r(statistics.mean(vals)),
        'min': _r(min(vals)),
        'p05': _r(percentile(vals_s, 5)),
        'p25': _r(percentile(vals_s, 25)),
        'median': _r(statistics.median(vals_s)),
        'p75': _r(percentile(vals_s, 75)),
        'p95': _r(percentile(vals_s, 95)),
        'max': _r(max(vals)),
    }
