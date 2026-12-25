#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""phase4b_audio.py — معاينات صوتية آلية (بلا غناء) لاختبار A/B البشري للقصائد الخمس.

يقرأ scores/phase4b/{new,old}/<slug>.abc، يركّب اللحن بآلة صلبة بسيطة (نغمة منفردة + طبقة خفيفة)،
ثم يبني أزواجًا عمياء A/B (نفس الكلمات/المقام/السرعة) ويكتب:
  scores/phase4b/ab/<slug>_A.mp3 · <slug>_B.mp3
  scores/phase4b/ab/manifest.json        (بلا كشف أي نسخة)
  scores/phase4b/ab/blind_map.json       (المفتاح — لا يُفتح قبل الإجابة)
  scores/phase4b/ab/answers_template.json
  scores/phase4b/ab/README.md            (تعليمات + كلمات القصائد + جدول الإجابة)

الاستعمال:
  python3 scripts/phase4b_audio.py
  python3 scripts/phase4b_audio.py --no-build   # يعيد توليد الصوت فقط
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import abclib  # noqa: E402

SR = 44100
SEED = 'lahn-phase4b-ab-2026-12-25'
SLUGS = ['nur_al_atma', 'layl_al_tufula', 'mawj_al_bahr', 'risala_lil_safar', 'suq_al_jumua']


def _synth_note(midi: int, dur_s: float, sr: int = SR, vel: float = 1.0) -> np.ndarray:
    n = max(1, int(dur_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    f0 = 440.0 * (2.0 ** ((int(midi) - 69) / 12.0))
    # gentle delayed vibrato
    vib = 0.0032 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.18) / 0.35, 0.0, 1.0)
    phase = 2 * np.pi * np.cumsum(f0 * (1.0 + vib)) / sr
    sig = np.zeros(n, dtype=np.float64)
    for h, a in enumerate([1.0, 0.40, 0.20, 0.10, 0.05, 0.025], start=1):
        decay = np.exp(-t * (0.42 + 0.52 * h) / max(0.45, dur_s + 0.30))
        sig += a * np.sin(h * phase + 0.17 * h) * decay
    # pluck attack
    att = 1.0 - np.exp(-t / 0.006)
    rel_n = min(n, max(1, int(0.055 * sr)))
    rel = np.ones(n, dtype=np.float64)
    rel[-rel_n:] = np.linspace(1.0, 0.0, rel_n)
    # tiny body resonance on attack
    sig += 0.10 * np.exp(-t / 0.020) * np.sin(2 * np.pi * 110.0 * t)
    return sig * att * rel * vel


def _tonic_midi(key: str) -> int:
    m = (key or 'C').strip()[0].upper()
    pc = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}.get(m, 0)
    # low-register drone between G2 and F3
    base = 43 + pc  # G2=43
    if base > 53:
        base -= 12
    return base


def render_abc(abc_text: str) -> tuple[np.ndarray, dict]:
    p = abclib.read_abc(abc_text, strict=True, require_lyrics=True)
    bpm = float(p.get('bpm') or 90.0)
    sp_tick = 60.0 / (bpm * 8.0)  # one quarter = 8 ticks (whole = 32 ticks)
    events = p['events']
    first = min(int(e['start']) for e in events) * sp_tick
    last = max(int(e['start']) + int(e['dur']) for e in events) * sp_tick
    lead_trim = max(0.0, first - 0.18)
    end = last + 1.15
    total = end - lead_trim
    buf = np.zeros(int(math.ceil(total * SR)) + SR // 10, dtype=np.float64)
    for e in events:
        st = int(e['start']) * sp_tick - lead_trim
        du = max(0.06, int(e['dur']) * sp_tick)
        # keep a little release tail after the nominal end
        sig = _synth_note(int(e['midi']), du + 0.05, vel=1.0)
        i0 = int(round(max(0.0, st) * SR))
        i1 = min(len(buf), i0 + len(sig))
        if i1 > i0:
            buf[i0:i1] += sig[:i1 - i0]
    # soft low tonic/fifth pad (very quiet) under the whole line
    tonic = _tonic_midi(p.get('initial_key') or 'C')
    tt = np.arange(len(buf)) / SR
    pad = (0.040 * np.sin(2 * np.pi * (440 * 2 ** ((tonic - 69) / 12)) * tt)
           + 0.028 * np.sin(2 * np.pi * (440 * 2 ** ((tonic + 7 - 69) / 12)) * tt))
    pad *= np.clip(tt / 0.8, 0, 1) * np.clip((total - tt) / 1.0, 0, 1)
    buf += pad
    # simple short room reflections
    dry = buf.copy()
    for delay_s, gain in ((0.115, 0.16), (0.237, 0.09), (0.381, 0.045)):
        d = int(delay_s * SR)
        buf[d:] += gain * dry[:-d]
    buf = buf[:int(round(total * SR))]
    # fades
    fn = int(0.03 * SR)
    if len(buf) > 2 * fn:
        buf[:fn] *= np.linspace(0, 1, fn)
        buf[-fn:] *= np.linspace(1, 0, fn)
    peak = float(np.max(np.abs(buf))) or 1.0
    buf = buf / peak * 0.88
    return buf, {'bpm': bpm, 'duration_s': round(len(buf) / SR, 2), 'n_notes': len(events)}


def to_mp3(wav_path: Path, mp3_path: Path):
    mp3_path.parent.mkdir(parents=True, exist_ok=True)
    cp = subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', str(wav_path),
                         '-codec:a', 'libmp3lame', '-q:a', '4', str(mp3_path)],
                        capture_output=True, text=True)
    if cp.returncode != 0:
        raise RuntimeError(f'ffmpeg failed: {cp.stderr[-300:]}')


