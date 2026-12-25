#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""phase4b composer: 5 new poems -> retrieve logs -> new (adapted) + old (free baseline) ABC + report."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'scripts'))
import abclib  # noqa: E402
import check  # noqa: E402
import retrieve as R  # noqa: E402
import yue2_export  # noqa: E402

OUT_DEFAULT = REPO / 'scores' / 'phase4b'
MAQAM_INTERVALS = {
    'ajam': [0, 2, 4, 5, 7, 9, 11],
    'hijaz': [0, 1, 4, 5, 7, 8, 10],
    'kurd': [0, 1, 3, 5, 7, 8, 10],
    'nahawand': [0, 2, 3, 5, 7, 8, 10],
}

POEMS = [
    {
        'slug': 'nur_al_atma', 'title': 'نُورُ العَتْمَة', 'latin': 'Nur al-Atma',
        'maqam': 'Nahawand', 'maqam_arg': 'nahawand', 'key': 'Dm', 'tonic_pc': 2, 'tonic_midi': 62, 'bpm': 84,
        'mood': 'أمل هادئ بعد الضيق', 'n_sections': 4, 'peak_position': 0.72, 'calm_position': 0.18,
        'lines': [
            dict(text='فِي دُجَى اللَّيْلِ نُورٌ يَتَسَلَّلُ', role='opening', energy=0.42, shape='valley', center=62.5, cadence=1, e=2, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='يَحْمِلُ الدِّفْءَ لِلْقَلْبِ المُعَنَّى', role='verse', energy=0.50, shape='falling', center=64.0, cadence=5, e=4, rest=(2, 2), m=2, tie=True, leaps=0),
            dict(text='كُلَّمَا ضَاقَ صَدْرِي قُلْتُ لَا تَخْشَ', role='verse', energy=0.55, shape='wave', center=65.0, cadence=3, e=3, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='إِنَّ بَعْدَ العُسْرِ يُسْرًا وَأَمَانَا', role='build', energy=0.68, shape='rising', center=69.0, cadence=2, e=2, rest=(2, 2), m=3, tie=True, leaps=1, leap_dir='up'),
            dict(text='نَجْمَةٌ فِي السَّمَا تَهْدِي خُطَانَا', role='peak', energy=0.90, shape='arch', center=75.5, cadence=5, e=0, rest=(2, 2), m=4, tie=False, leaps=1, leap_dir='up', phrase=True),
            dict(text='وَصَبَاحٌ يَجِيءُ بَعْدَ الظَّلَامِ', role='hook', energy=0.80, shape='arch', center=72.0, cadence=4, e=3, rest=(2, 2), m=3, tie=True, leaps=0, motif=True),
            dict(text='فَامْضِ قُدُمًا وَلَا تَلْتَفِتْ', role='release', energy=0.50, shape='falling', center=67.5, cadence=7, e=2, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='إِنَّ رَبَّ السَّمَاوَاتِ يَرَاكَ', role='closing', energy=0.40, shape='valley', center=63.0, cadence=1, e=4, rest=(2, 2), m=2, tie=True, leaps=0),
        ],
    },
    {
        'slug': 'layl_al_tufula', 'title': 'لَيْلُ الطُّفُولَة', 'latin': 'Layl al-Tufula',
        'maqam': 'Kurd', 'maqam_arg': 'kurd', 'key': 'Gm', 'tonic_pc': 7, 'tonic_midi': 55, 'bpm': 76,
        'mood': 'حنين دافئ إلى الطفولة', 'n_sections': 4, 'peak_position': 0.66, 'calm_position': 0.25,
        'lines': [
            dict(text='فِي زَوَايَا البَيْتِ ضَوْءٌ خَافِتُ', role='calm', energy=0.32, shape='valley', center=64.0, cadence=1, e=2, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='وَحِكَايَاتٌ تُدَاعِبُ مَسْمَعِي', role='verse', energy=0.42, shape='falling', center=65.0, cadence=5, e=4, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='كَانَ لَيْلُ الطُّفُولَةِ لَا يَنَامُ', role='verse', energy=0.45, shape='wave', center=66.5, cadence=3, e=3, rest=(2, 2), m=2, tie=True, leaps=0),
            dict(text='وَأَنَا فِي حِضْنِ أُمِّي أَحْلُمُ', role='verse', energy=0.50, shape='rising', center=68.0, cadence=2, e=2, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='يَا لَيَالِي الصِّغَرِ عُودِي سَاعَةً', role='hook', energy=0.68, shape='arch', center=72.0, cadence=5, e=3, rest=(2, 2), m=3, tie=True, leaps=1, leap_dir='up', phrase=True),
            dict(text='أَشْتَهِي صَوْتَ الحَكَايَا فِي الدُّجَى', role='peak', energy=0.82, shape='arch', center=75.0, cadence=4, e=0, rest=(2, 2), m=3, tie=False, leaps=0, motif=True),
            dict(text='رَحَلَ الصِّغَارُ وَبَقِيَ الحَنِينُ', role='release', energy=0.44, shape='falling', center=67.0, cadence=7, e=2, rest=(2, 2), m=2, tie=True, leaps=0),
            dict(text='فِي فُؤَادِي نَبْضُهُ لَا يَنْتَهِي', role='closing', energy=0.34, shape='valley', center=64.5, cadence=1, e=4, rest=(2, 2), m=2, tie=False, leaps=0),
        ],
    },
    {
        'slug': 'mawj_al_bahr', 'title': 'مَوْجُ البَحْر', 'latin': 'Mawj al-Bahr',
        'maqam': 'Ajam', 'maqam_arg': 'ajam', 'key': 'F', 'tonic_pc': 5, 'tonic_midi': 65, 'bpm': 96,
        'mood': 'انطلاق وبحر مشرق', 'n_sections': 4, 'peak_position': 0.68, 'calm_position': 0.15,
        'lines': [
            dict(text='يَا بَحْرُ كَمْ فِي مَوْجِكَ الأَسْرَارُ', role='opening', energy=0.55, shape='rising', center=63.5, cadence=1, e=1, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='تَحْكِي لَنَا عَنْ سَاحِلٍ وَدِيَارِ', role='verse', energy=0.60, shape='wave', center=66.5, cadence=5, e=3, rest=(2, 2), m=2, tie=True, leaps=0),
            dict(text='فِي كُلِّ مَوْجٍ قِصَّةٌ وَحِكَايَةٌ', role='build', energy=0.72, shape='rising', center=70.0, cadence=4, e=2, rest=(2, 2), m=3, tie=True, leaps=1, leap_dir='up'),
            dict(text='وَمَرَاكِبٌ سَارَتْ بِلَا مِيعَادِ', role='hook', energy=0.78, shape='arch', center=73.5, cadence=3, e=4, rest=(2, 2), m=3, tie=False, leaps=1, leap_dir='up', phrase=True),
            dict(text='زُرْقَةُ المَاءِ تُنَادِي رُوحِي', role='peak', energy=0.90, shape='arch', center=77.5, cadence=5, e=0, rest=(2, 2), m=3, tie=True, leaps=0, motif=True),
            dict(text='فَأُجِيبُ المَوْجَ بِقَلْبٍ صَادِقِ', role='hook', energy=0.76, shape='arch', center=73.0, cadence=2, e=2, rest=(2, 2), m=3, tie=False, leaps=1, leap_dir='up'),
            dict(text='يَا بَحْرُ عَلِّمْنِي الصَّبْرَ وَالْأَمَلَ', role='release', energy=0.60, shape='falling', center=68.0, cadence=7, e=3, rest=(2, 2), m=3, tie=True, leaps=0),
            dict(text='وَاحْفَظْ لِي أَحْلَامِي فِي الأَعْمَاقِ', role='closing', energy=0.52, shape='valley', center=63.5, cadence=1, e=4, rest=(2, 2), m=2, tie=True, leaps=0),
        ],
    },
    {
        'slug': 'risala_lil_safar', 'title': 'رِسَالَةٌ لِلسَّفَر', 'latin': 'Risala lil-Safar',
        'maqam': 'Hijaz', 'maqam_arg': 'hijaz', 'key': 'Dm', 'tonic_pc': 2, 'tonic_midi': 62, 'bpm': 88,
        'mood': 'شوق وغربة وأمل بالعودة', 'n_sections': 4, 'peak_position': 0.68, 'calm_position': 0.18,
        'lines': [
            dict(text='يَا رَسَائِلَ الشَّوْقِ فِي حَقَائِبِي', role='opening', energy=0.45, shape='falling', center=63.5, cadence=1, e=3, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='سَافَرَتْ بِيَ الرِّيحُ نَحْوَ الغُرُوبِ', role='verse', energy=0.52, shape='wave', center=65.0, cadence=5, e=2, rest=(2, 2), m=2, tie=False, leaps=0),
            dict(text='تَرَكْتُ دِيَارِي وَخَلْفِي دَمْعَةٌ', role='verse', energy=0.56, shape='falling', center=66.5, cadence=3, e=4, rest=(2, 2), m=2, tie=True, leaps=0),
            dict(text='وَفِي قَلْبِي وَطَنٌ لَا يَغِيبُ', role='build', energy=0.68, shape='rising', center=70.0, cadence=2, e=2, rest=(2, 2), m=3, tie=False, leaps=1, leap_dir='up'),
            dict(text='طَرِيقُ الغُرْبَةِ طَالَ وَاشْتَدَّ', role='peak', energy=0.86, shape='arch', center=75.0, cadence=5, e=0, rest=(2, 2), m=3, tie=True, leaps=1, leap_dir='up', phrase=True),
            dict(text='لَكِنَّ الأَمَلَ فِي العَيْنَيْنِ يَبْقَى', role='release', energy=0.55, shape='falling', center=69.0, cadence=4, e=3, rest=(2, 2), m=3, tie=True, leaps=0),
            dict(text='سَأَعُودُ يَوْمًا وَالشَّوْقُ دَلِيلِي', role='hook', energy=0.72, shape='arch', center=72.5, cadence=7, e=2, rest=(2, 2), m=3, tie=False, leaps=0, motif=True),
            dict(text='وَأَحْمِلُ لِأَهْلِي بَاقَةَ وَرْدِ', role='closing', energy=0.40, shape='valley', center=64.0, cadence=1, e=4, rest=(2, 2), m=2, tie=True, leaps=0),
        ],
    },
    {
        'slug': 'suq_al_jumua', 'title': 'سُوقُ الجُمُعَة', 'latin': 'Suq al-Jumua',
        'maqam': 'Nahawand', 'maqam_arg': 'nahawand', 'key': 'Cm', 'tonic_pc': 0, 'tonic_midi': 60, 'bpm': 104,
        'mood': 'فرح شعبي وحركة', 'n_sections': 4, 'peak_position': 0.66, 'calm_position': 0.15,
        'lines': [
            dict(text='صَبَاحُ الخَيْرِ يَا سُوقَ البَلَدْ', role='opening', energy=0.62, shape='rising', center=64.0, cadence=5, e=2, rest=(1, 2), m=2, tie=False, leaps=0),
            dict(text='نُورُ الشَّمْسِ عَلَى كُلِّ الأَيَادِي', role='verse', energy=0.68, shape='wave', center=67.0, cadence=1, e=3, rest=(2, 1), m=2, tie=True, leaps=0),
            dict(text='بَاعِدُونِي عَنِ الهُمُومِ قَلِيلًا', role='build', energy=0.75, shape='rising', center=70.5, cadence=4, e=0, rest=(2, 2), m=3, tie=False, leaps=1, leap_dir='up'),
            dict(text='هَيَّا نَشْتَرِي فَرَحًا وَحَنِينًا', role='hook', energy=0.82, shape='arch', center=73.0, cadence=5, e=2, rest=(2, 2), m=3, tie=True, leaps=1, leap_dir='up', phrase=True),
            dict(text='صَوْتُ البَائِعِ يُنَادِي بِالرِّزْقِ', role='peak', energy=0.88, shape='arch', center=75.5, cadence=2, e=4, rest=(2, 2), m=3, tie=True, leaps=0, motif=True),
            dict(text='وَرَائِحَةُ الخُبْزِ تَمْلَأُ الدُّنْيَا', role='verse', energy=0.62, shape='falling', center=68.5, cadence=3, e=2, rest=(2, 2), m=3, tie=False, leaps=0),
            dict(text='اِضْحَكْ مَعِي يَا صَاحِبِي فِي الزِّحَامِ', role='hook', energy=0.80, shape='wave', center=72.0, cadence=7, e=3, rest=(2, 1), m=3, tie=True, leaps=1, leap_dir='up'),
            dict(text='فَالحَيَاةُ أَجْمَلُ فِي البَسَاطَةِ', role='closing', energy=0.55, shape='valley', center=65.0, cadence=1, e=4, rest=(2, 2), m=2, tie=False, leaps=0),
        ],
    },
]


