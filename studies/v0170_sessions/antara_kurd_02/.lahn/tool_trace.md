# Tool trace — 79 calls (2 probes), 83.81s tool time, 0 failed, span 52340.5s

**By script:** `check.py` 5 (0.20s) · `line_helper.py` 59 (0.34s) · `plan_assemble.py` 1 (1.78s) · `plan_compile.py` 1 (0.27s) · `plan_scaffold.py` 2 (0.94s) · `plan_worksheet.py` 1 (59.26s) · `retrieve.py` 4 (16.18s) · `review.py` 1 (3.96s) · `verify_provenance.py` 2 (0.70s) · `yue2_check.py` 2 (0.11s) · `yue2_export.py` 1 (0.07s)

| # | t+s | script | exit | time | flags | args |
|---:|---:|---|---:|---:|---|---|
| 1 | 0.0 | `plan_scaffold.py` | 0 | 0.56s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key Dm --bpm 80 --climax-line 25 --calm-line 23 --title مُحَلِّم --out plan.json --co... |
| 2 | 5.4 | `plan_scaffold.py` | 0 | 0.38s | --source --meter --key --bpm --climax-line --calm-line --title --out --compact | --source poem.txt --meter 4/4 --key Dm --bpm 80 --climax-line 25 --calm-line 23 --title مُحَلِّم --out plan.json --co... |
| 3 | 7.1 | `line_helper.py` | 0 | 0.01s | --help [probe] | --help |
| 4 | 7.3 | `line_helper.py` | 0 | 0.01s | --help [probe] | syllabify --help |
| 5 | 9.4 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ --json |
| 6 | 11.6 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ --json |
| 7 | 11.7 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... --json |
| 8 | 11.8 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ --json |
| 9 | 11.8 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... --json |
| 10 | 11.9 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text أَيْقَنْتُ أَنْ سَيَكُونُ عِنْدَ لِقَائِهِمْ --json |
| 11 | 12.0 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text ضَرْبٌ يَطِيرُ عَنِ الْفِرَاخِ الْجُثَّمِ... --json |
| 12 | 12.1 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text لَمَّا رَأَيْتُ الْقَوْمَ أَقْبَلَ جَمْعُهُمْ --json |
| 13 | 12.1 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text يَتَذَامَرُونَ كَرَرْتُ غَيْرَ مُذَمَّمِ... --json |
| 14 | 12.2 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَلَقَدْ هَمَمْتُ بِغَارَةٍ فِي لَيْلَةٍ --json |
| 15 | 12.3 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text سَوْدَاءَ حَالِكَةٍ كَلَوْنِ الْأَدْلَمِ... --json |
| 16 | 12.4 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text يَدْعُونَ عَنْتَرَ وَالرِّمَاحُ كَأَنَّهَا --json |
| 17 | 12.5 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text أَشْطَانُ بِئْرٍ فِي لَبَانِ الْأَدْهَمِ... --json |
| 18 | 12.5 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text كَيْفَ التَّقَدُّمُ وَالرِّمَاحُ كَأَنَّهَا --json |
| 19 | 12.6 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text بَرْقٌ تَلَأْلَأَ فِي السَّحَابِ الْأَرْكَمِ... --json |
| 20 | 12.7 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text كَيْفَ التَّقَدُّمُ وَالسُّيُوفُ كَأَنَّهَا --json |
| 21 | 12.8 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text غَوْغَاءُ جَرَادٍ فِي كَثِيبٍ أَهْيَمِ... --json |
| 22 | 12.9 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text فَإِذَا اشْتَكَى وَقْعَ الْقَنَا بِلَبَانِهِ --json |
| 23 | 12.9 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text أَدْنَيْتُهُ مِنْ سَلِّ عَضْبٍ مِخْذَمِ... --json |
| 24 | 13.0 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text مَا زِلْتُ أَرْمِيهِمْ بِغُرَّةِ وَجْهِهِ --json |
| 25 | 13.1 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَلَبَانِهِ حَتَّى تَسَرْبَلَ بِالدَّمِ... --json |
| 26 | 13.1 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text فَازْوَرَّ مِنْ وَقْعِ الْقَنَا بِلَبَانِهِ --json |
| 27 | 13.2 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَشَكَا إِلَيَّ بِعَبْرَةٍ وَتَحَمْحُمِ... --json |
| 28 | 13.3 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text لَوْ كَانَ يَدْرِي مَا الْمُحَاوَرَةُ اشْتَكَى --json |
| 29 | 13.4 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text وَلَكَانَ لَوْ عَلِمَ الْكَلَامَ مُكَلِّمِي... --json |
| 30 | 13.4 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا --json |
| 31 | 13.5 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... --json |
| 32 | 13.6 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا --json |
| 33 | 13.6 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... --json |
| 34 | 77.6 | `plan_worksheet.py` | 0 | 59.26s | --input --out --summary --brief --compact --instrument | --input lines.json --out worksheet.json --summary --brief --compact --instrument intro,interlude,outro,answer |
| 35 | 168.7 | `retrieve.py` | 0 | 6.54s | --need --brief --compact | --need {"type":"instrument","role":"intro","n_bars":2,"meter":"4/4","key":"Dm","tier... --brief --compact |
| 36 | 174.8 | `retrieve.py` | 0 | 2.65s | --need --brief --compact | --need {"type":"instrument","role":"interlude","max_bars":3,"meter":"4/4","key":"Dm"... --brief --compact |
| 37 | 177.7 | `retrieve.py` | 0 | 2.74s | --need --brief --compact | --need {"type":"instrument","role":"outro","max_bars":3,"meter":"4/4","key":"Dm","ti... --brief --compact |
| 38 | 182.3 | `retrieve.py` | 0 | 4.26s | --need --brief --compact | --need {"type":"instrument","role":"answer","max_bars":3,"meter":"4/4","key":"Dm","t... --brief --compact |
| 39 | 226.2 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ --json |
| 40 | 226.4 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... --json |
| 41 | 226.5 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَمُحَلِّمٌ يَسْعَوْنَ تَحْتَ لِوَائِهِمْ --json |
| 42 | 226.6 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَالْمَوْتُ تَحْتَ لِوَاءِ آلِ مُحَلِّمِ... --json |
| 43 | 226.7 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text أَيْقَنْتُ أَنْ سَيَكُونُ عِنْدَ لِقَائِهِمْ --json |
| 44 | 226.8 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text ضَرْبٌ يَطِيرُ عَنِ الْفِرَاخِ الْجُثَّمِ... --json |
| 45 | 226.9 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text لَمَّا رَأَيْتُ الْقَوْمَ أَقْبَلَ جَمْعُهُمْ --json |
| 46 | 227.0 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text يَتَذَامَرُونَ كَرَرْتُ غَيْرَ مُذَمَّمِ... --json |
| 47 | 227.1 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَلَقَدْ هَمَمْتُ بِغَارَةٍ فِي لَيْلَةٍ --json |
| 48 | 227.2 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text سَوْدَاءَ حَالِكَةٍ كَلَوْنِ الْأَدْلَمِ... --json |
| 49 | 227.3 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text يَدْعُونَ عَنْتَرَ وَالرِّمَاحُ كَأَنَّهَا --json |
| 50 | 227.4 | `line_helper.py` | 0 | 0.00s | --text --json | syllabify --text أَشْطَانُ بِئْرٍ فِي لَبَانِ الْأَدْهَمِ... --json |
| 51 | 227.5 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text كَيْفَ التَّقَدُّمُ وَالرِّمَاحُ كَأَنَّهَا --json |
| 52 | 227.6 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text بَرْقٌ تَلَأْلَأَ فِي السَّحَابِ الْأَرْكَمِ... --json |
| 53 | 227.7 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text كَيْفَ التَّقَدُّمُ وَالسُّيُوفُ كَأَنَّهَا --json |
| 54 | 227.8 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text غَوْغَاءُ جَرَادٍ فِي كَثِيبٍ أَهْيَمِ... --json |
| 55 | 228.0 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text فَإِذَا اشْتَكَى وَقْعَ الْقَنَا بِلَبَانِهِ --json |
| 56 | 228.1 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text أَدْنَيْتُهُ مِنْ سَلِّ عَضْبٍ مِخْذَمِ... --json |
| 57 | 228.3 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text مَا زِلْتُ أَرْمِيهِمْ بِغُرَّةِ وَجْهِهِ --json |
| 58 | 228.4 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَلَبَانِهِ حَتَّى تَسَرْبَلَ بِالدَّمِ... --json |
| 59 | 228.6 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text فَازْوَرَّ مِنْ وَقْعِ الْقَنَا بِلَبَانِهِ --json |
| 60 | 228.9 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَشَكَا إِلَيَّ بِعَبْرَةٍ وَتَحَمْحُمِ... --json |
| 61 | 229.1 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text لَوْ كَانَ يَدْرِي مَا الْمُحَاوَرَةُ اشْتَكَى --json |
| 62 | 229.3 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text وَلَكَانَ لَوْ عَلِمَ الْكَلَامَ مُكَلِّمِي... --json |
| 63 | 229.5 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا --json |
| 64 | 229.7 | `line_helper.py` | 0 | 0.01s | --text --json | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... --json |
| 65 | 229.9 | `line_helper.py` | 0 | 0.02s | --text --json | syllabify --text آسَيْتُهُ فِي كُلِّ أَمْرٍ نَابَنَا --json |
| 66 | 230.3 | `line_helper.py` | 0 | 0.02s | --text --json | syllabify --text هَلْ بَعْدَ أُسْوَةِ صَاحِبٍ مِنْ مَذْمَمِ... --json |
| 67 | 292.8 | `plan_assemble.py` | 0 | 1.78s | --plan --choices --out --compact | --plan plan.json --choices choices.json --out plan_002.json --compact |
| 68 | 295.1 | `plan_compile.py` | 0 | 0.27s | --plan --out --manifest --compact | --plan plan_002.json --out work.abc --manifest manifest.json --compact |
| 69 | 301.1 | `verify_provenance.py` | 0 | 0.27s | --work --plan --brief --compact | --work work.abc --plan plan_002.json --brief --compact |
| 70 | 301.3 | `check.py` | 0 | 0.02s | --gate --compact | work.abc --gate --compact |
| 71 | 311.1 | `check.py` | 0 | 0.03s | --compact --compare --by-line | work.abc --compact --compare --by-line |
| 72 | 323.4 | `yue2_export.py` | 0 | 0.07s | --sidecar | work.abc -o score.abc --sidecar score.sidecar.json |
| 73 | 323.6 | `yue2_check.py` | 0 | 0.08s | --compact | score.abc --compact |
| 74 | 323.9 | `check.py` | 0 | 0.06s | --gate --compact --sidecar --maqam | score.abc --gate --compact --sidecar score.sidecar.json --maqam Kurd |
| 75 | 52316.7 | `verify_provenance.py` | 0 | 0.43s | --work --plan --brief --compact | --work /tmp/v0170/antara_kurd_02//work.abc --plan /tmp/v0170/antara_kurd_02//plan_002.json --brief --compact |
| 76 | 52316.9 | `check.py` | 0 | 0.04s | --gate --compact | /tmp/v0170/antara_kurd_02//work.abc --gate --compact |
| 77 | 52317.2 | `check.py` | 0 | 0.05s | --gate --compact | /tmp/v0170/antara_kurd_02//score.abc --gate --compact |
| 78 | 52317.4 | `yue2_check.py` | 0 | 0.03s | --compact | /tmp/v0170/antara_kurd_02//score.abc --compact |
| 79 | 52340.5 | `review.py` | 0 | 3.96s | --work --score --sidecar --plan --out | --work /tmp/v0170/antara_kurd_02//work.abc --score /tmp/v0170/antara_kurd_02//score.abc --sidecar /tmp/v0170/antara_k... |

**Flags used:** `--bpm` ×2 · `--brief` ×7 · `--by-line` ×1 · `--calm-line` ×2 · `--choices` ×1 · `--climax-line` ×2 · `--compact` ×18 · `--compare` ×1 · `--gate` ×4 · `--help` ×2 · `--input` ×1 · `--instrument` ×1 · `--json` ×57 · `--key` ×2 · `--manifest` ×1 · `--maqam` ×1 · `--meter` ×2 · `--need` ×4 · `--out` ×6 · `--plan` ×5 · `--score` ×1 · `--sidecar` ×3 · `--source` ×2 · `--summary` ×1 · `--text` ×57 · `--title` ×2 · `--work` ×3
