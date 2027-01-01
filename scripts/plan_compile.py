#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""plan_compile.py — ترجمة خطة سطور صريحة إلى work.abc ميكانيكيًا.

الوكيل يختار:
  - بطاقة إيقاع (rt:...) و/أو قالب مدد صريح،
  - بطاقة كنتور (ct:...) أو خطوات صريحة + نغمة البداية،
  - بطاقة قفلة (cd:...) اختياريًا وآخر نغمة،
  - مواضع المليسما (رموز `_`) في السطر،
  - أو سطورًا حرة بنغمات ومدد صريحة وسبب.
الأداة لا تختار لحنًا ولا إيقاعًا ولا موضع `_`؛ فقط تقرأ البطاقات المختارة،
تطبّق قوالبها حتميًا، تقسم المازورات وتضيف الأربطة، تبني `w:`، تفحص المدى،
وتكتب تعليقات أصل من العمليات التي حدثت فعلًا + بيان provenance JSON.

الاستعمال:
  python3 scripts/plan_compile.py --plan plan.json --out work.abc --manifest manifest.json
  python3 scripts/plan_compile.py --plan - --bank bank --out work.abc
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402
import line_helper  # noqa: E402


class PlanError(ValueError):
    """الخطة أو بطاقاتها غير صالحة."""


def _read_json_arg(raw: str, label: str) -> dict:
    if not raw:
        raise PlanError(f'مرّر {label} (مسار ملف أو JSON أو - لـstdin).')
    if raw == '-':
        text = sys.stdin.read()
    elif raw.lstrip().startswith('{'):
        text = raw
    else:
        text = Path(raw).read_text(encoding='utf-8')
    try:
        doc = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        raise PlanError(f'تعذّر قراءة {label}: {exc}') from exc
    if not isinstance(doc, dict):
        raise PlanError(f'{label} يجب أن يكون كائن JSON (dict).')
    return doc


def _int_value(v, label: str, *, minimum: int | None = None, maximum: int | None = None) -> int:
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise PlanError(f'{label} يجب أن يكون عددًا صحيحًا.')
    try:
        n = int(v)
    except (TypeError, ValueError) as exc:
        raise PlanError(f'{label} يجب أن يكون عددًا صحيحًا.') from exc
    if isinstance(v, float) and v != n:
        raise PlanError(f'{label} يجب أن يكون عددًا صحيحًا.')
    if minimum is not None and n < minimum:
        raise PlanError(f'{label} يجب أن يكون >= {minimum}.')
    if maximum is not None and n > maximum:
        raise PlanError(f'{label} يجب أن يكون <= {maximum}.')
    return n


def _float_value(v, label: str) -> float:
    if isinstance(v, bool):
        raise PlanError(f'{label} يجب أن يكون رقمًا.')
    try:
        return float(v)
    except (TypeError, ValueError) as exc:
        raise PlanError(f'{label} يجب أن يكون رقمًا.') from exc


def _load_cards(card_ids: set[str], bank_dir: Path) -> dict[str, dict]:
    if not card_ids:
        return {}
    paths = [bank_dir / 'cards.jsonl']
    if abclib.data_file_exists(bank_dir / 'cards_c.jsonl'):
        paths.append(bank_dir / 'cards_c.jsonl')
    for path in paths:
        if not abclib.data_file_exists(path):
            raise OSError(f'تعذّر فتح البنك: {path}')
    cards: dict[str, dict] = {}
    ids = sorted(card_ids)
    for path in paths:
        with abclib.open_data_text(path) as fh:
            for line in fh:
                if not line.strip() or not any(cid in line for cid in ids):
                    continue
                try:
                    card = json.loads(line)
                except Exception as exc:  # noqa: BLE001
                    raise PlanError(f'سطر بطاقة غير صالح في {path}: {exc}') from exc
                cid = card.get('id')
                if cid in card_ids and cid not in cards:
                    cards[cid] = card
                    if len(cards) == len(card_ids):
                        break
        if len(cards) == len(card_ids):
            break
    return cards


def _load_instrument_cards(card_ids: set[str], bank_dir: Path) -> dict[str, dict]:
    if not card_ids:
        return {}
    path = bank_dir / 'instrument_cards.jsonl'
    if not abclib.data_file_exists(path):
        raise OSError(f'ملف بطاقات الآلة غير موجود: {path}')
    cards: dict[str, dict] = {}
    ids = sorted(card_ids)
    with abclib.open_data_text(path) as fh:
        for line in fh:
            if not line.strip() or not any(cid in line for cid in ids):
                continue
            try:
                card = json.loads(line)
            except Exception as exc:  # noqa: BLE001
                raise PlanError(f'سطر بطاقة آلة غير صالح في {path}: {exc}') from exc
            cid = card.get('id')
            if cid in card_ids and cid not in cards:
                cards[cid] = card
                if len(cards) == len(card_ids):
                    break
    return cards


def _card(cards: dict[str, dict], cid: str, expected_type: str, line_no: int) -> dict:
    if not isinstance(cid, str) or not cid.strip():
        raise PlanError(f'line {line_no}: معرّف بطاقة فارغ.')
    cid = cid.strip()
    card = cards.get(cid)
    if card is None:
        raise PlanError(f'line {line_no}: البطاقة غير موجودة: {cid}')
    if card.get('unit_type') != expected_type:
        raise PlanError(
            f'line {line_no}: البطاقة {cid} نوعها {card.get("unit_type")!r} '
            f'لا {expected_type!r}.')
    return card


def _fit_list(src: list, target_len: int, fit: str, label: str, line_no: int) -> list:
    if not isinstance(src, list) or (target_len > 0 and not src):
        raise PlanError(f'line {line_no}: {label} قائمة فارغة/غير صالحة.')
    if target_len == 0:
        return []
    if len(src) == target_len:
        return list(src)
    if fit == 'cycle':
        reps = (target_len + len(src) - 1) // len(src)
        return (list(src) * reps)[:target_len]
    if fit not in ('strict', 'cycle'):
        raise PlanError(
            f'line {line_no}: fit={fit!r} غير مدعوم لـ{label}. القيم المقبولة في الخطة: '
            f'strict (افتراضي، يتطلب طولًا مطابقًا) أو cycle (تكرار/قصّ ميكانيكي)؛ '
            f'trim/tile معاينات ورقة فقط. اكتب {label} صريحة بطول {target_len} أو استعمل fit="cycle".')
    raise PlanError(
        f'line {line_no}: طول {label} ({len(src)}) لا يساوي المطلوب ({target_len}). '
        f'الخيارات: مرّر {label} صريحة بطول {target_len}، أو fit="cycle" (تكرار/قصّ ميكانيكي)، '
        f'أو اختر بطاقة/سطرًا بطول مناسب. trim/tile معاينات ورقة فقط ولا تُقبل في الخطة.')


LIGHT_ADAPT_MAX_SHARE = 1.0 / 3.0


def _is_light_adaptation(effect: dict | None) -> bool:
    return bool(effect and effect.get('changed')
                and effect.get('source_len') == effect.get('target_len')
                and (effect.get('changed_share') or 0.0) <= LIGHT_ADAPT_MAX_SHARE
                and (effect.get('l1_change_share') or 0.0) <= LIGHT_ADAPT_MAX_SHARE)


def _fit_effect(source_list, target_list, mode: str) -> dict:
    src = list(source_list) if isinstance(source_list, list) else None
    tgt = list(target_list) if isinstance(target_list, list) else None
    src_len = len(src) if src is not None else None
    tgt_len = len(tgt) if tgt is not None else 0
    changed = bool(src is not None and tgt is not None and src != tgt)
    added = max(0, tgt_len - (src_len or 0))
    removed = max(0, (src_len or 0) - tgt_len)
    aligned = min(src_len or 0, tgt_len)
    changed_positions = sum(1 for i in range(aligned) if src[i] != tgt[i])
    changed_count = changed_positions + added + removed
    changed_share = (changed_count / max(src_len or 0, tgt_len, 1)) if changed else 0.0
    l1 = 0.0
    denom = 0.0
    for i in range(aligned):
        try:
            l1 += abs(float(tgt[i]) - float(src[i]))
            denom += abs(float(src[i]))
        except (TypeError, ValueError):
            if src[i] != tgt[i]:
                l1 += 1.0
                denom += 1.0
    for v in (src or [])[aligned:]:
        try:
            l1 += abs(float(v))
            denom += abs(float(v))
        except (TypeError, ValueError):
            l1 += 1.0
            denom += 1.0
    for v in (tgt or [])[aligned:]:
        try:
            l1 += abs(float(v))
        except (TypeError, ValueError):
            l1 += 1.0
    l1_change_share = min(1.0, l1 / denom) if (changed and denom > 0) else (1.0 if changed else 0.0)
    return {
        'mode': mode,
        'source_len': src_len,
        'target_len': tgt_len,
        'changed': changed,
        'added': added,
        'removed': removed,
        'changed_count': changed_count,
        'changed_share': round(changed_share, 4),
        'l1_change_share': round(l1_change_share, 4),
        'similarity': round(1.0 - l1_change_share, 4),
        'light_adaptation': _is_light_adaptation({
            'changed': changed, 'source_len': src_len, 'target_len': tgt_len,
            'changed_share': changed_share, 'l1_change_share': l1_change_share}),
    }


def _choose_octave_shift(vals: list[int], min_midi: int, max_midi: int,
                         target_mean, line_no: int) -> tuple[int, list[int]]:
    best = None
    for k in (-2, -1, 0, 1, 2):
        cand = [v + 12 * k for v in vals]
        if min(cand) < min_midi or max(cand) > max_midi:
            continue
        mean = sum(cand) / len(cand)
        key = (abs(mean - target_mean), abs(k), k)
        if best is None or key < best[0]:
            best = (key, k, cand)
    if best is None:
        raise PlanError(
            f'line {line_no}: لا يوجد إزاحة أوكتاف داخل {min_midi}–{max_midi} '
            f'تحقق target_mean_midi={target_mean}.')
    return best[1], best[2]


def _tokens_for_line(syllables: list[str], melisma_cfg, line_no: int) -> tuple[list[str], list[int], int]:
    if melisma_cfg is None:
        melisma_cfg = {}
    if not isinstance(melisma_cfg, dict):
        raise PlanError(f'line {line_no}: melisma يجب أن يكون كائنًا فيه positions.')
    raw_positions = melisma_cfg.get('positions') or []
    if not isinstance(raw_positions, list):
        raise PlanError(f'line {line_no}: melisma.positions يجب أن تكون قائمة.')
    positions = []
    for i, p in enumerate(raw_positions):
        pos = _int_value(p, f'line {line_no}: melisma.positions[{i}]', minimum=1)
        positions.append(pos)
    if len(set(positions)) != len(positions):
        raise PlanError(f'line {line_no}: melisma.positions فيها تكرار.')
    n_notes = len(syllables) + len(positions)
    bad = [p for p in positions if p > n_notes]
    if bad:
        raise PlanError(
            f'line {line_no}: مواضع المليسما خارج نطاق النوتات 1..{n_notes}: {bad}')
    pos_set = set(positions)
    tokens: list[str] = []
    it = iter(syllables)
    for i in range(1, n_notes + 1):
        if i in pos_set:
            tokens.append('_')
        else:
            tokens.append(next(it))
    if any(not t or any(ch.isspace() for ch in t) for t in tokens):
        raise PlanError(f'line {line_no}: رمز مقطع غير صالح لـ w:.')
    return tokens, sorted(positions), n_notes


_PHRASE_SEGMENT_CACHE: dict[str, list[dict]] = {}


def _phrase_segments(card: dict) -> list[dict]:
    cid = str(card.get('id') or '')
    if cid in _PHRASE_SEGMENT_CACHE:
        return _PHRASE_SEGMENT_CACHE[cid]
    excerpt = card.get('excerpt') or card.get('abc')
    if not isinstance(excerpt, str) or not excerpt.strip():
        raise PlanError(f'بطاقة المقتطف {cid} بلا excerpt/abc.')
    try:
        parsed = abclib.read_abc(excerpt, strict=True, require_lyrics=True)
    except Exception as exc:  # noqa: BLE001
        raise PlanError(f'تعذّر قراءة مقتطف البطاقة {cid}: {exc}') from exc
    if not parsed.get('ok'):
        raise PlanError(f'مقتطف البطاقة {cid} غير صالح: {parsed.get("errors")}')
    events = parsed.get('events') or []
    groups = parsed.get('lyric_groups') or []
    segs = []
    for g in groups:
        a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
        evs = events[a:b]
        if not evs:
            raise PlanError(f'مقتطف البطاقة {cid}: مقطع فارغ.')
        pitches = [int(e['midi']) for e in evs]
        durs = [max(1, int(round(float(e['dur']) / 2.0))) for e in evs]
        segs.append({
            'idx': len(segs),
            'pitches': pitches,
            'durs_16': durs,
            'n_notes': len(pitches),
            'source_tokens': [str(t) for t in (g.get('tokens') or [])],
            'source_key': abclib.card_source_key(card, None),
        })
    if not segs:
        raise PlanError(f'مقتطف البطاقة {cid} بلا مقاطع غنائية.')
    _PHRASE_SEGMENT_CACHE[cid] = segs
    return segs


def _scale_position(pitch: int, scale: dict) -> tuple[int, int]:
    """Return (7*octave+degree, distance) for the nearest scale note."""
    best = None
    tonic = scale['tonic_pc']
    ivs = scale['intervals']
    for di, iv in enumerate(ivs):
        k = round((pitch - (tonic + iv)) / 12.0)
        p = tonic + 12 * int(k) + iv
        cand = (abs(p - pitch), int(k) * 7 + di, p)
        if best is None or cand < best:
            best = cand
    dist, degpos, _ = best
    return degpos, dist


