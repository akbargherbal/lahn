# Tool trace — 21 calls (2 probes), 116.21s tool time, 2 failed, span 361.2s

**By script:** `check.py` 3 (0.14s) · `plan_assemble.py` 4 (1.45s, 2 fail) · `plan_compile.py` 1 (0.27s) · `plan_scaffold.py` 2 (1.05s) · `plan_worksheet.py` 2 (58.52s) · `retrieve.py` 5 (53.90s) · `verify_provenance.py` 2 (0.81s) · `yue2_check.py` 1 (0.02s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.64s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_982e3dca.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 24 --calm-line 28 --title تحت لواء آل محلم... |
| 2 | 4.3 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 3 | 7.7 | `plan_scaffold.py` | 0 | 0.41s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source work/poem.txt --meter 4/4 --key D Kurd --bpm 84 --climax-line 24 --calm-line 28 --title تحت لواء آل محلم --o... |
| 4 | 14.6 | `plan_worksheet.py` | 0 | 0.01s | --schema [probe] | --schema |
| 5 | 33.5 | `retrieve.py` | 0 | 12.96s | --need --brief --out --compact | --need {"type":"blueprint","n_lines":28,"n_sections":5,"peak_position":0.82,"calm_po... --brief --out work/blueprint_... |
| 6 | 34.1 | `retrieve.py` | 0 | 13.72s | --need --brief --compact | --need {"type":"instrument","role":"intro","tiers":"A,C","n_bars":2,"max_bars":4} --brief --compact |
| 7 | 42.7 | `retrieve.py` | 0 | 8.17s | --need --brief --compact | --need {"type":"instrument","role":"interlude","tiers":"A,C","n_bars":2,"max_bars":4} --brief --compact |
| 8 | 48.0 | `retrieve.py` | 0 | 14.00s | --need --brief --out --compact | --need {"type":"motif","n_notes":4,"shape":"rising","role":"peak","has_leap":true,"t... --brief --out work/motif_brie... |
| 9 | 48.2 | `retrieve.py` | 0 | 5.05s | --need --brief --compact | --need {"type":"instrument","role":"outro","tiers":"A,C","n_bars":2,"max_bars":4} --brief --compact |
| 10 | 136.0 | `plan_worksheet.py` | 0 | 58.52s | --input --blueprint-brief --motif-brief --out --summary --brief --compact | --input work/lines.json --blueprint-brief work/blueprint_brief.json --motif-brief work/motif_brief.json --out work/wo... |
| 11 | 332.5 | `plan_assemble.py` | 1 | 0.38s | --plan --choices --out --compact | --plan work/plan.json --choices work/choices.json --out work/plan_final.json --compact |
| 12 | 339.3 | `plan_assemble.py` | 1 | 0.55s | --plan --choices --out --compact | --plan work/plan.json --choices work/choices.json --out work/plan_final.json --compact |
| 13 | 346.5 | `plan_assemble.py` | 0 | 0.52s | --plan --choices --out --compact | --plan work/plan.json --choices work/choices.json --out work/plan_final.json --compact |
| 14 | 349.3 | `plan_compile.py` | 0 | 0.27s | --plan --out --manifest --compact | --plan work/plan_final.json --out work/work.abc --manifest work/manifest.json --compact |
| 15 | 349.6 | `verify_provenance.py` | 0 | 0.27s | --work --plan --brief --compact | --work work/work.abc --plan work/plan_final.json --brief --compact |
| 16 | 349.8 | `check.py` | 0 | 0.03s | --gate --compact | work/work.abc --gate --compact |
| 17 | 358.2 | `check.py` | 0 | 0.07s | --gate --compact | work/work.abc --gate --compact |
| 18 | 359.1 | `verify_provenance.py` | 0 | 0.54s | --work --plan --brief --compact | --work work/work.abc --plan work/plan_final.json --brief --compact |
| 19 | 361.0 | `yue2_export.py` | 0 | 0.04s | --sidecar | work/work.abc -o score.abc --sidecar score.sidecar.json |
| 20 | 361.1 | `yue2_check.py` | 0 | 0.02s | --compact | score.abc --compact |
| 21 | 361.2 | `check.py` | 0 | 0.04s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam kurd |

**Flags used:** `--blueprint-brief` ×1 · `--bpm` ×2 · `--brief` ×8 · `--calm-line` ×2 · `--choices` ×3 · `--climax-line` ×2 · `--compact` ×18 · `--gate` ×3 · `--input` ×1 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×2 · `--motif-brief` ×1 · `--need` ×5 · `--out` ×9 · `--plan` ×6 · `--schema` ×2 · `--sidecar` ×2 · `--source` ×2 · `--summary` ×1 · `--title` ×2 · `--work` ×2

**Failed calls:**
- 332.5s `plan_assemble.py` exit 1: line 21: عدد نوتات المقطع 0 من ref_138:e50 هو 14 لكن السطر يحتاج 15 (المقاطع 13 + المليسما 2). اضبط melisma.positions أو استعمل مصدرًا آخر.
- 339.3s `plan_assemble.py` exit 1: line 23: عدد نوتات المقطع 0 من ref_154:e13 هو 18 لكن السطر يحتاج 15 (المقاطع 13 + المليسما 2). اضبط melisma.positions أو استعمل مصدرًا آخر.
