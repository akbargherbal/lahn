#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""line_helper.py — small mechanical helpers for writing a work-file line.

Three jobs, no musical choices:
  1. syllabify: split Arabic words into syllables with abclib.syllabify.
  2. format-line: turn explicit notes/durations and chosen tokens (including `_`)
     into a valid work-file ABC block with bars, ties, section/provenance comments.
  3. adapt-phrase: take a phrase card, transpose it, fit a register, change the
     first/last note if asked, and replace `w:` tokens with the given tokens.

The helper never chooses pitches, rhythm, or where `_` goes. The caller supplies
those in the JSON spec.

Usage:
  python3 scripts/line_helper.py syllabify --text "وَ مُحَلِّلُ"
  python3 scripts/line_helper.py format-line --spec spec.json
  python3 scripts/line_helper.py adapt-phrase --card-id ref_001:e01 --spec spec.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import abclib  # noqa: E402

VOCAL_MIN = 40
VOCAL_MAX = 96


class HelperError(ValueError):
    """Input cannot be turned into a valid work-file line."""


def _read_spec(raw: str) -> dict:
    if not raw:
        raise HelperError('مرّر --spec JSON أو ملفًا أو - لـstdin.')
    try:
        if raw == '-':
            text = sys.stdin.read()
        elif raw.lstrip().startswith('{'):
            text = raw
        else:
            text = Path(raw).read_text(encoding='utf-8')
        doc = json.loads(text)
    except Exception as exc:  # noqa: BLE001
        raise HelperError(f'تعذّر قراءة الـspec: {exc}') from exc
    if not isinstance(doc, dict):
        raise HelperError('الـspec يجب أن يكون كائن JSON (dict).')
    return doc


def _int_field(doc: dict, key: str, default=None, *, minimum=None, required=False) -> int:
    if key not in doc or doc[key] is None:
        if required:
            raise HelperError(f'الحقل {key} مطلوب.')
        return default
    try:
        v = int(doc[key])
    except (TypeError, ValueError) as exc:
        raise HelperError(f'الحقل {key} يجب أن يكون عددًا صحيحًا.') from exc
    if minimum is not None and v < minimum:
        raise HelperError(f'الحقل {key} يجب أن يكون >= {minimum}.')
    return v


def _clean_comment(s: str | None) -> str:
    return ' '.join(str(s or '').split())


def _header(meter: str, key: str, bpm, section: str, provenance: str | None) -> list[str]:
    try:
        ticks = abclib.meter_ticks(meter)
    except Exception as exc:  # noqa: BLE001
        raise HelperError(f'وزن غير صالح: {meter!r}') from exc
    if ticks <= 0:
        raise HelperError(f'وزن غير صالح: {meter!r}')
    try:
        bpm_i = int(round(float(bpm if bpm is not None else 90)))
    except (TypeError, ValueError) as exc:
        raise HelperError('bpm يجب أن يكون رقمًا.') from exc
    lines = [
        'X:1', 'T:', f'M:{meter}', 'L:1/32', f'Q:1/4={bpm_i}', f'K:{key}',
        f'% section: {section}',
    ]
    if provenance:
        lines.append(f'% provenance: {provenance}')
    else:
        lines.append('% provenance: (add source card here)')
    return lines