def _pitch_for_degpos(degpos: int, scale: dict) -> int:
    k, di = divmod(degpos, 7)
    return scale['tonic_pc'] + 12 * k + scale['intervals'][di]


def _map_cadence_pitches(src_pitches: list[int], source_key: str, target_key: str,
                         last_p: int) -> tuple[list[int] | None, dict]:
    src = abclib.parse_key_scale(source_key)
    tgt = abclib.parse_key_scale(target_key)
    info = {'mode': 'diatonic', 'source_key': source_key, 'target_key': target_key,
            'source_ok': bool(src), 'target_ok': bool(tgt)}
    if not src or not tgt:
        info['mode'] = 'none'
        return None, info
    src_pos = []
    for p in src_pitches:
        dp, dist = _scale_position(int(p), src)
        if dist != 0:
            info['reason'] = 'source_note_outside_source_scale'
            return None, info
        src_pos.append(dp)
    tgt_last, dist_last = _scale_position(int(last_p), tgt)
    if dist_last != 0:
        info['reason'] = 'final_pitch_outside_target_scale'
        return None, info
    offsets = [dp - src_pos[-1] for dp in src_pos]
    mapped = [_pitch_for_degpos(tgt_last + off, tgt) for off in offsets]
    info.update({'mapped': True,
                 'degree_offsets': offsets,
                 'mapped_pitches': mapped})
    return mapped, info


def _cadence_source_pitches(card: dict, steps: list) -> list[int] | None:
    """Read the example source pitches of a cadence card when its excerpt has them."""
    excerpt = str(card.get('excerpt') or '')
    m = re.search(r'MIDI\s*\[([^\]]+)\]', excerpt)
    if not m:
        return None
    try:
        pitches = [int(x.strip()) for x in m.group(1).split(',')]
    except (TypeError, ValueError):
        return None
    if len(pitches) != len(steps) + 1:
        return None
    diffs = [b - a for a, b in zip(pitches, pitches[1:])]
    if diffs != [int(s) for s in steps]:
        return None
    return pitches


INSTRUMENT_ROLES = ('intro', 'interlude', 'outro', 'answer')
_INSTRUMENT_ROLE_ALIASES = {
    'intro': 'intro', 'opening': 'intro', 'مقدمة': 'intro', 'مدخل': 'intro',
    'interlude': 'interlude', 'فاصل': 'interlude', 'فاصلة': 'interlude',
    'outro': 'outro', 'closing': 'outro', 'خاتمة': 'outro', 'نهاية': 'outro', 'ختام': 'outro',
    'answer': 'answer', 'fill': 'answer', 'رد': 'answer', 'ردّ': 'answer', 'جواب': 'answer',
}
_INSTRUMENT_CARD_CACHE: dict[str, dict] = {}


def _norm_instrument_role(value):
    if value is None:
        return None
    raw = str(value).strip().lower().replace(' ', '_').replace('-', '_')
    if raw in _INSTRUMENT_ROLE_ALIASES:
        return _INSTRUMENT_ROLE_ALIASES[raw]
    raw2 = raw.replace('ال', '', 1) if raw.startswith('ال') else raw
    return _INSTRUMENT_ROLE_ALIASES.get(raw2)


def _instrument_card_timeline(card: dict, block_idx: int) -> dict:
    cid = str(card.get('id') or '')
    if cid in _INSTRUMENT_CARD_CACHE:
        return _INSTRUMENT_CARD_CACHE[cid]
    excerpt = card.get('excerpt')
    if not isinstance(excerpt, str) or not excerpt.strip():
        raise PlanError(f'instrument block {block_idx}: بطاقة الآلة {cid} بلا excerpt.')
    try:
        parsed = abclib.read_abc(excerpt, strict=True, require_lyrics=False)
    except Exception as exc:  # noqa: BLE001
        raise PlanError(f'instrument block {block_idx}: تعذّر قراءة مقتطف بطاقة الآلة {cid}: {exc}') from exc
    if not parsed.get('ok'):
        raise PlanError(f'instrument block {block_idx}: مقتطف بطاقة الآلة {cid} غير صالح: {parsed.get("errors")}')
    bars = parsed.get('bars') or []
    events = parsed.get('events') or []
    if not bars:
        raise PlanError(f'instrument block {block_idx}: بطاقة الآلة {cid} بلا مازورات.')
    if not events:
        raise PlanError(f'instrument block {block_idx}: بطاقة الآلة {cid} بلا نوتات.')
    meters = {str(b.get('meter')) for b in bars}
    if len(meters) != 1:
        raise PlanError(f'instrument block {block_idx}: بطاقة الآلة {cid} تغيّر الوزن داخل الجملة ({sorted(meters)}).')
    meter = next(iter(meters))
    key = str(parsed.get('initial_key') or '')
    key_names = {str(k) for _, k in (parsed.get('key_events') or [])}
    if len(key_names) > 1:
        raise PlanError(f'instrument block {block_idx}: بطاقة الآلة {cid} تغيّر المفتاح داخل الجملة ({sorted(key_names)}).')
    total_ticks = int(parsed.get('total_ticks') or 0)
    bar_ticks = abclib.meter_ticks(meter)
    if total_ticks != len(bars) * bar_ticks:
        raise PlanError(f'instrument block {block_idx}: طول مازورات بطاقة الآلة {cid} غير متسق.')
    feats = card.get('features') or {}
    if feats.get('meter') and str(feats.get('meter')) != meter:
        raise PlanError(
            f'instrument block {block_idx}: meter mismatch في بطاقة {cid}: '
            f'الميزة {feats.get("meter")} والمقتطف {meter}.')
    if feats.get('key') and str(feats.get('key')) != key:
        raise PlanError(
            f'instrument block {block_idx}: key mismatch في بطاقة {cid}: '
            f'الميزة {feats.get("key")} والمقتطف {key}.')
    if feats.get('n_bars') is not None and int(feats.get('n_bars')) != len(bars):
        raise PlanError(
            f'instrument block {block_idx}: عدد مازورات بطاقة {cid} في الميزة '
            f'{feats.get("n_bars")} لا يطابق المقتطف {len(bars)}.')
    if feats.get('n_notes') is not None and int(feats.get('n_notes')) != len(events):
        raise PlanError(
            f'instrument block {block_idx}: عدد نوتات بطاقة {cid} في الميزة '
            f'{feats.get("n_notes")} لا يطابق المقتطف {len(events)}.')
    evs = [{'start': int(e['start']), 'dur': int(e['dur']), 'midi': int(e['midi'])}
           for e in events]
    evs.sort(key=lambda e: (e['start'], e['midi'], e['dur']))
    cursor = 0
    for e in evs:
        if e['start'] < cursor:
            raise PlanError(f'instrument block {block_idx}: تداخل نوتات في بطاقة الآلة {cid}.')
        cursor = e['start'] + e['dur']
    note_ticks = sum(e['dur'] for e in evs)
    data = {
        'id': cid,
        'meter': meter,
        'key': key,
        'n_bars': len(bars),
        'bar_ticks': bar_ticks,
        'total_ticks': total_ticks,
        'events': evs,
        'n_notes': len(evs),
        'rest_share': round(1.0 - (note_ticks / total_ticks if total_ticks else 0.0), 4),
    }
    _INSTRUMENT_CARD_CACHE[cid] = data
    return data


def _instrument_items(events: list[dict], total_ticks: int) -> list[tuple]:
    items: list[tuple] = []
    cursor = 0
    for e in sorted(events, key=lambda x: (x['start'], x['midi'], x['dur'])):
        if e['start'] > cursor:
            items.append(('rest', e['start'] - cursor))
        items.append(('note', int(e['midi']), int(e['dur'])))
        cursor = e['start'] + e['dur']
    if cursor < total_ticks:
        items.append(('rest', total_ticks - cursor))
    return items


def _parse_instrument_blocks(plan: dict, cards: dict[str, dict], *,
                             line_order: list[int],
                             header_key: str, meter: str,
                             min_midi: int, max_midi: int,
                             header_scale_map: str = 'chromatic',
                             refs_dir: Path | None = None) -> list[dict]:
    raw = plan.get('instrument')
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise PlanError('instrument في رأس الخطة يجب أن تكون قائمة كتل.')
    if not raw:
        return []
    line_pos = {int(ln): i for i, ln in enumerate(line_order)}
    n_lines = len(line_order)
    blocks = []
    seen_slots: dict[int, tuple[int, str]] = {}
    for idx, blk in enumerate(raw):
        if not isinstance(blk, dict):
            raise PlanError(f'instrument[{idx}]: يجب أن يكون كائنًا.')
        role = _norm_instrument_role(blk.get('role'))
        if role is None:
            raise PlanError(
                f'instrument[{idx}]: role غير معروف: {blk.get("role")!r}. '
                f'الأدوار: {" / ".join(INSTRUMENT_ROLES)}.')
        has_b = 'before_line' in blk and blk.get('before_line') is not None
        has_a = 'after_line' in blk and blk.get('after_line') is not None
        if has_b == has_a:
            raise PlanError(
                f'instrument[{idx}] ({role}): يجب تحديد before_line أو after_line فقط '
                f'ضمن الأسطر المتاحة {sorted(line_pos)}.')
        pkey = 'before_line' if has_b else 'after_line'
        prow = blk.get(pkey)
        try:
            pval = _int_value(prow, f'instrument[{idx}].{pkey}', minimum=1, maximum=n_lines)
        except PlanError:
            raise PlanError(
                f'instrument[{idx}] ({role}): {pkey} يجب أن يكون من الأسطر المتاحة '
                f'{sorted(line_pos)} (ضمن 1..{n_lines}).')
        if pval not in line_pos:
            raise PlanError(
                f'instrument[{idx}] ({role}): {pkey}={pval} غير موجود في أسطر الخطة؛ '
                f'المتاح {sorted(line_pos)}.')
        pos_i = line_pos[pval]
        slot = pos_i if pkey == 'before_line' else pos_i + 1
        if slot in seen_slots:
            other_idx, other_txt = seen_slots[slot]
            raise PlanError(
                f'instrument[{idx}] ({role}, {pkey}={pval}): يتعارض مع instrument[{other_idx}] '
                f'({other_txt}) في نفس موضع الإدراج (بعد {slot} أسطر).')
        seen_slots[slot] = (idx, f'{pkey}={pval}')
        placement_txt = f'{pkey} {pval}'
        placement = {pkey: pval}
        if 'segment' in blk:
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}): بطاقة الآلة جملة كاملة؛ '
                f'لا تُقسَّم بمقطع segment.')
        cid_raw = blk.get('card')
        if not isinstance(cid_raw, str) or not cid_raw.strip():
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}): card مطلوب ومعرّف بطاقة آلة صالح.')
        cid = cid_raw.strip()
        card = cards.get(cid)
        if card is None:
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}): بطاقة الآلة غير موجودة في البنك: {cid}')
        if card.get('unit_type') != 'instrument_phrase':
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}): البطاقة {cid} نوعها '
                f'{card.get("unit_type")!r} لا instrument_phrase.')
        if 'start_midi' not in blk or blk.get('start_midi') is None:
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): start_midi مطلوب؛ '
                f'الأداة لا تختار الطبقة.')
        start_midi = _int_value(
            blk['start_midi'], f'instrument[{idx}]: start_midi')
        data = _instrument_card_timeline(card, idx)
        if data['meter'] != meter:
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): meter mismatch: '
                f'وزن البطاقة {data["meter"]} لا يساوي وزن الخطة {meter}؛ لا تحويل وزن.')
        src_key = data['key']
        scale_mode = str(blk.get('scale_map') or header_scale_map or 'chromatic').strip().lower()
        if scale_mode not in ('diatonic', 'chromatic'):
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): scale_map يجب أن يكون '
                f'diatonic أو chromatic.')
        base_pitches = [e['midi'] for e in data['events']]
        sm_info = {'mode': scale_mode, 'applied': False, 'source_key': src_key,
                   'target_key': header_key, 'mapped_notes': 0, 'snapped_notes': 0}
        if scale_mode == 'diatonic':
            mapped, minfo = abclib.map_pitches_to_scale(base_pitches, src_key, header_key)
            if mapped is not None:
                k = int(round((start_midi - mapped[0]) / 12.0))
                if k:
                    mapped = [m + 12 * k for m in mapped]
                    minfo['octave_align'] = k
                base_pitches = mapped
                sm_info.update(minfo)
                sm_info['applied'] = True
            else:
                sm_info.update(minfo)
                shift = start_midi - base_pitches[0]
                base_pitches = [p + shift for p in base_pitches]
        else:
            shift = start_midi - base_pitches[0]
            base_pitches = [p + shift for p in base_pitches]
        sm_info['requested_start_midi'] = start_midi
        sm_info['mapped_start_midi'] = base_pitches[0]
        n_notes = len(base_pitches)
        explicit_edits: list[str] = []
        exp_notes = blk.get('notes')
        exp_steps = blk.get('steps')
        if exp_notes is not None and exp_steps is not None:
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): لا تجمع notes وsteps.')
        if exp_notes is not None:
            if not isinstance(exp_notes, list) or len(exp_notes) != n_notes:
                raise PlanError(
                    f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): notes يجب أن تكون '
                    f'قائمة بطول {n_notes}.')
            pitches = [_int_value(x, f'instrument[{idx}]: notes[]') for x in exp_notes]
            explicit_edits.append('instrument.notes')
        elif exp_steps is not None:
            if not isinstance(exp_steps, list) or len(exp_steps) != max(0, n_notes - 1):
                raise PlanError(
                    f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): steps يجب أن تكون '
                    f'قائمة بطول {n_notes - 1}.')
            pitches = [start_midi]
            for st in exp_steps:
                pitches.append(pitches[-1] + _int_value(st, f'instrument[{idx}]: steps[]'))
            explicit_edits.append('instrument.steps')
        else:
            pitches = list(base_pitches)
        comp = 'bank'
        fit_effect = None
        if explicit_edits:
            base_steps = [b - a for a, b in zip(base_pitches, base_pitches[1:])]
            eff_steps = [b - a for a, b in zip(pitches, pitches[1:])]
            fit_effect = _fit_effect(base_steps, eff_steps, 'manual')
            if pitches != base_pitches:
                if _is_light_adaptation(fit_effect):
                    comp = 'bank_adapted'
                else:
                    comp = 'explicit'
        for i, p in enumerate(pitches):
            if not (min_midi <= p <= max_midi):
                raise PlanError(
                    f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): النغمة {i + 1} '
                    f'MIDI {p} خارج المدى {min_midi}–{max_midi}. عدّل start_midi أو الطبقة.')
        events = []
        for i, e in enumerate(data['events']):
            events.append({'start': e['start'], 'dur': e['dur'], 'midi': int(pitches[i])})
        items = _instrument_items(events, data['total_ticks'])
        try:
            bars = line_helper._render_items(items, meter, header_key)
        except Exception as exc:  # noqa: BLE001
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): تعذّر ترتيب '
                f'مازورات الجملة: {exc}') from exc
        if len(bars) != data['n_bars']:
            raise PlanError(
                f'instrument[{idx}] ({role}, {placement_txt}, card {cid}): عدد مازورات الجملة '
                f'المرسومة {len(bars)} لا يطابق البطاقة {data["n_bars"]}.')
        music = '|'.join(bars) + '|'
        tier = str(card.get('tier', 'A')).upper()
        parts = [f'instrument {idx}: {role} {placement_txt}',
                 f'card {cid} (tier {tier}, start {sm_info.get("mapped_start_midi")}']
        if sm_info.get('applied'):
            parts[-1] += f', scale_map {src_key}→{header_key}'
            if sm_info.get('snapped_notes'):
                parts[-1] += f' snapped {sm_info["snapped_notes"]}'
        if comp == 'bank_adapted':
            parts[-1] += ', adapted light'
        elif comp == 'explicit':
            parts[-1] += ', explicit'
        parts[-1] += ')'
        if tier != 'A':
            parts[-1] += f' [tier {tier}; {card.get("ref")}]'
        provenance = '; '.join(parts) + f' — {comp}'
        adaptation = {
            'role': role,
            'placement': placement,
            'scale_mapping': {
                'mode': sm_info.get('mode'),
                'applied': bool(sm_info.get('applied')),
                'source_key': sm_info.get('source_key'),
                'target_key': sm_info.get('target_key'),
                'mapped_notes': int(sm_info.get('mapped_notes') or 0),
                'snapped_notes': int(sm_info.get('snapped_notes') or 0),
                'octave_align': int(sm_info.get('octave_align') or 0),
            },
            'register': {
                'first_midi': int(pitches[0]),
                'last_midi': int(pitches[-1]),
                'requested_start_midi': start_midi,
                'mapped_start_midi': sm_info.get('mapped_start_midi'),
            },
            'explicit_edits': list(explicit_edits),
            'fit_effect': fit_effect,
        }
        blocks.append({
            'index': idx,
            'role': role,
            'placement': placement,
            'placement_text': placement_txt,
            'slot': slot,
            'card': cid,
            'tier': tier,
            'ref': card.get('ref'),
            'source_track_id': card.get('source_track_id'),
            'source': comp,
            'components': {'instrument': comp},
            'n_bars': data['n_bars'],
            'bar_ticks_32': data['bar_ticks'],
            'n_notes': n_notes,
            'rest_share': data['rest_share'],
            'pitches': pitches,
            'music': music,
            'bars': bars,
            'scale_mapping': sm_info,
            'explicit_edits': list(explicit_edits),
            'provenance': provenance,
            'adaptation': adaptation,
        })
    blocks.sort(key=lambda b: (b['slot'], b['index']))
    return blocks


