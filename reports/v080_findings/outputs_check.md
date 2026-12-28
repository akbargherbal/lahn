# فحص المخرجات — جلستا v0.8.0 (بلا قراءة جلسة)

**مصدر الأرقام:** `tools/artifact_checks.py` على مخرجات `dsl_01` (A) و`dsl_02` (B)؛ `artifact_metrics.json` هو الأصل الرقمي. لم يُقرأ نص الجلسة ولا التفكير.

## جدول موجز

| المقياس | A | B |
|---|---:|---:|
| BPM / key | 100.0 / D | 88.0 / F |
| lines / nominal duration (s) | 44 / 232.8 | 44 / 272.73 |
| phrase lines / share | 40 / 0.9090909090909091 | 44 / 1.0 |
| final line sources | {"phrase": 40, "parts": 4} | {"phrase": 44} |
| phrase blocks / unique cards / reused | 15 / 15 / {} | 16 / 16 / {} |
| chorus sections identical | False | False |
| motif declared / match / all matching | 7 / True / [5, 15, 19, 35, 36, 39, 44] | 5 / True / [1, 16, 22, 38, 42] |
| manifest motif_returns entries | 1 | 0 |
| explicit phrase edits lines | 0 | 0 |
| repeated runs 8 / 12 (windows, repeated) | 555,62; 551,53 | 559,20; 555,12 |
| review warning codes | ["line_starts_downbeat_share", "line_starts_downbeat_run", "melisma_end_dominant", "trailing_padding_high"] | ["line_starts_downbeat_share", "line_starts_downbeat_run", "trailing_padding_high"] |
| copy guard matches | 21 | 13 |
| trailing padding share / ticks | 0.2339 / 726 | 0.2263 / 724 |
| orphan tail bars total / line-end / mid | 16 / 16 / 0 | 16 / 16 / 0 |
| melisma total / lines / last-note / last-two | 147 / 35 / 0.2381 / 0.3605 | 151 / 42 / 0.1126 / 0.1656 |
| melisma relative quartiles | [0.375, 0.714, 0.938] | [0.333, 0.583, 0.8] |
| tool trace calls / review.py calls | 14 / 0 | 15 / 0 |
| score Ins notes / bars / rest bars | 0 / 98 / 98 | 0 / 101 / 101 |
| refs with Ins notes | {'refs_total': 177, 'refs_with_ins_notes': 0} | {'refs_total': 177, 'refs_with_ins_notes': 0} |
| sections mean/min/max | intro 1-2: 59.25/55/64; verse 3-4: 59.94/54/66; chorus 5-8: 68.12/59/76; verse 9-28: 64.72/50/73; chorus 29-32: 67.93/61/76; verse 33-42: 65.74/57/71; outro 43-44: 62.22/57/67 | intro 1-2: 64.11/60/69; verse 3-4: 68.44/62/76; chorus 5-8: 70.85/64/79; verse 9-28: 70.6/60/81; chorus 29-32: 74.35/62/81; verse 33-42: 68.58/60/74; outro 43-44: 68.41/64/74 |
| global max / lines / declared climax | 76 / [8, 30] / 27 | 81 / [22, 25, 27, 30, 31] / 31 |
| chorus max vs verse max | 76 vs 73 | 81 vs 81 |
| intro bars / first vocal onset s | 4 / 1.2 | 10 / 0.0 |
| style prompt instrument words | ['guitar', 'oud', 'rhythm', 'choir', 'backing vocals'] | ['guitar', 'oud', 'rhythm', 'choir', 'backing vocals'] |
| chosen cards / mean lines / mean notes | 15 / 2.667 / 35.0 | 16 / 2.75 / 35.438 |

## قراءة حتمية مختصرة