def _blind_labels(slugs: list[str]) -> dict[str, bool]:
    """True = A هي النسخة الجديدة. متوازن (2 أو 3)."""
    bits = {}
    for slug in slugs:
        h = hashlib.sha256(f'{SEED}:{slug}'.encode()).hexdigest()
        bits[slug] = (int(h[:8], 16) % 2) == 0
    n_new_a = sum(bits.values())
    if n_new_a not in (2, 3):
        bits[slugs[-1]] = not bits[slugs[-1]]
        n_new_a = sum(bits.values())
    if n_new_a == 1:
        bits[slugs[0]] = True
    if n_new_a == 4:
        bits[slugs[0]] = False
    return bits


def build_readme(poems: dict[str, dict], manifest: list[dict], out_dir: Path):
    lines = [
        '# اختبار A/B السماعي — 5 قصائد جديدة (المرحلة 5)',
        '',
        'في هذا المجلد **خمسة أزواج** من المعاينات الصوتية الآلية (بلا غناء بشري — لحن فقط بآلة بسيطة):',
        'لكل قصيدة ملفان `A` و`B` **بنفس الكلمات ونفس المقام والسرعة والوزن**، ويختلف اللحن فقط.',
        '- إحدى النسختين مبنية بطريقة **المكتبي والتكييف** (الجديدة)، والأخرى **خط أساس حرّ** يحاكي التأليف من الصفر بلا مكتبي.',
        '- الترتيب **عمياء**: لا تعرف أي حرف هي الجديدة حتى تنتهي؛ المفتاح في `blind_map.json` (لا تفتحه قبل الإجابة).',
        '- المعاينة آلية (نغمة منفردة + طبقة خفيفة)؛ احكم على **اللحن**: الحيوية، التنويع، الوقفات/النَّفَس، القفلات، هل يعلق في رأسك، وهل تعيد سماعه.',
        '- المطلوب لكل قصيدة: اختر **A** أو **B** أو «لا فرق»، وقل هل تعيد سماع النسخة التي اخترتها، وملاحظة قصيرة إن أردت.',
        '- أجب في `answers_template.json` (انسخه إلى `answers.json` واملأه) أو أرسل الإجابات في المحادثة.',
        '- للحساب الآلي بعد الإجابة: `python3 scripts/phase4b_ab_score.py --answers scores/phase4b/ab/answers.json` (يفكّ العمى ويطبق معيار ≥4/5).',
        '',
        '**معيار النجاح:** تفضيل الجديدة في **≥4 من 5**، وأن تقول إنك ستعيد سماعها.',
        '',
        '## الملفات',
        '',
        '| # | القصيدة | A | B |',
        '|---|---|---|---|',
    ]
    for idx, m in enumerate(manifest, 1):
        lines.append(f"| {idx} | {m['title']} | `{m['A_file']}` | `{m['B_file']}` |")
    lines += ['', '## كلمات القصائد (نفسها للنسختين)', '']
    for idx, slug in enumerate(manifest_slugs(manifest), 1):
        po = poems[slug]
        lines += [f"### {idx}. {po['title']} — {po['latin']}", '',
                  f"المقام: {po['maqam']} · السرعة: {po['bpm']} BPM · المفتاح: {po['key']} · المزاج: {po['mood']}", '']
        for li, ln in enumerate(po['lines'], 1):
            lines.append(f"{li}. {ln['text']}")
        lines.append('')
    lines += ['## جدول الإجابة (مختصر)', '',
              '| القصيدة | تفضيل (A/B/لا فرق) | هل تعيد سماع المفضلة؟ | ملاحظة |', '|---|---|---|---|']
    for m in manifest:
        lines.append(f"| {m['title']} |  |  |  |")
    lines += ['', 'بعد الإجابة نكشف `blind_map.json` ونحسب النتيجة حسب معيار النجاح أعلاه.', '']
    (out_dir / 'README.md').write_text('\n'.join(lines), encoding='utf-8')