def _render_items(items: list[tuple], meter: str, key: str) -> list[str]:
    """Render sequential items into full bars. Items: ('rest', dur) or ('note', midi, dur)."""
    bar_ticks = abclib.meter_ticks(meter)
    bars: list[str] = []
    cur: list[str] = []
    cur_len = 0
    acc: dict = {}

    def flush():
        nonlocal cur, cur_len, acc
        if cur:
            bars.append(''.join(cur))
        cur, cur_len, acc = [], 0, {}

    def add_rest(dur: int):
        nonlocal cur_len
        if cur_len == 0 and dur == bar_ticks:
            # سكتة مازورة كاملة تُكتب Z (معيار ABC)؛ تُدمج المتتالية إلى ZN لاحقًا
            bars.append('Z')
            return
        tok = 'z' if dur == 1 else f'z{dur}'
        cur.append(tok)
        cur_len += dur

    for item in items:
        kind = item[0]
        if kind == 'rest':
            dur = int(item[1])
            if dur <= 0:
                continue
            remaining = dur
            while remaining > 0:
                space = bar_ticks - cur_len
                piece = min(remaining, space)
                add_rest(piece)
                remaining -= piece
                if cur_len == bar_ticks:
                    flush()
        elif kind == 'note':
            midi, dur = int(item[1]), int(item[2])
            if dur <= 0:
                raise HelperError('مدة النغمة يجب أن تكون > 0.')
            remaining = dur
            while remaining > 0:
                space = bar_ticks - cur_len
                piece = min(remaining, space)
                try:
                    tok = abclib.format_abc_note(
                        midi, key, acc_state=acc, unit_ticks=1,
                        dur_ticks=piece, tie=(remaining > piece))
                except Exception as exc:  # noqa: BLE001
                    raise HelperError(f'تعذّر كتابة النغمة {midi}: {exc}') from exc
                cur.append(tok)
                cur_len += piece
                remaining -= piece
                if cur_len == bar_ticks:
                    flush()
        else:
            raise HelperError(f'عنصر غير معروف: {kind!r}')
    if cur_len > 0:
        # Always end on a full bar so the output can be checked on its own.
        remaining = bar_ticks - cur_len
        add_rest(remaining)
        flush()
    if not bars:
        raise HelperError('لا توجد نغمات لكتابتها.')
    # دمج سكتات المازورات الكاملة المتتالية: Z + Z -> Z2
    merged: list[str] = []
    zrun = 0
    for b in bars:
        if b == 'Z':
            zrun += 1
            continue
        if zrun:
            merged.append('Z' if zrun == 1 else f'Z{zrun}')
            zrun = 0
        merged.append(b)
    if zrun:
        merged.append('Z' if zrun == 1 else f'Z{zrun}')
    return merged


def _render_joined_lines(items_list: list[list[tuple]], meter: str, key: str) -> list[str]:
    """Render consecutive lines with an open bar carried across line boundaries.

    Each returned string is the music fragment for one line: it appends '|' only
    when a bar completes inside that line. A non-final line may end without '|'
    and the next line continues the same bar. The final line is padded to a full
    bar so the whole score closes cleanly.
    """
    bar_ticks = abclib.meter_ticks(meter)
    fragments: list[list[str]] = [[] for _ in items_list]
    cur_len = 0
    acc: dict = {}
    n_lines = len(items_list)

    def close(li: int):
        nonlocal cur_len, acc
        fragments[li].append('|')
        cur_len = 0
        acc = {}

    for li, items in enumerate(items_list):
        out = fragments[li]
        for item in items:
            kind = item[0]
            if kind == 'rest':
                dur = int(item[1])
                if dur <= 0:
                    continue
                remaining = dur
                while remaining > 0:
                    space = bar_ticks - cur_len
                    if cur_len == 0 and remaining == bar_ticks:
                        out.append('Z|')
                        remaining = 0
                        cur_len = 0
                        acc = {}
                        continue
                    piece = min(remaining, space)
                    out.append('z' if piece == 1 else f'z{piece}')
                    cur_len += piece
                    remaining -= piece
                    if cur_len == bar_ticks:
                        close(li)
            elif kind == 'note':
                midi, dur = int(item[1]), int(item[2])
                if dur <= 0:
                    raise HelperError('مدة النغمة يجب أن تكون > 0.')
                remaining = dur
                while remaining > 0:
                    space = bar_ticks - cur_len
                    piece = min(remaining, space)
                    try:
                        tok = abclib.format_abc_note(
                            midi, key, acc_state=acc, unit_ticks=1,
                            dur_ticks=piece, tie=(remaining > piece))
                    except Exception as exc:  # noqa: BLE001
                        raise HelperError(f'تعذّر كتابة النغمة {midi}: {exc}') from exc
                    out.append(tok)
                    cur_len += piece
                    remaining -= piece
                    if cur_len == bar_ticks:
                        close(li)
            else:
                raise HelperError(f'عنصر غير معروف: {kind!r}')
        if li == n_lines - 1 and cur_len > 0:
            remaining = bar_ticks - cur_len
            out.append('z' if remaining == 1 else f'z{remaining}')
            close(li)
    return [''.join(x) for x in fragments]


