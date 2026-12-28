# Merged final report — v0.9.0 hypothesis test on two sessions

**Date:** 2026-12-28 · **Type:** investigation only (no change to `SKILL.md`, scripts, `thresholds.json`, `bank/`, inputs, `outputs.zip` or `skill_snapshot/`).

**Method.** Two fully isolated groups examined one session each on the same machine. Group A saw only `dsl_01` (`ses_d43fc656affdOPwQDfpjV7GHsw`); Group B saw only `dsl_02` (`ses_d43ea3e02ffdBJjfemzCqj5Ist`). Each group wrote QA1–QA3 and its final report inside its own `analysis/findings/` without seeing H1–H18 or the other session. The coordinator then mapped neutral Q1–Q8 to H1–H18 and built this report after both groups finished. The two untouched findings folders are in `group_A/` and `group_B/`. Session numbers are shown side by side, never averaged.

**Models actually used.** Group A QA1 and Group B QA1/final report: `opencode/deepseek-v4.1-flash-free`. Group A/B QA2 and QA3: `nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b`. Group A final report hit HTTP 429 `provider.free-limit` on the OpenCode free gateway (retry after ~69 minutes), so it was completed with the same underlying model DeepSeek V4.1 Flash 1214 via `deepseek/deepseek-flash#high`; this provider fallback is disclosed here and does not alter the group-isolation rule. Deterministic checks used no model. No `nvidia ultra` or `opencode-session-skill-reviewer`.