def manifest_slugs(manifest):
    return [m['slug'] for m in manifest]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--phase-dir', default=str(ROOT / 'scores' / 'phase4b'))
    ap.add_argument('--no-build', action='store_true', help='لا تعِد كتابة README/الخريطة/النموذج')
    args = ap.parse_args(argv)
    phase_dir = Path(args.phase_dir)
    ab_dir = phase_dir / 'ab'
    ab_dir.mkdir(parents=True, exist_ok=True)
    poems = {}
    for slug in SLUGS:
        poems[slug] = json.loads((phase_dir / 'poems' / f'{slug}.json').read_text(encoding='utf-8'))
    new_abc = {slug: (phase_dir / 'new' / f'{slug}.abc').read_text(encoding='utf-8') for slug in SLUGS}
    old_abc = {slug: (phase_dir / 'old' / f'{slug}.abc').read_text(encoding='utf-8') for slug in SLUGS}
    bits = _blind_labels(SLUGS)
    manifest = []
    blind_map = {'seed': SEED, 'note': 'لا تفتح هذا الملف قبل إرسال إجاباتك؛ A/B عمياء.', 'poems': {}}
    with tempfile.TemporaryDirectory(prefix='lahn_audio_') as td:
        td = Path(td)
        for idx, slug in enumerate(SLUGS, 1):
            po = poems[slug]
            files = {}
            info = {}
            for version, text in (('new', new_abc[slug]), ('old', old_abc[slug])):
                sig, meta = render_abc(text)
                wav = td / f'{slug}_{version}.wav'
                mp3 = td / f'{slug}_{version}.mp3'
                sf.write(wav, sig, SR, subtype='PCM_16')
                to_mp3(wav, mp3)
                files[version] = mp3
                info[version] = meta
            new_is_a = bool(bits[slug])
            ver_a = 'new' if new_is_a else 'old'
            ver_b = 'old' if new_is_a else 'new'
            a_name = f'{idx:02d}_{slug}_A.mp3'
            b_name = f'{idx:02d}_{slug}_B.mp3'
            shutil.copyfile(files[ver_a], ab_dir / a_name)
            shutil.copyfile(files[ver_b], ab_dir / b_name)
            manifest.append({
                'index': idx, 'slug': slug, 'title': po['title'], 'bpm': po['bpm'], 'key': po['key'],
                'maqam': po['maqam'],
                'A_file': a_name, 'B_file': b_name,
                'duration_A_s': info[ver_a]['duration_s'], 'duration_B_s': info[ver_b]['duration_s'],
            })
            blind_map['poems'][slug] = {
                'title': po['title'], 'A': ver_a, 'B': ver_b,
                'A_file': a_name, 'B_file': b_name,
                'A_source': f"new/{slug}.abc" if ver_a == 'new' else f"old/{slug}.abc",
                'B_source': f"new/{slug}.abc" if ver_b == 'new' else f"old/{slug}.abc",
            }
            print(f'[{idx}/5] {slug}: A={ver_a} B={ver_b} | A {info[ver_a]["duration_s"]}s B {info[ver_b]["duration_s"]}s')
    (ab_dir / 'manifest.json').write_text(json.dumps({'poems': manifest}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if not args.no_build:
        (ab_dir / 'blind_map.json').write_text(json.dumps(blind_map, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        template = {
            'listener': '', 'date': '',
            'instructions': 'لكل قصيدة: preferred = A أو B أو لا فرق؛ would_replay = نعم/لا للمفضلة؛ comment اختياري.',
            'responses': [
                {'slug': m['slug'], 'title': m['title'], 'preferred': '', 'confidence_1to5': None,
                 'would_replay': '', 'comment': ''} for m in manifest
            ],
            'overall': {'notes': ''},
        }
        (ab_dir / 'answers_template.json').write_text(json.dumps(template, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        build_readme(poems, manifest, ab_dir)
    print(f'[phase4b_audio] كتب {len(manifest) * 2} ملفات mp3 في {ab_dir}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