def _validate_abc(text: str) -> dict:
    parsed = abclib.read_abc(text, strict=True, require_lyrics=True)
    if not parsed.get('ok'):
        raise HelperError('الناتج ليس ABC صالحًا: ' + '; '.join(parsed.get('errors') or ['خطأ']))
    return parsed


def cmd_syllabify(args) -> int:
    if args.text is not None:
        text = args.text
    else:
        text = sys.stdin.read()
    lines = []
    for line in text.splitlines():
        toks = abclib.syllabify_tokens(line)
        if toks:
            lines.append(toks)
    if args.json:
        print(json.dumps({'lines': lines}, ensure_ascii=False))
    else:
        for toks in lines:
            print(' '.join(toks))
    return 0


def cmd_format_line(args) -> int:
    doc = _read_spec(args.spec)
    meter = str(doc.get('meter') or '4/4').replace(' ', '')
    key = str(doc.get('key') or 'C')
    section = str(doc.get('section') or 'verse')
    provenance = _clean_comment(doc.get('provenance'))
    start_rest_16 = _int_field(doc, 'start_rest_16', 0, minimum=0)
    notes = doc.get('notes')
    tokens = doc.get('tokens')
    if not isinstance(notes, list) or not notes:
        raise HelperError('notes يجب أن تكون قائمة غير فارغة.')
    if not isinstance(tokens, list) or not tokens:
        raise HelperError('tokens يجب أن تكون قائمة (مقطع لكل نغمة أو _).')
    if len(tokens) != len(notes):
        raise HelperError(f'عدد المقاطع/الرموز ({len(tokens)}) لا يساوي عدد النغمات ({len(notes)}).')
    tokens = [str(t) for t in tokens]
    if any(not t or any(ch.isspace() for ch in t) for t in tokens):
        raise HelperError('كل token يجب أن يكون كلمة/مقطعًا واحدًا بلا فراغات.')
    items: list[tuple] = []
    if start_rest_16:
        items.append(('rest', start_rest_16 * 2))
    for i, n in enumerate(notes):
        if not isinstance(n, dict):
            raise HelperError(f'notes[{i}] يجب أن يكون كائنًا فيه midi وdur_16.')
        if 'midi' not in n:
            raise HelperError(f'notes[{i}] ينقصه midi.')
        try:
            midi = int(n['midi'])
        except (TypeError, ValueError) as exc:
            raise HelperError(f'notes[{i}].midi يجب أن يكون عددًا صحيحًا.') from exc
        if not (0 <= midi <= 127):
            raise HelperError(f'notes[{i}].midi خارج 0–127: {midi}')
        dur_raw = n.get('dur_16', n.get('dur'))
        try:
            dur_16 = int(dur_raw)
        except (TypeError, ValueError) as exc:
            raise HelperError(f'notes[{i}] ينقصه dur_16 صحيح.') from exc
        if dur_16 <= 0:
            raise HelperError(f'notes[{i}].dur_16 يجب أن يكون > 0.')
        items.append(('note', midi, dur_16 * 2))
    bars = _render_items(items, meter, key)
    out_lines = _header(meter, key, doc.get('bpm'), section, provenance)
    out_lines.append('|'.join(bars) + '|')
    out_lines.append('w: ' + ' '.join(tokens))
    text = '\n'.join(out_lines) + '\n'
    _validate_abc(text)
    _write_out(text, args.out)
    return 0