class Scale:
    def __init__(self, tonic_midi: int, tonic_pc: int, intervals: list[int]):
        self.tonic_midi = tonic_midi
        self.tonic_pc = tonic_pc
        self.intervals = intervals

    def pitch(self, deg: int) -> int:
        q, r = divmod(deg, 7)
        return self.tonic_midi + 12 * q + self.intervals[r]

    def pc_degree(self, deg0: int) -> int:
        return (self.tonic_pc + self.intervals[deg0 % 7]) % 12


def line_tokens(line: dict) -> tuple[list[str], list[int]]:
    syls, word_ends = [], []
    for w in line['text'].split():
        sy = abclib.syllabify(w)
        if sy:
            syls.extend(sy)
            word_ends.append(len(syls) - 1)
    return syls, word_ends


def make_tokens(syls: list[str], word_ends: list[int], n: int) -> list[str]:
    S = len(syls)
    m = n - S
    if m < 0:
        raise ValueError('n < S')
    prio = []
    first = [S - 1] + [i for i in reversed(word_ends) if i != S - 1]
    for i in first + list(reversed(range(S))):
        if 0 <= i < S and i not in prio:
            prio.append(i)
    counts = [0] * S
    placed = 0
    k = 0
    while placed < m:
        for _ in range(len(prio)):
            idx = prio[k % len(prio)]
            k += 1
            if counts[idx] < 2:
                counts[idx] += 1
                placed += 1
                break
        else:
            raise ValueError('could not place melisma')
    tokens = []
    for i, s in enumerate(syls):
        tokens.append(s)
        tokens.extend(['_'] * counts[i])
    assert len(tokens) == n, (len(tokens), n)
    return tokens


