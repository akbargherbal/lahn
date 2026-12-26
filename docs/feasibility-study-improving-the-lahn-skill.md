# Feasibility study: improving the lahn skill

**Date:** 2026-12-26  
**Status:** draft for owner decision; no skill files changed  
**Base:** `main` at `2fae6e7`  
**Source:** `docs/feasibility-study-brief-improving-the-lahn-skill.md`

## 0. In plain words

I read the skill code, the bank data, the references and the saved test scores. I also ran small read-only checks outside the skill folders. I did not change the skill.

Here is the short version, item by item.

1. **Whole sung lines ready to reuse.** The references already contain 4,992 sung lines, and all of them can be read as complete melody units (notes, lengths and rests). They are not a separate kind of card yet. The main danger is that the agent could copy a whole reference line unchanged, because the old copy guard was removed.
2. **Search that understands the poetry.** The search does not currently use how many syllables a line has when picking a rhythm card, and it has no long/short syllable pattern. Adding it is possible, but a strict long/short filter would often find very few cards: there are 1,162 different patterns across 4,992 lines. A soft search experiment is the sensible next step.
3. **A short plan before writing, and a review after joining.** Much of this already exists: the blueprint cards hold sections, a climax and a calm point, and `check.py --compare` gives a whole-score comparison. What is missing is a short written plan for mood, climax and recurring motif before cutting, plus a deliberate pass over the joins afterwards. The price in tokens is modest.
4. **Remove hidden decisions and damage.** I found four concrete problems: saved card rests and entry positions are not carried into new scores; the "change from card" measure only says changed/not changed and lengths; many extra "tier C" phrase cards (from YouTube songs) count words as syllables and are returned by default; and the skill writes rests in a different style from the references. The skill file is also long and repeats tool details that live in the docs. These are worth fixing.
5. **Dataset-wide checks.** There is no permanent record of which cards were used across sessions, no automatic rejection of lines identical to a reference, and no cross-session variety control. In the five saved sample scores, several cards were reused in all five. Running one 8-line score produces roughly 4–12 thousand tokens of tool text (a token is a small word-piece the model reads; these are rough estimates); 1,000 scores would be about a few million tokens, before the model's own thinking and generation. A small local ledger experiment is the cheapest next step.
6. **Changing a melody from Nahawand to Kurd, Hijaz or Ajam.** The references are all minor-key melodies, while the maqam name is only a soft checker note. There is no conversion tool. A simple pitch remap changed 19% of notes for Kurd, 31% for Hijaz and 37% for Ajam, and changed many line endings. Writing directly in the target scale already worked in the five test poems. I recommend dropping automatic conversion for now; only run a listening test if the owner still wants it.

**Overall recommendation:** fix the concrete defects in item 4 first. Then run small, cheap experiments for items 2, 3, 5 and 1, with the owner listening and deciding at each checkpoint. Do not add a bigger bank or new checker metrics until those experiments show a benefit. Do not build automatic maqam conversion unless a listening test says it is worth it.

**Important limit:** passing the checker only means the file is structurally valid. It does not show that a melody is good. Every claim about musical quality still needs sample scores that the owner listens to and judges.

## 1. How I worked and what "measured" means

- Everything below was read or measured on `main` at `2fae6e7`; no skill code, bank or test was edited.
- Small experimental scripts were run under `/tmp/opencode` only.
- "Measured" means counted from the repository files or from a small repeatable script. "Expected" or "risk" means I reason it would happen but did not hear or prove it.
- Token numbers are **rough estimates** from character counts at about 4 characters per token. I did not run the model's real tokenizer. They are useful for comparing options, not for billing.
- No audio was generated or listened to in this study. Listening remains the final judge.

---

## 2. Item 1 — A shelf of whole sung lines

### Current state (measured)

- The 177 references contain **4,992 sung lines**: `docs/data-inventory.md:36` and `refs/intake_report.json` totals. Parsing every `refs/ref_*.abc` with `abclib.read_abc` gives 4,992 lyric groups, every one with notes: minimum 8, median 17, maximum 64 notes. Every line is usable as a melody-only unit by that count.
- After removing exact duplicates (same pitches, lengths, entry offset and internal rests), **4,969 lines remain**; 23 are extra copies of another line. Duplicates by pitches and lengths alone leave 21 duplicate groups.
- **Boundaries come from the sung line in the lyrics alignment**, not from musical bars: each line starts and ends where its words start and end in the reference. A line spans **2–31 bars, median 4 bars**. Most start inside a bar: **4,488 of 4,992** have a nonzero entry offset from the bar start; **2,544** contain at least one rest inside the line. The file `refs/README.md` explains that bars, meter and ties come from the reference ABC while notes and word alignment come from the dataset; the phrase windows are built separately in `scripts/intake.py:501-515` (2–4 lines).
- **Fit with current card types:** there is no whole-line card. `scripts/retrieve.py:61` lists the card types: blueprint, rhythm template, contour, phrase, motif, cadence, melisma, breath. Rhythm templates are **one bar** (`scripts/bank.py:575-633`); contour cards describe pitch movement, not a complete line with rests; phrase cards are **2–4 lines** (`scripts/bank.py:729-810`; 9,204 A phrases, all at least 4 bars when parsed, median 9 bars). A whole-line shelf would sit between contour and phrase.
- **Copy risk:** the old long-copy originality checker was removed in v0.2.2 (`docs/DECISIONS.md:25`, `CHANGELOG.md:26,36`). The current phrase cap is a per-request `used` list limit of 3 (`scripts/retrieve.py:64,1377-1379`), not a persistent or similarity check. `scripts/bank.py:1217` still contains an old note saying the checker prevents long copies, but that is stale. `verify_provenance.py` checks that the work file matches the plan (`scripts/verify_provenance.py:66-109`), not that the melody resembles a reference. A whole-line shelf would therefore make exact copy easy unless a guard is added.
- **Correction to the brief:** the brief says phrase excerpts are no longer than three bars. In the current repository, every one of the 9,204 tier A phrase cards parses to at least 4 bars (minimum 4, maximum 71, median 9). What is 2–4 is the number of lyric **lines** in a phrase excerpt, not the number of bars. See the disagreements section.