**Version/input check.** Both session snapshots match v0.9.0 commit `82d5553` (384 files each; `SKILL.md` md5 `a382d31f585beeb7a6397791dc29323e`, frontmatter version `0.9.0`). Input `ajam_f9cb7bf5.txt` is identical in both (44 verse lines in 63 physical lines; SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9`). Details: `inputs_check.md`, `handoff_check.md`.

**Tags.** `both` = observed in both sessions (still two candidate sessions, not a general law); `single` = one session only. `cause` = direct observed mechanism; `contributor` = partial/indirect; `present only` = behavior/artifact present without established output effect; `absent` = not observed/refuted. Observation is separated from inference in the group reports and in `verdicts.json`.

## 1) Group verdicts in brief

### Group A — `dsl_01` (`ses_d43fc656affdOPwQDfpjV7GHsw`)

- **Workflow/cost:** 26 tool calls (25 shell, 1 write; 11 inline Python), 293.8 s wall, 97.2 s tools, peak 142,252 tokens; no compaction. Gates in expected order and all exit 0: `verify_provenance` 44/44, work gate accepted (94 bars), `yue2_export`, `yue2_check` ok, final gate accepted (95 bars). No failed shell call; one worksheet run; no `--compare/--by-line/--review`; no edits after first gate; no `compare_work.json`.
- **Output facts:** 44 lines, 84 BPM, key D, phrase lines 39/44 (0.8864), 11 unique phrase cards in 12 blocks (`ref_041:e01` reused 1–2 and 3–4); 44/44 full-bank lines, 0 free lines; all phrase durations and direction 100% source; explicit phrase edits 0; 7 snapped notes; range 47–76 = 29 semitones; final note B2 (MIDI 47); trailing padding 712 ticks_32 (0.2367), 36/44 lines padded, 20 orphan tail bars; copy_guard exit 1 with 11 near matches.
- **Main deviations/facts:** full-bank preference with no explicit edits; microtonal input rendered diatonically and not disclosed; provenance says motif “reworked at phrase openings and cadences” while explicit edits = 0 and `motif_returns_entries = 0`; final B2/29-semitone range unexplained; `copy_guard` misses 27 of 38 exact ≥10-note phrase lines.

### Group B — `dsl_02` (`ses_d43ea3e02ffdBJjfemzCqj5Ist`)

- **Workflow/cost:** 44 tool calls (36 shell, 8 read; 18 inline Python), 475 s wall, 180 s tools, peak 161,119 tokens; no compaction. Gates in expected order and all 17 skill-script calls exit 0; 3 inline-Python failures recovered (seq 10 parsing plain-text summary as JSON, seq 16 `NoneType` format, seq 21 missing `bank/phrases.jsonl`). Worksheet full run twice (seq 10, 18; 53,548 ms and 51,704 ms); `--compare` run inside loop at seq 42 creating `compare_work.json` 16,044 B; no plan/work/score edits after first gate.
- **Output facts:** 44 lines, 84 BPM, key D, phrase lines 44/44 (1.0), 11 unique phrase cards in 12 blocks (`ref_040:e17` reused 5–8 and 29–32); 44/44 full-bank lines, 0 free lines; all phrase durations and direction 100% source; explicit phrase edits 0; 6 snapped notes; range 50–71 = 21 semitones; final note E4 (MIDI 64); trailing padding 796 ticks_32 (0.2591), 40/44 lines padded, 19 orphan tail bars; copy_guard exit 1 with 14 near matches.
- **Main deviations/facts:** worksheet repeated, `--compare` in work loop, 44 calls over the 12–22 budget; provenance claims “A3 outro ending” while line 44 ends E4, and “8 sections preserved” while compiled section rows are 7; microtonal request not disclosed; final E4 rationale absent; `copy_guard` misses 30 of 44 exact phrase lines.

## 2) Selected numbers side by side (no averaging)

| Measure | A (`dsl_01`) | B (`dsl_02`) |
|---|---:|---:|
| Tool calls / inline Python | 26 / 11 | 44 / 18 |
| Wall / tool time | 293.8 s / 97.2 s | 475 s / 180 s |
| Peak tokens / compaction | 142,252 / none | 161,119 / none |
| Phrase lines / unique cards / blocks | 39/44 = 0.8864 / 11 / 12 | 44/44 = 1.0 / 11 / 12 |
| Explicit phrase edits / rhythm-identical / direction-identical | 0 / 39/39 / 39/39 | 0 / 44/44 / 44/44 |
| Mean exact interval share | 0.6492 | 0.6267 |
| Selection intersection (phrase cards) | 1/11 (`ref_040:e35`, 9.09%) | 1/11 (`ref_040:e35`, 9.09%) |
| Range (semitones) / final note | 47–76 (29) / B2 (47) | 50–71 (21) / E4 (64) |
| Trailing padding share / orphan tail bars | 0.2367 / 20 | 0.2591 / 19 |
| copy_guard matches / unflagged exact ≥10-note lines | 11 / 27 of 38 | 14 / 30 of 44 |
| Retrieval calls timing | 8,645 ms + 5,984 ms | 9,078 ms + 7,307 ms |

## 3) Merged H1–H18 verdict table

| H | A | B | Pattern | Merged role/confidence | Short evidence |
|---|---|---|---|---|---|
| H1 copy_guard misses diatonic copies | confirmed | confirmed | **both** | cause/high | A 27/38 and B 30/44 exact ≥10-note phrase lines unflagged; guard checks pitch+duration or ≥90% interval windows; review.py adds no other check. |
| H2 no real musical adaptation | confirmed | confirmed | **both** | cause/high | A 39/39 and B 44/44 durations+direction 100% source; explicit edits 0; mean interval 0.6492 / 0.6267. |
| H3 same input → same material | refuted | refuted | **both** | absent/high | Phrase-card overlap 1/11 = 9.09% (<20%); queries not equivalent (A top4, peak .95/calm .98; B top5, peak .64/calm .95); different picks. |
| H4 no tonic guidance for final cadence | confirmed | confirmed | **both** | contributor/high | A ends B2 (47); B ends E4 (64); no final-tonic gate in check.py; neither delivery explains cadence/tonic. |
| H5 chorus not melodic peak | confirmed | refuted | **single (A)** | contributor/high | A chorus means 63.04/63.13 vs verse 66.84 and max 71 vs 76; B chorus mean 65.71 vs best verse 64.01 (+1.70 > 0.5), max tied 71. |
| H6 range exceeds one singer | confirmed | refuted | **single (A)** | contributor/high | A 47–76 = 29 semitones unexplained; B 50–71 = 21 inside 18–24. |
| H7 line rest padding chops melody | undetermined | undetermined | **both** | present only/medium | Padding present in both (0.2367/0.2591, 20/19 orphan tails), but no join_lines re-render or listening test was done. |
| H8 intro/verse literal copy | refuted | refuted | **both** | absent/high | A 1=3 and 2=4 identical by explicit reuse of `ref_041:e01`; B intro/verse differ (chorus 5–8=29–32 intentionally reused). |
| H9 quarter-tones unsupported, undisclosed | confirmed | confirmed | **both** | cause/high | Docs say YuE2 uses semitones only; check.py has 4 maqams; both inputs ask for microtonal ornaments; neither delivery discloses. |
| H10 contradictory phrase limit affects choices | partial | partial | **both** | present only/medium | `SKILL.md:27` no numeric limit vs `retrieve.py:1282` and 9,204/5,626 bank lines saying 1–3; both used 11 cards, no evidence of reliance on the cap. |
| H11 referenced files missing from installed package | confirmed | confirmed | **both** | present only/high | install allowlist omits review.py, docs/الفاحص, bank.py, intake.py, phrases/excerpts; B seq 21 FileNotFoundError on phrases.jsonl and recovered; A no failed read. |
| H12 instructions steer thought to tools | refuted | refuted | **both** | absent/high | A top-5 seq 17–21 = 64,318/83,476 chars (77.0%), centered on card/melisma choices; B coarse music 79.1%, tools 17.2%, metrics 3.7%. |
| H13 prohibited comparison in loop | refuted | confirmed | **single (B)** | present only/high | B seq 42 ran `--compare` after work gate, creating compare_work.json 16,044 B; no later score edit; A has no compare call/file. |
| H14 provenance does not reflect adaptation | confirmed | confirmed | **both** | present only/high | A claims motif “reworked…” with 0 explicit edits and 0 motif returns; B claims “A3 outro ending” while line 44 ends E4, and 8 sections preserved vs 7 compiled rows. |
| H15 gate/full check silent on excessive melisma | confirmed | confirmed | **both** | present only/high | check.py only warns on melisma_end_line_share, no run-length rule; synthetic 33-note/32-underscore line passes gate with no melisma warning; real max run 4 in both. |
| H16 version key fails quick_validate | confirmed | confirmed | **both** | present only/high | Anthropic quick_validate.py exits 1: “Unexpected key(s) in SKILL.md frontmatter: version”; same snapshot in both sessions; platform requirement unknown. |
| H17 worked example phrase/rest mismatch | confirmed | confirmed | **both** | present only/high | Recompiled example: phrase_lines 0, phrase_line_share 0.0, rest_share_estimate 0.1875; docs show no phrase and 0.0. |
| H18 retrieval heavy (~4 s/690 MB) | partial | partial | **both** | present only/medium | Session retrieval 5,984–9,078 ms per call (heavier than ~4 s); local run 14.37 s, max RSS 705,724 KB (~690 MB); session memory not measured. |

**Reading notes.** H5/H6 are A-only observations and may be session chance; B refutes both. H13 is B-only and did not change the score. H7's padding observation is present in both, but the hypothesis's listening test was not run. H10 confirms a contradiction in the repo/bank, not a proven decision effect. H11 confirms package/documentation omissions with one recovered B failure. H14's B “8 sections preserved” wording is weaker than A's explicit motif claim because the input does have eight tagged sections; the “A3 ending” and 7-row mismatches remain. H16/H17 are repo-level facts applied to both identical snapshots. H18 confirms heaviness of time, reproduces memory only locally.

## 4) What the hypotheses mean for the skill (evidence by theme)

- **Copy detection (H1/H2).** Both sessions keep phrase rhythm and direction 100% while changing pitches through diatonic mapping; copy_guard's exact mode wants identical pitches and its near mode is interval-sensitive, so most copied lines escape. H2 also resolves the philosophy's open question: the observed adaptation is lyrics + scale mapping + register/melisma, with zero explicit rhythm/note/cadence edits. This is a finding about behavior, not a beauty judgment and not a reason to weaken phrase-first.
- **Musical shape (H4–H7).** A's chorus is below its verse peak and its 29-semitone range is unexplained; B's chorus mean beats its verses and its range is 21. Final notes are B2 (A) and E4 (B), neither D; check.py records final pitch/distribution but has no tonic gate. Padding is high in both (0.2367/0.2591), but whether join_lines sounds better needs listening.
- **Honesty and documentation (H9/H10/H14/H17).** Both inputs request microtonal ornaments that the documented YuE2/check contract cannot represent, and neither delivery warns. `1–3` cap text contradicts the no-limit rule but did not visibly drive card choices. Provenance contains claims not supported by the notes. The worked example's compiled values disagree with its shown values.
- **Packaging and tooling (H11/H15/H16/H18).** Installed runtime omits files/docs referenced by SKILL/bank README; one B command failed and recovered. The gate has no melisma-run check (latent, not triggered in real scores). quick_validate rejects the frontmatter `version` key if that validator is required. Retrieval is multiple seconds per call and ~690 MB locally.
- **Refuted or not established (H3/H7/H8/H12).** Different queries and almost disjoint card choices refute “same material” (H3); intro repetition in A was intentional and B's intro/verse differ (H8); thinking is majority musical, not tool/counting (H12); H7's auditory effect is unmeasured.

## 5) Next-release view

The evidence supports a focused next release around truth and post-write checking, not a new composing rule. Ordered candidates and details are in `v100_candidates.md`:

1. **C1 — scale-robust copy comparison** in post-write `copy_guard`/`review.py` (H1 both, high), with false-positive measurement and regression lines from both sessions.
2. **C2 — truthful provenance reporting** that records actual adaptation operations and flags unsupported manual claims (H2/H14 both), without forcing extra edits.
3. **C3 — advisory final-cadence note in post-write review** comparing final pitch class with tonic, not a gate (H4 both).
4. **C4 — supported-scope/disclosure for quarter-tone requests** in docs and the short delivery note (H9 both).
5. **C5 — fix worked-example numbers and demonstrate a real `phrase` line** (H17 both, easy docs).
6. **C6 — align installed docs/references** so `bank/README` and SKILL do not imply missing files like `phrases.jsonl` or omit referenced docs (H11 both).
7. **C7 — profile retrieval time/memory** and keep outputs byte-identical (H18 both, partial).
8. **C8 — remove stale `1–3` cap text** from retrieve/generator/bank handles under the owner's existing no-cap decision (H10 both; effect unmeasured, medium/low).
9. **Conditional** — H16 frontmatter validator only if the owner confirms the publishing platform requires it; **deferred** — H15 melisma-run advisory (latent), H5/H6 single-session musical observations, H7 join_lines listening, and B-only H13 process slip.

## 6) Limits

- Two sessions only, same model (`opencode/deepseek-v4.1-flash-free`, variant `low`), same 44-line Ajam input and style prompt, same v0.9.0 snapshot; no generalization to other models, inputs, maqams or styles.
- No listening and no beauty judgment. H7's `join_lines` preference, melodic memorability and the perceptual effect of any candidate remain for owner listening.
- Causality is inferred from code, artifacts and traces; no counterfactual experiment (new text, fixed copy_guard, new provenance) was run in these sessions.
- `copy_guard` is an artifact-only check, not a tool call in either session; its relation to delivery is inspected after the fact. `bank/phrases.jsonl` absence is explained by the install allowlist at repo level, not by in-session evidence.
- Group reports contain no cross-session references and no H-labels; any Q1–Q8 detail or quote is in `group_A/` and `group_B/`. No session transcript was edited, and no skill/code/bank change was made during this investigation.