def resample_steps(seq: list, n: int) -> list:
    if n <= 0:
        return []
    if not seq:
        return [0] * n
    if len(seq) == n:
        return list(seq)
    out = []
    L = len(seq)
    for i in range(n):
        pos = i * (L - 1) / max(1, n - 1) if n > 1 else 0
        out.append(seq[int(round(pos))])
    return out


def adapt_template(seed: list[int], k: int, U: int, used_set: set[tuple]) -> list[int]:
    arr = [max(1, int(x)) for x in (seed or []) if x is not None]
    if not arr:
        arr = [2] * max(1, k)
    # normalize sum to U
    while sum(arr) < U:
        i = max(range(len(arr)), key=lambda j: (arr[j], -j))
        arr[i] += 1
    while sum(arr) > U:
        idxs = [j for j, v in enumerate(arr) if v > 1]
        if not idxs:
            raise ValueError(f'cannot reduce template {arr} to {U}')
        i = max(idxs, key=lambda j: (arr[j], -j))
        arr[i] -= 1
    # normalize length to k
    while len(arr) < k:
        i = max(range(len(arr)), key=lambda j: (arr[j], -j))
        if arr[i] <= 1:
            raise ValueError(f'cannot split template {arr} to {k}')
        v = arr[i]
        a = v // 2
        b = v - a
        arr[i:i + 1] = [a, b]
    while len(arr) > k:
        best_i, best_sum = 0, None
        for i in range(len(arr) - 1):
            s = arr[i] + arr[i + 1]
            if best_sum is None or s < best_sum:
                best_sum, best_i = s, i
        arr[best_i:best_i + 2] = [arr[best_i] + arr[best_i + 1]]
    assert sum(arr) == U and len(arr) == k and all(v >= 1 for v in arr), (arr, k, U)
    # uniqueness
    def ok(c):
        return (len(c) == k and sum(c) == U and all(v >= 1 for v in c)
                and tuple(c) != tuple(arr) and tuple(c) not in used_set)
    cands = []
    rev = list(reversed(arr))
    if ok(rev):
        cands.append(rev)
    for r in range(1, k):
        c = arr[r:] + arr[:r]
        if ok(c):
            cands.append(c)
    for i in range(k - 1):
        c = list(arr); c[i], c[i + 1] = c[i + 1], c[i]
        if ok(c):
            cands.append(c)
    for i in range(k):
        if arr[i] <= 1:
            continue
        for j in (i - 1, i + 1, i - 2, i + 2):
            if 0 <= j < k:
                c = list(arr); c[i] -= 1; c[j] += 1
                if ok(c):
                    cands.append(c)
    if cands:
        return cands[0]
    state = (sum((i + 1) * v for i, v in enumerate(arr)) * 7919 + k * 104729 + U * 15485863 + len(used_set) * 31) & 0x7fffffff
    for _ in range(400):
        state = (1103515245 * state + 12345) & 0x7fffffff
        i = state % k
        state = (1103515245 * state + 12345) & 0x7fffffff
        j = state % k
        if i == j or arr[i] <= 1:
            continue
        c = list(arr); c[i] -= 1; c[j] += 1
        if ok(c):
            return c
    return arr


def leap_delta(scale: Scale, cur: int, semis: int, direction: int) -> int:
    base = scale.pitch(cur)
    target = base + direction * abs(semis)
    cands = list(range(cur + 2 * direction, cur + 6 * direction, direction))
    valid = [d for d in cands if abs(scale.pitch(d) - base) > 4]
    if not valid:
        return 4 * direction
    return min(valid, key=lambda d: abs(scale.pitch(d) - target))


def generate_pitches(scale: Scale, n: int, raw_steps: list, center: float, cadence_deg: int,
                     leaps: int = 0, leap_dir: str = 'auto', motif_steps: list | None = None,
                     cadence_move: str | None = None, start_midi: float | None = None) -> list[int]:
    """Mean-reverting scale walk inside a per-line register window.

    - raw contour/phrase steps drive direction (sign) and large moves;
    - non-leap notes stay in cdeg±3 scale degrees; planned leaps may reach cdeg±4;
    - the final 3 notes approach the requested cadence degree; no pitch-class-changing shift.
    """
    raw = resample_steps(raw_steps, n - 1)
    # nearest scale degree to the target center (pitch class-preserving degree index)
    cdeg = min(range(-21, 36), key=lambda d: abs(scale.pitch(d) - center))
    lo, hi = cdeg - 3, cdeg + 3
    lo_leap, hi_leap = cdeg - 4, cdeg + 4
    prefix_moves = {}
    if motif_steps:
        ms = resample_steps(motif_steps, min(len(motif_steps), max(1, n - 4)))
        for j, v in enumerate(ms):
            if j + 1 < n - 3:
                prefix_moves[j] = v
    cand_leaps = [j for j in range(1, n - 3) if j not in prefix_moves]
    cand_leaps.sort(key=lambda j: (-abs(raw[j]), j))
    leap_indices = set(cand_leaps[:max(0, int(leaps))])
    # start near the previous line's final pitch when given (smoother inter-line joins),
    # otherwise slightly counter to the first move to leave headroom
    first_raw = prefix_moves.get(0, raw[0] if raw else 0)
    if start_midi is not None:
        sdeg = min(range(lo, hi + 1), key=lambda d: abs(scale.pitch(d) - start_midi))
        degs = [sdeg]
    else:
        degs = [cdeg + (-1 if first_raw > 0 else 1 if first_raw < 0 else 0)]
        degs[0] = max(lo, min(hi, degs[0]))
    for j in range(n - 1):
        cur = degs[-1]
        new = cur
        if j in prefix_moves:
            ms = prefix_moves[j]
            if abs(ms) > 4:
                direction = 1 if ms > 0 else -1
                semis = 5 if abs(ms) < 7 else 7
                cands = list(range(lo_leap, hi_leap + 1))
                valid = [d for d in cands if abs(scale.pitch(d) - scale.pitch(cur)) > 4
                         and ((scale.pitch(d) - scale.pitch(cur)) * direction > 0)]
                if valid:
                    target = scale.pitch(cur) + direction * semis
                    new = min(valid, key=lambda d: abs(scale.pitch(d) - target))
                else:
                    new = cur + (1 if direction > 0 else -1)
            elif ms > 0:
                new = cur + (2 if ms > 3 else 1)
            elif ms < 0:
                new = cur - (2 if ms < -3 else 1)
            else:
                new = cur
        elif j in leap_indices:
            direction = (1 if raw[j] >= 0 else -1) if leap_dir == 'auto' else (1 if leap_dir == 'up' else -1)
            # ensure the leap fits inside the line's leap window; if not, flip it
            semis = 5 if (j % 2 == 0) else 7
            opts = []
            for dr in (direction, -direction):
                target = scale.pitch(cur) + dr * semis
                for d in range(lo_leap, hi_leap + 1):
                    diff = scale.pitch(d) - scale.pitch(cur)
                    if diff * dr > 0 and abs(diff) > 4 and 3 <= abs(d - cur) <= 6:
                        opts.append((abs(scale.pitch(d) - target), d, dr))
            if opts:
                # prefer requested direction if it has a good option
                pref = [o for o in opts if o[2] == direction]
                pick = min(pref or opts, key=lambda o: (o[0], abs(o[1] - cur)))
                new = pick[1]
            else:
                new = cur
        else:
            rv = raw[j]
            if cur > hi:
                d = -1 if (j % 2 == 0) else -2
            elif cur < lo:
                d = 1 if (j % 2 == 0) else 2
            elif rv > 0:
                d = 2 if rv >= 5 else 1
            elif rv < 0:
                d = -2 if rv <= -5 else -1
            else:
                # avoid long flat stretches: every other zero pulls gently toward center
                if j % 2 == 0 and cur != cdeg:
                    d = 1 if cur < cdeg else -1
                else:
                    d = 0
            if d > 0 and cur + d > hi:
                # reflect rather than stick to the ceiling
                d = -1 if cur > cdeg else 0
            elif d < 0 and cur + d < lo:
                d = 1 if cur < cdeg else 0
            new = max(lo, min(hi, cur + d))
            if new == cur and d != 0:
                # try the opposite gentle step when clamped
                alt = cur + (-1 if d > 0 else 1)
                if lo <= alt <= hi:
                    new = alt
        degs.append(new)
    # cadence: final degree (with requested scale-degree pc) inside the window, near previous note
    target_pc = scale.pc_degree(cadence_deg - 1)
    cand_f = [d for d in range(lo, hi + 1) if scale.pc_degree(d) == target_pc]
    if not cand_f:
        cand_f = [d for d in range(lo_leap, hi_leap + 1) if scale.pc_degree(d) == target_pc]
    ref_deg = degs[-2]
    f = min(cand_f, key=lambda d: (abs(d - ref_deg), abs(scale.pitch(d) - center)))
    if cadence_move is None:
        cadence_move = 'down' if cadence_deg in (1, 3, 5) else 'up'
    down = cadence_move != 'up'
    old = list(degs)
    degs[-1] = f
    for back, off in ((2, 1), (3, 2)):
        idx = n - back
        nxt = degs[idx + 1]
        base = nxt + (off if down else -off)
        cands = [d for d in range(base - 2, base + 3) if 1 <= abs(d - nxt) <= 2
                 and lo_leap <= d <= hi_leap]
        if not cands:
            cands = [nxt + (1 if down else -1)]
        degs[idx] = min(cands, key=lambda d: (abs(d - old[idx]), abs(d - base)))
    pitches = [scale.pitch(d) for d in degs]
    # octave-only shift if the line drifted outside a sane vocal window
    for shift in (0, -7, 7, -14, 14):
        ps = [scale.pitch(d + shift) for d in degs]
        if 52 <= min(ps) and max(ps) <= 86:
            pitches = ps
            break
    return pitches