### Options

- **Do nothing.** Keep the current phrase, contour and rhythm cards. Effort zero; no new copy surface; no files change. The gap remains: the agent has no single-line complete melody card and must combine a one-bar rhythm and a contour itself.
- **Pilot shelf as a new card type (recommended experiment).** Extract lines into a separate file (for example `bank/lines.jsonl`), add a card type, and retrieve/adapt it with the existing phrase-style handle. Effort: medium; files likely `scripts/bank.py` (builder), `scripts/retrieve.py` (card type and scoring), `scripts/plan_compile.py` or `plan_worksheet.py` if it becomes selectable, tests and docs. Risk: large new copy surface, possible duplication with phrase cards, and adaptation still has to change the line to fit new syllables. Breakage: tests that assume the current card-type list, phrase budget tests, and any downstream script that iterates all card types.
- **Add single-line phrases instead.** Allow phrase cards with `n_lines: 1` and put the copy guard on them. Effort smaller than a new type; reuses phrase retrieval and `render_phrase_abc`, and avoids a new card type. Risk: phrase budget/per-request cap remains; phrase cards carry lyrics, so a lyric-less shelf would still need a variant; can break phrase line-count tests and assumptions (currently 2–4 lines). Files: `scripts/intake.py` or `scripts/bank.py`, retrieval/tests/docs.

### Cheapest experiment

Extract a small shelf of 20–50 lines outside the skill paths (no bank change). For two short poems, create blind pairs: current card-built lines versus lines adapted from the pilot shelf with matching syllable counts. The owner listens and says which sounds more natural and finished. Also count how many chosen shelf lines would be exact/near-exact copies without adaptation.

- **Success sign:** the owner prefers the shelf version in most pairs (or hears clearly better line flow), and the copy-guard prototype flags planted exact copies.
- **Failure sign:** no audible difference, awkward fits when syllable counts differ, or the owner cannot tell versions apart.

### Recommendation

**Experiment first.** The extraction is easy, but the value is musical and the copy risk is real. Build only a small pilot and listen before adding a permanent shelf.

---

## 3. Item 2 — Search that knows the poetry

### Current state (measured)

- **Syllable count does not steer rhythm choice.** The need accepts `n_syllables`, but the rhythm scorer only uses meter, bar note count, entry style and template richness (`scripts/retrieve.py:864-913`). At lines 908–910, `n_syllables` only adds an advice sentence; it does not change the score or filter. Running rhythm searches with `n_syllables` 5, 11, 14 and 22 returned the same five top cards: `rt:00889`, `rt:00965`, `rt:00992`, `rt:01026`, `rt:01027`. This confirms the brief.
- **No long/short syllable pattern in search.** I found no input field for long/short order in `retrieve.py`'s need handling or card features. The only long/short code is `abclib.syllable_weight`, a rough heuristic based on long vowels, sukun and shadda (`scripts/abclib.py:103-127`). `plan_worksheet.py:384,399` displays approximate weights for the input line and says they are a heuristic, not a gate. Card features store `n_syllables` for contours/phrases and `example_syllables` for some rhythm/motif/cadence cards, but no per-line long/short pattern.
- **Alignment quality:** `refs/intake_report.json` checks say all 177 references reparse, `w:` tokens equal merged notes, and notes match the dataset pitch order. Cross-checking with `abclib.syllabify_tokens`, **4,940 of 4,992 lines (99.0%)** have a token count equal to the recorded `n_syllables`. The 52 mismatches are concentrated in five references (113, 114, 143, 144, 145). Timing has more local noise: **345 lines (6.9%)** have notes flagged more than 2 seconds outside the line's alignment span (`notes_outside_span_2s`), totaling 1,460 notes; `max_dist_s` has median 0.218s and 90th percentile 1.465s. So syllable **counts** are good enough for broad search, while exact timing and individual syllable-to-note assignment have a small error rate.
- **Pattern coverage is limited.** Across the 4,992 lines there are only **1,162 distinct long/short patterns**; 261 lines have a pattern that appears only once, and only 340 patterns appear 5 or more times (covering 3,208 lines). Syllable counts are more concentrated: 16 distinct values from 7 to 29, with 2,986 lines at 14 syllables. A hard exact-pattern filter would often return one or zero candidates.
- **Cards and search are not shaped for line patterns.** Rhythm templates are one bar and do not have a line's syllable pattern. Contours and phrases are line-level or multi-line cards. So "search knows the poetry" is best attached to line-level cards or to phrase/contour features, or to a new whole-line card (item 1).
- **Five genuinely different candidates without ranking scores:** current default `top` is 4, and the allowed range is 3–5 (`scripts/retrieve.py:62`). Candidate selection is greedy with soft diversity penalties for same reference, same poem group and same diversity key (`scripts/retrieve.py:1330-1367`), but results are returned in score order with numeric `score` fields. It is diversity-aware, not a guarantee of five distinct musical choices, and scores are still shown.
- **Determinism:** running the same line query twice returned byte-identical output.