def _instrument_manifest(blocks: list[dict]) -> dict:
    total_notes = sum(b['n_notes'] for b in blocks)
    def share(comp: str) -> float:
        if not total_notes:
            return 0.0
        return round(sum(b['n_notes'] for b in blocks if b['source'] == comp) / total_notes, 4)
    total_ticks = sum(b['n_bars'] * b['bar_ticks_32'] for b in blocks)
    rest_ticks = sum((b['n_bars'] * b['bar_ticks_32']) * b['rest_share'] for b in blocks)
    out_blocks = []
    for b in blocks:
        out_blocks.append({
            'index': b['index'],
            'role': b['role'],
            'placement': b['placement'],
            'slot': b['slot'],
            'card': b['card'],
            'tier': b['tier'],
            'ref': b['ref'],
            'source_track_id': b['source_track_id'],
            'source': b['source'],
            'components': b['components'],
            'n_bars': b['n_bars'],
            'bar_ticks_32': b['bar_ticks_32'],
            'n_notes': b['n_notes'],
            'rest_share': b['rest_share'],
            'bank_note_share': round(1.0 if b['source'] == 'bank' else 0.0, 4),
            'adapted_note_share': round(1.0 if b['source'] == 'bank_adapted' else 0.0, 4),
            'explicit_note_share': round(1.0 if b['source'] == 'explicit' else 0.0, 4),
            'pitches': b['pitches'],
            'scale_mapping': b['scale_mapping'],
            'explicit_edits': b['explicit_edits'],
            'provenance': b['provenance'],
            'adaptation': b['adaptation'],
        })
    return {
        'blocks': out_blocks,
        'summary': {
            'n_blocks': len(blocks),
            'n_bars': sum(b['n_bars'] for b in blocks),
            'n_notes': total_notes,
            'bank_blocks': sum(1 for b in blocks if b['source'] == 'bank'),
            'bank_adapted_blocks': sum(1 for b in blocks if b['source'] == 'bank_adapted'),
            'explicit_blocks': sum(1 for b in blocks if b['source'] == 'explicit'),
            'bank_note_share': share('bank'),
            'adapted_note_share': share('bank_adapted'),
            'explicit_note_share': share('explicit'),
            'rest_share': round(rest_ticks / total_ticks, 4) if total_ticks else 0.0,
        },
    }


def _parse_join_breaths(raw, line_order: list[int], meter: str,
                        join_lines: bool = False) -> list[dict]:
    """Validate explicit plan.join_breaths entries as full-bar rests between lines."""
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise PlanError(
            'plan.join_breaths يجب أن تكون قائمة عناصر بالشكل '
            '{"after_line": N, "rest_16": M}.')
    if not raw:
        return []
    if join_lines:
        raise PlanError(
            'join_lines=true لا يجتمع مع join_breaths: السكتة الكاملة تُغلق المازورة '
            'بين السطرين، وjoin_lines يتركها مفتوحة. اختر أحدهما أو أفرغ join_breaths.')
    bar_units_16 = abclib.meter_ticks(meter) // 2
    if bar_units_16 <= 0:
        raise PlanError(f'وزن غير صالح لحساب سكتة كاملة: {meter!r}')
    line_pos = {int(ln): i for i, ln in enumerate(line_order)}
    last_line = int(line_order[-1]) if line_order else None
    entries = []
    seen_lines = set()
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            raise PlanError(
                f'plan.join_breaths[{i}]: يجب أن يكون كائنًا بالشكل '
                '{"after_line": N, "rest_16": M}.')
        if 'after_line' not in item or item.get('after_line') is None:
            raise PlanError(f'plan.join_breaths[{i}]: after_line مطلوب (رقم سطر في الخطة).')
        if 'rest_16' not in item or item.get('rest_16') is None:
            raise PlanError(
                f'plan.join_breaths[{i}]: rest_16 مطلوب (مضاعف صحيح لوحدات مازورة {meter}).')
        ln = _int_value(item.get('after_line'), f'plan.join_breaths[{i}].after_line',
                        minimum=1)
        if ln not in line_pos:
            raise PlanError(
                f'plan.join_breaths[{i}]: after_line={ln} غير موجود في أسطر الخطة؛ '
                f'المتاح {sorted(line_pos)}.')
        if last_line is not None and ln == last_line:
            raise PlanError(
                f'plan.join_breaths[{i}]: after_line={ln} هو السطر الأخير؛ '
                'السكتة الكاملة تُدرج بين سطرين وليس بعد آخر سطر.')
        if ln in seen_lines:
            raise PlanError(f'plan.join_breaths[{i}]: تكرار after_line={ln}.')
        rest = _int_value(item.get('rest_16'), f'plan.join_breaths[{i}].rest_16',
                          minimum=1)
        if rest % bar_units_16 != 0:
            raise PlanError(
                f'plan.join_breaths[{i}]: rest_16={rest} ليس مازورة كاملة في وزن {meter}; '
                f'المازورة الكاملة = {bar_units_16} وحدة 1/16. استعمل مضاعفًا صحيحًا '
                f'({bar_units_16} لمازورة واحدة، {bar_units_16 * 2} لمازورتين، ...).')
        seen_lines.add(ln)
        n_bars = rest // bar_units_16
        entries.append({
            'after_line': ln,
            'rest_16': rest,
            'n_bars': n_bars,
            'bar_units_16': bar_units_16,
            'bar_ticks_32': abclib.meter_ticks(meter),
            'slot': line_pos[ln] + 1,
        })
    entries.sort(key=lambda e: e['slot'])
    return entries


def _parse_two_voice_work(text: str) -> dict:
    vocal = abclib.read_abc(text, voice='Vocal', strict=True, require_lyrics=True)
    if not vocal.get('ok'):
        raise PlanError('ملف العمل ثنائي الصوت غير صالح (Vocal): '
                        + '; '.join(vocal.get('errors') or ['خطأ']))
    ins = abclib.read_abc(text, voice='Ins', strict=True, require_lyrics=False)
    if not ins.get('ok'):
        raise PlanError('ملف العمل ثنائي الصوت غير صالح (Ins): '
                        + '; '.join(ins.get('errors') or ['خطأ']))
    if len(vocal.get('bars') or []) != len(ins.get('bars') or []):
        raise PlanError('اختلاف عدد مازورات Vocal وIns في ملف العمل.')
    for i, (bv, bi) in enumerate(zip(vocal['bars'], ins['bars'])):
        if bv.get('len') != bi.get('len') or bv.get('meter') != bi.get('meter'):
            raise PlanError(f'اختلاف وزن/طول المازورة {i + 1} بين Vocal وIns.')
    if int(vocal.get('total_ticks') or 0) != int(ins.get('total_ticks') or 0):
        raise PlanError('اختلاف الزمن الكلي بين Vocal وIns في ملف العمل.')
    return {'vocal': vocal, 'ins': ins}


