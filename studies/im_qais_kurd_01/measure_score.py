#!/usr/bin/env python3
"""Read-only score measurements for the im_qais_kurd_01 study.

Usage:
  python3 measure_score.py DIR [--json]

DIR is a session directory containing work.abc (preferred) or score.abc,
plus optional manifest.json, plan_002.json, and .lahn/tool_trace.jsonl.
The script never edits the session.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def _parse_float(text: str) -> float:
    return float(text) if text else 1.0


def parse_abc(path: Path) -> dict:
    meter_num, meter_den = 4, 4
    unit_den = 32
    bpm = None
    voice = None
    tick = {"Vocal": 0.0, "Ins": 0.0}
    events = {"Vocal": [], "Ins": []}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("%"):
            continue
        if line.startswith("M:"):
            m = re.match(r"(\d+)\s*/\s*(\d+)", line[2:].strip())
            if m:
                meter_num, meter_den = int(m.group(1)), int(m.group(2))
            continue
        if line.startswith("L:"):
            m = re.match(r"1\s*/\s*(\d+)", line[2:].strip())
            if m:
                unit_den = int(m.group(1))
            continue
        if line.startswith("Q:"):
            m = re.search(r"(\d+(?:\.\d+)?)\s*$", line[2:].strip())
            if m:
                bpm = float(m.group(1))
            continue
        if line.startswith("V:"):
            name = line[2:].strip().split()[0]
            voice = name
            tick.setdefault(voice, 0.0)
            events.setdefault(voice, [])
            continue
        if re.match(r"^[A-Za-z]:", line) or line.startswith("w:"):
            continue
        if voice is None:
            continue
        bar_ticks = meter_num * unit_den / meter_den
        i = 0
        while i < len(line):
            ch = line[i]
            if ch in "| \t":
                i += 1
                continue
            if ch == "Z":
                tick[voice] += bar_ticks
                i += 1
                continue
            if ch == "z":
                i += 1
                m = re.match(r"[0-9/]*", line[i:])
                ds = m.group(0)
                i += len(ds)
                tick[voice] += _parse_float(ds)
                continue
            if ch == "x":
                i += 1
                m = re.match(r"[0-9/]*", line[i:])
                i += len(m.group(0))
                continue
            if ch in "^_=":
                i += 1
                continue
            if ch in "ABCDEFGabcdefg":
                i += 1
                while i < len(line) and line[i] in ",'":
                    i += 1
                m = re.match(r"[0-9/]*", line[i:])
                ds = m.group(0)
                i += len(ds)
                dur = _parse_float(ds)
                tied = False
                if i < len(line) and line[i] == "-":
                    tied = True
                    i += 1
                events[voice].append(
                    {"start": tick[voice], "dur": dur, "tied": tied}
                )
                tick[voice] += dur
                continue
            # Ignore unsupported decorations rather than hanging.
            i += 1
    bar_ticks = meter_num * unit_den / meter_den
    total_ticks = max(tick.values()) if tick else 0.0
    total_bars = int(round(total_ticks / bar_ticks)) if bar_ticks else 0
    return {
        "path": str(path),
        "meter": f"{meter_num}/{meter_den}",
        "meter_num": meter_num,
        "meter_den": meter_den,
        "unit_den": unit_den,
        "bar_ticks": bar_ticks,
        "bpm": bpm,
        "total_ticks": total_ticks,
        "total_bars": total_bars,
        "events": events,
    }


def active_bars(events: list[dict], bar_ticks: float) -> list[int]:
    bars = set()
    for ev in events:
        start = ev["start"]
        end = ev["start"] + ev["dur"]
        if ev["dur"] <= 0:
            continue
        first = int(start // bar_ticks)
        # Mark every bar the note touches; a note ending exactly on a bar line
        # does not enter the next bar.
        last = int((end - 1e-9) // bar_ticks)
        for b in range(first, last + 1):
            bars.add(b)
    return sorted(bars)


def runs(values: list[int]) -> list[list[int]]:
    if not values:
        return []
    out = [[values[0], values[0]]]
    for v in values[1:]:
        if v == out[-1][1] + 1:
            out[-1][1] = v
        else:
            out.append([v, v])
    return out


def load_json(path: Path):
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def measure(directory: Path) -> dict:
    work = directory / "work.abc"
    score = directory / "score.abc"
    path = work if work.exists() else score
    if not path.exists():
        raise SystemExit(f"missing work.abc/score.abc in {directory}")
    abc = parse_abc(path)
    bar_ticks = abc["bar_ticks"]
    bpm = abc["bpm"] or 0.0
    bar_seconds = (60.0 / bpm) * abc["meter_num"] if bpm else None
    total_bars = abc["total_bars"]
    vocal_events = abc["events"].get("Vocal", [])
    ins_events = abc["events"].get("Ins", [])
    ins_active = active_bars(ins_events, bar_ticks)
    ins_runs = runs(ins_active)

    manifest = load_json(directory / "manifest.json")
    plan = load_json(directory / "plan_002.json")
    plan_blocks = None
    if isinstance(plan, dict) and isinstance(plan.get("instrument"), list):
        plan_blocks = plan["instrument"]
    manifest_blocks = []
    if isinstance(manifest, dict) and isinstance(manifest.get("instrument"), dict):
        manifest_blocks = manifest["instrument"].get("blocks", [])
    manifest_lines = {}
    if isinstance(manifest, dict) and isinstance(manifest.get("lines"), list):
        for row in manifest["lines"]:
            if isinstance(row, dict) and isinstance(row.get("line"), int):
                manifest_lines[row["line"]] = row
    line_order = sorted(manifest_lines)

    blocks = []
    if manifest_blocks:
        for b in manifest_blocks:
            blocks.append(
                {
                    "role": b.get("role"),
                    "placement": b.get("placement"),
                    "slot": b.get("slot"),
                    "card": b.get("card"),
                    "n_bars": b.get("n_bars"),
                    "n_notes": b.get("n_notes"),
                    "rest_share": b.get("rest_share"),
                }
            )
    elif plan_blocks:
        for b in plan_blocks:
            blocks.append(
                {
                    "role": b.get("role"),
                    "placement": {
                        k: b[k]
                        for k in ("before_line", "after_line")
                        if k in b
                    },
                    "card": b.get("card"),
                }
            )
    else:
        for a, b in ins_runs:
            blocks.append({"role": "unknown", "placement": {}, "n_bars": b - a + 1})

    # Map each block to its active-bar run by order, and compute note-level end.
    for idx, blk in enumerate(blocks):
        if idx < len(ins_runs):
            a, b = ins_runs[idx]
            blk["bar_range"] = [a + 1, b + 1]
        else:
            blk["bar_range"] = None
        start_tick = None
        end_tick = None
        if blk["bar_range"]:
            first_bar, last_bar = blk["bar_range"]
            lo = (first_bar - 1) * bar_ticks
            hi = last_bar * bar_ticks
            notes = [
                e
                for e in ins_events
                if e["start"] < hi and e["start"] + e["dur"] > lo
            ]
            if notes:
                start_tick = min(e["start"] for e in notes)
                end_tick = max(e["start"] + e["dur"] for e in notes)
        blk["start_tick_32"] = start_tick
        blk["end_tick_32"] = end_tick
        if start_tick is not None:
            blk["start_bar"] = int(start_tick // bar_ticks) + 1
        if end_tick is not None:
            blk["end_bar"] = int((end_tick - 1e-9) // bar_ticks) + 1
        nb = blk.get("n_bars")
        if nb is None and blk["bar_range"]:
            nb = blk["bar_range"][1] - blk["bar_range"][0] + 1
            blk["n_bars"] = nb
        if nb is not None and bar_seconds is not None:
            blk["duration_s"] = round(nb * bar_seconds, 2)
        # First vocal note at or after this block's last instrument note.
        if end_tick is not None and vocal_events:
            after = [e["start"] for e in vocal_events if e["start"] >= end_tick - 1e-9]
            if after:
                next_vocal = min(after)
                gap_ticks = next_vocal - end_tick
                blk["next_vocal_start_tick_32"] = next_vocal
                blk["gap_ticks_32"] = gap_ticks
                blk["gap_16"] = gap_ticks / (bar_ticks / (abc["meter_num"] * 4))
            else:
                blk["next_vocal_start_tick_32"] = None
                blk["gap_ticks_32"] = None
                blk["gap_16"] = None
        else:
            blk["next_vocal_start_tick_32"] = None
            blk["gap_ticks_32"] = None
            blk["gap_16"] = None

    # Vocal line that follows each block, plus its planned entry rest.
    for blk in blocks:
        placement = blk.get("placement") or {}
        next_line = None
        if "before_line" in placement:
            next_line = placement["before_line"]
        elif "after_line" in placement:
            after = placement["after_line"]
            later = [n for n in line_order if n > after]
            next_line = later[0] if later else None
        blk["next_line"] = next_line
        entry_rest = None
        if next_line is not None and next_line in manifest_lines:
            transforms = manifest_lines[next_line].get("transforms") or {}
            er = transforms.get("entry_rest")
            if isinstance(er, dict):
                entry_rest = er.get("value")
            elif er is not None:
                entry_rest = er
        blk["next_line_entry_rest_16"] = entry_rest

    # Instrument-free runs across the whole score.
    all_bars = set(range(total_bars))
    inactive = sorted(all_bars - set(ins_active))
    inactive_runs = runs(inactive)
    inactive_runs_full = [
        {
            "start_bar": a + 1,
            "end_bar": b + 1,
            "bars": b - a + 1,
            "seconds": round((b - a + 1) * bar_seconds, 2) if bar_seconds else None,
        }
        for a, b in inactive_runs
    ]
    longest = max(inactive_runs_full, key=lambda r: r["bars"], default=None)

    transitions = [b for b in blocks if b.get("gap_16") is not None]
    zero_gap = [b for b in transitions if abs(b["gap_16"]) < 1e-9]

    result = {
        "directory": str(directory),
        "source_file": path.name,
        "meter": abc["meter"],
        "bpm": bpm,
        "bar_seconds": round(bar_seconds, 4) if bar_seconds else None,
        "total_bars": total_bars,
        "duration_s": round(total_bars * bar_seconds, 2) if bar_seconds else None,
        "n_vocal_lines": len(manifest.get("lines", [])) if isinstance(manifest, dict) else None,
        "n_vocal_notes": len(vocal_events),
        "instrument_blocks": len(blocks),
        "instrument_bars": len(ins_active),
        "instrument_bar_share": round(len(ins_active) / total_bars, 4) if total_bars else None,
        "instrument_share_percent": round(100 * len(ins_active) / total_bars, 2) if total_bars else None,
        "block_lengths_bars": [b.get("n_bars") for b in blocks],
        "block_durations_s": [b.get("duration_s") for b in blocks],
        "blocks": blocks,
        "transitions": len(transitions),
        "zero_gap_transitions": len(zero_gap),
        "transition_gaps_16": [b.get("gap_16") for b in transitions],
        "transition_next_lines": [b.get("next_line") for b in transitions],
        "transition_entry_rest_16": [
            b.get("next_line_entry_rest_16") for b in transitions
        ],
        "longest_vocal_only": longest,
        "vocal_only_runs": inactive_runs_full,
        "intro_blocks": [
            b for b in blocks if b.get("role") == "intro"
        ],
        "answer_blocks": [b for b in blocks if b.get("role") == "answer"],
        "manifest_summary": (
            {
                k: manifest["instrument"]["summary"].get(k)
                for k in ("n_blocks", "n_bars", "n_notes", "rest_share")
            }
            if isinstance(manifest, dict)
            and isinstance(manifest.get("instrument"), dict)
            and isinstance(manifest["instrument"].get("summary"), dict)
            else None
        ),
    }

    trace = directory / ".lahn" / "tool_trace.jsonl"
    if trace.exists():
        rows = [
            json.loads(line)
            for line in trace.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        by_script = {}
        for row in rows:
            name = row.get("script", "?")
            by_script[name] = by_script.get(name, 0) + 1
        result["tool_trace"] = {
            "calls": len(rows),
            "total_tool_duration_ms": sum(int(r.get("duration_ms", 0)) for r in rows),
            "failed_calls": sum(1 for r in rows if r.get("exit", 0) != 0),
            "probes": sum(1 for r in rows if r.get("probe")),
            "by_script": by_script,
        }
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("directory")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    result = measure(Path(args.directory))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        r = result
        print(f"source={r['source_file']} meter={r['meter']} bpm={r['bpm']} "
              f"bars={r['total_bars']} duration={r['duration_s']}s")
        print(f"lines={r['n_vocal_lines']} instrument_blocks={r['instrument_blocks']} "
              f"instrument_bars={r['instrument_bars']}/{r['total_bars']} "
              f"({r['instrument_share_percent']}%)")
        print(f"block_lengths_bars={r['block_lengths_bars']}")
        print(f"block_durations_s={r['block_durations_s']}")
        print(f"transitions={r['transitions']} zero_gap={r['zero_gap_transitions']} "
              f"gaps_16={r['transition_gaps_16']} "
              f"entry_rest_16={r['transition_entry_rest_16']}")
        for b in r["blocks"]:
            print(f"  block {b.get('role')} {b.get('placement')} "
                  f"bars={b.get('n_bars')} bars_pos={b.get('bar_range')} "
                  f"dur={b.get('duration_s')}s gap_16={b.get('gap_16')} "
                  f"next_line={b.get('next_line')} "
                  f"entry_rest_16={b.get('next_line_entry_rest_16')}")
        lo = r["longest_vocal_only"]
        if lo:
            print(f"longest_vocal_only={lo['bars']} bars "
                  f"({lo['seconds']}s) bars {lo['start_bar']}-{lo['end_bar']}")
        if "tool_trace" in r:
            t = r["tool_trace"]
            print(f"tool_calls={t['calls']} failed={t['failed_calls']} "
                  f"tool_time={t['total_tool_duration_ms']/1000:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
