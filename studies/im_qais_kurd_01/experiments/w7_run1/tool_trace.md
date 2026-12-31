# Tool trace — 20 calls (0 probes), 19.65s tool time, 0 failed, span 297.1s

**By script:** `check.py` 4 (0.03s) · `plan_assemble.py` 2 (0.40s) · `plan_compile.py` 2 (0.23s) · `plan_scaffold.py` 1 (0.14s) · `plan_worksheet.py` 1 (12.95s) · `retrieve.py` 3 (4.76s) · `review.py` 1 (0.79s) · `verify_provenance.py` 3 (0.31s) · `yue2_check.py` 2 (0.01s) · `yue2_export.py` 1 (0.01s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.14s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 21 --calm-line 3 --title ألا أيها الليل الطويل --ou... |
| 2 | 18.9 | `plan_worksheet.py` | 0 | 12.95s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 33.5 | `retrieve.py` | 0 | 1.12s | --need --brief --compact --out | --need {"type":"phrase","role":"opening","energy":0.35,"n_lines":2,"n_syllables":14,... --brief --compact --out retri... |
| 4 | 39.2 | `retrieve.py` | 0 | 2.10s | --needs-file --brief --compact --out | --needs-file needs_phrases.jsonl --brief --compact --out retrieve_phrases.json |
| 5 | 178.9 | `retrieve.py` | 0 | 1.54s | --needs-file --out | --needs-file needs_inst.jsonl --out retrieve_inst.json |
| 6 | 242.2 | `plan_assemble.py` | 0 | 0.20s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 7 | 243.7 | `plan_compile.py` | 0 | 0.12s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 8 | 243.9 | `verify_provenance.py` | 0 | 0.10s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 9 | 243.9 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 10 | 261.4 | `plan_assemble.py` | 0 | 0.20s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 11 | 261.6 | `plan_compile.py` | 0 | 0.12s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 12 | 261.7 | `verify_provenance.py` | 0 | 0.11s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 13 | 261.8 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 14 | 263.7 | `yue2_export.py` | 0 | 0.01s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 15 | 263.8 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |
| 16 | 263.8 | `check.py` | 0 | 0.01s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 17 | 273.5 | `review.py` | 0 | 0.79s | --work --score --sidecar --plan --out | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json |
| 18 | 297.0 | `verify_provenance.py` | 0 | 0.11s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 19 | 297.1 | `check.py` | 0 | 0.01s | --gate --compact | work.abc --gate --compact |
| 20 | 297.1 | `yue2_check.py` | 0 | 0.01s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×1 · `--brief` ×6 · `--calm-line` ×1 · `--choices` ×2 · `--climax-line` ×1 · `--compact` ×17 · `--gate` ×4 · `--input` ×1 · `--instrument` ×1 · `--key` ×1 · `--manifest` ×2 · `--maqam` ×1 · `--meter` ×1 · `--need` ×1 · `--needs-file` ×2 · `--out` ×10 · `--plan` ×8 · `--score` ×1 · `--sidecar` ×3 · `--source` ×1 · `--summary` ×1 · `--title` ×1 · `--work` ×4