def _parse_line(ldoc: dict, idx: int, cards: dict[str, dict], *,
                min_midi: int, max_midi: int,
                header_key: str | None = None,
                refs_dir: Path | None = None,
                header_scale_map: str = 'chromatic') -> dict:
    if not isinstance(ldoc, dict):
        raise PlanError(f'lines[{idx}] يجب أن يكون كائنًا.')
    line_no = _int_value(ldoc.get('line', idx + 1), f'lines[{idx}].line', minimum=1)
    section = str(ldoc.get('section') or 'verse').strip() or 'verse'
    section = ' '.join(section.split())
    lyrics = ldoc.get('lyrics', ldoc.get('text'))
    if not isinstance(lyrics, str) or not lyrics.strip():
        raise PlanError(f'line {line_no}: lyrics مطلوبة (نص عربي غير فارغ).')
    syllables = abclib.syllabify_tokens(lyrics)
    if not syllables:
        raise PlanError(f'line {line_no}: لا مقاطع في lyrics.')

    tokens, melisma_positions, n_notes = _tokens_for_line(syllables, ldoc.get('melisma'), line_no)

    is_free = 'free' in ldoc and ldoc.get('free') is not None
    is_phrase = ldoc.get('phrase') is not None
    bank_fields = [k for k in ('rhythm', 'contour', 'cadence') if ldoc.get(k) is not None]
    if is_phrase and (is_free or bank_fields):
        raise PlanError(f'line {line_no}: لا تجمع phrase مع free أو {bank_fields}; اختر مصدرًا واحدًا.')
    if is_free and bank_fields:
        raise PlanError(f'line {line_no}: لا تجمع free مع {bank_fields}; اختر مصدرًا واحدًا.')
    if not is_free and not is_phrase and not bank_fields:
        raise PlanError(
            f'line {line_no}: لا مصدر لحني. أعطِ phrase أو rhythm/contour/cadence أو free مع notes وreason.')

    cards_used: dict[str, str | None] = {'rhythm': None, 'contour': None, 'cadence': None}
    components: dict[str, str] = {'rhythm': 'none', 'contour': 'none', 'cadence': 'none'}
    cadence_covers = 0
    transforms: dict = {
        'entry_rest_16': 0,
        'melisma_positions': melisma_positions,
        'rhythm_fit': None,
        'contour_fit': None,
        'rhythm_fit_effect': None,
        'contour_fit_effect': None,
        'transpose_semitones': 0,
        'octave_shift': 0,
        'target_mean_midi': None,
        'override_last_midi': None,
        'scale_map': None,
        'phrase_fit_effect': None,
        'phrase_segment': None,
    }

    card_meta = {}
    explicit_edits: list[str] = []
    start_midi = None
    source_kind = 'free'
    source_card_id = None
    if is_free:
        free = ldoc.get('free')
        if not isinstance(free, dict):
            raise PlanError(f'line {line_no}: free يجب أن يكون كائنًا فيه notes وreason.')
        reason = ' '.join(str(free.get('reason') or '').split())
        if not reason:
            raise PlanError(f'line {line_no}: free.reason مطلوب لبيان سبب التأليف الحر.')
        raw_notes = free.get('notes')
        if not isinstance(raw_notes, list) or not raw_notes:
            raise PlanError(f'line {line_no}: free.notes قائمة غير فارغة مطلوبة.')
        if len(raw_notes) != n_notes:
            raise PlanError(
                f'line {line_no}: عدد free.notes ({len(raw_notes)}) لا يساوي '
                f'عدد النوتات المتوقع من المقاطع والمليسما ({n_notes}).')
        durs_16: list[int] = []
        pitches: list[int] = []
        for ni, note in enumerate(raw_notes):
            if not isinstance(note, dict):
                raise PlanError(f'line {line_no}: free.notes[{ni}] يجب أن يكون كائنًا.')
            if 'midi' not in note or 'dur_16' not in note:
                raise PlanError(f'line {line_no}: free.notes[{ni}] يحتاج midi وdur_16.')
            pitches.append(_int_value(note['midi'], f'line {line_no}: free.notes[{ni}].midi'))
            durs_16.append(_int_value(note['dur_16'], f'line {line_no}: free.notes[{ni}].dur_16', minimum=1))
        source = 'free'
        components = {'rhythm': 'none', 'contour': 'none', 'cadence': 'none'}
        explicit_edits.append('free.notes')
        provenance = f'line {line_no}: free — reason: {reason}'
        free_reason = reason
        entry_rest_16 = 0
    elif is_phrase:
        free_reason = None
        phrase = ldoc.get('phrase')
        if not isinstance(phrase, dict):
            raise PlanError(f'line {line_no}: phrase يجب أن يكون كائنًا فيه card وsegment وstart_midi.')
        cid = phrase.get('card')
        if not cid:
            raise PlanError(f'line {line_no}: phrase.card مطلوب.')
        if str(cid).strip().startswith('ip:'):
            raise PlanError(
                f'line {line_no}: البطاقة {cid} من بنك الآلة (instrument_phrase) ولا تصلح لسطر غنائي phrase.')
        pcard = _card(cards, str(cid).strip(), 'phrase', line_no)
        seg_idx = _int_value(phrase.get('segment', 0), f'line {line_no}: phrase.segment', minimum=0)
        segs = _phrase_segments(pcard)
        source_kind = 'phrase'
        source_card_id = pcard['id']
        if seg_idx >= len(segs):
            raise PlanError(
                f'line {line_no}: phrase.segment {seg_idx} خارج نطاق البطاقة {pcard["id"]} '
                f'({len(segs)} مقاطع؛ المتاح 0..{len(segs) - 1}).')
        seg = segs[seg_idx]
        if seg['n_notes'] != n_notes:
            raise PlanError(
                f'line {line_no}: عدد نوتات المقطع {seg_idx} من {pcard["id"]} هو {seg["n_notes"]} '
                f'لكن السطر يحتاج {n_notes} (المقاطع {len(syllables)} + المليسما {len(melisma_positions)}). '
                f'اضبط melisma.positions أو استعمل مصدرًا آخر.')
        if 'start_midi' not in phrase or phrase.get('start_midi') is None:
            raise PlanError(f'line {line_no}: phrase.start_midi مطلوب؛ الأداة لا تختر الطبقة.')
        start_midi = _int_value(phrase['start_midi'], f'line {line_no}: phrase.start_midi')
        cards_used['phrase'] = pcard['id']
        transforms['phrase_segment'] = seg_idx
        transforms['phrase_segments_total'] = len(segs)
        transforms['phrase_card'] = pcard['id']
        # entry rest
        entry_explicit = ('entry_rest_16' in ldoc) or ('start_rest_16' in ldoc)
        entry_req = ldoc.get('entry_rest_16', ldoc.get('start_rest_16', 0))
        entry_rest_16 = _int_value(entry_req, f'line {line_no}: entry_rest_16', minimum=0)
        entry_detail = {
            'value': entry_rest_16,
            'source': 'explicit' if entry_explicit else 'none',
            'override': bool(entry_explicit), 'card': None,
        }
        transforms['entry_rest_16'] = entry_rest_16
        transforms['entry_rest'] = entry_detail
        # scale mapping / register
        scale_mode = str(phrase.get('scale_map') or header_scale_map or 'chromatic').strip().lower()
        if scale_mode not in ('diatonic', 'chromatic', 'none'):
            raise PlanError(f'line {line_no}: phrase.scale_map يجب أن يكون diatonic أو chromatic.')
        src_key = seg.get('source_key') or abclib.card_source_key(pcard, refs_dir)
        base_pitches = list(seg['pitches'])
        base_durs = list(seg['durs_16'])
        sm_info = {'mode': scale_mode, 'applied': False, 'source_key': src_key,
                   'target_key': header_key, 'mapped_notes': 0, 'snapped_notes': 0}
        if scale_mode == 'diatonic':
            mapped, minfo = abclib.map_pitches_to_scale(base_pitches, src_key, header_key)
            if mapped is not None:
                k = int(round((start_midi - mapped[0]) / 12.0))
                if k:
                    mapped = [m + 12 * k for m in mapped]
                    minfo['octave_align'] = k
                base_pitches = mapped
                sm_info.update(minfo)
                sm_info['applied'] = True
            else:
                sm_info.update(minfo)
                # fallback chromatic shift keeps old behavior
                shift = start_midi - base_pitches[0]
                base_pitches = [p + shift for p in base_pitches]
        else:
            shift = start_midi - base_pitches[0]
            base_pitches = [p + shift for p in base_pitches]
        sm_info['requested_start_midi'] = start_midi
        sm_info['mapped_start_midi'] = base_pitches[0]
        transforms['scale_map'] = sm_info
        transforms['mapped_start_midi'] = base_pitches[0]
        source_steps = [b - a for a, b in zip(base_pitches, base_pitches[1:])]
        # explicit overrides (notes/steps/durs)
        exp_notes = phrase.get('notes')
        exp_steps = phrase.get('steps')
        exp_durs = phrase.get('durs_16', phrase.get('template'))
        if exp_notes is not None:
            explicit_edits.append('phrase.notes')
            if not isinstance(exp_notes, list) or len(exp_notes) != n_notes:
                raise PlanError(f'line {line_no}: phrase.notes يجب أن تكون قائمة بطول {n_notes}.')
            pitches = [_int_value(x, f'line {line_no}: phrase.notes[]') for x in exp_notes]
        elif exp_steps is not None:
            explicit_edits.append('phrase.steps')
            if not isinstance(exp_steps, list) or len(exp_steps) != n_notes - 1:
                raise PlanError(f'line {line_no}: phrase.steps يجب أن تكون قائمة بطول {n_notes - 1}.')
            steps = [_int_value(x, f'line {line_no}: phrase.steps[]') for x in exp_steps]
            pitches = [start_midi]
            for st in steps:
                pitches.append(pitches[-1] + st)
        else:
            pitches = base_pitches
        if exp_durs is not None:
            explicit_edits.append('phrase.durs_16')
            if not isinstance(exp_durs, list) or len(exp_durs) != n_notes:
                raise PlanError(f'line {line_no}: phrase.durs_16 يجب أن تكون قائمة بطول {n_notes}.')
            durs_16 = [_int_value(d, f'line {line_no}: phrase duration', minimum=1) for d in exp_durs]
        else:
            durs_16 = base_durs
        # adaptation effect vs mapped/source phrase
        eff_steps = [b - a for a, b in zip(pitches, pitches[1:])] if pitches else []
        steps_effect = _fit_effect(source_steps, eff_steps, 'manual') if (exp_steps is not None or exp_notes is not None) else None
        durs_effect = _fit_effect(seg['durs_16'], durs_16, 'manual') if exp_durs is not None else None
        comp = 'bank'
        phrase_effects = []
        if steps_effect is not None:
            phrase_effects.append(steps_effect)
        if durs_effect is not None:
            phrase_effects.append(durs_effect)
        if phrase_effects:
            all_light = all(_is_light_adaptation(e) for e in phrase_effects)
            all_exact = all(e.get('mode') == 'exact' for e in (steps_effect or {'mode': 'exact'},
                                                               durs_effect or {'mode': 'exact'}))
            comp = 'bank' if all_exact else ('bank_adapted' if all_light else 'explicit')
        components['phrase'] = comp
        if comp == 'explicit':
            cards_used['phrase'] = None
            transforms['phrase_replaced_card'] = pcard['id']
        transforms['phrase_fit_effect'] = {
            'steps': steps_effect, 'durs': durs_effect,
            'light_adaptation': bool(phrase_effects) and all(_is_light_adaptation(e) for e in phrase_effects),
        }
        source = 'full_bank' if comp in ('bank', 'bank_adapted') else 'free'
        p_eff = []
        if cards_used.get('phrase'):
            p_eff.append(f"phrase {pcard['id']} seg {seg_idx}/{len(segs) - 1} (start {transforms['mapped_start_midi']}")
            if sm_info.get('applied'):
                p_eff[-1] += f", scale_map {src_key}→{header_key}"
                if sm_info.get('snapped_notes'):
                    p_eff[-1] += f" snapped {sm_info['snapped_notes']}"
            if comp == 'bank_adapted':
                p_eff[-1] += ', adapted light'
            p_eff[-1] += ')'
        else:
            p_eff.append(f"phrase explicit from {pcard['id']} seg {seg_idx}")
            if transforms.get('phrase_replaced_card'):
                p_eff.append(f"replaced card {transforms['phrase_replaced_card']}")
        provenance = f"line {line_no}: " + '; '.join(p_eff) + f' — {source}'
        card_meta['phrase'] = {
            'id': pcard['id'],
            'tier': str(pcard.get('tier', 'A')).upper(),
            'ref': pcard.get('ref'),
            'source_track_id': pcard.get('source_track_id'),
            'segment': seg_idx,
        }
        if card_meta['phrase']['tier'] != 'A':
            provenance += f" [tier {card_meta['phrase']['tier']}; {pcard.get('ref')}]"
    else:
        free_reason = None
        rhythm = ldoc.get('rhythm')
        contour = ldoc.get('contour')
        cadence = ldoc.get('cadence')
        if not isinstance(rhythm, dict):
            raise PlanError(f'line {line_no}: rhythm مطلوب (كائن فيه card أو template/ Durations).')
        if not isinstance(contour, dict):
            raise PlanError(f'line {line_no}: contour مطلوب (card أو steps + start_midi).')
        entry_explicit = ('entry_rest_16' in ldoc) or ('start_rest_16' in ldoc)
        entry_req = ldoc.get('entry_rest_16', ldoc.get('start_rest_16', 0))
        entry_rest_16 = _int_value(
            entry_req, f'line {line_no}: entry_rest_16', minimum=0)
        entry_detail = {
            'value': entry_rest_16,
            'source': 'explicit' if entry_explicit else 'none',
            'override': bool(entry_explicit),
            'card': None,
        }
        transforms['entry_rest_16'] = entry_rest_16
        transforms['entry_rest'] = entry_detail

        # Rhythm (durations in 1/16)
        rhythm_fit = str(rhythm.get('fit') or 'strict')
        transforms['rhythm_fit'] = rhythm_fit
        rcard_id = rhythm.get('card')
        rcard_present = rcard_id is not None and str(rcard_id).strip() != ''
        card_durs = None
        r_feat = None
        if rcard_present:
            rcard = _card(cards, str(rcard_id).strip(), 'rhythm_template', line_no)
            cards_used['rhythm'] = rcard['id']
            r_feat = rcard.get('features') or {}
            card_durs = r_feat.get('template')
            if card_durs is not None and not isinstance(card_durs, list):
                card_durs = None
        explicit_durs = rhythm.get('durs_16', rhythm.get('template'))
        if explicit_durs is not None:
            explicit_edits.append('rhythm.durs_16' if 'durs_16' in rhythm else 'rhythm.template')
            if not isinstance(explicit_durs, list) or not explicit_durs:
                raise PlanError(f'line {line_no}: rhythm.durs_16/template قائمة غير فارغة مطلوبة.')
            if len(explicit_durs) != n_notes:
                raise PlanError(
                    f'line {line_no}: طول rhythm.durs_16/template ({len(explicit_durs)}) '
                    f'لا يساوي المطلوب ({n_notes}). عدّل القائمة لتطابق {n_notes} أو استعمل '
                    f'fit="cycle" مع بطاقة فقط؛ trim/tile معاينات ورقة فقط.')
            durs_16 = [_int_value(d, f'line {line_no}: rhythm duration', minimum=1)
                       for d in explicit_durs]
            if rcard_present:
                if card_durs is not None and list(card_durs) == durs_16:
                    components['rhythm'] = 'bank'
                    rhythm_effect = _fit_effect(card_durs, durs_16, 'exact')
                else:
                    rhythm_effect = _fit_effect(card_durs, durs_16, 'manual')
                    if _is_light_adaptation(rhythm_effect):
                        components['rhythm'] = 'bank_adapted'
                    else:
                        components['rhythm'] = 'explicit'
                        transforms['rhythm_replaced_card'] = cards_used['rhythm']
                        cards_used['rhythm'] = None
            else:
                components['rhythm'] = 'explicit'
                rhythm_effect = _fit_effect(durs_16, durs_16, 'manual')
        else:
            if rcard_present:
                src_durs = card_durs
                if not isinstance(src_durs, list) or not src_durs:
                    raise PlanError(f'line {line_no}: rhythm.card لا يحوي features.template، أو مرّر rhythm.template.')
                durs_16 = _fit_list(src_durs, n_notes, rhythm_fit, 'rhythm.template', line_no)
                durs_16 = [_int_value(d, f'line {line_no}: rhythm duration', minimum=1) for d in durs_16]
                if len(src_durs) == n_notes:
                    components['rhythm'] = 'bank'
                    rhythm_effect = _fit_effect(src_durs, durs_16, 'exact')
                elif rhythm_fit == 'cycle':
                    components['rhythm'] = 'bank_adapted'
                    rhythm_effect = _fit_effect(src_durs, durs_16, 'cycle')
                else:
                    components['rhythm'] = 'bank'
                    rhythm_effect = _fit_effect(src_durs, durs_16, 'manual')
            else:
                raise PlanError(f'line {line_no}: rhythm.card مطلوب أو rhythm.template/durs_16 صريحة.')
        transforms['rhythm_fit_effect'] = rhythm_effect
        if rhythm_fit == 'cycle' and components.get('rhythm') == 'bank_adapted':
            explicit_edits.append('rhythm.fit:cycle')

        # Contour (steps in semitones)
        source_kind = 'contour'
        if 'start_midi' not in contour or contour.get('start_midi') is None:
            raise PlanError(f'line {line_no}: contour.start_midi مطلوب؛ الأداة لا تختر الطبقة.')
        start_midi = _int_value(contour['start_midi'], f'line {line_no}: contour.start_midi')
        contour_fit = str(contour.get('fit') or 'strict')
        transforms['contour_fit'] = contour_fit
        ccard_id = contour.get('card')
        ccard_present = ccard_id is not None and str(ccard_id).strip() != ''
        source_card_id = str(ccard_id).strip() if ccard_present else None
        card_steps = None
        c_feat = None
        contour_card_obj = None
        if ccard_present:
            ccard = _card(cards, str(ccard_id).strip(), 'contour', line_no)
            contour_card_obj = ccard
            cards_used['contour'] = ccard['id']
            c_feat = ccard.get('features') or {}
            card_steps = c_feat.get('steps')
            if card_steps is not None and not isinstance(card_steps, list):
                card_steps = None
        explicit_steps = contour.get('steps')
        required_steps = max(0, n_notes - 1)
        if explicit_steps is not None:
            explicit_edits.append('contour.steps')
            if not isinstance(explicit_steps, list):
                raise PlanError(f'line {line_no}: contour.steps يجب أن تكون قائمة.')
            if len(explicit_steps) != required_steps:
                cid_txt = f' للبطاقة {source_card_id}' if source_card_id else ''
                raise PlanError(
                    f'line {line_no}: طول contour.steps ({len(explicit_steps)}) '
                    f'لا يساوي المطلوب ({required_steps}){cid_txt}. عدّل القائمة لتطابق '
                    f'{required_steps} أو استعمل fit="cycle" مع بطاقة فقط؛ trim/tile معاينات ورقة فقط.')
            steps = [_int_value(s, f'line {line_no}: contour step') for s in explicit_steps]
            if ccard_present:
                if card_steps is not None and list(card_steps) == steps:
                    components['contour'] = 'bank'
                    contour_effect = _fit_effect(card_steps, steps, 'exact')
                else:
                    contour_effect = _fit_effect(card_steps, steps, 'manual')
                    if _is_light_adaptation(contour_effect):
                        components['contour'] = 'bank_adapted'
                    else:
                        components['contour'] = 'explicit'
                        transforms['contour_replaced_card'] = cards_used['contour']
                        cards_used['contour'] = None
            else:
                components['contour'] = 'explicit'
                contour_effect = _fit_effect(steps, steps, 'manual')
        else:
            if ccard_present:
                src_steps = card_steps if isinstance(card_steps, list) else []
                steps = _fit_list(src_steps, required_steps, contour_fit, 'contour.steps', line_no)
                steps = [_int_value(s, f'line {line_no}: contour step') for s in steps]
                if len(src_steps) == required_steps:
                    components['contour'] = 'bank'
                    contour_effect = _fit_effect(src_steps, steps, 'exact')
                elif contour_fit == 'cycle':
                    components['contour'] = 'bank_adapted'
                    contour_effect = _fit_effect(src_steps, steps, 'cycle')
                else:
                    components['contour'] = 'bank'
                    contour_effect = _fit_effect(src_steps, steps, 'manual')
            else:
                if required_steps != 0 or 'steps' not in contour:
                    raise PlanError(f'line {line_no}: contour.card مطلوب أو contour.steps صريحة بطول {required_steps}.')
                steps = []
                components['contour'] = 'explicit'
                contour_effect = _fit_effect(steps, steps, 'manual')
        transforms['contour_fit_effect'] = contour_effect
        if contour_fit == 'cycle' and components.get('contour') == 'bank_adapted':
            explicit_edits.append('contour.fit:cycle')
        scale_mode = str(contour.get('scale_map') or header_scale_map or 'chromatic').strip().lower()
        if scale_mode not in ('diatonic', 'chromatic', 'none'):
            raise PlanError(f'line {line_no}: contour.scale_map يجب أن يكون diatonic أو chromatic.')
        if explicit_steps is not None:
            transforms['scale_map'] = {'mode': 'explicit', 'applied': False,
                                       'note': 'explicit contour.steps are kept untouched'}
        elif ccard_present and scale_mode == 'diatonic':
            source_key = abclib.card_source_key(contour_card_obj or {}, refs_dir)
            first_p = c_feat.get('first_pitch') if isinstance(c_feat, dict) else None
            if first_p is None:
                first_p = start_midi
            mapped_steps, map_info = abclib.map_steps_to_scale(
                steps, first_p, source_key, header_key, anchor_midi=start_midi)
            if mapped_steps is not None:
                steps = mapped_steps
                mapped_start = map_info.get('mapped_start_midi')
                if mapped_start is not None:
                    start_midi = int(mapped_start)
                map_info['applied'] = True
                map_info['requested_start_midi'] = int(contour.get('start_midi'))
                transforms['scale_map'] = map_info
                transforms['mapped_start_midi'] = start_midi
            else:
                map_info['applied'] = False
                transforms['scale_map'] = map_info
        elif scale_mode == 'chromatic':
            transforms['scale_map'] = {'mode': 'chromatic', 'applied': False}
        elif scale_mode == 'none':
            transforms['scale_map'] = {'mode': 'none', 'applied': False}
        if not entry_explicit:
            rf = r_feat if isinstance(r_feat, dict) else {}
            cf = c_feat if isinstance(c_feat, dict) else {}
            r_rest = _int_value(rf.get('first_rest_mode_16') or 0,
                                f'line {line_no}: rhythm first_rest_mode_16', minimum=0)
            c_gap = _int_value(cf.get('gap_before_16') or 0,
                               f'line {line_no}: contour gap_before_16', minimum=0)
            c_off = _int_value(cf.get('entry_offset_16') or 0,
                               f'line {line_no}: contour entry_offset_16', minimum=0)
            if r_rest > 0:
                entry_rest_16 = r_rest
                entry_detail.update({'value': entry_rest_16, 'source': 'rhythm_card',
                                     'card': cards_used.get('rhythm')})
            elif c_gap > 0 or c_off > 0:
                entry_rest_16 = c_gap if c_gap > 0 else c_off
                entry_detail.update({'value': entry_rest_16, 'source': 'contour_card',
                                     'card': cards_used.get('contour')})
            else:
                entry_rest_16 = 0
                entry_detail.update({'value': 0, 'source': 'none'})
        transforms['entry_rest_16'] = entry_rest_16
        pitches = [start_midi]
        for st in steps:
            pitches.append(pitches[-1] + st)

        transpose = _int_value(contour.get('transpose_semitones',
                                           contour.get('transpose', 0)),
                               f'line {line_no}: contour.transpose_semitones')
        transforms['transpose_semitones'] = transpose
        if transpose:
            pitches = [p + transpose for p in pitches]
        octave_shift = _int_value(contour.get('octave_shift', 0),
                                  f'line {line_no}: contour.octave_shift')
        if octave_shift:
            pitches = [p + 12 * octave_shift for p in pitches]
        target_mean = contour.get('target_mean_midi')
        if target_mean is not None:
            target_mean = _float_value(target_mean, f'line {line_no}: contour.target_mean_midi')
            transforms['target_mean_midi'] = target_mean
            best_k, pitches = _choose_octave_shift(pitches, min_midi, max_midi, target_mean, line_no)
            octave_shift += best_k
        transforms['octave_shift'] = octave_shift

        # Cadence (steps applied backward from chosen/current last pitch)
        if cadence is not None:
            if not isinstance(cadence, dict):
                raise PlanError(f'line {line_no}: cadence يجب أن يكون كائنًا فيه card.')
            cd_id = cadence.get('card')
            if not cd_id:
                raise PlanError(f'line {line_no}: cadence.card مطلوب.')
            ccard = _card(cards, str(cd_id).strip(), 'cadence', line_no)
            cards_used['cadence'] = ccard['id']
            components['cadence'] = 'bank'
            csteps = (ccard.get('features') or {}).get('steps')
            if not isinstance(csteps, list):
                raise PlanError(f'line {line_no}: بطاقة القفلة {ccard["id"]} بلا features.steps.')
            k = len(csteps) + 1
            cadence_covers = k
            if k > n_notes:
                raise PlanError(
                    f'line {line_no}: القفلة {ccard["id"]} تحتاج {k} نوتات والسطر {n_notes}.')
            override = cadence.get('override_last_midi')
            if override is not None:
                explicit_edits.append('cadence.override_last_midi')
                override = _int_value(override, f'line {line_no}: cadence.override_last_midi')
            last_p = override if override is not None else pitches[-1]
            step_values = [_int_value(csteps[i], f'line {line_no}: cadence step')
                           for i in range(len(csteps))]
            cpitches = [0] * k
            cpitches[-1] = last_p
            for i in range(k - 2, -1, -1):
                cpitches[i] = cpitches[i + 1] - step_values[i]
            cadence_mode = str(cadence.get('scale_map') or header_scale_map or 'chromatic').strip().lower()
            if cadence_mode not in ('diatonic', 'chromatic', 'none'):
                raise PlanError(
                    f'line {line_no}: cadence.scale_map يجب أن يكون diatonic أو chromatic.')
            if cadence_mode == 'diatonic':
                target_pcs = abclib.target_scale_pcs(header_key)
                source_key = abclib.card_source_key(ccard, refs_dir)
                cscale_info = {
                    'mode': 'diatonic', 'source_key': source_key,
                    'target_key': header_key, 'mapped': False,
                    'source_ok': bool(source_key),
                }
                if source_key:
                    src_pitches = _cadence_source_pitches(ccard, step_values)
                    mapped_pitches = None
                    if src_pitches is not None:
                        mapped_pitches, map_info = _map_cadence_pitches(
                            src_pitches, source_key, header_key, last_p)
                        if mapped_pitches is not None:
                            cpitches = list(mapped_pitches)
                            cscale_info.update({
                                'mapped': True,
                                'mapped_pitches': mapped_pitches,
                                'degree_offsets': map_info.get('degree_offsets'),
                            })
                        else:
                            cscale_info['reason'] = map_info.get('reason', 'mapping_failed')
                    else:
                        cscale_info['reason'] = 'missing_source_pitches'
                else:
                    cscale_info['reason'] = 'missing_source_key'
                bad_pcs = ([p for p in cpitches if p % 12 not in target_pcs]
                           if target_pcs else [])
                if bad_pcs:
                    remedies = ('اختر بطاقة قفلة أخرى، أو اضبط override_last_midi داخل السلّم، '
                                'أو استعمل cadence.scale_map="chromatic" (أو scale_map="chromatic") صراحةً.')
                    if not source_key:
                        why = 'بطاقة القفلة بلا مفتاح مصدر يمكن تحويله'
                    elif not cscale_info.get('mapped'):
                        if cscale_info.get('reason') == 'final_pitch_outside_target_scale':
                            why = 'نغمة القفلة النهائية خارج سلّم الهدف'
                        elif cscale_info.get('reason') == 'source_note_outside_source_scale':
                            why = 'نغمات مثال القفلة ليست في مفتاح مصدرها'
                        else:
                            why = 'تعذّر تحويل خطوات القفلة لأن مثال نغمات المصدر غير متاح'
                    else:
                        why = 'نغمة القفلة النهائية/المحوّلة خارج سلّم الهدف'
                    raise PlanError(
                        f'line {line_no}: القفلة {ccard["id"]} بخطوات {step_values} في المفتاح '
                        f'{header_key} تنتج نغمة خارج السلّم (MIDI {bad_pcs[0]})؛ {why}. {remedies}')
                if cscale_info.get('mapped'):
                    transforms['cadence_scale_map'] = cscale_info
                    transforms['cadence_scale_map_note'] = (
                        f", scale_map {source_key}→{header_key}")
                else:
                    transforms['cadence_scale_map'] = cscale_info
            pitches = pitches[:-k] + cpitches
            transforms['override_last_midi'] = override

        present_comps = [v for v in components.values() if v != 'none']
        has_card = any(v in ('bank', 'bank_adapted') for v in present_comps)
        has_explicit = any(v == 'explicit' for v in present_comps)
        if has_card and has_explicit:
            source = 'partial_bank'
        elif has_card and not has_explicit:
            source = 'full_bank'
        else:
            source = 'free'
        parts = []
        if cards_used['rhythm']:
            rpart = f"rhythm {cards_used['rhythm']}"
            reff = transforms.get('rhythm_fit_effect') or {}
            if components['rhythm'] == 'bank_adapted':
                rpart += f" (manual {reff.get('source_len')}→{reff.get('target_len')})"
            elif reff.get('mode') == 'cycle':
                rpart += f" (cycle {reff.get('source_len')}→{reff.get('target_len')})"
            parts.append(rpart)
        else:
            rpart = f"rhythm explicit ({len(durs_16)} notes)"
            if transforms.get('rhythm_replaced_card'):
                rpart += f", replaced card {transforms['rhythm_replaced_card']}"
            parts.append(rpart)
        if cards_used['contour']:
            cpart = f"contour {cards_used['contour']} (start {start_midi}"
            if transforms['transpose_semitones']:
                cpart += f", transpose {transforms['transpose_semitones']:+d}"
            if transforms['octave_shift']:
                cpart += f", octave {transforms['octave_shift']:+d}"
            if transforms['target_mean_midi'] is not None:
                cpart += f", target_mean {transforms['target_mean_midi']:g}"
            sm = transforms.get('scale_map') or {}
            if sm.get('applied'):
                cpart += f", scale_map {sm.get('source_key')}→{sm.get('target_key')}"
                if sm.get('snapped_notes'):
                    cpart += f" (snapped {sm.get('snapped_notes')})"
            cpart += ')'
            ceff = transforms.get('contour_fit_effect') or {}
            if components['contour'] == 'bank_adapted':
                cpart += f" (manual {ceff.get('source_len')}→{ceff.get('target_len')})"
            elif ceff.get('mode') == 'cycle':
                cpart += f" (cycle {ceff.get('source_len')}→{ceff.get('target_len')})"
            parts.append(cpart)
        else:
            cpart = f"contour explicit (start {start_midi})"
            if transforms.get('contour_replaced_card'):
                cpart += f", replaced card {transforms['contour_replaced_card']}"
            parts.append(cpart)
        if cards_used['cadence']:
            cpart = f"cadence {cards_used['cadence']}"
            if transforms['override_last_midi'] is not None:
                cpart += f" (last {transforms['override_last_midi']})"
            if transforms.get('cadence_scale_map_note'):
                cpart += transforms['cadence_scale_map_note']
            parts.append(cpart)
        for comp in ('rhythm', 'contour', 'cadence'):
            cid = cards_used.get(comp)
            if cid and cid in cards:
                cobj = cards[cid]
                t = str(cobj.get('tier', 'A')).upper()
                card_meta[comp] = {'id': cid, 'tier': t, 'ref': cobj.get('ref'),
                                   'source_track_id': cobj.get('source_track_id')}
                if t != 'A':
                    suffix = f" [tier {t}; {cobj.get('ref')}]"
                    parts = [p + suffix if p.startswith(comp + ' ') and suffix not in p else p
                             for p in parts]
        provenance = f"line {line_no}: " + '; '.join(parts) + f' — {source}'

    if len(pitches) != n_notes or len(durs_16) != n_notes:
        raise PlanError(f'line {line_no}: عدم تطابق داخلي بين النغمات/المدد/الرموز.')
    for i, p in enumerate(pitches):
        if not (min_midi <= p <= max_midi):
            msg = f'line {line_no}: النغمة {i + 1} MIDI {p} خارج المدى {min_midi}–{max_midi}'
            if source_card_id:
                msg += f' (بطاقة {source_kind} {source_card_id})'
            if start_midi is not None:
                sm = transforms.get('scale_map') if isinstance(transforms.get('scale_map'), dict) else {}
                req_start = sm.get('requested_start_midi')
                shown_start = req_start if req_start is not None else start_midi
                msg += f'؛ start_midi المطلوب {shown_start}'
                if shown_start != start_midi:
                    msg += f' (المحوّل {start_midi})'
                if pitches:
                    lo = start_midi + (min_midi - min(pitches))
                    hi = start_midi + (max_midi - max(pitches))
                    if lo <= hi:
                        msg += f'؛ المدى الصالح لـstart_midi تقريبًا {lo}–{hi}'
            msg += '. عدّل start_midi أو الطبقة/الإزاحة.'
            raise PlanError(msg)
    for i, d in enumerate(durs_16):
        if d <= 0:
            raise PlanError(f'line {line_no}: المدة {i + 1} يجب أن تكون > 0.')

    def _bank_derived(comp: str | None) -> bool:
        return comp in ('bank', 'bank_adapted')

    if is_phrase:
        derived = _bank_derived(components.get('phrase'))
        bank_rhythm_share = 1.0 if derived else 0.0
        bank_pitch_share = 1.0 if derived else 0.0
    else:
        bank_rhythm_share = 1.0 if _bank_derived(components.get('rhythm')) else 0.0
        if is_free:
            pitch_bank_notes = 0.0
        else:
            pitch_bank_notes = 0.0
            if _bank_derived(components.get('contour')):
                pitch_bank_notes += max(0, n_notes - cadence_covers)
            if _bank_derived(components.get('cadence')):
                pitch_bank_notes += cadence_covers
        bank_pitch_share = round(pitch_bank_notes / n_notes, 4) if n_notes else 0.0
    bank_note_share = round(bank_rhythm_share * bank_pitch_share, 4)

    sm = transforms.get('scale_map') if isinstance(transforms.get('scale_map'), dict) else {}
    if sm.get('applied'):
        scale_fact = {
            'mode': sm.get('mode'),
            'applied': True,
            'source_key': sm.get('source_key'),
            'target_key': sm.get('target_key'),
            'mapped_notes': int(sm.get('mapped_notes') or 0),
            'snapped_notes': int(sm.get('snapped_notes') or 0),
            'octave_align': int(sm.get('octave_align') or 0),
        }
    else:
        scale_fact = {
            'mode': sm.get('mode') or 'none',
            'applied': False,
            'source_key': sm.get('source_key'),
            'target_key': sm.get('target_key'),
            'mapped_notes': 0,
            'snapped_notes': 0,
            'octave_align': 0,
        }
    cad_sm = transforms.get('cadence_scale_map')
    cadence_scale_fact = None
    if isinstance(cad_sm, dict) and cad_sm.get('mapped'):
        cadence_scale_fact = {
            'mode': cad_sm.get('mode'),
            'source_key': cad_sm.get('source_key'),
            'target_key': cad_sm.get('target_key'),
            'mapped': True,
        }
    entry_info = transforms.get('entry_rest') if isinstance(transforms.get('entry_rest'), dict) else {}
    adaptation = {
        'lyrics': {'syllables': len(syllables), 'notes': n_notes},
        'melisma': {'positions': len(melisma_positions)},
        'entry_rest_16': int(entry_rest_16),
        'entry_rest_source': entry_info.get('source', 'none'),
        'scale_mapping': scale_fact,
        'cadence_scale_mapping': cadence_scale_fact,
        'register': {
            'first_midi': int(pitches[0]),
            'last_midi': int(pitches[-1]),
            'requested_start_midi': sm.get('requested_start_midi'),
            'mapped_start_midi': transforms.get('mapped_start_midi'),
            'octave_shift': int(transforms.get('octave_shift') or 0),
            'transpose_semitones': int(transforms.get('transpose_semitones') or 0),
            'target_mean_midi': transforms.get('target_mean_midi'),
        },
        'explicit_edits': list(explicit_edits),
        'free_reason': free_reason,
    }
    adapt_parts = [
        f"lyrics {adaptation['lyrics']['syllables']}s/{adaptation['lyrics']['notes']}n",
        f"melisma {adaptation['melisma']['positions']}",
        f"entry_rest {adaptation['entry_rest_16']} ({adaptation['entry_rest_source']})",
    ]
    if scale_fact['applied']:
        adapt_parts.append(
            f"scale_map {scale_fact['source_key']}→{scale_fact['target_key']} "
            f"mapped {scale_fact['mapped_notes']} snapped {scale_fact['snapped_notes']}")
    else:
        adapt_parts.append(f"scale_map {scale_fact['mode']} (not applied)")
    if cadence_scale_fact:
        adapt_parts.append(
            f"cadence_scale_map {cadence_scale_fact['source_key']}→{cadence_scale_fact['target_key']}")
    reg = adaptation['register']
    reg_bits = [f"first {reg['first_midi']}", f"last {reg['last_midi']}"]
    if reg.get('requested_start_midi') is not None and reg['requested_start_midi'] != reg['first_midi']:
        reg_bits.append(f"requested {reg['requested_start_midi']}")
    if reg['octave_shift']:
        reg_bits.append(f"octave {reg['octave_shift']:+d}")
    if reg['transpose_semitones']:
        reg_bits.append(f"transpose {reg['transpose_semitones']:+d}")
    if reg['target_mean_midi'] is not None:
        reg_bits.append(f"target_mean {reg['target_mean_midi']:g}")
    adapt_parts.append('register ' + ' '.join(reg_bits))
    adapt_parts.append('explicit_edits ' + (', '.join(explicit_edits) if explicit_edits else 'none'))
    provenance += '; adaptation: ' + '; '.join(adapt_parts)

    items: list[tuple] = []
    if entry_rest_16:
        items.append(('rest', entry_rest_16 * 2))
    for p, d in zip(pitches, durs_16):
        items.append(('note', int(p), int(d) * 2))
    return {
        'line': line_no, 'section': section, 'source': source,
        'components': components,
        'cards': cards_used, 'transforms': transforms,
        'free_reason': free_reason, 'provenance': provenance,
        'adaptation': adaptation,
        'card_meta': card_meta,
        'bank_rhythm_share': round(bank_rhythm_share, 4),
        'bank_pitch_share': bank_pitch_share,
        'bank_note_share': bank_note_share,
        'tokens': tokens, 'n_syllables': len(syllables), 'n_notes': n_notes,
        'pitches': pitches, 'durs_16': durs_16, 'items': items,
    }


