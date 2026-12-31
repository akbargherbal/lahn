# Tool trace — 31 calls (2 probes), 143.62s tool time, 0 failed, span 903.1s

**By script:** `check.py` 6 (0.24s) · `line_helper.py` 3 (0.05s) · `plan_assemble.py` 3 (0.79s) · `plan_compile.py` 1 (0.29s) · `plan_scaffold.py` 2 (0.90s) · `plan_worksheet.py` 2 (82.66s) · `retrieve.py` 9 (57.86s) · `verify_provenance.py` 2 (0.72s) · `yue2_check.py` 2 (0.06s) · `yue2_export.py` 1 (0.04s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.32s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key Dm --bpm 76 --climax-line 19 --calm-line 3 --title وليل كموج ا... |
| 2 | 49.9 | `plan_worksheet.py` | 0 | 43.03s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 3 | 97.2 | `plan_scaffold.py` | 0 | 0.58s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source kurd_im_qais_night_wolf.txt --meter 4/4 --key D Kurd --bpm 76 --climax-line 19 --calm-line 3 --title وليل كم... |
| 4 | 141.0 | `plan_worksheet.py` | 0 | 39.63s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 5 | 182.9 | `retrieve.py` | 0 | 5.69s | --need --brief --compact --out | --need {"type":"instrument","role":"interlude","n_bars":4,"meter":"4/4","key":"D Kur... --brief --compact --out retri... |
| 6 | 183.0 | `retrieve.py` | 0 | 5.83s | --need --brief --compact --out | --need {"type":"instrument","role":"intro","n_bars":4,"meter":"4/4","key":"D Kurd","... --brief --compact --out retri... |
| 7 | 199.8 | `retrieve.py` | 0 | 9.41s | --need --out --compact | --need {"type":"instrument","role":"intro","n_bars":4,"meter":"4/4","key":"D Kurd","... --out retrieve_intro_full.jso... |
| 8 | 200.1 | `retrieve.py` | 0 | 9.68s | --need --out --compact | --need {"type":"instrument","role":"interlude","n_bars":4,"meter":"4/4","key":"D Kur... --out retrieve_interlude_full... |
| 9 | 200.1 | `retrieve.py` | 0 | 9.64s | --need --out --compact | --need {"type":"instrument","role":"outro","n_bars":4,"meter":"4/4","key":"D Kurd","... --out retrieve_outro_full.jso... |
| 10 | 200.3 | `retrieve.py` | 0 | 9.90s | --need --out --compact | --need {"type":"instrument","role":"answer","n_bars":2,"meter":"4/4","key":"D Kurd",... --out retrieve_answer_full.js... |
| 11 | 253.1 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text كِلَانَا إِذَا مَا نَالَ شَيْئًا أَفَاتَهُ --json |
| 12 | 253.1 | `line_helper.py` | 0 | 0.02s | --text --json | syllabify --text وَمَنْ يَحْتَرِثْ حَرْثِي وَحَرْثَكَ يَهْزَلِ... --json |
| 13 | 253.1 | `line_helper.py` | 0 | 0.02s | --text --json | syllabify --text وَلَيْلٍ كَمَوْجِ الْبَحْرِ أَرْخَى سُدُولَهُ --json |
| 14 | 301.1 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 15 | 355.2 | `retrieve.py` | 0 | 2.93s | --need --out --compact | --need {"type":"instrument","role":"intro","n_bars":4,"meter":"4/4","key":"D Kurd","... --out retrieve_intro_full.jso... |
| 16 | 357.8 | `retrieve.py` | 0 | 2.44s | --need --out --compact | --need {"type":"instrument","role":"interlude","n_bars":4,"meter":"4/4","key":"D Kur... --out retrieve_interlude_full... |
| 17 | 360.2 | `retrieve.py` | 0 | 2.35s | --need --out --compact | --need {"type":"instrument","role":"outro","n_bars":4,"meter":"4/4","key":"D Kurd","... --out retrieve_outro_full.jso... |
| 18 | 714.2 | `plan_assemble.py` | 0 | 0.00s | --schema [probe] | --schema |
| 19 | 857.9 | `plan_assemble.py` | 0 | 0.79s | --plan --choices --out | --plan plan.json --choices choices.json --out plan_002.json |
| 20 | 860.0 | `plan_compile.py` | 0 | 0.29s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 21 | 864.6 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 22 | 864.8 | `verify_provenance.py` | 0 | 0.31s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 23 | 868.5 | `check.py` | 0 | 0.02s | --compact | work.abc --compact |
| 24 | 877.9 | `yue2_export.py` | 0 | 0.04s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 25 | 880.4 | `yue2_check.py` | 0 | 0.04s | --compact | score.abc --compact |
| 26 | 880.5 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 27 | 885.3 | `check.py` | 0 | 0.03s | --compact --sidecar --maqam | score.abc --compact --sidecar score.sidecar.json --maqam Kurd |
| 28 | 902.6 | `verify_provenance.py` | 0 | 0.41s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 29 | 902.8 | `check.py` | 0 | 0.03s | --gate --compact | work.abc --gate --compact |
| 30 | 902.9 | `yue2_check.py` | 0 | 0.03s | --compact | score.abc --compact |
| 31 | 903.1 | `check.py` | 0 | 0.05s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |

**Flags used:** `--bpm` ×2 · `--brief` ×6 · `--calm-line` ×2 · `--choices` ×1 · `--climax-line` ×2 · `--compact` ×24 · `--gate` ×4 · `--input` ×2 · `--instrument` ×2 · `--json` ×3 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×3 · `--meter` ×2 · `--need` ×9 · `--out` ×15 · `--plan` ×4 · `--schema` ×2 · `--sidecar` ×4 · `--source` ×2 · `--summary` ×2 · `--text` ×3 · `--title` ×2 · `--work` ×2