def _load_card(card_id: str, bank_dir: Path) -> dict:
    paths = [bank_dir / 'cards.jsonl']
    if abclib.data_file_exists(bank_dir / 'cards_c.jsonl'):
        paths.append(bank_dir / 'cards_c.jsonl')
    for path in paths:
        try:
            fh = abclib.open_data_text(path)
        except OSError as exc:
            raise HelperError(f'تعذّر فتح البنك: {exc}') from exc
        with fh:
            for line in fh:
                if not line.strip():
                    continue
                c = json.loads(line)
                if c.get('id') == card_id:
                    if c.get('unit_type') != 'phrase':
                        raise HelperError(f'البطاقة {card_id} ليست phrase (نوعها {c.get("unit_type")}).')
                    return c
    raise HelperError(f'لم تُوجد البطاقة: {card_id}')


def _bar_index_for_tick(bars: list[dict], tick: int) -> int:
    for i, b in enumerate(bars):
        if int(b['start']) <= tick < int(b['start']) + int(b['len']):
            return i
    raise HelperError(f'نغمة خارج مازورات المقتطف عند tick={tick}.')


def _shift_to_range(notes: list[int], semitones: int, min_midi: int, max_midi: int,
                    target_mean) -> tuple[int, int]:
    shift = semitones
    vals = [n + shift for n in notes]
    if not vals:
        raise HelperError('لا توجد نغمات للتحويل.')
    if min(vals) < min_midi or max(vals) > max_midi:
        for _ in range(8):
            if min(vals) >= min_midi and max(vals) <= max_midi:
                break
            if min(vals) < min_midi:
                shift += 12
                vals = [v + 12 for v in vals]
            elif max(vals) > max_midi:
                shift -= 12
                vals = [v - 12 for v in vals]
    if min(vals) < min_midi or max(vals) > max_midi:
        raise HelperError(
            f'لا يمكن ضبط الطبقة داخل {min_midi}–{max_midi} بإزاحة أوكتاف صحيحة '
            f'(المدى {min(vals)}–{max(vals)}).')
    if target_mean is not None:
        t = float(target_mean)
        best = None
        for k in (-2, -1, 0, 1, 2):
            cand_shift = shift + 12 * k
            cand_vals = [n + cand_shift for n in notes]
            if min(cand_vals) < min_midi or max(cand_vals) > max_midi:
                continue
            mean = sum(cand_vals) / len(cand_vals)
            key = (abs(mean - t), k)
            if best is None or key < best[0]:
                best = (key, cand_shift, cand_vals)
        if best is not None:
            shift, vals = best[1], best[2]
    return shift, vals