### Options

- **Do nothing.** Keep `n_syllables` as advice only and let the agent distribute syllables manually as `SKILL.md:130-132` says. Effort zero; no new risk; the known mismatch stays.
- **Add descriptive pattern fields and soft scoring, then return five unranked diverse candidates (recommended to test).** Store syllable count and a long/short pattern where the card is line-level (contour, phrase, or a pilot line card); rank with the pattern as a soft component, not a hard filter. Return five candidates chosen to differ by pattern/entry/shape/reference, and either hide numeric scores or replace them with reasons. Effort: medium; files `scripts/bank.py` or extraction, `scripts/retrieve.py`, `scripts/plan_worksheet.py`, tests and docs (`docs/المكتبي-والاسترجاع.md`, `SKILL.md` if adopted). Risks: the weight heuristic is not classical prosody; records from unvocalized text are unreliable; hiding scores changes the response format and tests; sparse patterns may still leave few good choices.
- **Hard exact long/short filter.** Effort small but risk high: 261 patterns are unique and cards would starve; alignment and heuristic errors become hard rejections. Not recommended.

### Cheapest experiment

Choose 20 new poem lines. For each, run current search and a prototype line-level search that uses syllable count and the long/short pattern as a soft feature (outside skill paths, using existing references). Compare how many candidates are returned, how different the top five are, and then make one or two short blind audio snippets to let the owner judge whether word stress and rhythm fit better.

- **Success sign:** for most lines (say 80% or more) the prototype returns five distinct candidates; the owner hears better word-stress/rhythm placement in the majority of sample pairs and does not reject the results.
- **Failure sign:** many rare patterns still return fewer than three candidates, or the owner hears no improvement or hears awkward stress.

### Recommendation

**Experiment first.** Add a soft pattern-aware search and unranked diverse candidates as a small test; do not add a hard long/short gate yet.

---

## 4. Item 3 — A short plan before cutting and a review after joining

### Current state (measured)

- **What already exists in blueprints:** there are 177 blueprint cards, one per reference. They contain 4–8 sections (median 6), each with role, energy, line range, pitch range, rest share and melisma rate; plus `peak_line`, `peak_pitch`, `peak_position_frac`, `calm_line`, `calm_mean_pitch`, breath statistics and line roles. See `scripts/bank.py:439-490` and the fields in `bank/blueprints.jsonl`. This already supplies a climax and a calm point and section shape.
- **What does not exist:** there is no `mood` field in the data: `refs/ref_001.json:10-11` says `mood: null` because the source dataset has no mood column; `scripts/intake.py:464-465` records the same. Blueprints do not contain a motif plan. The motif is a separate retrieval step (`SKILL.md:113-119`), and `plan_compile.py` can generate `motif_returns` provenance if the agent supplies return line numbers (`SKILL.md:72`).
- **Plan scaffold:** `plan_scaffold.py:78-140` builds a plan JSON from the poem with blank card fields, sections/roles and a duration estimate. It has no fields for a short mood sentence, chosen climax line or motif plan.
- **Whole-score review after joins:** `check.py --compare` already produces a named comparison report: section pitches, peak versus rest, adjacent line openings, literal motif repetition, cadence distribution, nominal duration, full range and an advisory prosody note (`scripts/check.py:918-990`; `SKILL.md:74,234`). It is advisory and does not change warnings or gates. Measured on one 8-line phase4b work score, `check.py --compare --compact` printed 7,540 characters versus 3,639 without compare. What is missing is a required step to read that report after assembly and deliberately adjust the joins, recording what was adjusted.
- **Token cost (measured sizes, rough tokens):** a blueprint search is 9,630 characters full and 2,578 characters with `--brief` (roughly 2.4k vs 0.6k tokens at 4 chars/token). One line need is 6,223 full vs 1,918 brief; one phrase need is 8,065 full vs 2,282 brief. Five phase4b retrieval logs are 36.2k compact characters each for an 8-line score (about 9k tokens). An 8-line `check --compare` output is about 7.5k characters (about 1.9k tokens). The short written plan itself would be small; its exact size was not measured.