def fmt_rest(units: int) -> str:
    if units <= 0:
        return ''
    return 'z' if units == 1 else f'z{units}'


def render_music_bar(scale_key: str, items: list[tuple[str, object]], acc_state: dict) -> str:
    """items: ('rest', units) or ('note', (midi, units, tie_bool))."""
    out = []
    for kind, val in items:
        if kind == 'rest':
            out.append(fmt_rest(int(val)))
        else:
            midi, units, tie = val
            s = abclib.format_abc_note(int(midi), scale_key, acc_state=acc_state, unit_ticks=2,
                                      dur_ticks=int(units) * 2, tie=bool(tie))
            out.append(s)
    return ' '.join(out)


# ---------------------------------------------------------------------------
# retrieval logs
# ---------------------------------------------------------------------------
def _pub(c: dict, unit_type: str) -> dict:
    f = c.get('features') or {}
    keep = {
        'blueprint': ['n_sections', 'n_lines', 'bpm', 'range_semitones', 'top3_rhythm_share',
                      'downbeat_line_starts', 'rest_share', 'section_roles', 'peak_position_frac',
                      'calm_position_frac', 'median_interline_gap16'],
        'rhythm_template': ['meter', 'template', 'n_notes', 'total_note_units_16', 'offbeat_onset_share', 'count', 'n_refs'],
        'contour': ['n_notes', 'n_syllables', 'steps', 'shape', 'net_contour', 'range_semitones', 'peak_position',
                    'leap_gt4_share', 'energy', 'role', 'entry', 'cadence_steps', 'end_move'],
        'phrase': ['n_lines', 'n_notes', 'n_syllables', 'shape', 'energy', 'range_semitones', 'leap_gt4_share',
                   'n_unique_dur16', 'n_barline_ties', 'melisma_rate', 'entry', 'role', 'end_role'],
        'motif': ['n_notes', 'steps', 'durs16', 'shape', 'n_refs', 'count', 'has_leap_gt4', 'has_repeated_note', 'example_roles'],
        'cadence': ['n_notes', 'steps', 'durs16', 'end_move', 'shape', 'n_refs', 'count',
                    'example_final_long_share', 'example_melisma_end_share', 'example_roles'],
        'breath': ['category', 'next_entry', 'count', 'n_refs', 'gap_beats_median', 'gap_beats_q25',
                   'gap_beats_q75', 'gap_beats_min', 'gap_beats_max'],
    }.get(unit_type, list(f))
    d = {
        'id': c.get('id'), 'unit_type': unit_type, 'tier': c.get('tier'), 'ref': c.get('ref'),
        'pkl_row': c.get('pkl_row'), 'score': c.get('score'), 'fit_score': c.get('fit_score'),
        'why': c.get('why'), 'adjust': c.get('adjust'), 'adaptation_handles': c.get('adaptation_handles'),
        'features': {k: f[k] for k in keep if k in f},
    }
    if c.get('excerpt'):
        d['excerpt'] = c['excerpt']
    return d


