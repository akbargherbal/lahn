#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yue2_check.py — strict validator for the YuE2 native two-voice ABC dialect.

The structural parser itself is the official stdlib-only helper vendored in
`yue2_abc.py` (MIT, see YUE2_ABC_LICENSE.txt). This wrapper adds the few
conditioning/hygiene rules that the structural parser intentionally leaves
open:

  * raw UTF-8/LF text: no BOM, CRLF, Markdown fences, blank lines or prose;
  * no `w:`/`W:` lyric fields and no arbitrary `%` directives/comments;
  * only exact native section-comment labels, and at least one label;
  * the last measure in BOTH voices must be written as a full-bar `Z` rest
    (the clean native stop signal).

Exit codes: 0 valid, 1 invalid, 2 unreadable input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import tool_trace  # noqa: E402

import yue2_abc  # noqa: E402

ALLOWED_LABELS = frozenset({
    'intro', 'verse', 'pre-chorus', 'chorus', 'bridge', 'interlude', 'outro',
})


def _err(code: str, message: str, **extra) -> dict:
    d = {'code': code, 'message': message}
    d.update(extra)
    return d


def looks_native(text: str) -> bool:
    """Cheap detection for check.py auto mode (exact native voice header)."""
    lines = text.splitlines()
    return ('V: Vocal clef=treble name="Vocal Melody" snm="Vocal"' in lines
            and 'V: Ins clef=treble name="Ins Melody" snm="Inst."' in lines)


def validate_text(text: str) -> dict:
    """Validate one raw native YuE2 ABC text. Does not read or write files."""
    errors: list[dict] = []
    warnings: list[dict] = []

    # --- file hygiene / wrappers -----------------------------------------
    if text.startswith('\ufeff'):
        errors.append(_err('bom', 'UTF-8 BOM is not allowed; write raw UTF-8'))
    if '\r' in text:
        errors.append(_err('crlf', 'Use LF line endings only'))
    lines = text.splitlines()
    if any(line.strip() == '' for line in lines):
        errors.append(_err('blank_line', 'Blank lines are not allowed'))
    for i, line in enumerate(lines, 1):
        if line.startswith('```'):
            errors.append(_err('markdown_fence', f'line {i}: Markdown fence is not allowed'))
        stripped = line.lstrip()
        if stripped.startswith(('w:', 'W:')):
            errors.append(_err('lyrics_field', f'line {i}: w:/W: lyric fields are not allowed in the native score'))
        if line.startswith('%%'):
            errors.append(_err('unsupported_field', f'line {i}: unsupported directive'))
        elif line.startswith('%'):
            if not line.startswith('% '):
                errors.append(_err('bad_directive', f'line {i}: only exact "% <section>" comments are allowed'))
            elif line[2:].strip() not in ALLOWED_LABELS:
                errors.append(_err('bad_section_label',
                                   f'line {i}: unsupported section label % {line[2:].strip()!r}',
                                   allowed=sorted(ALLOWED_LABELS)))
        if line.startswith(('I:', 'P:', 'R:')):
            errors.append(_err('unsupported_field', f'line {i}: unsupported field/directive'))

    labels = [line[2:].strip() for line in lines
              if line.startswith('% ') and line[2:].strip() in ALLOWED_LABELS]
    if not labels and not any(e['code'] in ('bad_section_label', 'bad_directive', 'markdown_fence')
                              for e in errors):
        errors.append(_err('missing_section_comment',
                           'At least one exact % section label is required'))

    # --- strict native parser -------------------------------------------
    score = None
    try:
        score = yue2_abc.parse(text)
    except yue2_abc.AbcError as exc:
        errors.append(_err('native_structure', str(exc)))
    except Exception as exc:  # noqa: BLE001
        errors.append(_err('native_structure', f'{type(exc).__name__}: {exc}'))

    summary = None
    if score is not None:
        # The parser accepts any final bar that balances the meter. Require the
        # clean native stop signal explicitly: final written bar == Z, no notes.
        last_line_by_voice: dict[str, int] = {}
        for idx, name in score.music_lines.items():
            last_line_by_voice[name] = idx
        for name in yue2_abc.VOICES:
            voice = score.voices[name]
            if not voice.bars:
                errors.append(_err('no_bars', f'{name}: no measures'))
                continue
            last_start, last_len, _last_meter = voice.bars[-1]
            last_end = last_start + last_len
            bad = [n for n in voice.notes if n[0] < last_end and n[0] + n[2] > last_start]
            if bad:
                errors.append(_err(
                    'final_bar_not_rest',
                    f'{name}: final bar must be a full-bar rest (Z|); '
                    f'found {len(bad)} sounding note(s) in it',
                ))
            li = last_line_by_voice.get(name)
            if li is None or li >= len(lines):
                errors.append(_err('final_bar_not_Z', f'{name}: no final music line found'))
            else:
                music = lines[li].strip()
                last_bar = music[:-1].split('|')[-1].strip() if music.endswith('|') else ''
                if last_bar != 'Z':
                    errors.append(_err(
                        'final_bar_not_Z',
                        f'{name}: final music bar must be written as Z (full-bar rest), '
                        f'got {last_bar!r}',
                    ))
        try:
            rep = yue2_abc.report(score)
            summary = {
                'bpm': rep['bpm'],
                'unit_length': rep['unit_length'],
                'duration_quarters': rep['duration_quarters'],
                'nominal_duration_seconds': rep['nominal_duration_seconds'],
                'voices': {k: {'notes': v['sounding_notes'], 'measures': v['measures'],
                               'chords': [[str(t), c] for t, c in v['chords']],
                               'keys': [[str(t), key] for t, key in v['keys']]}
                           for k, v in rep['voices'].items()},
                'section_labels': labels,
            }
        except Exception as exc:  # noqa: BLE001
            warnings.append(_err('summary_failed', f'could not build summary: {exc}'))

    return {
        'ok': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'summary': summary,
        'scope': ('native YuE2/SheetSage2 dialect check; not a claim about generated audio '
                  'or musical quality'),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Validate a native YuE2 two-voice ABC score')
    ap.add_argument('score', type=Path)
    ap.add_argument('--compact', action='store_true')
    ap.add_argument('--out', type=Path, default=None, help='also write the JSON report here')
    args = ap.parse_args(argv)
    try:
        # Read raw bytes so CRLF/BOM are visible to the hygiene checks.
        text = args.score.read_bytes().decode('utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        rep = {'ok': False, 'errors': [_err('file_unreadable', str(exc))],
               'warnings': [], 'summary': None}
        _emit(rep, args)
        return 2
    rep = validate_text(text)
    _emit(rep, args)
    return 0 if rep['ok'] else 1


def _emit(rep: dict, args) -> None:
    txt = json.dumps(rep, ensure_ascii=False, separators=(',', ':') if args.compact else None,
                     indent=None if args.compact else 1)
    if args.out:
        args.out.write_text(txt + '\n', encoding='utf-8')
    print(txt)


if __name__ == '__main__':
    raise SystemExit(tool_trace.run_cli(__file__, main))