### Options

- **Do nothing.** Continue using blueprint cards and optional `--compare`. Effort zero; no token increase; the agent may still skip thinking about joins and overall mood.
- **Add a short plan block and a required post-join review (recommended to test).** Put a short `plan` block in the plan JSON: one mood sentence, chosen climax line and calm line, motif card and return line numbers, plus intended breath at section joins. After compiling, read `check --compare` and `--by-line`, adjust joins on purpose, and record the adjustments in provenance. Effort: small–medium; files likely `scripts/plan_scaffold.py` (template fields), `SKILL.md` instructions, tests and maybe docs; no new checker metrics needed. Risk: more text/tokens and another step the agent may skip; need tests that it does not auto-choose music. Owner listening is the only proof of better flow.
- **Automatic planner.** A script that chooses mood, cards and joins. Effort high and it conflicts with the accepted decision that helpers are mechanical only and no auto plan builder (`docs/DECISIONS.md:24-25,35`); quality validation would be hard. Not recommended.

### Cheapest experiment

Use two or three short poems. Compare a current score with a score made following the short planning block and a deliberate post-join review using the existing brief blueprint and `--compare`. Keep the same poem and words; log the token difference. Make blind audio pairs for the owner.

- **Success sign:** the owner prefers the planned/reviewed version in most pairs (for example at least 3 of 4) and hears better climax, breathing or line joins; the review finds and fixes at least one real join problem.
- **Failure sign:** the owner hears no difference or prefers the current version, or the plan text has no effect on the resulting joins.

### Recommendation

**Experiment first.** This is cheap and builds on existing tools; adopt a small planning template only after the owner hears a benefit.

---

## 5. Item 4 — Removing what decides or damages behind the agent's back

### Current state (measured)

**a) Rests and entry position are not carried from cards.**
- Rhythm cards collect rest patterns and first-rest position (`scripts/bank.py:593-633`; features written at `scripts/bank.py:823-829`). Of 1,821 rhythm templates, **1,095** have a non-empty `typical_rest_patterns`; **156** have a nonzero `first_rest_mode_16`.
- `plan_compile.py` defaults `entry_rest_16` to 0 (`scripts/plan_compile.py:290-293`) and reads only the rhythm card's `features.template` (`scripts/plan_compile.py:301-344`); it never reads the rest features. Compiling with card `rt:00360` (first rest mode 2) produced `entry_rest_16: 0` and started notes at the bar start. Supplying `entry_rest_16: 2` explicitly did produce a leading rest, so the explicit path works; the automatic carry-over is missing.
- Contour cards have `entry_offset_16`/`gap_before_16` features (78% of contours have a nonzero gap before, median 8 sixteenths), but the compiler also reads only their `steps` (`scripts/plan_compile.py:355-402`).

**b) "Real change from the card" is not measured.**
- `_fit_effect` (`scripts/plan_compile.py:145-160`) returns mode, source length, target length, a changed boolean, and added/removed counts. It compares lists for equality but does not measure how far pitches, intervals or durations moved. A same-length completely unrelated rhythm list gives `changed: true, added: 0, removed: 0`. So a one-note touch and a wholesale rewrite look alike.
- When an explicit list is given beside a card, the component becomes `bank_adapted` and the line still becomes `full_bank` if any bank component exists (`scripts/plan_compile.py:317-326,372-381,454-462`). I reproduced the brief's observation: a plan citing `rt:00965` and a contour card but supplying an unrelated explicit rhythm gave `source: full_bank`, and `verify_provenance.py` passed with `full_bank_line_share: 1.0`. The verifier only checks the work file against recompilation of the plan (`scripts/verify_provenance.py:66-109`), not against the cited card's content.

**c) Tier C phrase excerpts are damaged and returned by default.**
- `bank/phrases_c.jsonl` has **5,626** tier C phrases. In **5,526**, `n_syllables == n_words`; 4,498 have no vowel marks at all in their text.
- Cause: `scripts/yt500_lyrics.py:232` calls `abclib.syllabify_tokens` on LRC words. `abclib.syllabify` (`scripts/abclib.py:58-100`) splits on Arabic vowel marks, so an unvocalized word becomes one token. Example `yt_ph:00001` has 13 words and "13 syllables"; its `w:` line contains whole words separated by `_`, not syllables.
- All 5,626 C phrases are marked `lyrics_trusted: true` and `synced_lyrics: true`. The tier rule accepts a C phrase if either flag is true (`scripts/retrieve.py:408-417`), and C is in the default allowed phrase tiers (`scripts/retrieve.py:67-76`). In 15 sample phrase needs (2–4 lines, 8–24 "syllables"), **12 of 15** returned a C card first and **13 of 15** exposed C cards; across returned candidates there were 53 C and 22 A cards. C cards can therefore crowd out A cards, especially when a caller asks for a syllable count equal to a word count.