def cmd_adapt_phrase(args) -> int:
    doc = _read_spec(args.spec)
    bank_dir = Path(args.bank)
    card = _load_card(args.card_id, bank_dir)
    excerpt = card.get('excerpt') or ''
    if not excerpt:
        raise HelperError('البطاقة لا تحوي excerpt.')
    parsed = abclib.read_abc(excerpt, strict=True, require_lyrics=True)
    if not parsed.get('ok'):
        raise HelperError('تعذّر قراءة مقتطف البطاقة: ' + '; '.join(parsed.get('errors') or []))
    bars = parsed.get('bars') or []
    events = parsed.get('events') or []
    groups = parsed.get('lyric_groups') or []
    if not bars or not events:
        raise HelperError('المقتطف لا يحوي مازورات/نغمات.')

    meters = {str(b.get('meter') or parsed.get('initial_meter') or '4/4') for b in bars}
    if len(meters) > 1:
        raise HelperError('المقتطف متعدد الأوزان؛ كيّفه يدويًا أو قسّمه أولًا.')
    meter = next(iter(meters))
    key = str(doc.get('key') or parsed.get('initial_key') or 'C')
    section = str(doc.get('section') or 'verse')
    provenance = _clean_comment(doc.get('provenance'))
    bpm = doc.get('bpm', parsed.get('bpm'))
    min_midi = _int_field(doc, 'min_midi', VOCAL_MIN)
    max_midi = _int_field(doc, 'max_midi', VOCAL_MAX)
    if min_midi > max_midi:
        raise HelperError('min_midi يجب أن يكون <= max_midi.')
    semitones = _int_field(doc, 'semitones', 0)
    target_mean = doc.get('target_mean')
    if target_mean is not None:
        try:
            target_mean = float(target_mean)
        except (TypeError, ValueError) as exc:
            raise HelperError('target_mean يجب أن يكون رقمًا.') from exc

    all_notes = [int(tok['midi']) for bar in bars for tok in (bar.get('tokens') or [])
                 if tok.get('kind') == 'note']
    shift, _ = _shift_to_range(all_notes, semitones, min_midi, max_midi, target_mean)

    # Copy bar tokens so we can transpose / change first and last note.
    model = []
    for b in bars:
        toks = []
        for tok in (b.get('tokens') or []):
            t = dict(tok)
            if t.get('kind') == 'note':
                t['midi'] = int(t['midi']) + shift
            toks.append(t)
        model.append({'start': int(b['start']), 'len': int(b['len']),
                      'meter': str(b.get('meter') or meter), 'tokens': toks})
    if 'first_midi' in doc and doc['first_midi'] is not None:
        fm = _int_field(doc, 'first_midi')
        if not (VOCAL_MIN <= fm <= VOCAL_MAX):
            raise HelperError(f'first_midi خارج المدى {VOCAL_MIN}–{VOCAL_MAX}.')
        ev = events[0]
        for b in model:
            for t in b['tokens']:
                if t.get('kind') == 'note' and ev['start'] <= int(t.get('tick', -1)) < ev['end']:
                    t['midi'] = fm
    if 'last_midi' in doc and doc['last_midi'] is not None:
        lm = _int_field(doc, 'last_midi')
        if not (VOCAL_MIN <= lm <= VOCAL_MAX):
            raise HelperError(f'last_midi خارج المدى {VOCAL_MIN}–{VOCAL_MAX}.')
        ev = events[-1]
        for b in model:
            for t in b['tokens']:
                if t.get('kind') == 'note' and ev['start'] <= int(t.get('tick', -1)) < ev['end']:
                    t['midi'] = lm
    edits = doc.get('note_edits')
    if edits is not None:
        if not isinstance(edits, (list, dict)):
            raise HelperError('note_edits يجب أن تكون قائمة {event, midi} أو كائنًا {event_index: midi}.')
        items_e = edits.items() if isinstance(edits, dict) else [
            (e.get('event', e.get('index')), e.get('midi')) if isinstance(e, dict) else (None, None)
            for e in edits]
        for raw_i, raw_m in items_e:
            try:
                ei, m = int(raw_i), int(raw_m)
            except (TypeError, ValueError) as exc:
                raise HelperError('note_edits تحتاج event/index وmidi صحيحين.') from exc
            if not (0 <= ei < len(events)):
                raise HelperError(f'note_edits: فهرس الحدث {ei} خارج 0..{len(events) - 1}.')
            if not (VOCAL_MIN <= m <= VOCAL_MAX):
                raise HelperError(f'note_edits: midi {m} خارج {VOCAL_MIN}–{VOCAL_MAX}.')
            ev = events[ei]
            for b in model:
                for t in b['tokens']:
                    if t.get('kind') == 'note' and ev['start'] <= int(t.get('tick', -1)) < ev['end']:
                        t['midi'] = m

    # Tokens: replace if given, else keep the card's tokens.
    orig_tokens = [str(e.get('lyric') if e.get('lyric') is not None else '_') for e in events]
    if 'tokens' in doc and doc['tokens'] is not None:
        new_tokens = doc['tokens']
        if not isinstance(new_tokens, list) or len(new_tokens) != len(events):
            raise HelperError(
                f'عدد tokens ({len(new_tokens) if isinstance(new_tokens, list) else "?"}) '
                f'لا يساوي عدد نغمات المقتطف ({len(events)}). ضع _ لمواضع المليسما صراحةً.')
        tokens = [str(t) for t in new_tokens]
    else:
        tokens = orig_tokens
    if any(not t or any(ch.isspace() for ch in t) for t in tokens):
        raise HelperError('كل token يجب أن يكون كلمة/مقطعًا واحدًا بلا فراغات.')

    # Split bars into segments: each lyric group owns its bar range; gaps are rests/notes only.
    segments = []  # (start_bar, end_bar_excl, group_idx or None)
    cursor = 0
    for gi, g in enumerate(groups):
        a, b = int(g.get('event_start', 0)), int(g.get('event_end', 0))
        if b <= a:
            continue
        es = events[a:b]
        gs = _bar_index_for_tick(bars, int(es[0]['start']))
        gl = _bar_index_for_tick(bars, int(es[-1]['start']) + int(es[-1]['dur']) - 1)
        if gs < cursor:
            raise HelperError('أسطر المقتطف تتشارك مازورة؛ كيّف المقتطف يدويًا بعد نقل الأسطر.')
        if gs > cursor:
            segments.append((cursor, gs, None))
        segments.append((gs, gl + 1, gi))
        cursor = gl + 1
    if cursor < len(bars):
        segments.append((cursor, len(bars), None))

    out_lines = _header(meter, key, bpm, section, provenance)
    for bs, be, gi in segments:
        if gi is not None:
            a, b = int(groups[gi].get('event_start', 0)), int(groups[gi].get('event_end', 0))
            group_tokens = tokens[a:b]
        else:
            group_tokens = None
        bar_texts = []
        for bar in model[bs:be]:
            acc: dict = {}
            parts = []
            toks = bar['tokens']
            if not toks:
                parts.append('z' + (str(bar['len']) if bar['len'] != 1 else ''))
            for tok in toks:
                dur = int(tok.get('dur') or 0)
                if dur <= 0:
                    continue
                if tok.get('kind') == 'rest':
                    parts.append('z' + (str(dur) if dur != 1 else ''))
                else:
                    parts.append(abclib.format_abc_note(
                        int(tok['midi']), key, acc_state=acc, unit_ticks=1,
                        dur_ticks=dur, tie=bool(tok.get('tie'))))
            bar_texts.append(''.join(parts))
        out_lines.append('|'.join(bar_texts) + '|')
        if group_tokens is not None:
            out_lines.append('w: ' + ' '.join(group_tokens))
    text = '\n'.join(out_lines) + '\n'
    _validate_abc(text)
    _write_out(text, args.out)
    return 0


