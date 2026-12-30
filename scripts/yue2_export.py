#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yue2_export.py — convert Lahn authoring ABC into the native YuE2 dialect.

Lahn keeps its authoring format (single melodic line, `w:` lyrics, provenance
comments). The downstream YuE2 parser accepts only a fixed two-voice plan:
exact header, 1–4 measures per voice group, allowed durations, explicit
accidentals, section labels from the native vocabulary, and a final `Z|` rest
in both voices.

This module is the deterministic export boundary:

  authoring .abc  ──►  native .abc  +  sidecar .json

The bank/reference corpus is never modified. Lyrics and provenance stay in the
sidecar; the authoring file keeps `w:` for the agent and Lahn's check.py.

CLI:
    python3 scripts/yue2_export.py AUTHORING.abc -o score.abc [--sidecar side.json]
    python3 scripts/yue2_export.py AUTHORING.abc -o score.abc --sections sections.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402
import yue2_abc  # noqa: E402
import yue2_check  # noqa: E402

UNITS_TICKS = 32  # L:1/32 == one internal tick (1/32 of a whole note)
ALLOWED_DURATIONS = tuple(sorted((1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48)))
ALLOWED_LABELS = yue2_check.ALLOWED_LABELS
VOCAL_LINE = 'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"'
INS_LINE = 'V: Ins clef=treble name="Ins Melody" snm="Inst."'

# Lahn internal roles -> YuE2 section labels. This is only an export mapping;
# the internal taxonomy is unchanged.
ROLE_TO_LABEL = {
    'opening': 'intro', 'intro': 'intro', 'بداية': 'intro', 'افتتاح': 'intro',
    'verse': 'verse', 'بيت': 'verse', 'بيت/مقطع': 'verse', 'مقطع': 'verse',
    'build': 'pre-chorus', 'بناء': 'pre-chorus', 'pre-chorus': 'pre-chorus', 'prechorus': 'pre-chorus',
    'hook': 'chorus', 'chorus': 'chorus', 'لازمة': 'chorus', 'كورس': 'chorus',
    'peak': 'chorus', 'ذروة': 'chorus',
    'bridge': 'bridge', 'جسر': 'bridge',
    'interlude': 'interlude', 'فاصل': 'interlude', 'فاصلة': 'interlude',
    'release': 'bridge', 'خفوت': 'bridge', 'calm': 'bridge', 'هدوء': 'bridge',
    'closing': 'outro', 'outro': 'outro', 'ختام': 'outro', 'خاتمة': 'outro', 'نهاية': 'outro',
}
_NATIVE_KEYS = set(yue2_abc.KEYS)
_MAJOR_BY_PC = {0: 'C', 1: 'C#', 2: 'D', 3: 'Eb', 4: 'E', 5: 'F',
                6: 'F#', 7: 'G', 8: 'Ab', 9: 'A', 10: 'Bb', 11: 'B'}
_MINOR_BY_PC = {0: 'Cm', 1: 'C#m', 2: 'Dm', 3: 'Ebm', 4: 'Em', 5: 'Fm',
                6: 'F#m', 7: 'Gm', 8: 'Abm', 9: 'Am', 10: 'Bbm', 11: 'Bm'}
_MODE_RE = re.compile(r'^([A-G](?:#|b)?)(.*)$')


class ExportError(ValueError):
    """The authoring score could not be converted to a valid native score."""