def build_log(poem: dict, lib: R.Librarian, refresh: bool, log_path: Path) -> dict:
    if log_path.exists() and not refresh:
        return json.loads(log_path.read_text(encoding='utf-8'))
    used: list[str] = []
    log: dict = {'poem': poem['slug'], 'split': 'all', 'steps': {}}

    def do_query(q: dict) -> dict:
        q = dict(q)
        q['used'] = list(used)
        resp = lib.retrieve(q)
        assert resp.get('status') == 'ok', resp
        return resp

    # 1) blueprint
    bq = {'type': 'blueprint', 'n_lines': len(poem['lines']), 'n_sections': poem['n_sections'],
          'peak_position': poem['peak_position'], 'calm_position': poem['calm_position'], 'bpm': poem['bpm'], 'top': 4}
    br = do_query(bq)
    bpc = _pub(br['groups'][0]['candidates'][0], 'blueprint')
    log['steps']['blueprint'] = {'query': {**bq, 'used': []}, 'picked': bpc, 'n_candidates': br['n_candidates']}
    used.append(bpc['id'])

    # 2) breath
    brq = {'type': 'breath', 'category': 'pause', 'next_entry': 'offbeat', 'gap_beats': 1.5, 'top': 3}
    brr = do_query(brq)
    brc = _pub(brr['groups'][0]['candidates'][0], 'breath')
    log['steps']['breath'] = {'query': {**brq, 'used': list(used[:-1])}, 'picked': brc, 'n_candidates': brr['n_candidates']}
    used.append(brc['id'])

    # 3) motif (from the line marked motif)
    motif_line_idx = next(i for i, l in enumerate(poem['lines']) if l.get('motif'))
    ml = poem['lines'][motif_line_idx]
    mq = {'type': 'motif', 'n_notes': 4, 'role': ml['role'], 'energy': ml['energy'], 'shape': 'rising',
          'has_leap': True, 'top': 3}
    mr = do_query(mq)
    mc = _pub(mr['groups'][0]['candidates'][0], 'motif')
    log['steps']['motif'] = {'query': {**mq, 'used': list(used)}, 'picked': mc, 'n_candidates': mr['n_candidates'],
                             'for_line': motif_line_idx + 1}
    used.append(mc['id'])

    # 4) cadence
    cq = {'type': 'cadence', 'role': 'closing', 'end_move': 'down', 'final_long': True, 'melisma_end': False,
          'avoid_same_end': True, 'top': 3}
    cr = do_query(cq)
    cc = _pub(cr['groups'][0]['candidates'][0], 'cadence')
    log['steps']['cadence'] = {'query': {**cq, 'used': list(used)}, 'picked': cc, 'n_candidates': cr['n_candidates']}
    used.append(cc['id'])

    # 5) phrase (for the line marked phrase)
    phrase_line_idx = next(i for i, l in enumerate(poem['lines']) if l.get('phrase'))
    pl = poem['lines'][phrase_line_idx]
    psyl, _ = line_tokens(pl)
    pq = {'type': 'phrase', 'role': pl['role'], 'energy': pl['energy'], 'n_syllables': len(psyl),
          'shape': pl['shape'], 'top': 3}
    pr = do_query(pq)
    pg = pr['groups'][0]
    pc = _pub(pg['candidates'][0], 'phrase')
    log['steps']['phrase'] = {'query': {**pq, 'used': list(used)}, 'picked': pc,
                              'budget_before': pg.get('phrase_budget'), 'n_candidates': pr['n_candidates'],
                              'for_line': phrase_line_idx + 1}
    used.append(pc['id'])

    # 6) lines
    log['lines'] = []
    for i, line in enumerate(poem['lines']):
        syls, _ = line_tokens(line)
        n = len(syls) + int(line['m']) + (1 if line['tie'] else 0)
        bar_notes = max(5, min(9, int(round(n / 2.0))))
        lq = {'type': 'line', 'role': line['role'], 'energy': line['energy'], 'n_syllables': len(syls),
              'bar_notes': bar_notes, 'meter': '4/4', 'shape': line['shape'],
              'entry': 'downbeat' if line['e'] == 0 else 'offbeat', 'top': 4}
        lr = do_query(lq)
        groups = lr['groups']
        rts = [c for g in groups if g['unit_type'] == 'rhythm_template' for c in g['candidates']]
        cts = [c for g in groups if g['unit_type'] == 'contour' for c in g['candidates']]
        pick_rts = [_pub(c, 'rhythm_template') for c in rts[:2]]
        pick_ct = _pub(cts[0], 'contour') if cts else None
        entry_log = {
            'line': i + 1, 'query': {**lq, 'used': list(used)},
            'groups': [{'unit_type': g['unit_type'], 'n_candidates': len(g['candidates']),
                        'n_eligible': g.get('n_eligible'), 'reuse_flags': [c.get('reuse_flags') for c in g['candidates']]}
                       for g in groups],
            'picked_rhythm': pick_rts,
            'picked_contour': pick_ct,
            'picked_contour_used': not bool(line.get('phrase')),
            'notes': lr.get('notes', []),
            'n_candidates': lr.get('n_candidates'),
        }
        if not pick_rts or pick_ct is None:
            raise RuntimeError(f"line {i+1}: missing candidates rts={len(rts)} cts={len(cts)}")
        log['lines'].append(entry_log)
        used.extend(c['id'] for c in pick_rts)
        if not line.get('phrase'):
            used.append(pick_ct['id'])
    log['used_final'] = used
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return log


