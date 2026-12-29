#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reproduce the comparison tables in final_report.md.

Reads the committed v0.12.0 baseline package (../v0120) and the two experiment
runs (run1, run2), and prints the same diagnostic metrics. It does not modify
any file.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / 'v0120'))
from abc_features import analyze

BASE = PKG / 'v0120' / 'v0120_agents_output'
META = json.loads((HERE / 'menu_meta.json').read_text(encoding='utf-8'))

files = {
    'REF': str(BASE / 'Antara_REF.abc'),
    'dsl_03': str(BASE / 'dsl_03' / 'score.abc'),
    'dsl_04': str(BASE / 'dsl_04' / 'score.abc'),
    'exp1': str(HERE / 'run1' / 'score.abc'),
    'exp2': str(HERE / 'run2' / 'score.abc'),
}
res = {k: analyze(v, k) for k, v in files.items()}
keys = ['notes', 'range', 'midi_max', 'midi_med', 'distinct_pitches', 'repeat_share',
        'step_share', 'third_share', 'leap_share', 'max_leap', 'avg_abs_int',
        'n_phrases', 'notes_per_phrase', 'end_long_share', 'last_note_med', 'med_dur',
        'short_dur_share', 'long_dur_share', 'neighbor_motif_share', 'rest_share', 'n_dur_values']
for v in ['Vocal', 'Ins']:
    print('\n###', v)
    print('metric'.ljust(22), *[k.rjust(9) for k in files])
    for k in keys:
        print(k.ljust(22), *[str(res[f][v][k]).rjust(9) for f in files])
print('\nTimeline')
for f in files:
    r = res[f]
    print(f, {kk: r[kk] for kk in ['bpm', 'dur_beats', 'vocal_time_share', 'ins_time_share',
                                  'ins_while_vocal_share', 'ins_during_vocal_rest_share']})

for name, rel in [('exp1', 'run1'), ('exp2', 'run2')]:
    ch = json.loads((HERE / rel / 'choices.json').read_text(encoding='utf-8'))
    lines = ch.get('lines') if isinstance(ch.get('lines'), list) else list(ch.get('lines').values())
    print('\n==', name, 'lines', len(lines), 'instrument', len(ch.get('instrument') or []))
    card_counts = {}
    for l in lines:
        cid = (l.get('phrase') or {}).get('card')
        card_counts.setdefault(cid, []).append(l['line'])
    print('cards:', card_counts)
    spans = [META['options'].get(cid, {}) for cid in card_counts]
    print('chosen cards:', len(card_counts), '| spacious cards:',
          sum(1 for v in spans if v and v['density'] <= 1.8),
          '| ornamented cards:', sum(1 for v in spans if v and v['neigh'] >= 0.15))
    picks = []
    for sc in META['scenes']:
        cid = None
        for l in lines:
            if l['line'] == sc['start']:
                cid = (l.get('phrase') or {}).get('card')
        picks.append(sc['option_ids'].index(cid) + 1 if cid in sc['option_ids'] else None)
    print('option ranks chosen:', picks)
    natural_ok = []
    for l in lines:
        cid = (l.get('phrase') or {}).get('card')
        o = META['options'].get(cid)
        if not o:
            continue
        seg = (l.get('phrase') or {}).get('segment')
        try:
            natural_ok.append(o['starts'][seg] == (l.get('phrase') or {}).get('start_midi'))
        except Exception:
            pass
    print('natural vocal start matches:', sum(natural_ok), '/', len(natural_ok))
    print('instrument:', json.dumps(ch.get('instrument') or [], ensure_ascii=False))
    side = HERE / rel / 'score.sidecar.json'
    if side.exists():
        d = json.loads(side.read_text(encoding='utf-8'))
        mel = sum(1 for ent in d.get('lyrics', []) for t in ent.get('tokens', []) if t == '_')
        total = sum(len(ent.get('tokens', [])) for ent in d.get('lyrics', []))
        print('sidecar tokens', total, 'melisma marks', mel)