**d) Rest writing is not standardised.**
- `line_helper._render_items` writes only lowercase rests (`z` or `zN`) and splits rests at bar boundaries (`scripts/line_helper.py:114-133`); it never writes uppercase `Z` multi-bar rests. The phase4b work files contain 115 lowercase rest tokens and 10 `Z2` tokens, while the references contain 10,157 lowercase `z` tokens and 1,088 uppercase `Z`/`ZN` tokens. `yue2_check.py:99-128` only requires the final bar of each voice to be a full-bar `Z`; there is no rule defining how all other rests should be written. So "standard rests" needs a chosen convention first.

**e) `SKILL.md` size and overlap.**
- `SKILL.md` is 236 lines, 22,096 characters, 3,107 words. Several tool descriptions and commands repeat material that also lives in `docs/`: the tool catalogue at `SKILL.md:47-80`, warning remedies at `SKILL.md:200-220`, and the final recap at `SKILL.md:234`. There are 14 mentions of `check.py`, 9 of `--compare`, 8 of `--by-line`, and 5 of `plan_compile`. Exact sentence duplication with docs is modest (about 20 long sentences share a 40-character run with docs), so most of the cut would be consolidation and trimming, not removing exact duplicate paragraphs.

### Options

- **Do nothing.** Leave all five issues. Effort zero; the defects remain and the C phrase noise stays in results.
- **Build the mechanical fixes (recommended).** Carry card rests and entry offsets automatically when the plan does not explicitly override them; record the explicit override. Replace the length-only change report with measurable differences (for example changed note count, duration share, interval change, and a similarity score), and stop calling an unrelated explicit rhythm `full_bank` without a clear note. Exclude unreliable tier C phrases by default (or hide them from syllable searches) until repaired; keep reliable C cards. Pick one rest convention and test it through `check.py` and `yue2_check.py`. Edit `SKILL.md` by replacing its long tool descriptions with short pointers to the docs, keeping the operational rules. Effort: small–medium overall; files `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `scripts/retrieve.py`, `scripts/line_helper.py`, maybe `scripts/bank.py`/tier build, `SKILL.md`, tests and docs. Risks: changing provenance expectations and existing test fixtures; changing rest tokens could break parser/export tests; excluding C could reduce phrase choices (but current C phrase quality is poor); trimming `SKILL.md` risks losing an instruction the agent needs.
- **Repair tier C phrases instead of excluding.** Effort high: needs reliable Arabic vocalization/syllable timing for unvocalized lyrics; risks adding wrong syllables. Better as a separate future project after the exclusion fix.
- **Full rewrite of provenance and bank schema.** High effort and high churn; unnecessary for the five issues above.

### Cheapest experiment

For each mechanical fix, add a targeted test and run the suite on a branch (outside this study): a card with a known leading rest and entry offset compiles with them carried; an explicit override is still respected and reported; a same-length unrelated replacement is visibly flagged in the change report; the 15 sample phrase needs no longer return C by default; every generated work file passes `check.py` and `yue2_check.py` with the chosen rest style. For `SKILL.md`, make a trimmed copy outside the skill path and have a fresh reader follow the quick route on one small poem, checking that no required command or rule disappears and measuring the size drop.

- **Success sign:** all targeted tests pass, the C phrase sample drops out of default results, the compiled rest/entry matches the card unless overridden, and the trimmed skill still completes a full score without missing steps.
- **Failure sign:** overrides or existing fixtures break, a parser/exporter rejects the new rest form, excluding C leaves too few phrase options for common needs, or the trimmed instructions cause a skipped step.

### Recommendation

**Build.** These are concrete, measured defects. Do the mechanical fixes first; they make later experiments trustworthy and cost less than the feature work.

---

## 6. Item 5 — Checking the dataset as a whole

### Current state (measured)

- **No persistent usage counter or cap.** The only usage state is the `used` list sent inside each request: `retrieve.py:377-394,674-690,1482-1484` builds `used_info` from that request only. The phrase cap of 3 is computed from that same request list (`retrieve.py:64,1377-1379`); the card fields `usage_limit_per_score` (`scripts/bank.py:806`, `scripts/yt500_lyrics.py:333`) are metadata, not counters. Nothing is written to disk across sessions. If a caller omits `used`, every cap starts fresh.
- **No identity rejection.** The long-copy/originality feature was removed entirely in v0.2.2 (`docs/DECISIONS.md:25`, `CHANGELOG.md:26,36`). There is no current code in `retrieve.py`, `check.py` or `verify_provenance.py` that compares a new score or line against `refs/` to reject identical lines. The old note in `scripts/bank.py:1217` is stale.
- **No cross-session variety control.** Retrieval is deterministic: the same query returns the same output, and there is no random seed or session memory in the skill. In the five saved phase4b retrieval logs, **58 unique cards were used 140 times** across five 8-line poems; eight cards appeared in all five (`br:08`, `cd:00079`, `rt:00992`, `rt:00978`, `rt:00988`, `rt:01020`, `rt:01047`, `ct:ref_144:L28`). All five phase4b work scores are in 4/4 and 8 lines; their BPM varied 76–104 and their maqams varied, so tempo/mood varied but meter and line count did not.
- **Cost of one score (measured output sizes; rough tokens):**
  - Existing benchmark for a 44-line poem: 44 separate brief retrieve calls took 30.51s with 44 bank loads and 67,187 bytes output; one-load brief retrieval took 5.34s and 84,324 bytes; full response file was 266,341 bytes; a 44-line worksheet with 3 queries per line took 8.85s and 156,929 bytes (`docs/BENCHMARK-v0.2.1.md`).
  - An 8-line phase4b score: retrieval log was about 36.2k compact characters (about 9k tokens at 4 chars/token), work ABC ~4.0k characters, check report ~13k characters, and `check --compare` output 7,540 characters. An 8-line brief retrieve batch took 9.94s and returned 16,530 characters (about 4.1k tokens).
  - One 8-line score therefore produces roughly **15–50k characters of tool output (about 4–12k tokens)** depending on brief/full settings, before the agent's own reasoning/generation and audio. Full payloads are roughly 3× the brief payloads in the benchmark.
- **Cost of 1,000 scores (extrapolated, not measured):** multiplying those outputs gives roughly **15–36 million characters (about 4–9 million tokens)** for 1,000 8-line scores with brief or compact retrieval, and about **84–266 million characters (about 21–66 million tokens)** if every 1,000 score is a 44-line full-payload run like the benchmark. Script-only time for 1,000 8-line one-load retrieval runs at the measured 8-need 9.94s each would be about 2.8 hours, before generation/listening; this is a linear extrapolation, not a benchmark. These figures exclude the model's own output tokens, audio generation and human review.

### Options

- **Do nothing.** Keep per-request `used` and trust the agent to choose variety. Effort zero; repeat cards and exact copies remain possible; cross-session state stays empty.
- **Lightweight local ledger + exact-copy guard + variety hints (recommended to test).** Add an optional workspace-local append-only JSONL log (outside read-only skill files, or under a project working folder) recording card/reference ids used per score/session, poem hash, meter, mood and BPM. Retrieval reads it when told to and applies caps or penalties; a small guard compares new lines against reference pitch/duration n-grams and rejects exact copies while allowing changes. Variety can be encouraged by passing the last sessions' used ids/meters/tempos and documenting a reasoned choice (not a dice roll). Effort: medium; new script or module plus `retrieve.py`/`verify_provenance.py` or a separate check script, `SKILL.md` and tests. Risks: install path/permissions (skill may be read-only), concurrent sessions, privacy of logs, caps starving the relatively small bank, and tension with "reasoned decisions, not random"; copy guard thresholds could reject legitimate short matches. Files likely: new `scripts/usage_log.py`/`copy_guard.py`, `scripts/retrieve.py`, maybe `scripts/check.py`/`verify_provenance.py`, `SKILL.md`, docs and tests.
- **Full stateful service (database, locks, quotas, audit).** Effort high; solves multi-user concurrency but overkill until a pilot shows the problem matters.

### Cheapest experiment

Run three independent sessions on the same input poem: one with the current stateless search, two with the local ledger and a simple cap/avoid list, using fresh copies of the workspace so each session starts independently. Also plant one line copied exactly from a reference to test the guard. Compare which cards/references repeat, whether a copied line is rejected, and how much the scores differ in card choices while still fitting the same words. If useful, make one blind audio pair for the owner.

- **Success sign:** the guard flags the planted exact copy and lets normal new lines pass; across the three sessions, no card exceeds the chosen cap and the repeated top cards drop; each score still compiles and passes `check.py`; the owner sees/hears variety that still fits the poem (differences are reasoned and recorded).
- **Failure sign:** the ledger does not change choices because deterministic scores still dominate, caps block good candidates and cause structural warnings, or the guard rejects legitimate lines; or the only way to vary is random dice.

### Recommendation

**Experiment first.** Test a local ledger, avoid list and exact-copy guard on three sessions before adding any permanent cap or service.

---

## 7. Item 6 — Maqam conversion

### Current state (measured)

- **All references are minor-key melodies, and maqam labels are prompt-only.** `docs/data-inventory.md:40,42` shows every `score_key` and ABC header is a minor key (`D:minor` 72, `D#:minor` 31, `G:minor` 28, etc.). The maqam tag split is Hijaz 49, Ajam 43, Kurd 43, Nahawand 42, but the same document's analysis at lines 46–75 finds the recorded notes all fit natural minor/Nahawand rather than their labelled maqam; `refs/ref_001.json:6` marks `source_maqam_label` as "prompt label only; unused in indexing". There is no maqam field in cards (`scripts/bank.py:1216`).
- **The skill's maqam guidance is deliberately soft.** `SKILL.md:41,212` says a note outside the requested maqam is an advisory note only; never reject a card or score, and do not ask the librarian about maqam. `check.py:36-40` hard-codes approximate 12-TET scale intervals for Ajam, Hijaz, Kurd and Nahawand; `maqam_note` (`scripts/check.py:110-156`) counts notes outside that scale and reports positions, but does not rewrite or reject (`docs/الفاحص-والعتبات.md:98`). There is no conversion code in the skill; only `check.py` uses `MAQAM_SCALES`. The non-skill experiment script `scripts/phase4b_compose.py:20-25` has its own `MAQAM_INTERVALS` and a `Scale` class used to generate five test poems directly in target scales.
- **What the code can convert now:** nothing. It can only flag out-of-scale notes after the agent writes them. Existing phase4b scores show direct writing in all four scales reached zero out-of-scale notes on the approximate scales, but that is a checker fact, not proof of good sound.
- **Prototype measurement (simple degree-map from Nahawand/minor to each target with the same tonic, across all 177 references; out-of-scale notes mapped to nearest target pitch):**
  - Kurd: **19.4% of notes changed** overall (median reference 20.1%); line-final notes changed in **578 of 4,992 lines (11.6%)**.
  - Hijaz: **30.8%** of notes changed (median 31.5%); line-final notes changed in **763 lines (15.3%)**.
  - Ajam: **36.7%** of notes changed (median 37.0%); line-final notes changed in **1,522 lines (30.5%)**.
  This was a simple pitch-class mapping, not a musical arrangement; it ignores ornament, cadence rules and phrase direction. It also changed many endings, which is why the brief expects the agent to repair endings. No listening was done.