# ---------------------------------------------------------------------------
# Helpers: keys, labels, durations
# ---------------------------------------------------------------------------
def native_key(raw_key: str) -> str:
    """Map a Lahn/modal key spelling to a standard native major/minor key."""
    raw = str(raw_key or 'C').strip()
    if not raw:
        return 'C'
    raw = re.sub(r'^K\s*:\s*', '', raw, flags=re.I).strip()
    norm = abclib.normalize_key_field(raw)
    if raw in _NATIVE_KEYS:
        return raw
    if norm in _NATIVE_KEYS:
        return norm
    info = abclib.parse_key_scale(raw)
    text = raw.replace('_', ' ').strip()
    first = text.split()[0] if text else 'C'
    first = first.strip(':,;.()[]{}')
    m = _MODE_RE.match(first)
    if not m:
        return 'C'
    root = m.group(1)
    suffix = (m.group(2) or '').strip(':,;.()[]{}').lower()
    if info is not None:
        is_minor = info.get('intervals') != [0, 2, 4, 5, 7, 9, 11]
    else:
        rest = [t.strip(':,;.()[]{}').strip().lower() for t in text.split()[1:]]
        rest = [t for t in rest if t]
        mode_raw = suffix or ' '.join(rest)
        major_modes = {'', 'maj', 'major', 'ion', 'ionian', 'lyd', 'lydian',
                       'mix', 'mixolydian', 'ajam', 'عجم'}
        is_minor = mode_raw not in major_modes
    cand = root + ('m' if is_minor else '')
    if cand in _NATIVE_KEYS:
        return cand
    # Enharmonic fallback by tonic pitch class (always a key present in the helper).
    root_pc = (abclib.BASE[root[0]]
               + (1 if root[1:2] == '#' else -1 if root[1:2] == 'b' else 0)) % 12
    return (_MINOR_BY_PC if is_minor else _MAJOR_BY_PC)[root_pc]

def _key_tonic_pc(key: str) -> int:
    km = re.match(r'^([A-G])([#b]?)(m?)$', key)
    if not km:
        return 0
    return (abclib.BASE[km.group(1)] + (1 if km.group(2) == '#' else -1 if km.group(2) == 'b' else 0)) % 12


def normalize_label(label: str | None, default: str = 'verse') -> str:
    if not label:
        return default
    s = str(label).strip()
    low = s.lower()
    if low in ALLOWED_LABELS:
        return low
    if low in ROLE_TO_LABEL:
        return ROLE_TO_LABEL[low]
    if s in ROLE_TO_LABEL:
        return ROLE_TO_LABEL[s]
    # common variants
    low2 = low.replace('_', '-')
    if low2 in ROLE_TO_LABEL:
        return ROLE_TO_LABEL[low2]
    return default


_PROVENANCE_PREFIXES = ('أصل', 'اصل', 'origin', 'source', 'provenance', 'lyrics:', 'poem:', 'نص:', 'كلمات:')


def is_provenance_comment(comment: str) -> bool:
    """True for source/lyrics comments that must never set a section label."""
    low = comment.strip().lower()
    return any(low.startswith(p) for p in _PROVENANCE_PREFIXES)


def section_label_from_comment(comment: str) -> str | None:
    """Read a section label only from an explicit section comment.

    Accepted forms: `% section: verse`, `% section verse`, `% قسم: verse`,
    plain role words (`% verse`), and the older structured line comments.
    Provenance comments are ignored.
    """
    s = comment.strip()
    if not s or is_provenance_comment(s):
        return None
    explicit = re.match(r'^(?:section|قسم)\s*[:：-]?\s*(.+)$', s, re.IGNORECASE)
    if explicit:
        return infer_role_label(explicit.group(1).strip())
    return infer_role_label(s)


def infer_role_label(comment: str) -> str | None:
    """Infer a section label from an authoring comment without exposing it."""
    s = comment.strip()
    if s in ALLOWED_LABELS:
        return s
    low = s.lower()
    if low in ALLOWED_LABELS:
        return low
    if low in ROLE_TO_LABEL:
        return ROLE_TO_LABEL[low]
    if s in ROLE_TO_LABEL:
        return ROLE_TO_LABEL[s]
    # Structured labels: "% ---- سطر 3 · بيت/مقطع · ..." or "section | chorus".
    for part in re.split(r'[·|]', s):
        token = part.strip()
        if not token:
            continue
        low_t = token.lower()
        if low_t in ALLOWED_LABELS:
            return low_t
        if low_t in ROLE_TO_LABEL:
            return ROLE_TO_LABEL[low_t]
        if token in ROLE_TO_LABEL:
            return ROLE_TO_LABEL[token]
    # phase4b-style line comments without a clean role token.
    if s.startswith('---') or re.match(r'^(?:قسم\s+)?سطر\s*\d+', s):
        for key, label in (
            ('بداية', 'intro'), ('بيت/مقطع', 'verse'), ('بيت', 'verse'), ('مقطع', 'verse'),
            ('بناء', 'pre-chorus'), ('ذروة', 'chorus'), ('لازمة', 'chorus'),
            ('خفوت', 'bridge'), ('هدوء', 'bridge'), ('فاصل', 'interlude'), ('ختام', 'outro'),
            ('closing', 'outro'), ('release', 'bridge'), ('peak', 'chorus'), ('hook', 'chorus'),
            ('verse', 'verse'), ('build', 'pre-chorus'), ('interlude', 'interlude'),
        ):
            if key in low or key in s:
                return label
    return None


