#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_yue2.py — اختبار تصدير «لحن» إلى صيغة YuE2 الأصلية والتحقق منها.

يغطي:
- تصدير ملف عمل معقّد (مفتاح مقامي، مدد غير مسموحة، إشارات عرضية، تغيير وزن/مفتاح،
  نهاية غير صامتة) ومطابقة النغمات/الأزمنة بين العمل والتصدير.
- الـsidecar: الكلمات، المحاذاة، الأصل، التسميات، التحذيرات، البصمات.
- حالات سلبية للصيغة الأصلية (BOM/CRLF/سطر فارغ/سور/ترويسة/`w:`/مدة/كورد Ins/
  نهاية غير Z/تسمية قسم خاطئة/أكثر من 4 مازورات).
- قبول check.py للنهائي ورفضه للمعطوب، والتحقق بالمحلل الرسمي إن وُجد.
- CLI المصدر.

الاستعمال: python3 scripts/test_yue2.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import abclib  # noqa: E402
import check  # noqa: E402
import yue2_abc  # noqa: E402
import yue2_check  # noqa: E402
import yue2_export  # noqa: E402

OFFICIAL_HELPER = ROOT.parent / 'arabmaqamrock' / 'plumbing' / 'yue2_instrumental' / 'abc_tools.py'

AUTHORING = """X:1
T:Test Song — عنوان
M:4/4
L:1/16
Q:1/4=83.6
K:Dphr
% ============================================================
% أصل تجريبي: bp:ref_000 (A) — وضع اختبار
% ============================================================
% intro
z2 ^F4 g4 ^f4 B2 |
w: a b c d
% verse
z5 C5 D3 E3 |
w: e f g
G7 A2 B3 C4 |
w: h i j k
D10 E2 F2 G2 |
w: l m n o
M:3/4
K:G
D3 E4 F5 |
w: t u v
G4 A4 B4 |
w: w x y
% outro
C6 D6 |
w: z aa
"""


def _all_ok(tests: list[dict]) -> bool:
    return all(t['pass'] for t in tests)


