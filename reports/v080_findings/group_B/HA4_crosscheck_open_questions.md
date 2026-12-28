# HA4 — Cross-check and open questions (session v0.8.0, group B)

**Session:** `ses_d46bd0f3effejy8P1EHqX7wgkn`, model `opencode/deepseek-v4.1-flash-free (low)`, 46 messages, 45 tool calls. **Scope:** this single session only. **Method:** re-check numbers and quotes used in HA1/HA2 (and HA3 where relevant) against `analysis/outputs_check.md`, `analysis/artifact_metrics.json`, and `analysis/slice.py`; `outputs.zip` used read-only for fact verification (file sizes, manifest hashes, `score.abc` tail). No raw-session dump; reasoning read only in bounded slices (`--reason 1500` cap per hot turn). Every claim is marked **observation** vs **inference**.

## 1) Numbers: `outputs_check.md` vs `artifact_metrics.json`

**Observation:** the two files agree on every row I spot-checked:

| metric | outputs_check §1 | artifact_metrics.json |
|---|---|---|
| BPM / key | 88.0 / F | summary.bpm 88.0, key F |
| lines / nominal duration | 44 / 272.73 | 44 / 272.73 |
| phrase lines / share | 44 / 1.0 | phrase_line_share 1.0, phrase_lines 44 |
| final line sources | {"phrase": 44} | {"phrase": 44} |
| phrase blocks / unique / reused | 16 / 16 / {} | 16 / 16 / {} |
| chorus sections identical | False | false |
| motif declared / match / all matching | 5 / True / [1,16,22,38,42] | 5; return_lines_all_match true; list identical |
| manifest motif_returns entries | 0 | 0 |
| explicit phrase edits | 0 | [] |
| repeated runs | 20/559 (w8), 12/555 (w12) | identical arrays |
| review advisory codes | 3 codes (downbeat share/run, trailing padding) | identical list |
| copy guard matches | 13 | 13 |
| trailing padding share / ticks | 0.2263 / 724 | 0.2263 / 724 |
| orphan tail bars | 16 / line-end 16 / mid 0 | 16 / 16 / 0 |
| melisma | 151 / 42 / 0.1126 / 0.1656 | identical; quartiles [0.333,0.583,0.8] |
| tool trace calls / review.py calls | 15 / 0 | 15 / 0 |
| score Ins: notes / bars / rest bars | 0 / 101 / 101 | 0 / 101 / 101 |
| refs with Ins notes | 0 of 177 | 0 of 177 |
| global max MIDI / lines / declared climax | 81 / [22,25,27,30,31] / 31 | identical; chorus_max=verse_max=81 |
| intro bars / first vocal onset | 10 / 0.0 s | 10 / 0.0 |
| chosen cards / mean lines / mean notes | 16 / 2.75 / 35.438 | identical |

**Result:** no numeric mismatch between `outputs_check.md` and `artifact_metrics.json` for this session.

**Observation (outputs.zip, read-only):** `manifest.json` lines 38 and 42 both carry `music_sha256=31bd55a1cbd68d1ae274d88ab4235cd1219074bc7e870a891fbd2d90fff81188` (HA1 H4 evidence — confirmed); `worksheet.json` = 332,821 bytes and `worksheet_summary.json` = 23,190 bytes and `choices.json` = 9,741 bytes (HA3 sizes — confirmed); `score.abc` ends with `Z|` in both `V: Vocal` and `V: Ins` (HA3 — confirmed); `score.sidecar.json` and `score.abc` are at the archive root per `MANIFEST.md` (HA3 — confirmed).

## 2) Session quotes re-checked via `slice.py`

Status key: `OK-exact` = literal substring found verbatim; `OK-prefix` = quoted text is an exact prefix of the visible slice; `NOT-VISIBLE` = reasoning beyond the ~1,500-char reading cap (message not fully readable under the cap); `MISMATCH` = citation does not match the visible evidence.