def split_duration(units: int) -> list[int]:
    """Split an integer tick duration into allowed native multipliers."""
    n = int(units)
    if n <= 0:
        raise ExportError(f'non-positive duration: {units}')
    if n in ALLOWED_DURATIONS:
        return [n]
    # Minimal-piece DP over allowed values. For L:1/32, 1 exists so any integer works.
    coins = [c for c in ALLOWED_DURATIONS if c <= n]
    best: list[int | None] = [None] * (n + 1)
    choice = [0] * (n + 1)
    best[0] = []
    for total in range(1, n + 1):
        for c in coins:
            if c > total:
                continue
            prev = best[total - c]
            if prev is None:
                continue
            cand = prev + [c]
            if best[total] is None or len(cand) < len(best[total]):
                best[total] = cand
                choice[total] = c
    if best[n] is None:
        raise ExportError(f'cannot split duration {units} into {ALLOWED_DURATIONS}')
    # Deterministic: preserve descending order within the token.
    return sorted(best[n], reverse=True)


def _dur_text(units: int) -> str:
    return '' if units == 1 else str(units)


_LETTER_ORDER = {letter: i for i, letter in enumerate('CDEFGAB')}


def _native_spell(midi: int, key: str) -> tuple[str, int, int]:
    """Spell a MIDI pitch using the native key signature's accidentals.

    `abclib.spell_midi` remains untouched for Lahn authoring/bank compatibility,
    but its key-signature helper misreads flat-heavy keys.  Export binds to the
    official YuE2 key table instead, so flat keys are spelled idiomatically and
    every sounding pitch is exact.
    """
    value = int(midi)
    defaults = yue2_abc.key_accidentals(key)
    prefer_sharp = sum(defaults.values()) > 0
    pc = value % 12
    best = None
    for letter, natural in abclib.BASE.items():
        diff = (pc - natural) % 12
        if diff > 6:
            diff -= 12
        if abs(diff) > 2:
            continue
        base = value - diff
        octv = (base - natural) // 12 - 5
        in_key = diff == defaults.get(letter, 0)
        cand = (
            0 if in_key else 1,
            0 if in_key else abs(diff),
            0 if diff == 0 or (diff > 0) == prefer_sharp else 1,
            0 if diff == 0 else 1,
            _LETTER_ORDER[letter],
        )
        if best is None or cand < best[0]:
            best = (cand, letter, octv, diff)
    if best is None:
        raise ExportError(f'cannot spell MIDI pitch {midi} in key {key}')
    _, letter, octv, diff = best
    return letter, octv, int(diff)


def _note_text(midi: int, key: str, local_state: dict[str, int]) -> str:
    """Native/YuE2 spelling: alteration propagates by letter across octaves.

    Every note whose alteration differs from the key signature gets an explicit
    accidental (even if repeated in the same bar), so abcjs/YuE2/parser octave
    convention differences cannot change the sounding pitch.
    """
    letter, octv, alt = _native_spell(int(midi), key)
    alt = int(alt)
    default_alt = yue2_abc.key_accidentals(key).get(letter, 0)
    prefix_map = {0: '=', 1: '^', -1: '_', 2: '^^', -2: '__'}
    state = local_state.get(letter, default_alt)
    if alt != default_alt or state != alt:
        prefix = prefix_map[alt]
    else:
        prefix = ''
    local_state[letter] = alt
    if octv <= 0:
        base = letter + ',' * (-octv)
    else:
        base = letter.lower() + "'" * (octv - 1)
    return prefix + base


