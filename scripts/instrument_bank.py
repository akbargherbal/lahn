#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""instrument_bank.py — بناء بطاقات الجمل الآلية (طبقة A وC) للمستودع فقط.

المدخل:
  - طبقة A: data/177_abc_lyrics_dataset_enriched.pkl (عمود ABC_SCORE)
  - طبقة C: data/yt_abc/shard-*.json (مفتاح abc)
المخرج:
  - bank/instrument_cards.jsonl (ملف تشغيل مثبت: بطاقات مختصرة)
  - bank/instrument_phrases.jsonl (مستودع فقط: نفس الحمولة + مواضع المازورات والتحقق)
  - bank/instrument_bank_report.json (مستودع فقط)
  - reports/v011_instrument_sample.md (عينة سماع للمالك)

الوحدة: جملة آلية كاملة من صوت Ins، 1–4 مازورات متصلة في مازوراتها الفعّالة،
بحدود مازورة كاملة، من مفتاح/وزن/سرعة المصدر، بلا كلمات ولا كوردات.
لا يُعدّل أي ملف في refs/ أو بنك الغناء أو thresholds.json.

الاستعمال:
  python3 scripts/instrument_bank.py
"""
from __future__ import annotations

import argparse
import glob
import json
import pickle
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import yue2_abc  # noqa: E402

BANK_VERSION = 1
UNIT_TICKS_PER_QUARTER = 8  # L:1/32 = 1 tick, and 1/4 note = 8 ticks
ALLOWED_DURS = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48)
MAX_BARS = 4
ROLES = ("intro", "interlude", "outro", "answer")

CHORD_SYMBOL_RE = re.compile(r'"[^"\n]*"')

ADAPTATION_HANDLES = [
    "انقل الطبقة/الأوكتاف لتناسب مدى القصيدة ومدى الصوت",
    "بدّل المفتاح/السلّم مع حفظ المازورات والإيقاع",
    "عدّل أول أو آخر نوتة، أو أضف/أزل ربطًا وسكتة",
    "أدخل/أخرج سكتة من بداية المقتطف أو نهايته ضمن مازورات كاملة",
    "استعمل الجملة وحدةً كاملة في مقدمة أو فاصل أو خاتمة أو ردّ بين الأسطر",
]


class BankError(RuntimeError):
    pass


def _clean_c_abc(text: str) -> str:
    """إزالة رموز الكوردات من سطور الموسيقى فقط (لا من ترويسات V:)."""
    out = []
    for line in text.splitlines():
        if line.startswith("V:"):
            out.append(line)
        else:
            out.append(CHORD_SYMBOL_RE.sub("", line))
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def _tick(value) -> int:
    x = Fraction(value) * UNIT_TICKS_PER_QUARTER
    if x.denominator != 1:
        raise BankError(f"duration/time {value!r} is not on the 1/32 grid")
    return int(x)


def section_labels(abc_text: str, n_bars: int) -> list[str]:
    """يرجع اسم القسم لكل مازورة من تعليقات % في ABC (أو unknown عند التعذر)."""
    labels: list[str] = []
    current = "unknown"
    voice = None
    for raw in abc_text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("%"):
            name = s[1:].strip()
            if name:
                current = name
            continue
        if s.startswith("V:"):
            parts = s[2:].split()
            voice = parts[0] if parts else None
            continue
        if voice != "Vocal":
            continue
        if "|" not in s or s.startswith(("M:", "K:", "L:", "Q:")):
            continue
        segs = [seg.strip() for seg in s.split("|") if seg.strip()]
        if not segs:
            continue
        for seg in segs:
            m = re.fullmatch(r"Z([2-4])?", seg)
            n = int(m.group(1) or "1") if m else 1
            labels.extend([current] * n)
    if len(labels) != n_bars or not labels:
        return ["unknown"] * n_bars
    return labels


def _bar_grid(score: yue2_abc.Score) -> tuple[list[dict], list[dict]]:
    """يرجع (مازورات Ins، نوتات Ins) بتكات 1/32 مع مفتاح كل مازورة."""
    voice = score.voices["Ins"]
    keys = [(Fraction(t), k) for t, k in voice.keys]
    bars = []
    for start, length, meter in voice.bars:
        start_t = _tick(start)
        len_t = _tick(length)
        key = keys[0][1] if keys else voice.key
        for kt, kv in keys:
            if Fraction(kt) <= Fraction(start):
                key = kv
        bars.append({
            "index": len(bars),
            "start": start_t,
            "end": start_t + len_t,
            "len": len_t,
            "meter": f"{meter[0]}/{meter[1]}",
            "key": key,
        })
    notes = []
    for onset, pitch, dur in voice.notes:
        o = _tick(onset)
        d = _tick(dur)
        notes.append({"start": o, "end": o + d, "dur": d, "midi": int(pitch)})
    return bars, notes


def _vocal_span(score: yue2_abc.Score) -> tuple[int | None, int | None, list[tuple[int, int]]]:
    notes = []
    for onset, pitch, dur in score.voices["Vocal"].notes:
        o = _tick(onset)
        d = _tick(dur)
        notes.append((o, o + d))
    if not notes:
        return None, None, []
    return min(a for a, _ in notes), max(b for _, b in notes), notes


def _active_flags(bars: list[dict], notes: list[dict]) -> list[bool]:
    flags = []
    for bar in bars:
        flags.append(any(n["start"] < bar["end"] and n["end"] > bar["start"] for n in notes))
    return flags


def _split_run(length: int) -> list[int]:
    """يقسم تشغيلة طويلة إلى قطع متوازنة 1–4، ويفضّل 2–4 إن أمكن."""
    if length <= MAX_BARS:
        return [length]
    k = (length + MAX_BARS - 1) // MAX_BARS
    base, extra = divmod(length, k)
    sizes = [base + (1 if i < extra else 0) for i in range(k)]
    assert all(1 <= s <= MAX_BARS for s in sizes)
    return sizes


def _chunk_bounds(flags: list[bool], bars: list[dict]) -> list[tuple[int, int]]:
    """مازورات فعّالة متصلة؛ تُقطع عند تغيّر الوزن أو المفتاح."""
    runs: list[tuple[int, int]] = []
    i = 0
    n = len(flags)
    while i < n:
        if not flags[i]:
            i += 1
            continue
        j = i
        while j < n and flags[j]:
            if j > i and (bars[j]["meter"] != bars[j - 1]["meter"]
                          or bars[j]["key"] != bars[j - 1]["key"]):
                break
            j += 1
        # قسّم التشغيلة الطويلة إلى قطع متوازنة
        cur = i
        for size in _split_run(j - i):
            runs.append((cur, cur + size))
            cur += size
        i = j
    return runs


def _duration_tokens(dur: int) -> list[int]:
    if dur <= 0:
        return []
    out = []
    rem = dur
    while rem > 0:
        pick = next((x for x in reversed(ALLOWED_DURS) if x <= rem), None)
        if pick is None:
            raise BankError(f"cannot split duration {dur} into supported tokens")
        out.append(pick)
        rem -= pick
    return out


def _render_with_bpm(bars: list[dict], notes: list[dict], b0: int, b1: int,
                     bpm: int) -> tuple[str, dict, list[dict], list[dict]]:
    first = bars[b0]
    last = bars[b1 - 1]
    c_start = first["start"]
    c_end = last["end"]
    meter = first["meter"]
    key = first["key"]
    bar_segs: list[list[dict]] = [[] for _ in range(b1 - b0)]
    expected: list[dict] = []
    for n in notes:
        if n["start"] >= c_end or n["end"] <= c_start:
            continue
        s = max(n["start"], c_start)
        e = min(n["end"], c_end)
        if e <= s:
            continue
        expected.append({"start": s - c_start, "dur": e - s, "midi": n["midi"]})
        cur_s = s
        while cur_s < e:
            bi = None
            for k in range(b0, b1):
                if bars[k]["start"] <= cur_s < bars[k]["end"]:
                    bi = k
                    break
            if bi is None:
                raise BankError("note time is outside phrase bars")
            seg_end = min(e, bars[bi]["end"])
            bar_segs[bi - b0].append({
                "start": cur_s - bars[bi]["start"],
                "dur": seg_end - cur_s,
                "midi": n["midi"],
                "orig_start": s,
                "orig_end": e,
                "phrase_end": c_end,
            })
            cur_s = seg_end
    expected.sort(key=lambda x: (x["start"], x["midi"], x["dur"]))

    rendered_bars: list[str] = []
    for idx, segs in enumerate(bar_segs):
        bar = bars[b0 + idx]
        acc_state: dict = {}
        segs.sort(key=lambda x: (x["start"], x["midi"]))
        cursor = 0
        tokens: list[str] = []
        for seg in segs:
            if seg["start"] > cursor:
                for d in _duration_tokens(seg["start"] - cursor):
                    tokens.append("z" if d == 1 else f"z{d}")
                cursor = seg["start"]
            elif seg["start"] < cursor:
                raise BankError(f"overlapping Ins notes in bar {bar['index']}")
            pieces = _duration_tokens(seg["dur"])
            for pi, d in enumerate(pieces):
                token_end_abs = bar["start"] + seg["start"]
                # احسب نهاية هذه القطعة داخل المازورة
                consumed = sum(pieces[:pi + 1])
                token_end_abs = bar["start"] + seg["start"] + consumed
                tie = (pi < len(pieces) - 1) or (
                    token_end_abs < seg["orig_end"] and token_end_abs < seg["phrase_end"])
                tokens.append(abclib.format_abc_note(
                    seg["midi"], key, acc_state, unit_ticks=1, dur_ticks=d, tie=tie))
            cursor = seg["start"] + seg["dur"]
        if cursor < bar["len"]:
            for d in _duration_tokens(bar["len"] - cursor):
                tokens.append("z" if d == 1 else f"z{d}")
        if cursor > bar["len"]:
            raise BankError(f"bar {bar['index']} overflow")
        rendered_bars.append(" ".join(tokens))

    excerpt = (
        f"X:1\n"
        f"T:instrument phrase\n"
        f"M:{meter}\n"
        f"L:1/32\n"
        f"Q:1/4={bpm}\n"
        f"K:{key}\n"
        + " |\n".join(rendered_bars)
        + " |\n"
    )
    return excerpt, {"meter": meter, "key": key, "bpm": bpm,
                     "total_ticks": c_end - c_start, "n_bars": b1 - b0}, expected, bars[b0:b1]


def _features_from_parse(parsed: dict, meta: dict, role: str, tier: str) -> dict:
    events = parsed["events"]
    pitches = [int(e["midi"]) for e in events]
    total_ticks = meta["total_ticks"] or 1
    note_ticks = sum(int(e["dur"]) for e in events)
    first = events[0] if events else None
    rng = max(pitches) - min(pitches) if pitches else 0
    mean_midi = round(sum(pitches) / len(pitches), 2) if pitches else None
    shape = "flat"
    if len(pitches) >= 2:
        # استخدام تصنيف bank.classify_shape نفسه للحفاظ على معاني موحّدة
        try:
            import bank as bank_a
            shape = bank_a.classify_shape(pitches)
        except Exception:  # noqa: BLE001
            shape = "flat"
    energy = None
    if mean_midi is not None:
        energy = round(max(0.0, min(1.0, (mean_midi - 48.0) / 36.0)), 3)
    return {
        "role": role,
        "n_bars": meta["n_bars"],
        "meter": meta["meter"],
        "key": meta["key"],
        "bpm": meta["bpm"],
        "n_notes": len(events),
        "start_midi": pitches[0] if pitches else None,
        "end_midi": pitches[-1] if pitches else None,
        "min_midi": min(pitches) if pitches else None,
        "max_midi": max(pitches) if pitches else None,
        "mean_midi": mean_midi,
        "range_semitones": rng,
        "net_contour": (pitches[-1] - pitches[0]) if len(pitches) >= 2 else 0,
        "shape": shape,
        "rest_share": round(1.0 - (note_ticks / total_ticks), 4),
        "entry": "downbeat" if first is not None and int(first["start"]) == 0 else "offbeat",
        "entry_offset_ticks": int(first["start"]) if first is not None else None,
        "energy": energy,
        "tier": tier,
    }


def _validate_excerpt(excerpt: str, expected: list[dict], meta: dict):
    """يرجع (parsed, validation, reason)؛ reason=None عند النجاح."""
    if '"' in excerpt:
        return None, None, "chord_in_excerpt"
    if "\nw:" in excerpt:
        return None, None, "lyrics_in_excerpt"
    p = abclib.read_abc(excerpt, strict=True, require_lyrics=False)
    if not p["ok"]:
        return None, None, "excerpt_invalid: " + "; ".join(p["errors"][:2])
    if p["warnings"]:
        return None, None, "excerpt_warning: " + "; ".join(p["warnings"][:2])
    bars = p["bars"]
    if len(bars) != meta["n_bars"]:
        return None, None, f"bars_mismatch {len(bars)} != {meta['n_bars']}"
    for b in bars:
        if b["meter"] != meta["meter"]:
            return None, None, f"meter_mismatch {b['meter']} != {meta['meter']}"
        if b["len"] != meta["total_ticks"] // meta["n_bars"]:
            return None, None, f"bar_len_mismatch {b['len']}"
    evs = sorted(
        ({"start": int(e["start"]), "dur": int(e["dur"]), "midi": int(e["midi"])}
         for e in p["events"]),
        key=lambda x: (x["start"], x["midi"], x["dur"]))
    exp = sorted(expected, key=lambda x: (x["start"], x["midi"], x["dur"]))
    if evs != exp:
        return None, None, f"events_mismatch {len(evs)} != {len(exp)}"
    if not evs:
        return None, None, "empty_excerpt"
    val = {
        "reader": "abclib.read_abc(strict=True, require_lyrics=False)",
        "ok": True,
        "bars": len(bars),
        "events": len(evs),
        "chords": 0,
        "w_lines": 0,
        "errors": [],
    }
    return p, val, None


def extract_candidates(tracks: list[dict]) -> tuple[list[dict], dict]:
    """يستخرج كل الجمل المرشحة من قائمة تراك موحّدة (tier/ref/abc/...)."""
    candidates: list[dict] = []
    rejections: Counter = Counter()
    tracks_ok = 0
    tracks_bad: list[dict] = []
    source_notes = 0
    source_bars = 0
    for tr in tracks:
        tier = tr["tier"]
        try:
            abc = tr["abc"]
            parse_text = _clean_c_abc(abc) if tier == "C" else abc
            score = yue2_abc.parse(parse_text)
        except Exception as exc:  # noqa: BLE001
            rejections["parse_error"] += 1
            tracks_bad.append({"tier": tier, "ref": tr.get("ref"),
                               "track_id": tr.get("source_track_id"),
                               "reason": f"{type(exc).__name__}: {exc}"})
            continue
        try:
            bars, ins_notes = _bar_grid(score)
        except Exception as exc:  # noqa: BLE001
            rejections["grid_error"] += 1
            tracks_bad.append({"tier": tier, "ref": tr.get("ref"),
                               "track_id": tr.get("source_track_id"),
                               "reason": str(exc)})
            continue
        if not ins_notes:
            rejections["no_ins_notes"] += 1
            continue
        tracks_ok += 1
        source_notes += len(ins_notes)
        source_bars += len(bars)
        labels = section_labels(parse_text, len(bars))
        flags = _active_flags(bars, ins_notes)
        v_first, v_last, v_notes = _vocal_span(score)
        chunks = _chunk_bounds(flags, bars)
        for b0, b1 in chunks:
            first = bars[b0]
            last = bars[b1 - 1]
            if first["meter"] != last["meter"] or first["key"] != last["key"]:
                rejections["mixed_bar_context"] += 1
                continue
            try:
                excerpt, meta, expected, chunk_bars = _render_with_bpm(
                    bars, ins_notes, b0, b1, int(score.bpm))
            except BankError as exc:
                rejections["render_error"] += 1
                tracks_bad.append({"tier": tier, "ref": tr.get("ref"),
                                   "track_id": tr.get("source_track_id"),
                                   "reason": str(exc)})
                continue
            parsed, validation, why = _validate_excerpt(excerpt, expected, meta)
            if validation is None:
                rejections[why.split(":")[0]] += 1
                continue
            # الدور إرشادي من الموضع ونشاط الغناء ونوع القسم
            c_start, c_end = first["start"], last["end"]
            vocal_overlap = any(s < c_end and e > c_start for s, e in v_notes)
            if v_first is None:
                role = "interlude"
            elif c_end <= v_first:
                role = "intro"
            elif c_start >= v_last:
                role = "outro"
            elif not vocal_overlap:
                role = "interlude"
            else:
                role = "answer"
            source_section = labels[b0] if b0 < len(labels) else "unknown"
            features = _features_from_parse(parsed, meta, role, tier)
            # أضف معلومات التقطيع للفهرس فقط
            role_from_section = source_section.lower() if source_section else "unknown"
            rec = {
                "tier": tier,
                "ref": tr["ref"],
                "source_track_id": tr.get("source_track_id"),
                "pkl_row": tr.get("pkl_row"),
                "video_id": tr.get("video_id"),
                "title": tr.get("title"),
                "artist": tr.get("artist"),
                "bar_start": b0,
                "bar_end": b1,
                "n_bars": b1 - b0,
                "source_section": source_section,
                "role_hint": role_from_section,
                "features": features,
                "excerpt": excerpt,
                "expected_events": expected,
                "validation": validation,
            }
            candidates.append(rec)
    stats = {
        "tracks_seen": len(tracks),
        "tracks_ok": tracks_ok,
        "tracks_bad": tracks_bad,
        "source_notes": source_notes,
        "source_bars": source_bars,
        "candidates": len(candidates),
        "rejections": dict(rejections),
    }
    return candidates, stats


def dedupe_candidates(candidates: list[dict]) -> tuple[list[dict], dict]:
    """يجمع الجمل المتطابقة تمامًا (نفس الوزن/المفتاح/القياسات والمدد) في البطاقة."""
    groups: dict[tuple, list[dict]] = {}
    order: list[tuple] = []
    for c in candidates:
        evs = tuple((int(e["start"]), int(e["dur"]), int(e["midi"]))
                    for e in c["expected_events"])
        key = (c["tier"], c["features"]["meter"], c["features"]["key"],
               c["features"]["n_bars"], c["features"]["role"], evs)
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(c)
    cards = []
    examples_total = 0
    n_dup_groups = 0
    for key in order:
        group = groups[key]
        primary = group[0]
        if len(group) > 1:
            n_dup_groups += 1
            examples_total += len(group)
        # ترتيب المصادر: المفتاح الأساسي أولًا ثم بقية المصادر بترتيب ثابت
        examples = []
        seen_src = set()
        for c in group:
            src_key = (c["tier"], c["ref"], c["source_track_id"],
                       c["pkl_row"], c["video_id"], c["bar_start"], c["bar_end"])
            if src_key in seen_src:
                continue
            seen_src.add(src_key)
            examples.append({
                "tier": c["tier"],
                "ref": c["ref"],
                "source_track_id": c["source_track_id"],
                "pkl_row": c["pkl_row"],
                "video_id": c["video_id"],
                "bar_start": c["bar_start"],
                "bar_end": c["bar_end"],
                "source_section": c["source_section"],
                "role": c["features"]["role"],
            })
        refs = {c["ref"] for c in group}
        compact_sources = []
        seen_compact = set()
        for ex in examples:
            ck = (ex["tier"], ex["ref"], ex["source_track_id"], ex["pkl_row"], ex["video_id"])
            if ck in seen_compact:
                continue
            seen_compact.add(ck)
            compact_sources.append({
                "tier": ex["tier"],
                "ref": ex["ref"],
                "source_track_id": ex["source_track_id"],
                "pkl_row": ex["pkl_row"],
                "video_id": ex["video_id"],
            })
        card = {
            "id": None,
            "unit_type": "instrument_phrase",
            "tier": primary["tier"],
            "ref": primary["ref"],
            "source_track_id": primary["source_track_id"],
            "pkl_row": primary["pkl_row"],
            "video_id": primary["video_id"],
            "occurrences": len(group),
            "n_refs": len(refs),
            "sources": compact_sources,
            "features": primary["features"],
            "adaptation_handles": list(ADAPTATION_HANDLES),
            "excerpt": primary["excerpt"],
        }
        detailed = dict(card)
        detailed["bar_start"] = primary["bar_start"]
        detailed["bar_end"] = primary["bar_end"]
        detailed["source_section"] = primary["source_section"]
        detailed["n_bars"] = primary["n_bars"]
        detailed["validation"] = primary["validation"]
        detailed["examples"] = examples
        cards.append({
            "card": card,
            "detailed": detailed,
            "primary": primary,
        })
    # ترتيب وتسمية المعرّفات: A بترتيب ref ثم bar_start، ثم C بترتيب ref ثم bar_start
    cards.sort(key=lambda x: (0 if x["primary"]["tier"] == "A" else 1,
                              x["primary"]["ref"], x["primary"]["bar_start"],
                              x["primary"]["bar_end"]))
    per_ref: Counter = Counter()
    for item in cards:
        p = item["primary"]
        per_ref[(p["tier"], p["ref"])] += 1
        if p["tier"] == "A":
            cid = f"ip:{p['ref']}:{per_ref[(p['tier'], p['ref'])]:03d}"
        else:
            cid = f"ip:{p['ref']}:{per_ref[(p['tier'], p['ref'])]:03d}"
        item["card"]["id"] = cid
        item["detailed"]["id"] = cid
    stats = {
        "unique_cards": len(cards),
        "duplicate_groups": n_dup_groups,
        "grouped_occurrences": examples_total,
        "deduped_away": len(candidates) - len(cards),
    }
    return cards, stats


def _load_a_tracks(pkl_path: Path) -> list[dict]:
    import pandas as pd  # noqa: F401  (pickle DataFrame needs pandas)
    with pkl_path.open("rb") as fh:
        df = pickle.load(fh)
    tracks = []
    for i, row in df.iterrows():
        tracks.append({
            "tier": "A",
            "ref": f"ref_{int(i) + 1:03d}",
            "source_track_id": row.get("track_id"),
            "pkl_row": int(i),
            "video_id": None,
            "title": "",
            "artist": "",
            "abc": row.get("ABC_SCORE"),
        })
    return tracks


def _load_c_tracks(shards_dir: Path, limit: int | None = None) -> tuple[list[dict], dict]:
    files = sorted(shards_dir.glob("shard-*.json"))
    tracks = []
    seen = set()
    n_seen = 0
    skipped_no_abc = 0
    meta_notes = 0
    for fp in files:
        data = json.loads(fp.read_text(encoding="utf-8"))
        for t in data.get("tracks", []):
            n_seen += 1
            tid = t.get("track_id")
            if tid in seen:
                continue
            seen.add(tid)
            meta_notes += int(t.get("notes_ins") or 0)
            if not t.get("abc"):
                skipped_no_abc += 1
                continue
            v = t.get("video_id") or (tid.split("/")[-1].split("_", 1)[-1] if tid else None)
            tracks.append({
                "tier": "C",
                "ref": f"yt_{v}",
                "source_track_id": tid,
                "pkl_row": None,
                "video_id": v,
                "title": t.get("title") or "",
                "artist": t.get("artist") or t.get("source_artist") or "",
                "abc": t.get("abc"),
            })
            if limit is not None and len(tracks) >= limit:
                break
        if limit is not None and len(tracks) >= limit:
            break
    meta = {"shard_files": len(files), "tracks_seen": n_seen,
            "tracks_with_abc": len(tracks), "skipped_no_abc": skipped_no_abc,
            "notes_ins_metadata_total": meta_notes,
            "notes_definition": ("source_notes counts sounding Ins notes after merging tied "
                                 "tokens; notes_ins_metadata_total is the shard metadata "
                                 "token count before tie merging")}
    return tracks, meta


def _pick_sample(cards: list[dict], per_tier: int = 6) -> list[dict]:
    """عيّنة حتمية متنوعة: أدوار/أطوال/طبقات، بلا اختيار جمالي."""
    out = []
    for tier in ("A", "C"):
        tier_cards = [it for it in cards if it["card"]["tier"] == tier]
        picked = []
        seen_ids = set()
        # 1) دور واحد من كل دور متاح
        for role in ROLES:
            cand = next((it for it in tier_cards
                         if it["card"]["features"]["role"] == role
                         and it["card"]["id"] not in seen_ids), None)
            if cand is not None:
                picked.append(cand)
                seen_ids.add(cand["card"]["id"])
        # 2) أكمل بعينات من أطوال/مفاتيح مختلفة
        for n_bars in (2, 3, 4, 1):
            if len(picked) >= per_tier:
                break
            cand = next((it for it in tier_cards
                         if it["card"]["features"]["n_bars"] == n_bars
                         and it["card"]["id"] not in seen_ids), None)
            if cand is not None:
                picked.append(cand)
                seen_ids.add(cand["card"]["id"])
        # 3) أكمل من أي بطاقة
        for it in tier_cards:
            if len(picked) >= per_tier:
                break
            if it["card"]["id"] not in seen_ids:
                picked.append(it)
                seen_ids.add(it["card"]["id"])
        out.extend(picked[:per_tier])
    return out


def _sample_markdown(sample: list[dict]) -> str:
    lines = [
        "# v0.11.0 — عينة سماع للجمل الآلية",
        "",
        "عينة حتمية صغيرة من بطاقات `instrument_phrase` (ليست اختيارًا جماليًا).",
        "كل واحدة جملة آلية كاملة من صوت `Ins` بمازورات كاملة، بلا كلمات ولا كوردات.",
        "تُقرأ/تُسمع للتحقق من أنها جمل حقيقية تصلح لمقدمة/فاصل/خاتمة/ردّ، قبل تثبيت البنك.",
        "",
        "| # | الطبقة | الدور | المازورات | المصدر | المفتاح/الوزن | النوتات |",
        "|---|---|---|---:|---|---|---:|",
    ]
    for i, it in enumerate(sample, 1):
        c = it["card"]
        f = c["features"]
        src = it["detailed"]
        lines.append(
            f"| {i} | {c['tier']} | {f['role']} | {f['n_bars']} | "
            f"`{c['ref']}` مازورات {src['bar_start'] + 1}–{src['bar_end']} | "
            f"{f['key']} / {f['meter']} | {f['n_notes']} |")
    lines.append("")
    for i, it in enumerate(sample, 1):
        c = it["card"]
        f = c["features"]
        src = it["detailed"]
        lines.extend([
            f"## {i}. {c['tier']} — {f['role']} — `{c['id']}`",
            "",
            f"- المصدر: `{c['ref']}` (مازورات {src['bar_start'] + 1}–{src['bar_end']})، "
            f"القسم: `{src['source_section']}`، وزن {f['meter']}، مفتاح {f['key']}، سرعة {f['bpm']}.",
            f"- المدى MIDI: {f['min_midi']}–{f['max_midi']}، الشكل: {f['shape']}، "
            f"حصة السكتات: {f['rest_share']}.",
            "",
            "```abc",
            c["excerpt"].rstrip("\n"),
            "```",
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def _write_jsonl(path: Path, records: list[dict]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for r in records:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(records)


def build(pkl_path: Path, shards_dir: Path | None, c_limit: int | None = None) -> dict:
    tracks_a = _load_a_tracks(pkl_path)
    cand_a, stats_a = extract_candidates(tracks_a)
    c_meta = None
    cand_c, stats_c = [], {"tracks_seen": 0, "tracks_ok": 0, "tracks_bad": [],
                           "source_notes": 0, "source_bars": 0,
                           "candidates": 0, "rejections": {}}
    if shards_dir is not None:
        tracks_c, c_meta = _load_c_tracks(shards_dir, limit=c_limit)
        cand_c, stats_c = extract_candidates(tracks_c)
    all_cands = cand_a + cand_c
    cards, dedupe_stats = dedupe_candidates(all_cands)
    sample = _pick_sample(cards, per_tier=6)
    report = {
        "version": BANK_VERSION,
        "generator": "scripts/instrument_bank.py",
        "source": {
            "pkl": str(pkl_path),
            "shards": str(shards_dir) if shards_dir is not None else None,
            "tier_c": c_meta,
        },
        "tier_a": stats_a,
        "tier_c": stats_c,
        "dedupe": dedupe_stats,
        "cards": len(cards),
        "by_tier": dict(Counter(c["card"]["tier"] for c in cards)),
        "by_role": dict(Counter(c["card"]["features"]["role"] for c in cards)),
        "by_tier_role": dict(Counter(
            f"{c['card']['tier']}:{c['card']['features']['role']}" for c in cards)),
        "by_bars": dict(Counter(str(c["card"]["features"]["n_bars"]) for c in cards)),
        "by_tier_bars": dict(Counter(
            f"{c['card']['tier']}:{c['card']['features']['n_bars']}" for c in cards)),
        "sample_ids": [it["card"]["id"] for it in sample],
        "validation": {
            "all_cards_validated": all(it["card"]["excerpt"] and it["detailed"]["validation"]["ok"]
                                       for it in cards),
            "rules": "abclib.read_abc(strict=True, require_lyrics=False); no chords; no w:; "
                     "full bars; exact event comparison",
        },
    }
    return {
        "cards": [it["card"] for it in cards],
        "detailed": [it["detailed"] for it in cards],
        "sample": sample,
        "report": report,
        "stats_a": stats_a,
        "stats_c": stats_c,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="بناء بطاقات الجمل الآلية من طبقتي A وC")
    ap.add_argument("--pkl", default=str(ROOT / "data" / "177_abc_lyrics_dataset_enriched.pkl"))
    ap.add_argument("--shards", default=str(ROOT / "data" / "yt_abc"))
    ap.add_argument("--bank-dir", default=str(ROOT / "bank"))
    ap.add_argument("--sample", default=str(ROOT / "reports" / "v011_instrument_sample.md"))
    ap.add_argument("--c-limit", type=int, default=None,
                    help="حدّ تراك C للاختبار السريع (العادي: كل التركات)")
    args = ap.parse_args(argv)
    pkl_path = Path(args.pkl)
    shards_dir = Path(args.shards)
    if not pkl_path.exists():
        print(f"[instrument_bank] missing tier A pkl: {pkl_path}", file=sys.stderr)
        return 2
    if not shards_dir.exists() or not list(shards_dir.glob("shard-*.json")):
        print(f"[instrument_bank] missing tier C shards: {shards_dir}", file=sys.stderr)
        return 2
    result = build(pkl_path, shards_dir, c_limit=args.c_limit)
    rep = result["report"]
    n_c = sum(1 for c in result["cards"] if c["tier"] == "C")
    n_a = sum(1 for c in result["cards"] if c["tier"] == "A")
    if n_c == 0:
        print("[instrument_bank] tier C produced no valid cards; refusing to write bank",
              file=sys.stderr)
        return 2
    if n_a == 0:
        print("[instrument_bank] tier A produced no valid cards", file=sys.stderr)
        return 2
    rep["by_tier"] = {"A": n_a, "C": n_c}
    bank_dir = Path(args.bank_dir)
    bank_dir.mkdir(parents=True, exist_ok=True)
    _write_jsonl(bank_dir / "instrument_cards.jsonl", result["cards"])
    _write_jsonl(bank_dir / "instrument_phrases.jsonl", result["detailed"])
    (bank_dir / "instrument_bank_report.json").write_text(
        json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sample_path = Path(args.sample)
    sample_path.parent.mkdir(parents=True, exist_ok=True)
    sample_path.write_text(_sample_markdown(result["sample"]), encoding="utf-8")
    print(f"[instrument_bank] A cards={n_a} C cards={n_c} total={len(result['cards'])} "
          f"(candidates {rep['tier_a']['candidates'] + rep['tier_c']['candidates']}, "
          f"deduped {rep['dedupe']['deduped_away']})")
    print(f"[instrument_bank] wrote {bank_dir / 'instrument_cards.jsonl'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