### Options

- **Do nothing / write directly in the target maqam.** Keep the soft checker note and let the agent adapt or write within the target scale as phase4b did. Effort zero; no new conversion risk; references remain useful as rhythm/contour/cadence models while target-scale notes come from the requested scale. The limitation remains: references are not actual Kurd/Hijaz/Ajam melodies.
- **Small standalone conversion experiment (not integrated).** Write a temporary script outside skill paths that maps pitches from the reference minor scale to a target scale, flags changed line endings, and lets the agent repair a few endings by hand or with existing cadence cards; render one score per target and have the owner listen. Effort medium; files only experimental at first, or later `scripts/adapt` if approved. Risk: turning a large share of notes (19–37%) and endings (12–31%) changes the tune's character; a passing scale check does not prove the maqam sound; pitch spelling and accidentals need careful handling.
- **Integrated production converter.** Add conversion to `line_helper`, `plan_compile` or a new tool with scale-aware spelling, cadence repair rules and tests. Effort high; high risk of silently altering melodies behind the agent's back, which conflicts with the mechanical-helper rule (`docs/DECISIONS.md:7,35`) unless it is strictly opt-in and reports every change.

### Cheapest experiment

If the owner wants reuse of reference lines in other maqams, convert one short score (or two phrases) from Nahawand into each of Kurd, Hijaz and Ajam with the standalone prototype, repair the final note of each phrase to a target-scale ending, render simple audio previews, and ask the owner to judge whether each target sounds like a finished, distinct maqam and whether the melody is still pleasant.