# ---------------------------------------------------------------------------
# Source scanning for section labels
# ---------------------------------------------------------------------------
def _extract_sections_from_source(text: str, n_bars: int, default: str = 'verse',
                                  bars=None) -> list[str]:
    if bars and all(isinstance(b.get('line'), int) for b in bars):
        line_label: dict[int, str | None] = {}
        current: str | None = None
        for ln, raw in enumerate(text.splitlines(), 1):
            s = raw.strip()
            if s.startswith('%'):
                lab = section_label_from_comment(s[1:].strip())
                if lab:
                    current = lab
            line_label[ln] = current
        labels = [line_label.get(int(b['line'])) or default for b in bars]
        if len(labels) < n_bars:
            labels.extend([default] * (n_bars - len(labels)))
        return labels[:n_bars]
    labels: list[str] = []
    pending: str | None = None
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith('%'):
            lab = section_label_from_comment(s[1:].strip())
            if lab:
                pending = lab
            continue
        if s.startswith('w:') or s.startswith('W:'):
            continue
        if re.match(r'^[A-Za-z]:', s):
            continue
        # music line
        line = s.split('%', 1)[0].strip()
        if '|' not in line:
            continue
        count = 0
        for seg in line.split('|'):
            seg = seg.strip()
            if not seg:
                continue
            m = re.fullmatch(r'Z([0-9]*)', seg)
            if m:
                count += int(m.group(1) or '1')
            else:
                count += 1
        if count:
            labels.extend([pending or default] * count)
    if len(labels) < n_bars:
        labels.extend([default] * (n_bars - len(labels)))
    return labels[:n_bars]


def _normalize_sections_arg(sections, n_bars: int, default: str = 'verse') -> list[str]:
    if isinstance(sections, dict):
        sections = sections.get('bars', sections.get('sections'))
    if isinstance(sections, str):
        sections = json.loads(sections)
    if sections is None:
        return [default] * n_bars
    if not isinstance(sections, list):
        raise ExportError('sections must be a JSON list of labels per bar')
    out = [normalize_label(x, default) for x in sections]
    if len(out) < n_bars:
        out.extend([default] * (n_bars - len(out)))
    return out[:n_bars]


# ---------------------------------------------------------------------------
# Compile a bar / score
# ---------------------------------------------------------------------------
def _compile_bar(bar: dict, key: str) -> str:
    tokens = bar.get('tokens') or []
    if bar.get('kind') == 'silent' or not any(t.get('kind') == 'note' for t in tokens):
        return 'Z'
    local_state: dict[str, int] = {}
    out: list[str] = []
    for tok in tokens:
        kind = tok.get('kind')
        if kind == 'note':
            pieces = split_duration(int(tok['dur']))
            for idx, units in enumerate(pieces):
                base = _note_text(int(tok['midi']), key, local_state)
                tie = '-' if (idx < len(pieces) - 1 or tok.get('tie')) else ''
                out.append(f'{base}{_dur_text(units)}{tie}')
        elif kind == 'rest':
            pieces = split_duration(int(tok['dur']))
            for units in pieces:
                out.append('z' + _dur_text(units))
        else:
            raise ExportError(f'unsupported internal token kind: {kind!r}')
    if not out:
        return 'Z'
    return ''.join(out)


def _bar_keys(bars: list[dict], parsed: dict) -> list[str]:
    events = []
    for tick, key in (parsed.get('key_events') or []):
        events.append((int(tick), str(key)))
    events.sort(key=lambda x: x[0])
    # Merge same-tick events: last one wins.
    merged: list[tuple[int, str]] = []
    for tick, key in events:
        if merged and merged[-1][0] == tick:
            merged[-1] = (tick, key)
        else:
            merged.append((tick, key))
    if not merged:
        initial = str(parsed.get('initial_key') or 'C')
        return [native_key(initial)] * len(bars)
    starts = {int(b['start']) for b in bars}
    for tick, _key in merged:
        if tick != 0 and tick not in starts:
            raise ExportError(f'key change at tick {tick} is not at a measure boundary')
    out = []
    for bar in bars:
        start = int(bar['start'])
        key_raw = merged[0][1]
        for tick, k in merged:
            if tick <= start:
                key_raw = k
            else:
                break
        out.append(native_key(key_raw))
    return out