def _write_out(text: str, out: str | None) -> None:
    if out:
        Path(out).write_text(text, encoding='utf-8')
    else:
        sys.stdout.write(text)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='مساعد كتابة السطر الميكانيكي (تقطيع/تنسيق/تكييف مقتطف)')
    sub = ap.add_subparsers(dest='cmd', required=True)

    sp = sub.add_parser('syllabify', help='تقطيع النص إلى مقاطع عبر abclib.syllabify')
    sp.add_argument('--text', default=None, help='النص؛ إن غاب يقرأ من stdin')
    sp.add_argument('--json', action='store_true', help='اطبع JSON بدل الأسطر النصية')
    sp.set_defaults(func=cmd_syllabify)

    fp = sub.add_parser('format-line', help='ابنِ سطر عمل من نغمات ومدد ورموز w: محددة')
    fp.add_argument('--spec', required=True, help='JSON مباشر أو ملف أو - لـstdin')
    fp.add_argument('--out', default=None, help='اكتب الناتج في ملف بدل stdout')
    fp.set_defaults(func=cmd_format_line)

    pp = sub.add_parser('adapt-phrase', help='كيّف بطاقة phrase ميكانيكيًا (نقل/طبقة/رموز/أول وآخر نغمة)')
    pp.add_argument('--card-id', required=True, help='معرّف بطاقة phrase مثل ref_001:e01')
    pp.add_argument('--spec', required=True, help='JSON مباشر أو ملف أو - لـstdin')
    pp.add_argument('--bank', default=str(ROOT / 'bank'), help='مجلد البنك (cards.jsonl)')
    pp.add_argument('--out', default=None, help='اكتب الناتج في ملف بدل stdout')
    pp.set_defaults(func=cmd_adapt_phrase)

    args = ap.parse_args(argv)
    try:
        return int(args.func(args))
    except HelperError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    except OSError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
