# Tool trace — 18 calls (1 probes), 84.08s tool time, 1 failed, span 301.9s

**By script:** `check.py` 3 (0.11s) · `plan_assemble.py` 2 (0.79s, 1 fail) · `plan_compile.py` 1 (0.46s) · `plan_scaffold.py` 2 (1.05s) · `plan_worksheet.py` 2 (56.74s) · `retrieve.py` 5 (24.42s) · `verify_provenance.py` 1 (0.45s) · `yue2_check.py` 1 (0.02s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.70s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key D kurd --bpm 88 --title معلقة عنترة --climax-line 20 --calm-line 1 --out plan.jso... |
| 2 | 3.5 | `plan_scaffold.py` | 0 | 0.35s | --source --meter --key --bpm --title --climax-line --calm-line --out --compact | --source poem.txt --meter 4/4 --key D kurd --bpm 88 --title معلقة عنترة --climax-line 20 --calm-line 1 --out plan.jso... |
| 3 | 11.4 | `retrieve.py` | 0 | 7.81s | --need --brief --out --compact | --need {"type":"blueprint","n_lines":28,"n_sections":5,"peak_position":0.72,"calm_po... --brief --out blueprint_brief... |
| 4 | 18.6 | `retrieve.py` | 0 | 6.98s | --need --brief --out --compact | --need {"type":"motif","n_notes":4,"shape":"rising","role":"peak","has_leap":true,"t... --brief --out motif_brief.jso... |
| 5 | 21.4 | `plan_worksheet.py` | 0 | 0.01s | --schema [probe] | --schema |
| 6 | 96.4 | `plan_worksheet.py` | 0 | 56.74s | --input --blueprint-brief --motif-brief --out --summary --brief --compact | --input lines.json --blueprint-brief blueprint_brief.json --motif-brief motif_brief.json --out worksheet.json --summa... |
| 7 | 224.9 | `retrieve.py` | 0 | 2.48s | --need --brief --out --compact | --need {"type":"instrument","role":"intro","tiers":"A,C","top":4} --brief --out instr_intro.json --compact |
| 8 | 231.7 | `retrieve.py` | 0 | 3.04s | --need --brief --out --compact | --need {"type":"instrument","role":"outro","tiers":"A,C","top":4} --brief --out instr_outro.json --compact |
| 9 | 236.0 | `retrieve.py` | 0 | 4.11s | --need --brief --out --compact | --need {"type":"instrument","role":"interlude","tiers":"A,C","top":4} --brief --out instr_interlude.json --compact |
| 10 | 278.2 | `plan_assemble.py` | 1 | 0.25s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 11 | 281.1 | `plan_assemble.py` | 0 | 0.54s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 12 | 283.9 | `plan_compile.py` | 0 | 0.46s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 13 | 286.9 | `verify_provenance.py` | 0 | 0.45s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 14 | 287.2 | `check.py` | 0 | 0.04s | --gate --compact | work.abc --gate --compact |
| 15 | 298.2 | `check.py` | 0 | 0.03s | --by-line --compare --compact --maqam | work.abc --by-line --compare --compact --maqam kurd |
| 16 | 301.6 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 17 | 301.7 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 18 | 301.9 | `check.py` | 0 | 0.04s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam kurd |

**Flags used:** `--blueprint-brief` ×1 · `--bpm` ×2 · `--brief` ×7 · `--by-line` ×1 · `--calm-line` ×2 · `--choices` ×2 · `--climax-line` ×2 · `--compact` ×16 · `--compare` ×1 · `--gate` ×2 · `--input` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×2 · `--meter` ×2 · `--motif-brief` ×1 · `--need` ×5 · `--out` ×11 · `--plan` ×4 · `--schema` ×1 · `--sidecar` ×2 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×1

**Failed calls:**
- 278.2s `plan_assemble.py` exit 1: instrument[1] (answer, after_line 18, card ip:ref_004:002): النغمة 16 MIDI 33 خارج المدى 40–96. عدّل start_midi أو الطبقة.