| seq | quote (≤300 chars) | status | notes |
|---|---|---|---|
| 8 | Core is phrase cards. We need use full phrase segments across consecutive lines. | OK-exact | HA2 R4 |
| 10 | We have many phrase candidates. Key challenge: use full phrase cards sequentially for each group. | OK-exact | HA1 H3 |
| 22 | Intro tag "single clean guitar \| close-mic'd, plate reverb, short decay" calm; long melisma 33 notes over "يا أيها المغتابنا" could be beautiful tarab. | OK-exact | HA2 R2 |
| 25 | Reuse ref_150:e67 for chorus2, same hook melody, at higher register. | OK-exact | HA1 H1 (reuse intent) |
| 25 | ...a 3-line phrase starting at line32 covering 32-34, combining chorus end and verse4 start, but that blurs section boundary. Avoid. | OK-exact | HA2 M3 |
| 25 | Wait the top3 full worksheet line29 phrase candidates didn't include ref_037:e59 or ref_041:e59, but partial top5 did. | OK-exact | HA2 M1 (first sentence) |
| 26 | ...start_midi values form good arcs. Let's choose final start_midi table: / ... climax line31 at A5 (81), global max 81, min 60 = 21 semitones. | OK-exact | HA1 H9 |
| 27 | final should probably resolve to tonic F. | OK-exact | HA2 M2 |
| 28 | ref_039:e87 ends on F (65) at start 65, perfect final cadence! / Choose ref_039:e87 instead for lines 43-44. | OK-exact | HA2 M2 |
| 29 | I mis-summed bars: 1142/16 = 71.375 bars ... at 88 beats/min = 194.7 sec, not 48.66. | OK-exact | HA2 M4 |
| 33 | Wait we switched chorus2 to ref_145:e17 + ref_038:e62, so no shared phrase. / Our chosen phrases already have motifs. | OK-exact | HA1 H1/H2 |
| 34 | This is a nice rising-then-hold motif, returns in lines 1, 16, 22, 38, 42. We can set plan.motif_card "mt:00727", motif_return_lines [1,16,22,38,42] | OK-prefix | HA1 H2 |
| 36 | Better use write tool with explicit JSON. | OK-exact | HA2 R4 |
| 41 | ...total_ticks_32 3200 vs earlier durs sum 1142? ... Maybe phrase durations got doubled? Let me not worry; duration_prior advisory. | OK-prefix (condensed with ellipsis) | HA2 M4 |
| 43 | Let me quickly verify score.abc has lyrics aligned, V/Ins, Z|. | OK-prefix | HA1 H7/H8 |
| 44 | Free-composition lines: none — all 44 lines use phrase cards | OK-exact | HA2 R4 (message text; 711 chars per messages.json) |

**Not visible within the reading cap (reasoning longer than ~1,500 chars; only the message head was readable):**
- seq 10 (~6,500 reasoning chars): HA1 H1 "Use same phrase for second chorus lines 29-32? Repeating the same chorus melody is desirable! ... we can reuse ref_150:e67? ... chorus returns."; HA1 H4 "Alternatively choose another 4-line hook for the second chorus to vary." and "The copy guard checked after writing; repetition of chorus welcomed."; HA2 M3 "outro repeats 41-42 as 43-44" and "does the plan allow same phrase card again? yes no limit." **Unverified** — treat HA1/HA2 wording here as potentially paraphrased; the visible head of seq 10 does not contain them.
- seq 23 (~15,000 reasoning chars): HA1 H6 Arabic warning quote `"لا تجعل كل النوتات الزائدة في آخر الشطر" ... We can vary.` **Unverified** — not in the visible head.
- seq 3 (~2,300 reasoning chars): HA1 H9 "the second chorus (29-32) is a natural peak." **Unverified** — visible head names climax candidates lines 39/44 and "chorus second occurrence", not this quote.

## 3) Mismatches and unsupported claims