def _bpm_int(bpm, warnings: list[dict]) -> int:
    if bpm is None:
        raise ExportError('authoring score has no Q: tempo')
    try:
        f = float(bpm)
    except (TypeError, ValueError) as exc:
        raise ExportError(f'invalid tempo: {bpm!r}') from exc
    if f <= 0:
        raise ExportError(f'invalid tempo: {bpm!r}')
    r = int(round(f))
    if abs(f - r) > 1e-9:
        warnings.append({'code': 'tempo_rounded', 'message': f'tempo {f} rounded to integer {r}'})
    return r


def _has_two_voice_markers(text: str) -> bool:
    return any(line.strip() in ('V: Vocal', 'V: Ins') for line in text.splitlines())


def _bar_has_note(bar: dict | None) -> bool:
    return bool(bar and any(t.get('kind') == 'note' for t in (bar.get('tokens') or [])))


def export_score(text: str, *, sections=None, default_label: str = 'verse',
                 require_lyrics: bool = True) -> tuple[str, dict]:
    """Convert Lahn authoring ABC text to (native_abc_text, sidecar_dict)."""
    warnings: list[dict] = []
    two_voice = _has_two_voice_markers(text)
    ins_parsed = None
    if two_voice:
        parsed = abclib.read_abc(text, voice='Vocal', strict=True, require_lyrics=require_lyrics)
        if not parsed.get('ok'):
            raise ExportError('invalid authoring Vocal voice: '
                              + '; '.join(parsed.get('errors') or ['unknown error']))
        ins_parsed = abclib.read_abc(text, voice='Ins', strict=True, require_lyrics=False)
        if not ins_parsed.get('ok'):
            raise ExportError('invalid authoring Ins voice: '
                              + '; '.join(ins_parsed.get('errors') or ['unknown error']))
    else:
        parsed = abclib.read_abc(text, strict=True, require_lyrics=require_lyrics)
        if not parsed.get('ok'):
            raise ExportError('invalid authoring ABC: ' + '; '.join(parsed.get('errors') or ['unknown error']))
    bars = list(parsed.get('bars') or [])
    if not bars:
        raise ExportError('authoring score has no measures')
    if not parsed.get('events'):
        raise ExportError('authoring score has no notes')
    ins_bars = list(ins_parsed.get('bars') or []) if ins_parsed is not None else None
    if ins_bars is not None:
        if len(ins_bars) != len(bars):
            raise ExportError(
                f'Vocal and Ins bar counts differ in authoring score ({len(bars)} vs {len(ins_bars)})')
        for i, (bv, bi) in enumerate(zip(bars, ins_bars)):
            if int(bv.get('len', -1)) != int(bi.get('len', -2)) \
                    or str(bv.get('meter')) != str(bi.get('meter')):
                raise ExportError(f'Vocal and Ins differ in bar {i + 1} meter/length')
    ins_events = list(ins_parsed.get('events') or []) if ins_parsed is not None else []

    keys = _bar_keys(bars, parsed)
    labels = _extract_sections_from_source(text, len(bars), default=default_label, bars=bars) if sections is None \
        else _normalize_sections_arg(sections, len(bars), default=default_label)
    labels = [normalize_label(x, default_label) for x in labels]

    # Ensure a clean final full-bar rest after the final cadence in both voices.
    last_has_note = _bar_has_note(bars[-1]) or (ins_bars is not None and _bar_has_note(ins_bars[-1]))
    if last_has_note:
        last_meter = str(bars[-1].get('meter') or bars[0].get('meter') or '4/4')
        last_len = abclib.meter_ticks(last_meter)
        last_start = int(bars[-1]['start']) + int(bars[-1]['len'])
        silent = {
            'index': len(bars),
            'start': last_start,
            'len': last_len,
            'meter': last_meter,
            'kind': 'silent',
            'tokens': [],
        }
        bars.append(silent)
        if ins_bars is not None:
            ins_bars.append({
                'index': len(ins_bars),
                'start': last_start,
                'len': last_len,
                'meter': last_meter,
                'kind': 'silent',
                'tokens': [],
            })
        keys.append(keys[-1] if keys else native_key(parsed.get('initial_key') or 'C'))
        labels.append(labels[-1] if labels else default_label)

    bpm = _bpm_int(parsed.get('bpm'), warnings)
    initial_meter = str(bars[0].get('meter') or parsed.get('initial_meter') or '4/4').replace(' ', '')
    for bar in bars:
        mt = str(bar.get('meter') or initial_meter).replace(' ', '')
        mm = re.fullmatch(r'([1-9][0-9]*)/([1-9][0-9]*)', mt)
        if (mm is None or int(mm.group(2)) > 1024
                or int(mm.group(2)) & (int(mm.group(2)) - 1)
                or abclib.meter_ticks(mt) <= 0):
            raise ExportError(f'unsupported meter {mt!r}; native export needs a 1/32-grid measure')
    initial_key = keys[0]

    # Group into 1–4 measure blocks, splitting at section/meter/key changes.
    groups: list[list[int]] = []
    cur: list[int] = []
    for i, bar in enumerate(bars):
        if not cur:
            cur = [i]
            continue
        prev = cur[-1]
        same_meta = (bar.get('meter') == bars[prev].get('meter')
                     and keys[i] == keys[prev] and labels[i] == labels[prev])
        if not same_meta or len(cur) >= 4:
            groups.append(cur)
            cur = [i]
        else:
            cur.append(i)
    if cur:
        groups.append(cur)

    lines = [
        'X:1',
        'T:',
        f'M:{initial_meter}',
        'L:1/32',
        f'Q:1/4={bpm}',
        VOCAL_LINE,
        INS_LINE,
        f'K:{initial_key}',
    ]
    prev_meter = initial_meter
    prev_key = initial_key
    group_meta: list[dict] = []
    for g in groups:
        meter = str(bars[g[0]].get('meter') or initial_meter).replace(' ', '')
        key = keys[g[0]]
        label = labels[g[0]]
        fields: list[str] = []
        if meter != prev_meter:
            fields.append(f'M:{meter}')
        if key != prev_key:
            fields.append(f'K:{key}')
        lines.append(f'% {label}')
        lines.append('V: Vocal')
        lines.extend(fields)
        vocal = '|'.join(_compile_bar(bars[i], keys[i]) for i in g) + '|'
        lines.append(vocal)
        lines.append('V: Ins')
        lines.extend(fields)
        if ins_bars is not None:
            ins = '|'.join(_compile_bar(ins_bars[i], keys[i]) for i in g) + '|'
        else:
            ins = '|'.join('Z' for _ in g) + '|'
        lines.append(ins)
        group_meta.append({'label': label, 'bars': len(g), 'meter': meter, 'key': key})
        prev_meter, prev_key = meter, key

    out = '\n'.join(lines) + '\n'
    validation = yue2_check.validate_text(out)
    if not validation['ok']:
        msgs = '; '.join(e['message'] for e in validation['errors'])
        raise ExportError(f'exported score failed native validation: {msgs}')

    if two_voice:
        ins_added = bool(ins_events)
        native_sidecar = {
            'bpm': bpm,
            'unit_length': '1/32',
            'n_bars': len(bars),
            'groups': group_meta,
            'sections_by_bar': labels,
            'chords_added': False,
            'ins_notes_added': ins_added,
            'ins_strategy': (
                'instrumental phrases from bank cards in the optional Ins voice; monophonic, no chords, '
                'bar-aligned with Vocal; final Z rests in both voices'
                if ins_added else
                'full-bar rests (native minimum); source has no Ins notes'),
        }
        if ins_added:
            src_comments = [
                {'line': ln, 'text': raw.strip()}
                for ln, raw in enumerate(text.splitlines(), 1)
                if raw.strip().startswith('% provenance: instrument')
            ]
            active_bars = sum(
                1 for b in ins_bars
                if any(t.get('kind') == 'note' for t in (b.get('tokens') or [])))
            native_sidecar['ins_summary'] = {
                'n_notes': len(ins_events),
                'n_bars': len(ins_bars),
                'n_active_bars': active_bars,
                'source_comments': src_comments,
            }
    else:
        native_sidecar = {
            'bpm': bpm,
            'unit_length': '1/32',
            'n_bars': len(bars),
            'groups': group_meta,
            'sections_by_bar': labels,
            'chords_added': False,
            'ins_notes_added': False,
            'ins_strategy': 'full-bar rests (native minimum); add instrumental notes in a later revision if desired',
        }
    sidecar = {
        'format': 'lahn-yue2-sidecar-v1',
        'source': {
            'title': parsed.get('title') or '',
            'xref': parsed.get('xref'),
            'bpm': parsed.get('bpm'),
            'initial_key': parsed.get('initial_key'),
            'native_key': initial_key,
            'meter': initial_meter,
            'key_was_remapped': native_key(parsed.get('initial_key') or 'C') != str(parsed.get('initial_key') or 'C'),
        },
        'native': native_sidecar,
        'lyrics': [
            {'line': g.get('line'), 'tokens': g.get('tokens') or [],
             'event_start': g.get('event_start'), 'event_end': g.get('event_end')}
            for g in (parsed.get('lyric_groups') or [])
        ],
        'provenance_comments': [
            {'line': ln, 'text': raw.strip()}
            for ln, raw in enumerate(text.splitlines(), 1)
            if raw.strip().startswith('%')
        ],
        'notes': [
            {'start_tick': int(e['start']), 'dur_ticks': int(e['dur']), 'midi': int(e['midi']),
             'lyric': e.get('lyric'), 'crosses_bar': bool(e.get('crosses_bar'))}
            for e in (parsed.get('events') or [])
        ],
        'warnings': warnings,
        'hashes': {
            'source_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
            'native_sha256': hashlib.sha256(out.encode('utf-8')).hexdigest(),
        },
    }
    return out, sidecar


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _default_output(inp: Path) -> Path:
    stem = inp.stem
    if stem.endswith('.yue2'):
        return inp.with_name(stem + '.native.abc')
    return inp.with_name(stem + '.yue2.abc')