def main() -> int:
    tests: list[dict] = []

    def add(name: str, cond: bool, **detail):
        tests.append({'name': name, 'pass': bool(cond), **detail})

    # ------------------------------------------------------------------
    # 1) split_duration
    # ------------------------------------------------------------------
    allowed = set(yue2_export.ALLOWED_DURATIONS)
    bad_splits = []
    for n in range(1, 49):
        parts = yue2_export.split_duration(n)
        if sum(parts) != n or any(p not in allowed for p in parts):
            bad_splits.append((n, parts))
    add('split_duration_exact_allowed', not bad_splits, bad=bad_splits)

    # ------------------------------------------------------------------
    # 2) export + invariants
    # ------------------------------------------------------------------
    source_parsed = abclib.read_abc(AUTHORING, strict=True, require_lyrics=True)
    add('authoring_fixture_valid', source_parsed.get('ok') is True,
        errors=source_parsed.get('errors'))

    native, sidecar = yue2_export.export_score(AUTHORING)
    add('native_text_is_raw_lf_utf8',
        not native.startswith('\ufeff') and '\r' not in native
        and native.endswith('\n') and '\n\n' not in native)
    add('native_has_no_lyrics_or_free_comments',
        not any(line.lstrip().startswith(('w:', 'W:')) for line in native.splitlines())
        and all(line == '' or not line.startswith('%') or line[2:].strip() in yue2_check.ALLOWED_LABELS
                for line in native.splitlines()))
    nv = yue2_check.validate_text(native)
    add('native_strict_valid', nv.get('ok') is True, errors=nv.get('errors'))

    nlines = native.splitlines()
    add('header_exact',
        nlines[0:8] == [
            'X:1', 'T:', 'M:4/4', 'L:1/32', 'Q:1/4=84',
            'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"',
            'V: Ins clef=treble name="Ins Melody" snm="Inst."',
            'K:Dm',
        ], header=nlines[0:8])
    add('tempo_rounded_warning',
        any(w.get('code') == 'tempo_rounded' for w in sidecar.get('warnings') or []),
        warnings=sidecar.get('warnings'))
    add('modal_key_mapped_and_kept_in_sidecar',
        sidecar['source']['initial_key'] == 'Dphr'
        and sidecar['source']['native_key'] == 'Dm'
        and sidecar['source']['key_was_remapped'] is True)
    add('meter_and_key_change_fields_in_both_voices',
        native.count('M:3/4') == 2
        and sum(1 for line in nlines if line == 'K:G') == 2)

    # Modal spellings must parse, preserve full K: in work ABC, and map to
    # the standard native key by mode (Kurd/Nahawand/Hijaz minor, Ajam major).
    modal_cases = [
        ('D Kurd', 'Dm'),
        ('D Nahawand', 'Dm'),
        ('D Hijaz', 'Dm'),
        ('D Ajam', 'D'),
        ('Dphr', 'Dm'),
        ('D# Kurd', 'D#m'),
        ('D Kurd (Phrygian)', 'Dm'),
    ]
    modal_bad = []
    modal_parsed_bad = []
    for raw_key, expected in modal_cases:
        if abclib.parse_key_scale(raw_key) is None:
            modal_parsed_bad.append(raw_key)
        modal_src = (
            'X:1\nT:Modal\nM:4/4\nL:1/16\nQ:1/4=90\n'
            f'K:{raw_key}\nC4 D4 E4 F4 |\nw: a b c d\n'
        )
        try:
            modal_native, modal_side = yue2_export.export_score(modal_src)
            modal_parsed = abclib.read_abc(modal_src, strict=True, require_lyrics=True)
            modal_expected_midis = [int(e['midi']) for e in modal_parsed['events']]
            modal_got_midis = [int(n[1]) for n in yue2_abc.parse(modal_native).voices['Vocal'].notes]
            header_key = modal_native.splitlines()[7]
            ok = (
                header_key == f'K:{expected}'
                and modal_side['source']['initial_key'] == abclib.normalize_key_field(raw_key)
                and modal_side['source']['native_key'] == expected
                and modal_side['source']['key_was_remapped'] is True
                and modal_got_midis == modal_expected_midis
            )
            if not ok:
                modal_bad.append({
                    'key': raw_key, 'expected': expected, 'header': header_key,
                    'source': modal_side['source'], 'got': modal_got_midis,
                    'want': modal_expected_midis,
                })
        except Exception as exc:  # noqa: BLE001
            modal_bad.append({'key': raw_key, 'error': f'{type(exc).__name__}: {exc}'})
    add('modal_keys_parse_planner_vocabulary', not modal_parsed_bad,
        bad=modal_parsed_bad)
    add('modal_keys_export_as_native_key_with_sidecar_remap',
        not modal_bad, bad=modal_bad)
    add('modal_parse_and_alternations_agree',
        abclib.key_alternations('D Kurd') == abclib.key_alternations('Dm') == {'B': -1}
        and abclib.key_alternations('Dphr') == {'B': -1}
        and abclib.key_alternations('D Nahawand') == {'B': -1}
        and abclib.key_alternations('D Hijaz') == {'B': -1}
        and abclib.key_alternations('D Ajam') == abclib.key_alternations('D') == {'F': 1, 'C': 1}
        and abclib.parse_key_scale('D Kurd')['intervals'] == abclib.parse_key_scale('Dphr')['intervals']
        and abclib.parse_key_scale('K:D Kurd')['tonic_pc'] == 2
        and abclib.parse_key_scale('D Kurd :')['mode'] == 'kurd'
        and abclib.parse_key_scale('D Kurd (Phrygian)')['mode'] == 'kurd'
        and abclib.parse_key_scale('D Ajam')['intervals'] == [0, 2, 4, 5, 7, 9, 11],
        alt_kurd=abclib.key_alternations('D Kurd'),
        alt_ajam=abclib.key_alternations('D Ajam'))
    read_k = abclib.read_abc(
        'X:1\nT:K\nM:4/4\nL:1/16\nQ:1/4=90\nK:D Kurd\nC4 D4 E4 F4 |\nw: a b c d\n',
        strict=True, require_lyrics=True)
    inline_k = abclib.read_abc(
        'X:1\nT:K\nM:4/4\nL:1/16\nQ:1/4=90\nK:C\nC4 [K:D Kurd] D4 E4 F4 |\nw: a b c d\n',
        strict=True, require_lyrics=True)
    add('read_abc_preserves_full_modal_key',
        read_k.get('initial_key') == 'D Kurd'
        and inline_k.get('key_events') == [(0, 'C'), (8, 'D Kurd')],
        standalone=read_k.get('initial_key'), inline=inline_k.get('key_events'))
    add('card_source_key_preserves_modal_key',
        abclib.card_source_key({'unit_type': 'phrase',
                                'excerpt': 'X:1\nT:t\nK:D Kurd\nC4 |'}) == 'D Kurd'
        and abclib.card_source_key({'unit_type': 'phrase',
                                    'excerpt': 'X:1\nT:t\nK:Dphr\nC4 |'}) == 'Dphr')

    # Exact sounding-event equivalence (tied/split pieces merged by native parser).
    score = yue2_abc.parse(native)
    src_events = source_parsed['events']
    expected = [((int(e['start']) / 8.0), int(e['midi']), (int(e['dur']) / 8.0)) for e in src_events]
    got = [(float(t), int(p), float(d)) for t, p, d in score.voices['Vocal'].notes]
    add('sounding_pitches_and_times_preserved', got == expected,
        n_expected=len(expected), n_got=len(got),
        first_diff=next((i for i, (a, b) in enumerate(zip(got, expected)) if a != b), None))
    add('ins_is_monophonic_rests_only',
        score.voices['Ins'].notes == [] and score.voices['Ins'].chords == [])
    last_bars = [line[:-1].split('|')[-1].strip() for line in nlines
                 if line.endswith('|')]
    # last Vocal and last Ins music lines both end with Z
    body_lines = [line for line in nlines if line.endswith('|')]
    add('final_clean_Z_in_both_voices',
        len(body_lines) >= 2 and body_lines[-1].endswith('Z|')
        and any(line.endswith('Z|') for line in body_lines[:-1]))

    # Explicit accidentals: altered notes repeated across octaves and cancellation.
    vocal_lines = []
    for i, line in enumerate(nlines):
        if line == 'V: Vocal' and i + 1 < len(nlines):
            j = i + 1
            while j < len(nlines) and nlines[j].startswith(('M:', 'K:')):
                j += 1
            if j < len(nlines):
                vocal_lines.append(nlines[j])
    intro_music = vocal_lines[0]
    add('explicit_accidentals_across_octaves_and_reset',
        bool(re.search(r'[_^=][Gg]', intro_music))
        and ('=G' in intro_music or '=g' in intro_music),
        intro_music=intro_music)

    # Unsupported durations split into allowed pieces (C5 -> C4-C1, D10 -> D8-D2, rest z5 -> z4z1).
    add('unsupported_note_durations_split_with_ties',
        'C8-C' in native and 'D16-D4' in native,
        has_c5_tie='C8-C' in native, has_d10_tie='D16-D4' in native)
    add('unsupported_rest_duration_split',
        'z8z2' in native,
        verse_music=vocal_lines[1] if len(vocal_lines) > 1 else None)
    add('final_bar_appended_after_last_note',
        len(score.voices['Vocal'].bars) == len(source_parsed['bars']) + 1,
        source_bars=len(source_parsed['bars']), native_bars=len(score.voices['Vocal'].bars))

    # Sidecar content.
    add('sidecar_has_lyrics_alignment',
        len(sidecar.get('lyrics') or []) == 7
        and sum(len(g['tokens']) for g in sidecar['lyrics']) == len(src_events),
        groups=len(sidecar.get('lyrics') or []),
        tokens=sum(len(g['tokens']) for g in sidecar.get('lyrics') or []),
        events=len(src_events))
    add('sidecar_keeps_provenance_comments',
        any('أصل تجريبي' in c['text'] for c in sidecar.get('provenance_comments') or []),
        n_comments=len(sidecar.get('provenance_comments') or []))
    add('sidecar_sections_and_hashes',
        sidecar['native']['sections_by_bar'][0] == 'intro'
        and sidecar['native']['sections_by_bar'][-1] == 'outro'
        and len(sidecar['hashes']['native_sha256']) == 64
        and len(sidecar['hashes']['source_sha256']) == 64)
    add('sidecar_chords_free_and_ins_rests',
        sidecar['native']['chords_added'] is False
        and sidecar['native']['ins_notes_added'] is False
        and 'rests' in sidecar['native']['ins_strategy'])

    # Section labels: provenance comments never change the label; explicit syntax works.
    label_src = """X:1
T:Labels
M:4/4
L:1/16
Q:1/4=90
K:C
% verse
% أصل السطر 1 (chorus | ذروة): بطاقة
C4 D4 E4 F4 |
w: a b c d
% section: chorus
% source: outro | peak
G4 A4 B4 C4 |
w: e f g h
"""
    _, label_side = yue2_export.export_score(label_src)
    add('exporter_ignores_provenance_role_words',
        label_side['native']['sections_by_bar'][:2] == ['verse', 'chorus'],
        labels=label_side['native']['sections_by_bar'])
    add('exporter_accepts_explicit_section_syntax',
        yue2_export.section_label_from_comment('section: chorus') == 'chorus'
        and yue2_export.section_label_from_comment('قسم: ذروة') == 'chorus'
        and yue2_export.section_label_from_comment('source: chorus') is None)

    # Enharmonic octave boundaries must keep exact sounding MIDI pitch.
    boundary_src = """X:1
T:Boundary
M:4/4
L:1/16
Q:1/4=90
K:C#
B,4 C4 D4 E4 |
w: a b c d
"""
    boundary_native, _ = yue2_export.export_score(boundary_src)
    bscore = yue2_abc.parse(boundary_native)
    bsrc = abclib.read_abc(boundary_src, strict=True, require_lyrics=True)
    add('enharmonic_key_octave_boundary_preserved',
        [int(n[1]) for n in bscore.voices['Vocal'].notes]
        == [int(e['midi']) for e in bsrc['events']],
        got=[int(n[1]) for n in bscore.voices['Vocal'].notes],
        expected=[int(e['midi']) for e in bsrc['events']],
        body=boundary_native.splitlines()[8:])

    # Every native key and every MIDI pitch must round-trip exactly through export.
    bad_roundtrip = []
    for k in sorted(yue2_abc.KEYS):
        body = []
        for b in range(4):
            st = {}
            body.append(''.join(yue2_export._note_text(m, k, st) + '1'
                                for m in range(b * 32, (b + 1) * 32)))
        probe = ('X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=100\n'
                 'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
                 'V: Ins clef=treble name="Ins Melody" snm="Inst."\n'
                 f'K:{k}\n% verse\nV: Vocal\n' + '|'.join(body) + '|\n'
                 'V: Ins\nZ|Z|Z|Z|\n')
        got = [int(n[1]) for n in yue2_abc.parse(probe).voices['Vocal'].notes]
        if got != list(range(128)):
            bad_roundtrip.append(k)
    add('all_native_keys_all_midi_roundtrip', not bad_roundtrip, bad=bad_roundtrip)

    # ------------------------------------------------------------------
    # 3) check.py native mode
    # ------------------------------------------------------------------
    T = check.load_thresholds(ROOT / 'thresholds.json')
    rep = check.check_score(native, T, maqam='nahawand', native=None)
    add('check_auto_detects_native_and_accepts',
        rep['exit_code'] == 0 and rep['dialect'] == 'yue2-native'
        and rep['n_structural_errors'] == 0,
        exit_code=rep['exit_code'], dialect=rep['dialect'],
        errors=rep['structural_errors'][:3])
    add('check_native_keeps_vocal_analysis',
        rep.get('metrics', {}).get('n_notes') == len(src_events)
        and 'authenticity' not in rep
        and rep['maqam_note']['status'] == 'checked',
        n_metrics=(rep.get('metrics') or {}).get('n_notes'))
    work_rep = check.check_score(AUTHORING, T, maqam='nahawand', native=False,
                                 include_by_line=True)
    native_side_rep = check.check_score(native, T, maqam='nahawand', native=True,
                                        sidecar=sidecar, include_by_line=True)
    add('check_native_with_sidecar_matches_work_warnings',
        [w['code'] for w in native_side_rep['warnings']] == [w['code'] for w in work_rep['warnings']]
        and native_side_rep['line_group_source'] == 'sidecar'
        and native_side_rep['line_warnings_skipped'] is False,
        work=[w['code'] for w in work_rep['warnings']],
        native=[w['code'] for w in native_side_rep['warnings']])
    add('check_native_without_sidecar_skips_line_warnings',
        rep.get('line_group_source') == 'none'
        and rep.get('line_warnings_skipped') is True
        and not any(w['code'] in ('cadence_same_degree', 'line_register_flat',
                                  'adjacent_same_opening', 'line_starts_downbeat_share',
                                  'motif_repeat_unchanged')
                    for w in rep['warnings'])
        and any('sidecar' in m for m in rep.get('parser_warnings') or []),
        source=rep.get('line_group_source'), codes=[w['code'] for w in rep['warnings']])
    add('check_by_line_matches_line_count',
        len(work_rep.get('by_line') or []) == len(sidecar.get('lyrics') or []),
        n_by_line=len(work_rep.get('by_line') or []),
        n_lyrics=len(sidecar.get('lyrics') or []))

    # Native check must analyze exact sounding pitches for flat-heavy keys too.
    flat_key_ok = True
    flat_details = []
    for fk in ('Db', 'Gb', 'Cb', 'Abm', 'Ebm', 'Bbm'):
        src_fk = ('X:1\nT:Flat\nM:4/4\nL:1/16\nQ:1/4=90\n'
                  f'K:{fk}\nC4 D4 E4 F4 |\nw: a b c d\n')
        sp = abclib.read_abc(src_fk, strict=True, require_lyrics=True)
        if not sp.get('ok'):
            flat_key_ok = False
            flat_details.append((fk, 'source', sp.get('errors')))
            continue
        out_fk, _ = yue2_export.export_score(src_fk)
        fr = check.check_score(out_fk, T, native=True)
        official = [int(n[1]) for n in yue2_abc.parse(out_fk).voices['Vocal'].notes]
        expected = [int(e['midi']) for e in sp['events']]
        if fr['status'] != 'accepted' or official != expected:
            flat_key_ok = False
            flat_details.append((fk, expected, official, fr['structural_errors'][:2]))
    add('check_native_flat_keys_exact_pitches', flat_key_ok, details=flat_details)

    # Tied altered notes must keep their pitch even across a group boundary.
    tie_native = (
        'X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=80\n'
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n'
        '% verse\nV: Vocal\nC8 D8 E8 ^F8-|\nV: Ins\nZ|\n'
        '% verse\nV: Vocal\nF8 A8 B8 c8|\nV: Ins\nZ|\n'
        '% outro\nV: Vocal\nZ|\nV: Ins\nZ|\n'
    )
    tie_nv = yue2_check.validate_text(tie_native)
    tie_official = yue2_abc.parse(tie_native).voices['Vocal'].notes
    tie_analysis = check._parse_native_vocal(tie_native)
    tie_got = [(int(e['start']), int(e['midi']), int(e['dur']))
               for e in (tie_analysis.get('events') or [])]
    tie_expected = [(int(round(t * 8)), int(p), int(round(d * 8)))
                    for t, p, d in tie_official]
    add('check_native_tie_across_group_exact',
        tie_nv.get('ok') is True and tie_analysis.get('ok') is True
        and tie_got == tie_expected,
        errors=tie_nv.get('errors'), got=tie_got, expected=tie_expected,
        parse_errors=tie_analysis.get('errors'))

    # ------------------------------------------------------------------
    # 4) Negative dialect mutations
    # ------------------------------------------------------------------
    def expect_reject(label: str, bad_text: str, code: str | None = None):
        r = yue2_check.validate_text(bad_text)
        codes = [e['code'] for e in r.get('errors') or []]
        ok = not r.get('ok') and (code is None or code in codes)
        add('reject_' + label, ok, codes=codes[:6], message=(r.get('errors') or [{}])[0].get('message'))

    expect_reject('bom', '\ufeff' + native, 'bom')
    expect_reject('crlf', native.replace('\n', '\r\n'), 'crlf')
    expect_reject('blank_line', native[:-1] + '\n\n', 'blank_line')
    expect_reject('markdown_fence', '```abc\n' + native + '```\n', 'markdown_fence')
    expect_reject('nonempty_title', native.replace('T:\n', 'T:Title\n', 1), 'native_structure')
    expect_reject('lyrics_field', native.replace('% verse\n', '% verse\nw: x\n', 1), 'lyrics_field')
    bad_dur = re.sub(r'(?<=[A-Ga-gz])(?:1|2|3|4|6|8|12|16|24|32|48)(?!\d)', '5', native, count=1)
    expect_reject('unsupported_duration', bad_dur, 'native_structure')
    bad_section = native.replace('% verse\n', '% verse_1\n', 1)
    expect_reject('bad_section_label', bad_section, 'bad_section_label')
    final_not_z = native[::-1].replace('|Z'[::-1], '|z'[::-1], 1)[::-1]
    # The reverse trick can be confusing; replace the exact final Z bar directly.
    final_not_z = native[:native.rfind('Z|')] + 'z24|' + native[native.rfind('Z|') + 2:]
    expect_reject('final_not_Z', final_not_z, 'final_bar_not_Z')
    bad_ins_chord = native.replace('V: Ins\nZ|', 'V: Ins\n"C"z32|', 1)
    expect_reject('chord_in_ins', bad_ins_chord, 'native_structure')

    # More than 4 measures in a group: duplicate one silent bar group.
    small5 = (
        'X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=80\n'
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n'
        '% verse\nV: Vocal\nZ|Z|Z|Z|Z|\nV: Ins\nZ|Z|Z|Z|Z|\n'
        '% outro\nV: Vocal\nZ|\nV: Ins\nZ|\n'
    )
    expect_reject('more_than_four_measures', small5, 'native_structure')
    # Two music lines under one voice block.
    two_lines = (
        'X:1\nT:\nM:4/4\nL:1/32\nQ:1/4=80\n'
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"\n'
        'V: Ins clef=treble name="Ins Melody" snm="Inst."\nK:C\n'
        '% verse\nV: Vocal\nZ|\nZ|\nV: Ins\nZ|Z|\n'
        '% outro\nV: Vocal\nZ|\nV: Ins\nZ|\n'
    )
    expect_reject('multiple_music_lines_under_voice', two_lines, 'native_structure')

    bad_rep = check.check_score(bad_dur, T, native=True)
    add('check_reports_native_error_code',
        bad_rep['exit_code'] == 1
        and any(e['code'].startswith('yue2_') for e in bad_rep['structural_errors']),
        errors=bad_rep['structural_errors'][:3])

    # ------------------------------------------------------------------
    # 5) CLI + official helper
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        tmpd = Path(tmp)
        src = tmpd / 'work.abc'
        out = tmpd / 'score.abc'
        side = tmpd / 'score.sidecar.json'
        src.write_text(AUTHORING, encoding='utf-8')
        cp = subprocess.run([sys.executable, str(HERE / 'yue2_export.py'), str(src),
                             '-o', str(out), '--sidecar', str(side)],
                            capture_output=True, text=True, encoding='utf-8')
        add('cli_export_ok', cp.returncode == 0 and out.exists() and side.exists(),
            rc=cp.returncode, err=cp.stderr[-200:])
        out_text = out.read_text(encoding='utf-8') if out.exists() else ''
        add('cli_export_matches_library', out_text == native)
        cp2 = subprocess.run([sys.executable, str(HERE / 'yue2_check.py'), str(out), '--compact'],
                             capture_output=True, text=True, encoding='utf-8')
        js = None
        try:
            js = json.loads(cp2.stdout)
        except Exception:  # noqa: BLE001
            pass
        add('cli_check_ok', cp2.returncode == 0 and (js or {}).get('ok') is True,
            rc=cp2.returncode, err=cp2.stderr[-200:])
        # check.py on native with sidecar + by-line
        cp_general = subprocess.run([sys.executable, str(HERE / 'check.py'), str(out),
                                     '--sidecar', str(side), '--by-line', '--compact'],
                                    capture_output=True, text=True, encoding='utf-8')
        gj = None
        try:
            gj = json.loads(cp_general.stdout)
        except Exception:  # noqa: BLE001
            pass
        add('cli_check_native_sidecar_by_line',
            cp_general.returncode == 0 and gj is not None
            and gj.get('line_group_source') == 'sidecar'
            and len(gj.get('by_line') or []) > 0
            and 'bar_templates' in gj['by_line'][0],
            rc=cp_general.returncode,
            line_source=(gj or {}).get('line_group_source'))
        cp_noside = subprocess.run([sys.executable, str(HERE / 'check.py'), str(out),
                                    '--compact'],
                                   capture_output=True, text=True, encoding='utf-8')
        nsj = None
        try:
            nsj = json.loads(cp_noside.stdout)
        except Exception:  # noqa: BLE001
            pass
        add('cli_check_native_without_sidecar_skips_lines',
            cp_noside.returncode == 0 and nsj is not None
            and nsj.get('line_warnings_skipped') is True,
            rc=cp_noside.returncode,
            skipped=(nsj or {}).get('line_warnings_skipped'))
        # Raw-file hygiene must reject BOM/CRLF on disk (not only in-memory strings).
        for bad_name, bad_bytes in (
            ('bom_file', b'\xef\xbb\xbf' + native.encode('utf-8')),
            ('crlf_file', native.replace('\n', '\r\n').encode('utf-8')),
        ):
            bad_path = tmpd / f'{bad_name}.abc'
            bad_path.write_bytes(bad_bytes)
            bcp = subprocess.run([sys.executable, str(HERE / 'yue2_check.py'),
                                  str(bad_path), '--compact'],
                                 capture_output=True, text=True, encoding='utf-8')
            add(f'cli_rejects_{bad_name}', bcp.returncode == 1,
                rc=bcp.returncode, out=bcp.stdout[:120], err=bcp.stderr[-120:])
        if OFFICIAL_HELPER.exists():
            cp3 = subprocess.run([sys.executable, str(OFFICIAL_HELPER), 'inspect', str(out)],
                                 capture_output=True, text=True, encoding='utf-8')
            add('official_helper_accepts_cli', cp3.returncode == 0, err=cp3.stderr[-200:])
        else:
            add('official_helper_accepts_cli', True, skipped='helper not present')

    # ------------------------------------------------------------------
    # 9) two-voice authoring export (optional Ins notes, v0.11.0)
    # ------------------------------------------------------------------
    two_voice = """X:1
T:Two voice
M:4/4
L:1/32
Q:1/4=96
K:D
% section: intro
% provenance: instrument 0: intro before_line 1; card ip:test:001 (tier A, start 62) — bank
V: Vocal
Z|
V: Ins
C8D8E8F8|
% section: verse
% provenance: line 1: synthetic — free
V: Vocal
C8D8E8F8|
w: a b c d
V: Ins
Z|
"""
    try:
        native2, side2 = yue2_export.export_score(two_voice)
        nv2 = yue2_check.validate_text(native2)
        sc2 = yue2_abc.parse(native2)
        add('two_voice_export_valid_native', nv2.get('ok') is True, errors=nv2.get('errors'))
        add('two_voice_ins_notes_and_no_chords',
            len(sc2.voices['Ins'].notes) == 4
            and len(sc2.voices['Vocal'].notes) == 4
            and sc2.voices['Ins'].chords == []
            and len(sc2.voices['Vocal'].bars) == len(sc2.voices['Ins'].bars))
        nlines2 = native2.splitlines()
        voc_music = [nlines2[i].strip() for i in range(1, len(nlines2))
                     if nlines2[i - 1].strip() == 'V: Vocal']
        ins_music = [nlines2[i].strip() for i in range(1, len(nlines2))
                     if nlines2[i - 1].strip() == 'V: Ins']
        add('two_voice_final_bar_Z_both_voices',
            bool(voc_music) and voc_music[-1].endswith('Z|') and voc_music[-1].split('|')[-2] == 'Z'
            and bool(ins_music) and ins_music[-1].endswith('Z|') and ins_music[-1].split('|')[-2] == 'Z',
            vocal_last=voc_music[-1] if voc_music else None,
            ins_last=ins_music[-1] if ins_music else None)
        add('two_voice_sidecar_truthful',
            side2['native']['ins_notes_added'] is True
            and side2['native']['ins_summary']['n_notes'] == 4
            and len(side2['native']['ins_summary']['source_comments']) == 1)
        # negative authoring/Ins cases are rejected
        bad_cases = {
            'bar_mismatch': two_voice.replace('C8D8E8F8|\n% section: verse',
                                              'C8D8E8|\n% section: verse', 1),
            'chord_in_ins': two_voice.replace('V: Ins\nC8D8E8F8|',
                                              'V: Ins\n"C"C8D8E8F8|', 1),
            'malformed_ins': two_voice.replace('V: Ins\nC8D8E8F8|',
                                               'V: Ins\nQ8D8E8F8|', 1),
        }
        for name, bad_text in bad_cases.items():
            raised = False
            try:
                yue2_export.export_score(bad_text)
            except yue2_export.ExportError:
                raised = True
            add(f'two_voice_export_rejects_{name}', raised)
        # check.py rejects broken Ins in work mode
        gate_ok = check.check_score(two_voice, check.load_thresholds(ROOT / 'thresholds.json'),
                                    gate=True)['status'] == 'accepted'
        add('two_voice_work_gate_accepts_valid', gate_ok)
        bad_final = two_voice.replace('V: Ins\nZ|\n', 'V: Ins\nz32|\n')
        gb = check.check_score(bad_final, check.load_thresholds(ROOT / 'thresholds.json'),
                               gate=True)
        add('two_voice_work_gate_rejects_bad_final_z',
            gb['status'] == 'rejected'
            and any(e.get('code') == 'ins_final_bar_not_Z'
                    for e in gb.get('structural_errors') or []))
    except Exception as exc:  # noqa: BLE001
        add('two_voice_export_block', False, error=f'{type(exc).__name__}: {exc}')

    rep_out = {
        'version': 1, 'generator': 'scripts/test_yue2.py',
        'n_tests': len(tests), 'n_passed': sum(1 for t in tests if t['pass']),
        'pass': _all_ok(tests), 'tests': tests,
    }
    print(f"[test_yue2] {rep_out['n_passed']}/{rep_out['n_tests']} PASS")
    for t in tests:
        if not t['pass']:
            print('[test_yue2] FAIL:', t)
    return 0 if rep_out['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