- **Success sign:** the owner accepts most target samples as finished and distinct from the original minor version (and, where the owner has a reference feel for the targets, says they resemble that target); endings do not sound wrong.
- **Failure sign:** the owner hears it still as Nahawand/minor, hears wrong or unfinished endings, or prefers the original; or the number of changed notes/endings feels like rewriting the tune.

### Recommendation

**Dropped by owner decision (2026-12-26).** The agent already writes directly in Kurd, Ajam and Hijaz through the normal bank and checker (three of the five phase4b scores did this with 0 out-of-scale notes). Conversion was only ever about reusing reference melodies across maqams, not about the agent being able to deliver a non-Nahawand score. Keep the soft-scale check and direct writing; revisit only if listening shows direct writing sounds wrong.

---

## 8. Comparison table

| Item | Expected benefit | Effort | Risk | Confidence | Recommendation |
|---|---|---|---|---|---|
| 1. Shelf of whole sung lines | Complete one-line melodies available to adapt; may improve line flow | Medium | High copy risk; new card type and adaptation needed | Medium (counts high, musical benefit untested) | Experiment first with a small shelf |
| 2. Poetry-aware search | Better rhythm/word-stress fit; five different options without scalar ranking | Medium | Heuristic weights, sparse patterns, response-format churn | Medium | Experiment first with soft pattern search |
| 3. Short plan + post-join review | Better climax/breathing/joins with little extra token cost | Small–medium | Agent may skip it; benefit is musical and unproven | Medium–high on feasibility, low on quality proof | Experiment first |
| 4. Remove hidden/damaging behaviour | Fixes confirmed defects; trustworthy provenance, cleaner results, simpler skill | Small–medium | Test/fixture churn; rest-convention and trimming mistakes | High (defects measured) | Build |
| 5. Dataset-wide checks | Stops repeats and exact copies; measurable usage; controls cost | Medium | Cross-session storage, permissions, caps starving bank, concurrency | Medium | Experiment first with local ledger/guard |
| 6. Maqam conversion | Not needed: direct writing already works in all four maqams | Medium–high if built | Changes 19–37% of notes and many endings; quality unknown; scale check is not proof | High that direct writing passes the checker; quality untested | Dropped by owner decision |

