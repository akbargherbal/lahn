# Tool trace — 20 calls (1 probes), 81.51s tool time, 1 failed, span 328.2s

**By script:** `check.py` 4 (0.33s) · `plan_assemble.py` 4 (3.38s, 1 fail) · `plan_compile.py` 2 (1.07s) · `plan_scaffold.py` 2 (1.35s) · `plan_worksheet.py` 1 (66.26s) · `review.py` 1 (6.33s) · `verify_provenance.py` 3 (2.62s) · `yue2_check.py` 2 (0.09s) · `yue2_export.py` 1 (0.06s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.33s | --source --meter --key --bpm --climax-line --calm-line --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key Dm --bpm 76 --climax-line 18 --calm-line 1 --out plan_test.jso... |
| 2 | 5.5 | `plan_scaffold.py` | 0 | 1.02s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key D Kurd --bpm 72 --climax-line 18 --calm-line 1 --title وليل كموج البحر --out plan... |
| 3 | 82.9 | `plan_worksheet.py` | 0 | 66.26s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 4 | 196.7 | `plan_assemble.py` | 0 | 0.01s | --schema [probe] | --schema |
| 5 | 262.2 | `plan_assemble.py` | 1 | 0.88s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 6 | 272.0 | `plan_assemble.py` | 0 | 0.99s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 7 | 274.3 | `plan_compile.py` | 0 | 0.58s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 8 | 280.2 | `check.py` | 0 | 0.12s | --gate --compact | work.abc --gate --compact |
| 9 | 281.1 | `verify_provenance.py` | 0 | 1.14s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 10 | 289.1 | `plan_assemble.py` | 0 | 1.50s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 11 | 289.7 | `plan_compile.py` | 0 | 0.49s | --plan --out --manifest --compact --review | --plan plan_002.json --out work.abc --manifest manifest.json --compact --review |
| 12 | 290.3 | `verify_provenance.py` | 0 | 0.53s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 13 | 290.6 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 14 | 296.4 | `yue2_export.py` | 0 | 0.06s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 15 | 296.6 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 16 | 296.9 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 17 | 311.7 | `review.py` | 0 | 6.33s | --work --score --sidecar --plan --out --maqam | --work work.abc --score score.abc --sidecar score.sidecar.json --plan plan_002.json --out review.json --maqam Kurd |
| 18 | 327.3 | `verify_provenance.py` | 0 | 0.95s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 19 | 327.8 | `check.py` | 0 | 0.12s | --gate --compact | work.abc --gate --compact |
| 20 | 328.2 | `yue2_check.py` | 0 | 0.06s | --compact | score.abc --compact |

**Flags used:** `--bpm` ×2 · `--brief` ×4 · `--calm-line` ×2 · `--choices` ×3 · `--climax-line` ×2 · `--compact` ×17 · `--gate` ×4 · `--input` ×1 · `--instrument` ×1 · `--key` ×2 · `--manifest` ×2 · `--maqam` ×2 · `--meter` ×2 · `--out` ×9 · `--plan` ×9 · `--review` ×1 · `--schema` ×1 · `--score` ×1 · `--sidecar` ×3 · `--source` ×2 · `--summary` ×1 · `--title` ×1 · `--work` ×4

**Failed calls:**
- 262.2s `plan_assemble.py` exit 1: instrument[0] (intro, before_line 1, card ip:ref_077:001): meter mismatch: وزن البطاقة 2/4 لا يساوي وزن الخطة 4/4؛ لا تحويل وزن.

**Core scripts not seen:** `retrieve.py`