1. **HA3 §2 S3 row:** "plan_worksheet.py ... 6 calls incl. 1 failure" — **mismatch.** `summary.json` `tool_counts` and `tool_calls.json` show 5 calls (seq 2 `--help`, seq 5 `--schema`, seq 6 exit 1, seq 10, seq 23), 1 failure.
2. **HA3 §3:** seq 6 exit 1 described as "inline Python failed to parse `worksheet_summary.json`" — **mismatch.** `tool_calls.json` seq 6 command reads `plan.json` and computes an energy dict; `worksheet_summary.json` (23,190 bytes) exists and is read at seq 7 (`head -c 1500`). Cause/file misattributed.
3. **HA3 §3:** "one full worksheet (332,821 bytes) was generated at seq 6" — **mismatch on attribution.** Size is correct, but seq 6 exited 1; the file predates seq 7 and was not produced by the failing call.
4. **HA3 §4 H1/H3:** "Worksheet consultation happened (seq 5–12, 6 calls)" — **mismatch.** Calls are at seq 2, 5, 6, 10, 23 (5 calls), not a contiguous 5–12 range and not 6.
5. **HA1 H5:** seq 28 quote "Durations total per line may not align to bars; compiler pads with rests/trailing? It wraps lines in bars and pads." — **unverified/mismatch risk.** Not found in seq 28 visible reasoning (tail truncated at the cap); the padding fact itself (trailing_padding_share=0.2263, orphans 16/16 line-end) is correct from `artifact_metrics.json` H5 — only the seq citation/quote is suspect.
6. **HA1 H9:** seq 3 "the second chorus (29-32) is a natural peak" — **unverified within cap** (see table).
7. **Coverage limit (not a mismatch):** HA2 R2/HA1 H8 claim "no assistant message mentions `Ins` or instrumental voicing" is based on bounded slices of hot turns, not a full-text search of all 41 assistant messages. Negative claim is sampling-limited.
8. **Delivery wording:** seq 44 (711 text chars per `messages.json`) cannot be quoted — `messages.json` is metadata-only and the raw session is off-limits to full dump. HA3 §4 already notes this.

**Inference:** none of the mismatches changes any HA1/HA2/HA3 verdict; they are citation/scoping slips. The artifact numbers and the verified quotes support the reported verdicts.

## 4) Top 5 quotes (verified via slice.py; seq + literal quote ≤300 chars)

1. seq 44: `Free-composition lines: none — all 44 lines use phrase cards` — anchors R4 refuted (all lines phrase cards).
2. seq 25: `Reuse ref_150:e67 for chorus2, same hook melody, at higher register.` — anchors H1 reuse intent (considered, not attempted; `reused_cards={}`).
3. seq 41: `Maybe phrase durations got doubled? Let me not worry; duration_prior advisory.` — anchors M4 unresolved duration confusion before delivery.
4. seq 26: `That yields chorus2 climax line31 at A5 (81), global max 81, min 60 = 21 semitones.` — anchors H9 per-line climax choice vs section register.
5. seq 8: `Core is phrase cards. We need use full phrase segments across consecutive lines.` — anchors R4 refuted and H3 refuted (agent worked from phrase cards despite scaffold lacking a phrase slot).

## 5) What this single session cannot establish

- **Listening / memorability (R3):** "memorable" or "hook-like" cannot be proved from card features (16 cards, mean energy up to 0.918, 3 candidates per chorus line) or trace; requires listening, which is out of scope and explicitly left open.
- **Other models or inputs:** one model (`deepseek-v4.1-flash-free`, low), one poem, one style prompt; nothing here generalizes to other sessions, models, inputs, or skill versions. R1 (model tendency) is not separable from skill wording from this trace alone.
- **Hidden intent:** reasoning was read only in bounded slices; long messages (seq 10 ~6,500 chars, seq 23 ~15,000 chars) exceed the per-message cap, so some quoted intents in HA1/HA2 could not be re-confirmed (see §2).
- **Musical hearing:** no audio exists in this package; the agent never performed a whole-score musical read (H7 confirmed: 0 `review.py`/full-check calls, head/tail peek only). Whether the score "works" musically is not established.
- **Causality of the anti-sameness text (H4):** undetermined — the agent discussed varying the second chorus but never cited the same-duration rule, and the full check was never run.
- **Counterfactuals:** allowing phrase-card reuse, adding an `Ins` melody, or changing the anti-sameness text are owner-direction items; this session does not test them.
- **Final delivery wording:** seq 44 text is not in the metadata-only files.

## 6) Observation vs inference

**Observations** above are verbatim slice substrings or artifact/code numbers with file refs. **Inferences** (verdicts, roles, root causes such as `skill`/`tool`/`agent`) belong to HA1–HA3; HA4 only flags where the evidence base for those inferences is incomplete: unverified seq-10/seq-23/seq-3 quotes, the HA3 call-count/seq-6 slips, and the coverage-limited negative claim about `Ins`. No musical beauty judgment is made anywhere here.