def compile_plan(plan: dict, bank_dir: Path | str, *,
                 include_review: bool = False) -> tuple[str, dict]:
    if not isinstance(plan, dict):
        raise PlanError('الخطة يجب أن تكون كائن JSON (dict).')
    meter = str(plan.get('meter') or '4/4').replace(' ', '')
    try:
        if abclib.meter_ticks(meter) <= 0:
            raise ValueError
    except Exception as exc:  # noqa: BLE001
        raise PlanError(f'وزن غير صالح: {meter!r}') from exc
    key = str(plan.get('key') or 'C').strip()
    if not key:
        raise PlanError('key مطلوب.')
    title = ' '.join(str(plan.get('title') or '').split())
    raw_prov = plan.get('provenance')
    if raw_prov is None:
        raw_prov = []
    elif isinstance(raw_prov, str):
        raw_prov = [raw_prov]
    if not isinstance(raw_prov, list):
        raise PlanError('provenance يجب أن يكون نصًا أو قائمة نصوص (ملاحظات القوس/الموتيف).')
    score_provenance = []
    for item in raw_prov:
        if not isinstance(item, str):
            raise PlanError('كل عنصر في provenance يجب أن يكون نصًا.')
        line = ' '.join(item.split())
        if line:
            score_provenance.append(line)
    bpm_raw = plan.get('bpm', 90)
    bpm = _int_value(bpm_raw, 'bpm', minimum=1)
    min_midi = _int_value(plan.get('min_midi', line_helper.VOCAL_MIN), 'min_midi')
    max_midi = _int_value(plan.get('max_midi', line_helper.VOCAL_MAX), 'max_midi')
    if min_midi > max_midi:
        raise PlanError('min_midi يجب أن يكون <= max_midi.')
    lines_in = plan.get('lines')
    if not isinstance(lines_in, list) or not lines_in:
        raise PlanError('lines يجب أن تكون قائمة غير فارغة.')
    header_scale_map = str(plan.get('scale_map') or 'chromatic').strip().lower()
    if header_scale_map not in ('diatonic', 'chromatic', 'none'):
        raise PlanError('scale_map في رأس الخطة يجب أن يكون diatonic أو chromatic.')
    join_lines = plan.get('join_lines', False)
    if join_lines is None:
        join_lines = False
    if not isinstance(join_lines, bool):
        raise PlanError('join_lines في رأس الخطة يجب أن يكون true أو false.')

    # Collect card IDs first so cards.jsonl is scanned once.
    needed: set[str] = set()
    for ldoc in lines_in:
        if not isinstance(ldoc, dict) or ldoc.get('free') is not None:
            continue
        for field in ('rhythm', 'contour', 'cadence', 'phrase'):
            obj = ldoc.get(field)
            if isinstance(obj, dict) and obj.get('card'):
                needed.add(str(obj['card']).strip())
    bank_dir = Path(bank_dir)
    refs_dir = bank_dir.parent / 'refs'
    cards = _load_cards(needed, bank_dir)
    needed_instrument: set[str] = set()
    raw_instrument = plan.get('instrument')
    if isinstance(raw_instrument, list):
        for blk in raw_instrument:
            if isinstance(blk, dict) and isinstance(blk.get('card'), str) and blk['card'].strip():
                needed_instrument.add(blk['card'].strip())
    instrument_cards = _load_instrument_cards(needed_instrument, bank_dir) if needed_instrument else {}

    parsed_lines = []
    seen_line_nos = set()
    for idx, ldoc in enumerate(lines_in):
        row = _parse_line(ldoc, idx, cards, min_midi=min_midi, max_midi=max_midi,
                          header_key=key, refs_dir=refs_dir,
                          header_scale_map=header_scale_map)
        if row['line'] in seen_line_nos:
            raise PlanError(f'رقم السطر مكرر: {row["line"]}')
        seen_line_nos.add(row['line'])
        parsed_lines.append(row)
    instrument_blocks = _parse_instrument_blocks(
        plan, instrument_cards, line_order=[r['line'] for r in parsed_lines],
        header_key=key, meter=meter, min_midi=min_midi, max_midi=max_midi,
        header_scale_map=header_scale_map, refs_dir=refs_dir)
    if instrument_blocks and join_lines:
        raise PlanError(
            'join_lines=true غير مدعوم مع كتل instrument: كتل الآلة تشغل مازورات كاملة '
            'ولا تُدمج داخل مازورة غنائية مفتوحة.')
    # Render with the real meter/key after parsing (parse is meter-independent).
    join_boundaries = 0
    if join_lines:
        fragments = line_helper._render_joined_lines(
            [row['items'] for row in parsed_lines], meter, key)
        for i, (row, frag) in enumerate(zip(parsed_lines, fragments)):
            row['music'] = frag
            if i < len(fragments) - 1 and not frag.endswith('|'):
                join_boundaries += 1
    else:
        for row in parsed_lines:
            bars = line_helper._render_items(row['items'], meter, key)
            row['bars'] = bars
            row['music'] = '|'.join(bars) + '|'

    # Phrase cards are used as whole units per use: a card may return later as
    # another complete run (same segments in order on consecutive lines).
    phrase_groups: dict[str, list[tuple[int, int, int, int]]] = {}
    for idx, row in enumerate(parsed_lines):
        tr = row.get('transforms') or {}
        pcid = tr.get('phrase_card')
        if pcid:
            phrase_groups.setdefault(str(pcid), []).append(
                (idx, row['line'], int(tr.get('phrase_segment', 0)),
                 int(tr.get('phrase_segments_total', 1))))
    for pcid, items in phrase_groups.items():
        total = items[0][3]
        required = list(range(total))
        if any(it[3] != total for it in items):
            raise PlanError(
                f'بطاقة المقتطف {pcid}: عدد المقاطع غير متسق بين الاستعمالات.')
        runs: list[list[tuple[int, int, int, int]]] = []
        cur: list[tuple[int, int, int, int]] = []
        for it in items:
            seg = it[2]
            if seg == 0 and (not cur or len(cur) == total):
                if cur:
                    runs.append(cur)
                cur = [it]
                if len(cur) == total:
                    runs.append(cur)
                    cur = []
            elif cur and seg == len(cur):
                cur.append(it)
                if len(cur) == total:
                    runs.append(cur)
                    cur = []
            else:
                segs_seen = [x[2] for x in (cur + [it])]
                lines_seen = [x[1] for x in (cur + [it])]
                raise PlanError(
                    f'بطاقة المقتطف {pcid} ({total} مقاطع): يجب استعمال المقاطع بالترتيب '
                    f'{required} في أسطر خطة متتالية؛ وجدت المقاطع {segs_seen} على الأسطر {lines_seen}.')
        if cur:
            runs.append(cur)
        for run in runs:
            idxs = [it[0] for it in run]
            segs_used = [it[2] for it in run]
            lines_here = [it[1] for it in run]
            if len(run) != total or sorted(segs_used) != required:
                raise PlanError(
                    f'بطاقة المقتطف {pcid} ({total} مقاطع) تحتاج كل مقاطعها {required} في أسطر متتالية؛ '
                    f'المستعمل: {sorted(segs_used)} على {len(run)} أسطر (أرقام الأسطر: {lines_here}). '
                    f'أضف المقاطع الناقصة أو احذف البطاقة كاملة.')
            if max(idxs) - min(idxs) + 1 != len(idxs) or segs_used != required:
                raise PlanError(
                    f'بطاقة المقتطف {pcid} ({total} مقاطع): يجب استعمال المقاطع بالترتيب '
                    f'{required} في أسطر خطة متتالية؛ وجدت المقاطع {segs_used} على الأسطر {lines_here}.')
            if lines_here != list(range(lines_here[0], lines_here[0] + total)):
                raise PlanError(
                    f'بطاقة المقتطف {pcid} ({total} مقاطع): أرقام الأسطر يجب أن تكون متتالية؛ '
                    f'وجدت {lines_here} والمطلوب مثل {list(range(lines_here[0], lines_here[0] + total))}.')

    # Structured motif-return provenance: generated from compiled facts so it cannot go stale.
    raw_motif = plan.get('motif_returns')
    if raw_motif is None:
        motif_returns = []
    elif isinstance(raw_motif, dict):
        motif_returns = [raw_motif]
    elif isinstance(raw_motif, list):
        motif_returns = raw_motif
    else:
        raise PlanError('motif_returns يجب أن تكون قائمة كائنات فيها lines.')
    rows_by_line = {row['line']: row for row in parsed_lines}
    generated_provenance = []
    motif_facts = []
    for i, item in enumerate(motif_returns):
        if not isinstance(item, dict):
            raise PlanError(f'motif_returns[{i}] يجب أن يكون كائنًا.')
        refs = item.get('lines')
        if not isinstance(refs, list) or not refs:
            raise PlanError(f'motif_returns[{i}].lines يجب أن تكون قائمة أرقام أسطر غير فارغة.')
        norm = []
        for x in refs:
            ln = _int_value(x, f'motif_returns[{i}].lines', minimum=1)
            if ln in norm:
                raise PlanError(f'motif_returns[{i}].lines فيها تكرار: {ln}')
            if ln not in rows_by_line:
                raise PlanError(f'motif_returns[{i}]: السطر {ln} غير موجود في الخطة.')
            norm.append(ln)
        facts = []
        parts = []
        for ln in norm:
            r = rows_by_line[ln]
            cards = r['cards']
            comps = r['components']
            f = {
                'line': ln, 'section': r['section'],
                'start_midi': r['pitches'][0], 'end_midi': r['pitches'][-1],
                'rhythm': cards['rhythm'] or f"explicit({comps['rhythm']})",
                'contour': cards['contour'] or f"explicit({comps['contour']})",
                'cadence': cards['cadence'] or 'none',
                'components': comps,
            }
            facts.append(f)
            parts.append(
                f"line {ln} start={f['start_midi']} end={f['end_midi']} "
                f"rhythm={f['rhythm']} contour={f['contour']} cadence={f['cadence']}")
        if item.get('note'):
            note = ' '.join(str(item['note']).split())
        else:
            note = ''
        text = f"motif returns [{', '.join(str(x) for x in norm)}]: " + '; '.join(parts)
        if note:
            text += f" — {note}"
        generated_provenance.append(text)
        motif_facts.append({'lines': norm, 'facts': facts, 'note': note})

    # كتلة الخطة القصيرة (اختيارية) ومراجعة الوصلات بعد الترجمة: تُسجَّل ولا تغيّر الموسيقى.
    design_block = plan.get('plan')
    if design_block is None:
        design_block = {}
    if not isinstance(design_block, dict):
        raise PlanError('plan يجب أن يكون كائنًا (mood/climax_line/calm_line/motif_card/motif_return_lines/join_breaths).')
    join_breaths = _parse_join_breaths(
        design_block.get('join_breaths'), [r['line'] for r in parsed_lines],
        meter, join_lines=join_lines)
    if not join_breaths and design_block.get('join_breaths') == []:
        design_block = {k: v for k, v in design_block.items() if k != 'join_breaths'}
    breath_by_line = {int(e['after_line']): e for e in join_breaths}
    review_raw = plan.get('post_join_review')
    if review_raw is None:
        review_raw = []
    if not isinstance(review_raw, list):
        raise PlanError('post_join_review يجب أن تكون قائمة كائنات.')
    review_facts = []
    for i, item in enumerate(review_raw):
        if not isinstance(item, dict):
            raise PlanError(f'post_join_review[{i}] يجب أن يكون كائنًا.')
        ln = item.get('line')
        if ln is not None:
            ln = _int_value(ln, f'post_join_review[{i}].line', minimum=1)
            if ln not in rows_by_line:
                raise PlanError(f'post_join_review[{i}]: السطر {ln} غير موجود في الخطة.')
        adj_txt = ' '.join(str(item.get('adjustment') or '').split())
        rsn = ' '.join(str(item.get('reason') or '').split())
        if not adj_txt:
            raise PlanError(f'post_join_review[{i}].adjustment مطلوب.')
        review_facts.append({'line': ln, 'adjustment': adj_txt, 'reason': rsn})
        prov = f"post-join review: line {ln or '?'} {adj_txt}" + (f' — {rsn}' if rsn else '')
        generated_provenance.append(prov)

    out_lines = [
        'X:1', f'T:{title}', f'M:{meter}', 'L:1/32', f'Q:1/4={bpm}', f'K:{key}',
    ]
    for prov in score_provenance:
        out_lines.append(f'% provenance manual (unverified): {prov}')
    for prov in generated_provenance:
        out_lines.append(f'% provenance: {prov}')
    manifest_lines = []

    def _line_manifest_record(row: dict, music_line: str, block_lines: list[str]) -> dict:
        block_text = '\n'.join(block_lines) + '\n'
        return {
            'line': row['line'], 'section': row['section'], 'source': row['source'],
            'components': row['components'],
            'cards': row['cards'], 'transforms': row['transforms'],
            'card_meta': row.get('card_meta') or {},
            'free_reason': row['free_reason'],
            'provenance': row['provenance'],
            'adaptation': row.get('adaptation'),
            'bank_rhythm_share': row['bank_rhythm_share'],
            'bank_pitch_share': row['bank_pitch_share'],
            'bank_note_share': row['bank_note_share'],
            'n_syllables': row['n_syllables'], 'n_notes': row['n_notes'],
            'tokens': row['tokens'], 'pitches': row['pitches'],
            'durs_16': row['durs_16'],
            'music_sha256': hashlib.sha256(music_line.encode('utf-8')).hexdigest(),
            'block_sha256': hashlib.sha256(block_text.encode('utf-8')).hexdigest(),
        }

    if instrument_blocks or join_breaths:
        blocks_by_slot: dict[int, list[dict]] = {}
        for b in instrument_blocks:
            blocks_by_slot.setdefault(b['slot'], []).append(b)
        prev_section = None
        for slot in range(len(parsed_lines) + 1):
            for b in blocks_by_slot.get(slot, []):
                out_lines.append(f"% section: {b['role']}")
                prev_section = b['role']
                out_lines.append(f"% provenance: {b['provenance']}")
                rest_block = '|'.join('Z' for _ in range(b['n_bars'])) + '|'
                out_lines.extend(['V: Vocal', rest_block, 'V: Ins', b['music']])
            if slot >= len(parsed_lines):
                continue
            row = parsed_lines[slot]
            if row['section'] != prev_section:
                out_lines.append(f"% section: {row['section']}")
                prev_section = row['section']
            prov_line = f"% provenance: {row['provenance']}"
            breath = breath_by_line.get(int(row['line']))
            breath_str = ('|'.join('Z' for _ in range(breath['n_bars'])) + '|') if breath else ''
            music_line = row['music'] + breath_str
            w_line = 'w: ' + ' '.join(row['tokens'])
            ins_rest = '|'.join('Z' for _ in range(len(row['bars']))) + '|' + breath_str
            out_lines.extend([prov_line, 'V: Vocal', music_line, w_line, 'V: Ins', ins_rest])
            if breath:
                out_lines.append(
                    f"% breath: after line {row['line']} {breath['n_bars']} full silent bar(s), "
                    f"rest_16={breath['rest_16']}, in Vocal and Ins")
            manifest_lines.append(_line_manifest_record(
                row, music_line, [prov_line, music_line, w_line]))
        text = '\n'.join(out_lines) + '\n'
        parsed_out = _parse_two_voice_work(text)['vocal']
    else:
        prev_section = None
        for row in parsed_lines:
            block_lines = []
            if row['section'] != prev_section:
                out_lines.append(f"% section: {row['section']}")
                prev_section = row['section']
            prov_line = f"% provenance: {row['provenance']}"
            music_line = row['music']
            w_line = 'w: ' + ' '.join(row['tokens'])
            block_lines.extend([prov_line, music_line, w_line])
            out_lines.extend(block_lines)
            manifest_lines.append(_line_manifest_record(row, music_line, block_lines))
        text = '\n'.join(out_lines) + '\n'
        parsed_out = line_helper._validate_abc(text)
    n_lines = len(manifest_lines)
    full_bank_lines = sum(1 for r in manifest_lines if r['source'] == 'full_bank')
    partial_bank_lines = sum(1 for r in manifest_lines if r['source'] == 'partial_bank')
    free_lines = sum(1 for r in manifest_lines if r['source'] == 'free')
    phrase_lines = sum(1 for r in manifest_lines
                       if (r.get('components') or {}).get('phrase') in ('bank', 'bank_adapted'))
    total_ticks = int(parsed_out.get('total_ticks') or 0)
    out_bpm = parsed_out.get('bpm') or bpm
    nominal_duration_s = round((total_ticks / 8.0) * 60.0 / float(out_bpm), 2) if out_bpm else None
    total_notes = sum(r['n_notes'] for r in manifest_lines)
    live_metrics = abclib.liveliness_metrics(parsed_out)
    rest_share_estimate = live_metrics.get('rest_share')
    trailing_padding_ticks_32 = live_metrics.get('trailing_padding_ticks_32')
    trailing_padding_share = live_metrics.get('trailing_padding_share')
    def _is_cycle(row: dict, kind: str) -> bool:
        tr = row.get('transforms') or {}
        eff = tr.get(f'{kind}_fit_effect') or {}
        return eff.get('mode') == 'cycle' or tr.get(f'{kind}_fit') == 'cycle'
    rhythm_cycles = sum(1 for r in manifest_lines if _is_cycle(r, 'rhythm'))
    contour_cycles = sum(1 for r in manifest_lines if _is_cycle(r, 'contour'))
    any_cycles = sum(1 for r in manifest_lines if _is_cycle(r, 'rhythm') or _is_cycle(r, 'contour'))
    fit_cycle_counts = {
        'rhythm': rhythm_cycles, 'contour': contour_cycles, 'any': any_cycles,
        'n_lines': n_lines,
    }
    warnings: list[dict] = []
    if rhythm_cycles > n_lines / 2 or contour_cycles > n_lines / 2:
        warnings.append({
            'code': 'bulk_cycle_fit', 'severity': 'advisory',
            'message': 'fit:cycle مستعمل في أكثر من نصف الأسطر لأحد المكوّنات؛ راجع كل سطر وسجّل التكييف الصريح.',
            'fit_cycle_counts': fit_cycle_counts,
        })
    # Advisory duration-vs-prior check: only when plan carries a valid broad range.
    duration_prior = plan.get('duration_prior')
    prior_range = None
    prior_estimate = None
    if isinstance(duration_prior, dict):
        prior_estimate = duration_prior.get('estimate_seconds')
        br = duration_prior.get('broad_range_seconds')
        if (isinstance(br, (list, tuple)) and len(br) == 2
                and all(isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 for x in br)
                and float(br[0]) <= float(br[1])):
            prior_range = (float(br[0]), float(br[1]))
    if (prior_range and nominal_duration_s is not None and out_bpm
            and (nominal_duration_s < prior_range[0] or nominal_duration_s > prior_range[1])):
        lo, hi = prior_range
        beats = total_ticks / 8.0
        needed_beats = [round(lo * out_bpm / 60.0, 2), round(hi * out_bpm / 60.0, 2)]
        suggested_bpm = [round(beats * 60.0 / hi, 1), round(beats * 60.0 / lo, 1)]
        est_txt = f" (التقدير {prior_estimate:g} ثانية)" if isinstance(prior_estimate, (int, float)) and not isinstance(prior_estimate, bool) else ""
        warnings.append({
            'code': 'duration_far_from_prior', 'severity': 'advisory',
            'message': (
                f"المدة الاسمية {nominal_duration_s:g} ثانية خارج المدى الاسترشادي "
                f"{lo:g}–{hi:g} ثانية{est_txt}. عند BPM {out_bpm} تحتاج "
                f"{needed_beats[0]:g}–{needed_beats[1]:g} ضربة بدل {round(beats, 2):g}، "
                f"أو BPM {suggested_bpm[0]:g}–{suggested_bpm[1]:g} بنفس النوتات. "
                "تحذير استشاري: عدّل موضعيًا قبل التصدير إن أردت."
            ),
            'value': nominal_duration_s,
            'threshold': [lo, hi],
            'detail': {
                'duration_prior_estimate_s': prior_estimate,
                'broad_range_seconds': [lo, hi],
                'current_bpm': out_bpm,
                'beats_quarters': round(beats, 3),
                'needed_beats_quarters': needed_beats,
                'suggested_bpm_range': suggested_bpm,
            },
        })
    try:
        _th_doc = json.loads((ROOT / 'thresholds.json').read_text(encoding='utf-8'))
        _tp_high = (_th_doc.get('thresholds', {})
                    .get('trailing_padding_share', {}).get('warn_high'))
    except Exception:  # noqa: BLE001
        _tp_high = None
    if (trailing_padding_share is not None and isinstance(_tp_high, (int, float))
            and trailing_padding_share > _tp_high):
        warnings.append({
            'code': 'trailing_padding_high', 'severity': 'advisory',
            'message': (
                f"حشو آخر المازورات {trailing_padding_share * 100:.1f}% من إجمالي التكات "
                f"أعلى من {_tp_high * 100:.0f}% (فراغ بعد نهاية آخر نوتة في السطر حتى ختام مازورته)."
            ),
            'value': trailing_padding_share, 'threshold': _tp_high,
            'detail': {'trailing_padding_ticks_32': trailing_padding_ticks_32},
        })
    weighted_rhythm = sum(r['bank_rhythm_share'] * r['n_notes'] for r in manifest_lines)
    weighted_pitch = sum(r['bank_pitch_share'] * r['n_notes'] for r in manifest_lines)
    weighted_note = sum(r['bank_note_share'] * r['n_notes'] for r in manifest_lines)
    bank_rhythm_share = round(weighted_rhythm / total_notes, 4) if total_notes else 0.0
    bank_pitch_share = round(weighted_pitch / total_notes, 4) if total_notes else 0.0
    bank_note_share = round(weighted_note / total_notes, 4) if total_notes else 0.0
    mean_line_bank_note_share = (
        round(sum(r['bank_note_share'] for r in manifest_lines) / n_lines, 4) if n_lines else 0.0)
    manifest = {
        'format': 'lahn-plan-manifest-v2',
        'plan': {
            'title': title, 'meter': meter, 'key': key, 'bpm': bpm,
            'min_midi': min_midi, 'max_midi': max_midi, 'n_lines': n_lines,
            'provenance': score_provenance,
            'provenance_generated': generated_provenance,
            'provenance_manual_unverified': bool(score_provenance),
            'motif_returns': motif_facts,
            'design': design_block,
            'post_join_review': review_facts,
        },
        'lines': manifest_lines,
        'summary': {
            'n_lines': n_lines,
            'full_bank_lines': full_bank_lines,
            'partial_bank_lines': partial_bank_lines,
            'free_lines': free_lines,
            'full_bank_line_share': full_bank_lines / n_lines if n_lines else 0.0,
            'partial_bank_line_share': partial_bank_lines / n_lines if n_lines else 0.0,
            'free_line_share': free_lines / n_lines if n_lines else 0.0,
            'phrase_lines': phrase_lines,
            'phrase_line_share': phrase_lines / n_lines if n_lines else 0.0,
            'bank_rhythm_share': bank_rhythm_share,
            'bank_pitch_share': bank_pitch_share,
            'bank_note_share': bank_note_share,
            'mean_line_bank_note_share': mean_line_bank_note_share,
            'bpm': out_bpm,
            'total_ticks_32': total_ticks,
            'beats_quarters': round(total_ticks / 8.0, 3),
            'nominal_duration_s': nominal_duration_s,
            'rest_share_estimate': rest_share_estimate,
            'trailing_padding_ticks_32': trailing_padding_ticks_32,
            'trailing_padding_share': trailing_padding_share,
            'fit_cycle_counts': fit_cycle_counts,
        },
        'warnings': warnings if include_review else [],
    }
    if join_lines:
        manifest['plan']['join_lines'] = True
        manifest['summary']['joined_line_boundaries'] = join_boundaries
    if instrument_blocks:
        manifest['instrument'] = _instrument_manifest(instrument_blocks)
    if join_breaths:
        manifest['join_breaths'] = [
            {
                'after_line': int(e['after_line']),
                'rest_16': int(e['rest_16']),
                'n_bars': int(e['n_bars']),
                'bar_units_16': int(e['bar_units_16']),
                'bar_ticks_32': int(e['bar_ticks_32']),
                'full_bar_silence': True,
                'voices': ['Vocal', 'Ins'],
            }
            for e in join_breaths
        ]
        manifest['summary']['join_breaths'] = len(join_breaths)
        manifest['summary']['join_breath_bars'] = sum(e['n_bars'] for e in join_breaths)
    return text, manifest