### A
- H1: 15 blocks / 15 unique cards / reused={}; chorus pairs identical=[False, False, False, False].
- H2: motif declared on 7 lines; all match in notes=True; other lines matching=[]; explicit phrase edits=0; manifest motif_returns=1.
- H3: scaffold has phrase slot=False; final sources={'phrase': 40, 'parts': 4}; phrase_line_share=0.9090909090909091.
- H4: repeated runs=[{'window_len': 8, 'windows': 555, 'repeated': 62}, {'window_len': 12, 'windows': 551, 'repeated': 53}]; review warnings=['line_starts_downbeat_share', 'line_starts_downbeat_run', 'melisma_end_dominant', 'trailing_padding_high'].
- H5: trailing_padding_share=0.2339; orphan bars=16 all at line end=16, mid=0.
- H6: melisma last note 0.2381, last two 0.3605, mean rel 0.655, quartiles [0.375, 0.714, 0.938].
- H7: review.py calls=0, full check calls=0, compile calls=2, assemble nonzero=[{'script': 'plan_assemble.py', 'exit': 1, 'args': '--plan work/plan.json --choices work/choices.json --out work/plan_002.json --compact'}].
- H8: Ins notes=0 of 98 bars; refs with Ins notes={'refs_total': 177, 'refs_with_ins_notes': 0}.
- H9: global max MIDI 76 at lines [8, 30] sections ['chorus']; declared climax 27 at global max=False; chorus max 76 vs verse max 73.
- R2: intro lines [1, 2] = 4 bars; first vocal onset 1.2 s; style instrument words ['guitar', 'oud', 'rhythm', 'choir', 'backing vocals'].
- R3: chosen cards 15, worksheet refrain phrase candidates [{'line': 5, 'phrase_candidates': 3}, {'line': 6, 'phrase_candidates': 3}, {'line': 7, 'phrase_candidates': 3}, {'line': 8, 'phrase_candidates': 3}, {'line': 29, 'phrase_candidates': 3}, {'line': 30, 'phrase_candidates': 3}, {'line': 31, 'phrase_candidates': 3}, {'line': 32, 'phrase_candidates': 3}]; memorable requires listening=True.
- R4: phrase_line_share=0.9090909090909091, full/partial/free=44/0/0.

### B
- H1: 16 blocks / 16 unique cards / reused={}; chorus pairs identical=[False, False, False, False].
- H2: motif declared on 5 lines; all match in notes=True; other lines matching=[]; explicit phrase edits=0; manifest motif_returns=0.
- H3: scaffold has phrase slot=False; final sources={'phrase': 44}; phrase_line_share=1.0.
- H4: repeated runs=[{'window_len': 8, 'windows': 559, 'repeated': 20}, {'window_len': 12, 'windows': 555, 'repeated': 12}]; review warnings=['line_starts_downbeat_share', 'line_starts_downbeat_run', 'trailing_padding_high'].
- H5: trailing_padding_share=0.2263; orphan bars=16 all at line end=16, mid=0.
- H6: melisma last note 0.1126, last two 0.1656, mean rel 0.567, quartiles [0.333, 0.583, 0.8].
- H7: review.py calls=0, full check calls=0, compile calls=1, assemble nonzero=[].
- H8: Ins notes=0 of 101 bars; refs with Ins notes={'refs_total': 177, 'refs_with_ins_notes': 0}.
- H9: global max MIDI 81 at lines [22, 25, 27, 30, 31] sections ['chorus', 'verse']; declared climax 31 at global max=True; chorus max 81 vs verse max 81.
- R2: intro lines [1, 2] = 10 bars; first vocal onset 0.0 s; style instrument words ['guitar', 'oud', 'rhythm', 'choir', 'backing vocals'].
- R3: chosen cards 16, worksheet refrain phrase candidates [{'line': 5, 'phrase_candidates': 3}, {'line': 6, 'phrase_candidates': 3}, {'line': 7, 'phrase_candidates': 3}, {'line': 8, 'phrase_candidates': 3}, {'line': 29, 'phrase_candidates': 3}, {'line': 30, 'phrase_candidates': 3}, {'line': 31, 'phrase_candidates': 3}, {'line': 32, 'phrase_candidates': 3}]; memorable requires listening=True.
- R4: phrase_line_share=1.0, full/partial/free=44/0/0.

## حدود

- لا حكم على الجمال أو «هل يعلق اللحن»؛ R3 يترك السماع مفتوحًا. القرارات والنوايا والسببية تُقرأ من الجلسة فقط في W5.
- أرقام Claude في `skill_critique.md` (مثل 99 و50 للتكرار) استعملت تعريفًا مختلفًا للتكرار؛ نعتمد هنا تعريف `interval_runs` أعلاه ونذكر الفرق.