## 9. Proposed order of work and owner checkpoints

This is an order for later work, not a plan to change the skill now.

1. **Fix item 4 first — mechanical fixes.** Carry card rests/entry, measure real change, exclude unreliable C phrases, choose a rest convention, trim `SKILL.md`. Run tests and reread changed docs.
   - **Checkpoint C0 (owner listens):** one before/after sample from an existing score to confirm the carried rests/entries did not make the joins worse; approve moving on. Mechanical tests still decide correctness.
2. **Items 2 + 3 experiments together.** Soft syllable/long-short search and a short plan/review on two or three poems. Use brief payloads; log sizes.
   - **Checkpoint C1 (owner listens and decides):** blind pairs from planned/reviewed and pattern-aware versions versus current; owner decides whether to build each feature.
3. **Item 5 pilot.** Local ledger, per-card/reference cap trial, exact-copy guard and avoid list across three independent sessions. Measure repetition and token/time cost.
   - **Checkpoint C2 (owner reviews and listens):** look at which cards differ across sessions and listen to one pair; approve cap values/log location or drop the idea.
4. **Item 1 pilot.** Only after the copy-guard decision, extract a small whole-line shelf and run the blind listening comparison.
   - **Checkpoint C3 (owner listens and decides):** shelf version versus current; approve building a permanent shelf or drop it.
5. **Item 6 is dropped.** The agent writes directly in the target maqam. Listening to the existing Kurd/Ajam/Hijaz phase4b scores stays a quality check, not a conversion project.
   - **Checkpoint C4 (owner listens and decides):** accept or drop conversion. Otherwise continue direct target-maqam writing.

At every checkpoint: a passing checker is not a quality result. The owner's listening answer decides whether to build, change or drop.

## 10. Where I disagree with the brief, and what I could not verify

### Disagreements and corrections to the brief

1. **Phrase excerpts are not limited to three bars.** The brief says "`phrase` excerpts are no longer than three bars." In the current repo, all 9,204 tier A phrase cards parse to at least 4 bars (median 9, max 71); what is 2–4 is the number of lyric lines in a phrase window (`scripts/intake.py:501-515`). If the zipped copy had a three-bar limit, it is not in this repository.
2. **The C phrase defect is worse than "syllable count equals word count" alone.** It is not only 5,526 of 5,626 counts; those cards also carry literal whole words in `w:` and are all marked trustworthy, so default phrase queries actively prefer them (12 of 15 sample top picks). Repair would need real vocalization/alignment, not a quick count tweak.
3. **Rest writing needs a defined target before calling a fix "standard".** References mix lowercase `z` and uppercase `Z`; the skill's own `yue2_check.py` only requires final `Z`; the generator only writes lowercase `z`. I agree it should be standardised, but the standard itself is a decision to make, not a bug with one obvious fix.
4. **Cross-session variety conflicts slightly with "reasoned decisions, not dice."** Any deterministic tool can be repeated; getting different scores requires either persistent memory of past sessions or explicit avoid lists from the agent, and the difference must still be justified in provenance. Do not treat randomness as the shortcut.

### Confirmed brief observations

- Rhythm template is one bar (`scripts/bank.py:575-633`) and `n_syllables` does not change rhythm results (confirmed with 5/11/14/22 returning identical cards).
- `plan_compile.py` does not carry card rests or entry positions automatically (confirmed with `rt:00360` and with an explicit override).
- An explicit unrelated rhythm beside a cited card still yields `full_bank` and `verify_provenance.py` passes (confirmed with a one-line test).
- Tier C syllable count equals word count in 5,526 of 5,626 and C cards are returned by default.
- Running the same query twice gives identical output.

### What I could not verify

- **Musical quality** of any proposed option, shelf, plan, search or conversion. No audio was heard or generated.
- **Real tokenizer counts and full model cost.** I measured characters/bytes and estimated tokens at 4 characters/token; model reasoning tokens, retries, audio/TTS and human listening time are excluded. The 1,000-score extrapolation is linear from small samples.
- **The correctness of the long/short weight heuristic** against classical Arabic prosody. I measured agreement with token counts and coverage; I did not have an expert judge the weights.
- **All alignment errors.** I measured count mismatch (52 lines) and notes far from the span (345 lines) and inspected flags; I did not manually audit every note-to-syllable assignment.
- **Whether the phase4b saved scores were produced with the final skill version exactly as it stands.** `scores/phase4b/README.md` notes they predate two monotony guards; they were used as measurement data, not as proof of current quality.
- **Concurrent/multi-user behavior of any future ledger.** Not tested; separate sessions were discussed conceptually only.
- **Owner's musical preferences and tolerance for changed endings.** Only the owner's listening can settle these.