def _parse_bpm_table(spec: str) -> list[float]:
    out: list[float] = []
    for part in str(spec or '').split(','):
        tok = part.strip()
        if not tok:
            continue
        try:
            n = float(tok)
        except ValueError as exc:
            raise PlanError(f'--bpm-table يحتوي قيمة غير رقمية: {tok!r}') from exc
        if not (1 <= n <= 240):
            raise PlanError(f'--bpm-table يجب أن يكون بين 1 و240: {tok!r}')
        if n not in out:
            out.append(n)
    if not out:
        raise PlanError('--bpm-table يحتاج قائمة BPM مثل 76,88,104.')
    return out


SCHEMA = {
    'tool': 'scripts/plan_compile.py', 'version': 1,
    'description': 'Mechanical compiler: plan JSON -> work.abc + manifest; chooses nothing.',
    'cli_flags': ['--plan', '--bank', '--out', '--manifest', '--bpm-table', '--review',
                  '--compact', '--schema'],
    'input_top_keys': ['title', 'meter', 'key', 'scale_map', 'bpm', 'min_midi', 'max_midi',
                       'provenance', 'motif_returns', 'plan', 'post_join_review',
                       'duration_prior', 'join_lines', 'instrument', 'lines'],
    'instrument_keys': ['role', 'before_line', 'after_line', 'card', 'start_midi',
                        'scale_map', 'notes', 'steps'],
    'line_keys': ['line', 'section', 'lyrics', 'role', 'phrase', 'rhythm', 'contour',
                  'cadence', 'melisma', 'entry_rest_16', 'free'],
    'phrase_keys': ['card', 'segment', 'start_midi', 'scale_map', 'notes', 'steps', 'durs_16'],
    'rhythm_keys': ['card', 'template', 'durs_16', 'fit'],
    'contour_keys': ['card', 'steps', 'start_midi', 'transpose_semitones',
                     'target_mean_midi', 'fit', 'scale_map'],
    'cadence_keys': ['card', 'override_last_midi', 'scale_map'],
    'manifest_summary_keys': ['n_lines', 'full_bank_lines', 'partial_bank_lines', 'free_lines',
                              'phrase_lines', 'phrase_line_share',
                              'bank_rhythm_share', 'bank_pitch_share', 'bank_note_share',
                              'bpm', 'total_ticks_32', 'beats_quarters', 'nominal_duration_s',
                              'rest_share_estimate', 'trailing_padding_ticks_32',
                              'trailing_padding_share', 'fit_cycle_counts', 'duration_by_bpm',
                              'joined_line_boundaries', 'join_breaths', 'join_breath_bars'],
    'join_breaths_shape': {'after_line': 'existing line number before the last line',
                           'rest_16': 'positive multiple of one full-bar 1/16 units; silence in both voices'},
    'summary_keys': ['status', 'tool', 'out', 'manifest', 'n_lines', 'full_bank_lines',
                     'partial_bank_lines', 'free_lines', 'phrase_lines', 'phrase_line_share',
                     'bpm', 'nominal_duration_s', 'total_ticks_32', 'rest_share_estimate',
                     'trailing_padding_share', 'instrument_blocks', 'instrument_bars',
                     'instrument_notes', 'warnings'],
    'warnings': ['bulk_cycle_fit', 'duration_far_from_prior', 'trailing_padding_high'],
    'review_flag': '--review restores advisory warnings; default output has warnings=[]',
    'summary_behavior': 'when --out writes work.abc, print a short JSON summary; without --out stdout stays pure ABC',
    'fit_values': ['strict', 'cycle'],
    'preview_only_fit_modes': ['trim', 'tile'],
    'exit_codes': {'0': 'ok', '1': 'invalid plan/input', '2': 'unreadable input/bank'},
}