def _default_sidecar(out: Path) -> Path:
    return out.with_name(out.stem + '.sidecar.json')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Export Lahn authoring ABC to native YuE2 ABC + sidecar')
    ap.add_argument('input', type=Path, help='authoring .abc (may contain w: lyrics/provenance)')
    ap.add_argument('-o', '--output', type=Path, default=None,
                    help='native output .abc (default: <stem>.yue2.abc next to input)')
    ap.add_argument('--sidecar', type=Path, default=None,
                    help='sidecar JSON path (default: <output stem>.sidecar.json)')
    ap.add_argument('--sections', default=None,
                    help='JSON file/list of section labels per bar (roles are mapped to native labels)')
    ap.add_argument('--default-label', default='verse')
    ap.add_argument('--allow-missing-lyrics', action='store_true',
                    help='export an authoring score that has no w: lyric lines')
    args = ap.parse_args(argv)

    inp = args.input
    try:
        text = inp.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        print(f'error: cannot read {inp}: {exc}', file=sys.stderr)
        return 2
    out_path = args.output or _default_output(inp)
    if out_path.resolve() == inp.resolve():
        print('error: refusing to overwrite the authoring source', file=sys.stderr)
        return 2
    side_path = args.sidecar or _default_sidecar(out_path)
    sections = None
    if args.sections:
        try:
            if Path(args.sections).exists():
                sections = json.loads(Path(args.sections).read_text(encoding='utf-8'))
            else:
                sections = json.loads(args.sections)
        except Exception as exc:  # noqa: BLE001
            print(f'error: invalid --sections: {exc}', file=sys.stderr)
            return 2
    try:
        native, sidecar = export_score(text, sections=sections, default_label=args.default_label,
                                       require_lyrics=not args.allow_missing_lyrics)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(native, encoding='utf-8', newline='\n')
        side_path.write_text(json.dumps(sidecar, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    except ExportError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    except OSError as exc:
        print(f'error: cannot write output: {exc}', file=sys.stderr)
        return 2
    print(f'{inp} -> {out_path} (+ {side_path})')
    for w in sidecar.get('warnings') or []:
        print(f'warning: {w.get("message")}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