# ---------------------------------------------------------------------------
# composition
# ---------------------------------------------------------------------------
def median(vals):
    xs = sorted(vals)
    return xs[len(xs) // 2] if xs else 0


def compose_new(poem: dict, log: dict, out_dir: Path) -> tuple[str, dict]:
    tonic_pc = poem['tonic_pc']
    scale = Scale(poem['tonic_midi'], tonic_pc, MAQAM_INTERVALS[poem['maqam_arg']])
    used_templates: set[tuple] = set()
    lines_comp = []
    line_audit = []
    errors = []
    prev_final = None
    for i, line in enumerate(poem['lines']):
        syls, word_ends = line_tokens(line)
        S = len(syls)
        m = int(line['m'])
        N = S + m
        tie = bool(line['tie'])
        e = int(line['e'])
        r1, r2 = int(line['rest'][0]), int(line['rest'][1])
        U1 = 16 - e - r1
        U2 = 16 - r2
        k_total = N + (1 if tie else 0)
        k1 = k_total // 2
        k2 = k_total - k1
        if k1 < 4:
            k1, k2 = 4, k_total - 4
        if k1 > U1 or k2 > U2:
            errors.append(f'line {i+1}: k1={k1}/U1={U1}, k2={k2}/U2={U2} infeasible')
            continue
        llog = log['lines'][i]
        rt_cards = llog['picked_rhythm']
        ct_card = llog['picked_contour']
        seed1 = rt_cards[0]['features'].get('template') or []
        seed2 = rt_cards[1]['features'].get('template') if len(rt_cards) > 1 else seed1
        d1 = adapt_template(seed1, k1, U1, used_templates)
        used_templates.add(tuple(d1))
        d2 = adapt_template(seed2, k2, U2, used_templates)
        used_templates.add(tuple(d2))
        # pitch seed
        cards_used = [rt_cards[0], rt_cards[1] if len(rt_cards) > 1 else rt_cards[0]]
        mods = []
        phrase_used = None
        if line.get('phrase'):
            pcard = log['steps']['phrase']['picked']
            try:
                pp = abclib.read_abc(pcard['excerpt'], strict=False, require_lyrics=False)
                pe = [int(ev['midi']) for ev in pp.get('events', [])]
                raw = [b - a for a, b in zip(pe, pe[1:])]
                if len(raw) < 2:
                    raise ValueError('too few phrase events')
                cards_used.append(pcard)
                phrase_used = pcard
                mods.append('نغمات المقتطف أُعيدت صياغتها بمدد وقالب مختلفين وبلا نسخ حرفي طويل')
            except Exception as exc:  # noqa: BLE001
                errors.append(f'line {i+1}: phrase parse failed: {exc}')
                raw = ct_card['features'].get('steps') or []
                cards_used.append(ct_card)
        else:
            raw = ct_card['features'].get('steps') or []
            cards_used.append(ct_card)
        motif_used = None
        motif_steps = None
        if line.get('motif'):
            motif_used = log['steps']['motif']['picked']
            motif_steps = motif_used['features'].get('steps') or []
            if motif_used not in cards_used:
                cards_used.append(motif_used)
            mods.append('الموتيف أُعيد إدخاله في أول السطر بطبقة/مدد مختلفة عن بطاقته')
        if i == len(poem['lines']) - 1:
            cdc = log['steps']['cadence']['picked']
            if cdc not in cards_used:
                cards_used.append(cdc)
            mods.append('استُرشد باتجاه قفلة البطاقة مع تنويع درجات القفلات بين الأسطر')
        pitches = generate_pitches(scale, N, raw, float(line['center']), int(line['cadence']),
                                   leaps=int(line.get('leaps') or 0), leap_dir=line.get('leap_dir', 'auto'),
                                   motif_steps=motif_steps, start_midi=prev_final)
        prev_final = pitches[-1]
        tokens = make_tokens(syls, word_ends, N)
        # render bars
        bar1_items: list = []
        bar2_items: list = []
        if e > 0:
            bar1_items.append(('rest', e))
        if tie:
            # bar1: normal notes, trailing rest, then the tied note right before the barline
            # (a rest between a tie and its continuation is invalid ABC)
            for idx in range(k1 - 1):
                bar1_items.append(('note', (pitches[idx], d1[idx], False)))
            if r1:
                bar1_items.append(('rest', r1))
            bar1_items.append(('note', (pitches[k1 - 1], d1[k1 - 1], True)))
            # bar2: continuation + remaining events
            bar2_items.append(('note', (pitches[k1 - 1], d2[0], False)))
            for j in range(1, k2):
                ev_idx = k1 - 1 + j
                bar2_items.append(('note', (pitches[ev_idx], d2[j], False)))
            if r2:
                bar2_items.append(('rest', r2))
        else:
            for idx in range(k1):
                bar1_items.append(('note', (pitches[idx], d1[idx], False)))
            if r1:
                bar1_items.append(('rest', r1))
            for j in range(k2):
                ev_idx = k1 + j
                bar2_items.append(('note', (pitches[ev_idx], d2[j], False)))
            if r2:
                bar2_items.append(('rest', r2))
        bar1_str = render_music_bar(poem['key'], bar1_items, {})
        bar2_str = render_music_bar(poem['key'], bar2_items, {})
        music = f'{bar1_str} | {bar2_str} |'
        lines_comp.append({'line': i + 1, 'music': music, 'tokens': tokens, 'role': line['role'],
                           'energy': line['energy'], 'shape': line['shape'], 'cadence': line['cadence'],
                           'e': e, 'rests': [r1, r2], 'tie': tie, 'n_events': N, 'n_melisma': m,
                           'cards': cards_used, 'mods': mods, 'd1': d1, 'd2': d2, 'k1': k1, 'k2': k2,
                           'bar1_note_units': U1, 'bar2_note_units': U2, 'pitches': pitches, 'S': S})
        # audit
        line_audit.append({
            'line': i + 1, 'text': line['text'], 'role': line['role'], 'energy': line['energy'],
            'shape': line['shape'], 'center_target': line['center'], 'n_syllables': S, 'n_events': N,
            'n_melisma': m, 'tie_across_bar': tie, 'entry_rest_16': e, 'rests_16': [r1, r2],
            'cadence_degree': line['cadence'], 'bar1_template': d1, 'bar2_template': d2,
            'bar1_note_units': U1, 'bar2_note_units': U2,
            'cards': [{'role': ('phrase' if c['unit_type'] == 'phrase' else 'motif' if c['unit_type'] == 'motif'
                                else 'cadence' if c['unit_type'] == 'cadence' else c['unit_type']),
                       'id': c['id'], 'ref': c['ref'], 'tier': c['tier']}
                      for c in cards_used],
            'phrase_card': phrase_used['id'] if phrase_used else None,
            'motif_card': motif_used['id'] if motif_used else None,
            'modifications': mods,
        })
    if errors:
        raise RuntimeError('; '.join(errors))

    # header and body
    bp = log['steps']['blueprint']['picked']
    brc = log['steps']['breath']['picked']
    cdc = log['steps']['cadence']['picked']
    phrase_card = log['steps']['phrase']['picked']
    out = []
    out.append('X:1')
    out.append(f"T:{poem['latin']} — {poem['title']}")
    out.append('M:4/4')
    out.append('L:1/16')
    out.append(f"Q:1/4={poem['bpm']}")
    out.append(f"K:{poem['key']}")
    out.append('% ============================================================')
    out.append(f"% قصيدة جديدة (خارج قصائد المراجع الـ112) — «{poem['title']}»")
    out.append(f"% MAQAM={poem['maqam']} · MOOD={poem['mood']} · BPM={poem['bpm']} · الوزن 4/4 · المفتاح {poem['key']}")
    out.append('% النسخة: (جديدة) تكييف من بنك A — المرحلة 4ب — 2026-12-25')
    out.append(f"% القوس: {bp['id']} (A/{bp['ref']}) — كُيّف إلى {len(poem['lines'])} أسطر و{poem['n_sections']} أقسام؛ الذروة ~{poem['peak_position']:.2f} والهدوء ~{poem['calm_position']:.2f}")
    out.append(f"% النَّفَس: {brc['id']} (A/{brc['ref']}) — {brc['features'].get('category')} قبل مدخل {brc['features'].get('next_entry')}؛ فجوات الأسطر 2–8/16")
    out.append(f"% القفلة: {cdc['id']} (A/{cdc['ref']}) — اتجاه {cdc['features'].get('end_move')}؛ نُوّعت درجات القفلات بين الأسطر")
    out.append(f"% المقتطف المكيّف: مقتطف {phrase_card['id']} (A/{phrase_card['ref']}) — 1/3 للسكور؛ غُيّرت نغماته ومدده وكلماته")
    out.append('% ============================================================')
    out.append('Z2 |')
    for lc, la in zip(lines_comp, line_audit):
        role_ar = {'opening': 'بداية', 'verse': 'بيت/مقطع', 'build': 'بناء', 'peak': 'ذروة', 'hook': 'لازمة',
                   'calm': 'هدوء', 'release': 'خفوت', 'closing': 'ختام'}.get(lc['role'], lc['role'])
        out.append(f"% ---- سطر {lc['line']} · {role_ar} · طاقة {lc['energy']:.2f} · {lc['S']} مقطعًا · {lc['n_events']} نغمة · "
                   f"مليسما {lc['n_melisma']} · ربط {'نعم' if lc['tie'] else 'لا'} · قفلة درجة {lc['cadence']} ----")
        def _tag(card):
            if card['role'] == 'phrase':
                return f"مقتطف {card['id']}"
            return card['id']
        ids = ' + '.join(_tag(c) for c in la['cards'])
        out.append(f"% أصل: {ids} (A) | كُيّف: قالبا المازورة {lc['d1']} و{lc['d2']} (مجموع {lc['bar1_note_units']}+{lc['bar2_note_units']}/16)، "
                   f"{lc['n_events']} نغمة، مدى السطر {max(lc['pitches'])-min(lc['pitches'])} نصف تون، دخول بعد {lc['e']}/16")
        if lc['mods']:
            out.append('%   ' + '؛ '.join(lc['mods']))
        out.append(lc['music'])
        out.append('w: ' + ' '.join(lc['tokens']))
    out.append('Z2 |')
    text = '\n'.join(out) + '\n'
    audit = {
        'poem': poem['slug'], 'title': poem['title'], 'version': 'new',
        'blueprint_card': bp['id'], 'breath_card': brc['id'], 'cadence_card': cdc['id'],
        'phrase_card': phrase_card['id'], 'phrase_count': 1, 'phrase_limit': 3,
        'motif_card': log['steps']['motif']['picked']['id'],
        'used_cards': log.get('used_final', []),
        'lines': line_audit,
    }
    return text, audit


def compose_old(poem: dict) -> tuple[str, dict]:
    scale = Scale(poem['tonic_midi'], poem['tonic_pc'], MAQAM_INTERVALS[poem['maqam_arg']])
    template = [4, 2, 2, 2, 2, 2, 2]  # 7 notes, 16/16, one bar; same for every bar
    motif_pitches = [scale.pitch(0), scale.pitch(0), scale.pitch(1), scale.pitch(0)]
    out = []
    out.append('X:1')
    out.append(f"T:{poem['latin']} — {poem['title']} (خط الأساس الحر)")
    out.append('M:4/4')
    out.append('L:1/16')
    out.append(f"Q:1/4={poem['bpm']}")
    out.append(f"K:{poem['key']}")
    out.append('% ============================================================')
    out.append(f"% قصيدة جديدة — «{poem['title']}» — MAQAM={poem['maqam']} · MOOD={poem['mood']}")
    out.append('% النسخة: (قديمة/خط أساس) تأليف حر من الصفر بلا مكتبي — للمقارنة العمياء فقط')
    out.append('% النمط: قالب إيقاعي واحد لكل المازورات [4,2,2,2,2,2,2] · بدايات على أول مازورة · بلا أربطة/نَفَس/سكتات')
    out.append('% القفلات: كلها على الأساس · الموتيف: [الأساس، الأساس، الثانية، الأساس] يتكرر في أول كل مازورة')
    out.append('% ============================================================')
    out.append('Z2 |')
    line_audit = []
    for i, line in enumerate(poem['lines']):
        syls, word_ends = line_tokens(line)
        N = 14
        if len(syls) > N:
            raise RuntimeError(f"old baseline: line {i+1} has {len(syls)} > 14 syllables")
        tokens = make_tokens(syls, word_ends, N)
        # fixed motif at events 0..3 and 7..10; fill varied degrees around tonic
        mid = [1, 2, 1, 0, 1, -1, 0]  # variants; we pick by line index
        var = [1, 2, 1, 1, 2, 1, 1, 1][i]
        degs = [0, 0, 1, 0, 1, 2, 1, 0, 0, 1, 0, 1, 0, 0]
        if i % 2 == 1:
            degs[4], degs[5], degs[6] = 2, 1, 2
            degs[11], degs[12] = 1, 1
        else:
            degs[4], degs[5], degs[6] = 1, 2, 1
            degs[11], degs[12] = 2, 1
        degs[13] = 0
        pitches = [scale.pitch(d) for d in degs]
        # force exact repeated motif pitches at 0..3 and 7..10
        pitches[0:4] = motif_pitches
        pitches[7:11] = motif_pitches
        items = []
        for j in range(14):
            b = j // 7
            items.append(('note', (pitches[j], template[j % 7], False)))
        bar1 = render_music_bar(poem['key'], items[:7], {})
        bar2 = render_music_bar(poem['key'], items[7:], {})
        out.append(f"% سطر {i+1} — خط الأساس الحر")
        out.append(f'{bar1} | {bar2} |')
        out.append('w: ' + ' '.join(tokens))
        line_audit.append({'line': i + 1, 'text': line['text'], 'n_events': N, 'pitches': pitches,
                           'bar_template': template, 'tokens': tokens, 'cards': [],
                           'origin': 'تأليف حر (خط أساس قديم) — بلا بطاقات'})
    out.append('Z2 |')
    text = '\n'.join(out) + '\n'
    return text, {'poem': poem['slug'], 'version': 'old', 'lines': line_audit}


def summarize_check(rep: dict, with_metrics: bool = True) -> dict:
    out = {
        'status': rep.get('status'), 'exit_code': rep.get('exit_code'), 'headline': rep.get('headline'),
        'n_structural_errors': rep.get('n_structural_errors'),
        'structural_errors': [{'code': e.get('code'), 'message': e.get('message')} for e in (rep.get('structural_errors') or [])],
        'n_warnings': rep.get('n_warnings'),
        'warning_codes': [w.get('code') for w in (rep.get('warnings') or [])],
        'warning_messages': [w.get('message') for w in (rep.get('warnings') or [])],
        'n_matches': (rep.get('authenticity') or {}).get('n_matches'),
        'max_match_length': (rep.get('authenticity') or {}).get('max_length'),
        'maqam_note': None,
    }
    mn = rep.get('maqam_note')
    if mn:
        out['maqam_note'] = {k: mn.get(k) for k in ('requested', 'status', 'name_ar', 'n_notes', 'n_outside', 'outside_share')}
    if with_metrics and rep.get('metrics'):
        keys = ['n_notes', 'n_bars', 'n_lines', 'range_semitones', 'top1_rhythm_share', 'top3_rhythm_share',
                'same_template_run_max', 'downbeat_line_starts', 'max_consecutive_downbeat_starts',
                'leap_gt4_share', 'leap_gt4_count', 'rest_share', 'barline_tie_count', 'line_mean_spread',
                'cadence_same_pc_share', 'adjacent_same_opening_share', 'exact4_max_repeat', 'exact5_max_repeat',
                'interline_breath_share', 'positive_breaths', 'melisma_share', 'offbeat_share',
                'n_unique_rhythm_templates', 'rhythm_top1_template', 'rhythm_top3']
        out['metrics'] = {k: rep['metrics'].get(k) for k in keys if k in rep['metrics']}
    return out


def _phase4b_sections(poem: dict) -> list[str]:
    """Per-bar YuE2 section labels for the 2 + 2*lines + 2 bar layout."""
    labels = ['intro', 'intro']
    for line in poem['lines']:
        label = yue2_export.normalize_label(line.get('role'), 'verse')
        labels.extend([label, label])
    labels.extend(['outro', 'outro'])
    return labels


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default=str(OUT_DEFAULT))
    ap.add_argument('--refresh-logs', action='store_true')
    ap.add_argument('--poem', default=None, help='slug only')
    ap.add_argument('--check-corpus', action='store_true', default=True)
    ap.add_argument('--no-check', action='store_true')
    args = ap.parse_args(argv)
    out_dir = Path(args.out_dir)
    logs_dir = out_dir / 'logs'
    poems_dir = out_dir / 'poems'
    new_dir = out_dir / 'new'
    old_dir = out_dir / 'old'
    yue2_new_dir = out_dir / 'yue2' / 'new'
    yue2_old_dir = out_dir / 'yue2' / 'old'
    for d in (logs_dir, poems_dir, new_dir, old_dir, yue2_new_dir, yue2_old_dir):
        d.mkdir(parents=True, exist_ok=True)

    T = check.load_thresholds(REPO / 'thresholds.json')
    corpus = check.load_corpus(REPO / 'refs') if not args.no_check else None
    lib = R.Librarian(R.Bank(REPO / 'bank', thresholds_doc=T, split='all'))
    results = []
    for poem in POEMS:
        if args.poem and poem['slug'] != args.poem:
            continue
        slug = poem['slug']
        log = build_log(poem, lib, args.refresh_logs, logs_dir / f'{slug}.retrieval.json')
        # write poem md/json
        (poems_dir / f'{slug}.json').write_text(json.dumps(poem, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        md = [f"# {poem['title']} — {poem['latin']}", '',
              f"- **المقام (وسم الطلب):** {poem['maqam']} · **المفتاح:** {poem['key']} · **BPM:** {poem['bpm']} · **المزاج:** {poem['mood']}",
              f"- **المقام الفعلي في الصوت:** غير مضمون (الوسم برومبت)؛ الفاحص يعطي ملاحظة ناعمة فقط.", '',
              '| # | الشطر | الدور | الطاقة | الشكل | المقاطع | المليسما | بداية خارج الضربة (1/16) | قفلة درجة | ربط |',
              '|---|---|---|---:|---|---:|---:|---:|---:|---|']
        for i, line in enumerate(poem['lines'], 1):
            syls, _ = line_tokens(line)
            md.append(f"| {i} | {line['text']} | {line['role']} | {line['energy']} | {line['shape']} | {len(syls)} | {line['m']} | {line['e']} | {line['cadence']} | {'نعم' if line['tie'] else 'لا'} |")
        (poems_dir / f'{slug}.md').write_text('\n'.join(md) + '\n', encoding='utf-8')

        new_text, new_audit = compose_new(poem, log, out_dir)
        old_text, old_audit = compose_old(poem)
        (new_dir / f'{slug}.abc').write_text(new_text, encoding='utf-8')
        (old_dir / f'{slug}.abc').write_text(old_text, encoding='utf-8')
        # Deterministic YuE2-native deliverables + sidecars (authoring sources stay above).
        sections = _phase4b_sections(poem)
        yue2_new, side_new = yue2_export.export_score(new_text, sections=sections)
        yue2_old, side_old = yue2_export.export_score(old_text, sections=sections)
        (yue2_new_dir / f'{slug}.abc').write_text(yue2_new, encoding='utf-8', newline='\n')
        (yue2_new_dir / f'{slug}.sidecar.json').write_text(
            json.dumps(side_new, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        (yue2_old_dir / f'{slug}.abc').write_text(yue2_old, encoding='utf-8', newline='\n')
        (yue2_old_dir / f'{slug}.sidecar.json').write_text(
            json.dumps(side_old, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        if args.no_check:
            print(f'[{slug}] composed + exported (no check)')
            continue
        new_rep = check.check_score(new_text, T, corpus, maqam=poem['maqam_arg'], filename=f'new/{slug}.abc')
        old_rep = check.check_score(old_text, T, corpus, maqam=poem['maqam_arg'], filename=f'old/{slug}.abc')
        yue2_new_rep = check.check_score(yue2_new, T, corpus, maqam=poem['maqam_arg'],
                                         filename=f'yue2/new/{slug}.abc', native=True)
        yue2_old_rep = check.check_score(yue2_old, T, corpus, maqam=poem['maqam_arg'],
                                         filename=f'yue2/old/{slug}.abc', native=True)
        rec = {
            'poem': slug, 'title': poem['title'],
            'new': summarize_check(new_rep), 'old': summarize_check(old_rep),
            'yue2_new': summarize_check(yue2_new_rep), 'yue2_old': summarize_check(yue2_old_rep),
            'new_audit': new_audit,
            'phrase_count': 1,
            'improvement': {
                'fewer_warnings': (new_rep.get('n_warnings') or 0) < (old_rep.get('n_warnings') or 0),
                'delta_warnings': (old_rep.get('n_warnings') or 0) - (new_rep.get('n_warnings') or 0),
            },
        }
        (out_dir / f'{slug}.report.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        results.append(rec)
        print(f"[{slug}] new rc={new_rep['exit_code']} warns={new_rep['n_warnings']} {[w['code'] for w in new_rep['warnings']]}")
        print(f"           old rc={old_rep['exit_code']} warns={old_rep['n_warnings']} {[w['code'] for w in old_rep['warnings']]}")
        print(f"           yue2 native rc={yue2_new_rep['exit_code']}/{yue2_old_rep['exit_code']} "
              f"warns={yue2_new_rep['n_warnings']}/{yue2_old_rep['n_warnings']}")
        m = new_rep.get('metrics') or {}
        print(f"           new metrics: range={m.get('range_semitones')} spread={m.get('line_mean_spread')} leaps={m.get('leap_gt4_share')} rest={m.get('rest_share')} ties={m.get('barline_tie_count')} top1={m.get('top1_rhythm_share')} top3={m.get('top3_rhythm_share')} cad={m.get('cadence_same_pc_share')} adj={m.get('adjacent_same_opening_share')} mel={m.get('melisma_share')}")
        print(f"           new maqam outside: {(new_rep.get('maqam_note') or {}).get('n_outside')}/{(new_rep.get('maqam_note') or {}).get('n_notes')}")
    if results:
        # aggregate
        agg = {
            'generator': 'phase4b composer', 'version': 1,
            'n_poems': len(results),
            'all_new_structurally_accepted': all(r['new']['exit_code'] == 0 for r in results),
            'all_new_zero_structural_errors': all(r['new']['n_structural_errors'] == 0 for r in results),
            'all_old_structurally_accepted': all(r['old']['exit_code'] == 0 for r in results),
            'all_new_fewer_warnings': all(r['improvement']['fewer_warnings'] for r in results),
            'all_phrase_le_3': all(r['phrase_count'] <= 3 for r in results),
            'all_lines_have_cards': all(all(l['cards'] for l in r['new_audit']['lines']) for r in results),
            'all_authenticity_clean': all(r['new']['n_matches'] == 0 for r in results),
            'all_new_yue2_native_accepted': all(r.get('yue2_new', {}).get('exit_code') == 0 for r in results),
            'all_old_yue2_native_accepted': all(r.get('yue2_old', {}).get('exit_code') == 0 for r in results),
            'poems': results,
        }
        (out_dir / 'phase4b_report.json').write_text(json.dumps(agg, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        # md summary
        rows = ['| القصيدة | جديد: رمز/تحذيرات | قديم: رمز/تحذيرات | تحذيرات الجديد | تحذيرات القديم |', '|---|---:|---:|---|---|']
        for r in results:
            rows.append(f"| {r['title']} | {r['new']['exit_code']} / {r['new']['n_warnings']} | {r['old']['exit_code']} / {r['old']['n_warnings']} | "
                        f"{', '.join(r['new']['warning_codes']) or '—'} | {', '.join(r['old']['warning_codes']) or '—'} |")
        md = ['# تقرير المرحلة 4ب — 5 قصائد جديدة', '',
              f"- القصائد: {len(results)} · الجديد مقبول بنيويًا: {agg['all_new_structurally_accepted']} · بلا أخطاء بنيوية: {agg['all_new_zero_structural_errors']}",
              f"- الجديد تحذيراته أقل من القديم في كل القصائد: {agg['all_new_fewer_warnings']} · الأصالة نظيفة (0 تطابق ≥12): {agg['all_authenticity_clean']}",
              f"- لكل سطر بطاقة/أصل: {agg['all_lines_have_cards']} · المقتطف المكيّف 1/3 لكل قصيدة: {agg['all_phrase_le_3']}", '',
              '## المقارنة', ''] + rows + ['', 'التفاصيل الكاملة في `phase4b_report.json` وسجلات الاسترجاع في `logs/`.', '']
        (out_dir / 'phase4b_report.md').write_text('\n'.join(md), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