def _short_compile_summary(manifest: dict, out_path, manifest_path) -> dict:
    summary = manifest.get('summary') or {}
    keys = ('n_lines', 'full_bank_lines', 'partial_bank_lines', 'free_lines',
            'phrase_lines', 'phrase_line_share', 'bpm', 'nominal_duration_s',
            'total_ticks_32', 'rest_share_estimate', 'trailing_padding_share')
    out = {'status': 'ok', 'tool': 'scripts/plan_compile.py'}
    if out_path:
        out['out'] = str(out_path)
    if manifest_path:
        out['manifest'] = str(manifest_path)
    for k in keys:
        if k in summary:
            out[k] = summary[k]
    out['warnings'] = [w.get('code') if isinstance(w, dict) else str(w)
                       for w in (manifest.get('warnings') or [])]
    inst = manifest.get('instrument')
    if isinstance(inst, dict) and isinstance(inst.get('summary'), dict):
        out['instrument_blocks'] = inst['summary'].get('n_blocks')
        out['instrument_bars'] = inst['summary'].get('n_bars')
        out['instrument_notes'] = inst['summary'].get('n_notes')
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='مترجم خطة سطور ميكانيكي إلى work.abc + بيان أصل (بلا اختيار لحني).')
    ap.add_argument('--plan', default=None, help='مسار plan.json أو JSON مباشر أو - لـstdin')
    ap.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك (cards.jsonl)')
    ap.add_argument('--out', default=None, help='اكتب work.abc هنا (افتراضي stdout)')
    ap.add_argument('--manifest', default=None, help='اكتب بيان provenance JSON هنا')
    ap.add_argument('--bpm-table', default=None,
                    help='قائمة BPM مفصولة بفواصل (1–240) لحساب duration_by_bpm دون إعادة ترجمة')
    ap.add_argument('--review', action='store_true',
                    help='أضف التحذيرات الاستشارية (للمراجعة بعد الكتابة)؛ الافتراضي بلا تحذيرات')
    ap.add_argument('--compact', action='store_true',
                    help='ملخص JSON مضغوط عند الكتابة إلى ملفات (لا يغيّر work.abc/manifest)')
    ap.add_argument('--schema', action='store_true', help='اطبع مخططًا مختصرًا للمدخلات والخيارات')
    args = ap.parse_args(argv)
    if args.schema:
        print(json.dumps(SCHEMA, ensure_ascii=False, indent=1))
        return 0
    if not args.plan:
        ap.error('the following arguments are required: --plan')

    try:
        bpm_values = _parse_bpm_table(args.bpm_table) if args.bpm_table else None
        plan = _read_json_arg(args.plan, 'plan')
        text, manifest = compile_plan(plan, args.bank, include_review=args.review)
    except PlanError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    except OSError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2

    bpm_report = None
    if bpm_values:
        ticks = manifest['summary'].get('total_ticks_32') or 0
        bpm_report = {f'{bpm:g}': round((ticks / 8.0) * 60.0 / bpm, 2)
                      for bpm in bpm_values}
        manifest['summary']['duration_by_bpm'] = bpm_report

    if args.out:
        abclib.atomic_write_text(args.out, text)
    else:
        sys.stdout.write(text)
    if args.manifest:
        abclib.atomic_write_text(
            args.manifest, json.dumps(manifest, ensure_ascii=False, indent=1) + '\n')
    if bpm_report and not args.manifest:
        print(json.dumps({'duration_by_bpm': bpm_report,
                          'current_bpm': manifest['summary'].get('bpm'),
                          'note': 'duration_s = total_ticks_32/8*60/BPM؛ لا يغيّر BPM'},
                         ensure_ascii=False), file=sys.stderr)
    if args.out:
        summary = _short_compile_summary(manifest, args.out, args.manifest)
        print(json.dumps(summary, ensure_ascii=False,
                         separators=(',', ':') if args.compact else None,
                         indent=None if args.compact else 1))
    return 0


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
