#!/usr/bin/env python3
"""Render an anonymized A/B audio pair for the owner's blind listening.

Reads two two-voice score.abc files (baseline and branch), renders both the
Vocal and Ins voices in parallel with the simple synth from
scripts/phase4b_audio.py, writes A.mp3 and B.mp3 plus blind_map.json, and
never prints the mapping to stdout.

Usage:
  python3 render_blind_pair.py \
    --baseline ../../v0170_sessions/im_qais_kurd_01/score.abc \
    --branch ../experiments/w7_run2/score.abc \
    --out-dir .
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import phase4b_audio as audio  # noqa: E402
import yue2_abc  # noqa: E402

SR = 44100
SEED = "lahn-w9-im-qais-2026-12-31"


def render_two_voice(abc_text: str) -> tuple[np.ndarray, dict]:
    """Mix Vocal and Ins from a native score.abc in parallel."""
    score = yue2_abc.parse(abc_text)
    bpm = float(score.bpm)
    events = []
    for voice_name, gain in (("Vocal", 0.95), ("Ins", 0.80)):
        voice = score.voices[voice_name]
        for start, midi, dur in voice.notes:
            st_s = float(start) * 60.0 / bpm
            du_s = float(dur) * 60.0 / bpm
            events.append((st_s, du_s, int(midi), gain, voice_name))
    if not events:
        raise ValueError("no notes to render")
    last_end = max(st + du for st, du, _p, _g, _v in events)
    total = last_end + 0.9
    buf = np.zeros(int(math.ceil(total * SR)) + SR // 10, dtype=np.float64)
    for st_s, du_s, midi, gain, _voice in events:
        sig = audio._synth_note(midi, du_s + 0.05, vel=gain)
        i0 = int(round(max(0.0, st_s) * SR))
        i1 = min(len(buf), i0 + len(sig))
        if i1 > i0:
            buf[i0:i1] += sig[: i1 - i0]
    buf = buf[: int(round(total * SR))]
    # Gentle room reflections, kept short so rests/gaps stay audible.
    dry = buf.copy()
    for delay_s, gain in ((0.115, 0.10), (0.237, 0.05)):
        d = int(delay_s * SR)
        buf[d:] += gain * dry[:-d]
    fn = int(0.04 * SR)
    if len(buf) > 2 * fn:
        buf[:fn] *= np.linspace(0, 1, fn)
        buf[-fn:] *= np.linspace(1, 0, fn)
    peak = float(np.max(np.abs(buf))) or 1.0
    buf = buf / peak * 0.88
    return buf, {
        "bpm": bpm,
        "duration_s": round(len(buf) / SR, 2),
        "n_notes": len(events),
        "voices": {name: len(score.voices[name].notes) for name in ("Vocal", "Ins")},
    }


def to_mp3(wav_path: Path, mp3_path: Path) -> None:
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    cp = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-i", str(wav_path), "-codec:a", "libmp3lame", "-q:a", "4",
         str(mp3_path)],
        capture_output=True, text=True,
    )
    if cp.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {cp.stderr[-300:]}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--out-dir", default=str(HERE))
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    texts = {
        "baseline": Path(args.baseline).read_text(encoding="utf-8"),
        "branch": Path(args.branch).read_text(encoding="utf-8"),
    }
    # Deterministic blind assignment, not printed.
    digest = hashlib.sha256(SEED.encode()).hexdigest()
    branch_is_a = (int(digest[:8], 16) % 2) == 0
    version_for = {"A": "branch" if branch_is_a else "baseline",
                   "B": "baseline" if branch_is_a else "branch"}

    info = {}
    with tempfile.TemporaryDirectory(prefix="lahn_blind_", dir="/tmp/opencode") as td:
        td_path = Path(td)
        for slot in ("A", "B"):
            version = version_for[slot]
            sig, meta = render_two_voice(texts[version])
            wav = td_path / f"{slot}.wav"
            mp3 = td_path / f"{slot}.mp3"
            sf.write(wav, sig, SR, subtype="PCM_16")
            to_mp3(wav, mp3)
            (out_dir / f"{slot}.mp3").write_bytes(mp3.read_bytes())
            info[slot] = {"version": version, **meta}

    blind_map = {
        "seed": SEED,
        "note": "لا تفتح هذا الملف قبل إرسال إجاباتك؛ A/B عمياء.",
        "poem": "وليل كموج البحر",
        "A": version_for["A"],
        "B": version_for["B"],
        "A_file": "A.mp3",
        "B_file": "B.mp3",
        "A_source": str(Path(args.branch if version_for["A"] == "branch" else args.baseline)),
        "B_source": str(Path(args.branch if version_for["B"] == "branch" else args.baseline)),
        "duration_A_s": info["A"]["duration_s"],
        "duration_B_s": info["B"]["duration_s"],
    }
    (out_dir / "blind_map.json").write_text(
        json.dumps(blind_map, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({
        "wrote": [str(out_dir / "A.mp3"), str(out_dir / "B.mp3"),
                  str(out_dir / "blind_map.json")],
        "duration_s": {"A": info["A"]["duration_s"], "B": info["B"]["duration_s"]},
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
