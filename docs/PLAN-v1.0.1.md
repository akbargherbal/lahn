# Implementation Plan — 1.0.1: repair invented lyrics, hidden return cues, and missing breathing space

**Date:** 2027-01-01
**Status:** approved — in progress
**Base:** `main` at `38f63d4`; release branch `release/1.0.1`; version 1.0.1
**Source:** owner listening notes on the v0190 `hijaz_01` score (`ليت شعري`), `critic_notes_v0190.md`, and the diagnosis recorded on 2027-01-01.
**One sentence:** Stop the agent from inventing lyrics when none are given, show optional return cues for chorus/opening/returning sections even when the words differ, and make breathing space real in the compiled score without adding a quota or a new gate.

## 0. In plain words

The Malik bin al-Rayb score had three separate problems.

1. **The words were invented.** The input file had music notes and style notes, but no poem. The agent wrote its own 32-line file of `آ / لا` sounds. Because every line was different, the score had no repeated words and no return cue. This release says: if the input has no Arabic lyrics, stop and ask the owner for them. Never invent placeholder lyrics, and never copy words from a reference automatically. Sounding out `آ / لا` is not lyrics.
2. **The return cue was hidden.** The worksheet only offered to bring back an earlier phrase when the exact same words appeared again. If a chorus or opening section came back with different words, the sheet stayed silent. This release shows optional return opportunities for chorus, opening, and returning sections based on the song's own section labels. The agent still decides whether to reuse the earlier phrase or pick a new one; nothing is forced.
3. **The singing did not breathe.** The intro was one 4-bar card, which is only about 7.6 seconds at 63 BPM in 2/4, and the voice entered right after it. The `join_breaths` field was recorded in the manifest but produced no silence. This release makes an explicit `join_breaths` entry become real full-bar silence between lines in both voices, and allows a longer intro or interlude to be built from existing instrument cards. Because an older chained-block attempt (v0.18.0 W5) was never used by the agent, that part comes with ready-to-see longer options and a keep/revert check.

This release does not change the bank, the structural gate, thresholds, YuE2 output, either export layout, the optionality of instrument, or constraint 3. It adds no musical-quality gate, no instrument quota, no automatic rewrite, and no automatic copying of reference lyrics or melodies.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| Missing lyrics can be handled with a safe placeholder | **false** — `SKILL.md:19` says work alone and never ask, with no missing-lyrics rule; the agent invented `poem_vocalise.txt` with 32 unique `آ / لا` lines; the real input `hijaz_05ded404.abc` has notes/style only, no lyrics | W1 adds a narrow stop-and-ask exception and forbids invented or placeholder lyrics |
| The worksheet shows return cues for chorus/opening sections | **half** — `plan_worksheet.py:582-591` and `831-874` build `repeat_groups` only from exact normalized lyric lines; `877-959` matches only exact ordered normalized lyric spans. `hijaz_01` had `repeat_groups=0` and 0 reuse options, while the other five v0190 sessions had 4–8 repeat groups and 48–72 reuse options | W2 adds display-only return opportunities from chorus/opening/returning sections without exact lyric repeats |
| Section labels that could guide a return are already present | **true** — `plan_scaffold.py:32-45` maps `chorus`→`hook`, `intro`→`opening`, etc.; `hijaz_01` had `[chorus]`, `[verse]`, `[outro]` tags | W2 reads existing literal section/role labels; it does not rename or invent sections |
| The blank/breath field already creates breathing space | **false** — `plan_compile.py:1770-1775` only validates and records `plan.join_breaths`; `docs/skill/مرجع-الأدوات.md:96` says `plan` does not change music; `hijaz_01` had `join_breaths=[]` and 0 entry rests on all 32 lines | W3 makes explicit `join_breaths` entries produce real full-bar rests in both voices |
| Instrument cards can already make a longer intro or interlude | **half** — cards are 1–4 bars (`SKILL.md:29`, `docs/skill/بطاقات-البنك.md:72`, `docs/skill/مرجع-الأدوات.md:113`) and the compiler allows one block per insertion slot (`plan_compile.py:513-547`); the `hijaz_01` intro was 4 bars = 7.6 s at 2/4 63 BPM | W4 allows ordered existing cards in one slot and shows ready longer intro/interlude options in the worksheet |
| Re-adding chained blocks alone will work | **false** — v0.18.0 W5 added chained blocks and a doc sentence; two agent replays used zero chained slots, so it was reverted (`docs/archive/PLAN-v0.18.0.md:124-131`) | W4 does not repeat the bare W5 change; it adds visible ready longer options and a replay pass/fail with revert rule |
| Reference lyrics are available and can replace missing input lyrics | **out of scope** — real lyrics for track `05ded404` exist in `refs/ref_075.abc` / `refs/ref_075.json` (28 lines, 392 syllables), and the agent never called `retrieve.py`; automatic copying is forbidden by owner scope | W1 stops and asks the owner; no automatic reference-lyric copy |
| A new gate, bank edit, or quota is needed | **out of scope** — these are separate owner decisions | No bank, gate, threshold, YuE2, quota, or accompaniment-under-vocals change |

## 2. Decisions to approve

1. **Stop and ask only when lyrics are missing.** Add one narrow exception to the no-questions rule in `SKILL.md:19`, `docs/skill/دليل-الكتابة.md:39`, and `docs/ai_agent_workflow.md`: if the request and its files contain no Arabic lyric lines (for example a notes-only ABC file or a style-only prompt), stop before scaffolding or writing a score and ask the owner for the lyrics. Never write a substitute poem, vocalise, `آ / لا`, or other placeholder; never auto-copy lyrics from refs. Once lyrics exist, work alone as before.
2. **Show return opportunities from section structure; the agent chooses.** Keep exact-lyric `repeat_groups` behavior unchanged. Add read-only return opportunities when a section/role is chorus/hook, opening/intro, or a section label that returns later (for example a second `chorus` or repeated `verse`), even if the words are different. Offer compatible earlier whole cards as optional candidates beside new-card options. No forced return, no renamed/invented sections, no automatic lyric or melody copying, and choosing a new card stays equally valid.
3. **Make breathing real, without repeating the unused W5 change.** Make explicit `plan.join_breaths` entries produce real full-bar silence in both voices between lines (optional, no automatic placement, no quota, no gate). Allow longer intros/interludes from existing instrument cards by (a) accepting ordered blocks in one insertion slot and (b) showing ready 5–8 bar chain options in the worksheet instrument section. Keep the longer-block part only if deterministic tests pass and agent replay actually uses it; if the agent ignores it as in W5, revert that part and keep the real breaths.
4. **Keep all musical and structural boundaries unchanged.** No bank/refs content edit, no threshold or structural-gate change, no new musical-quality gate, no YuE2 format or export-layout change, no instrument quota or fixed intro length, no accompaniment under vocals (constraint 3 stays closed), no automatic filling of `choices.json` or `plan.json`. Phrase-first material, full-bank unit, scale-aware mapping, post-write review separation, and the v0.19.0/v1.0.0 stop point stay untouched.

## 3. Base state

Measured on 2027-01-01 on `main` at `38f63d4`:

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **68 OK** (202.579 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **179 OK (skipped=1)** (604.399 s).
- Case evidence (`hijaz_01`, kept outside the repo in `/tmp/opencode/v0190/hijaz_01/`): input `hijaz_05ded404.abc` (2/4, Cm, 63 BPM, notes/style only, no lyrics); agent-created `poem_vocalise.txt` has 32 unique `آ / لا` lines; worksheet has `repeat_groups=[]`; all 32 lines have `entry_rest_16: 0`; 7 instrument blocks (18 bars: 4, 2, 1, 4, 4, 1, 2); intro 4 bars = 7.6 s; 144 bars, nominal 272.38 s, gate accepted.
- Other five v0190 worksheets: `repeat_groups` 4–8, reuse options 48–72 each; the defect was silent whenever exact lyric repeats happened to exist.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No missing-lyrics rule; no-ask rule has no exception | `SKILL.md:19`, `docs/skill/دليل-الكتابة.md:39`, `docs/ai_agent_workflow.md:54,179`; `scripts/plan_scaffold.py:126` only has a generic empty-Arabic error | Agent invents a poem (`poem_vocalise.txt`) instead of stopping; score is built on placeholder lyrics |
| 2 | Return context uses only exact normalized lyric repeats | `scripts/plan_worksheet.py:582-591` (`READING_POLICY`, `REUSE_PANEL_NOTE`), `831-874` (`_build_reading`), `877-959` (`_attach_panel_reuse`) | Hijaz case has 0 `repeat_groups` and 0 reuse options; no return cue is shown |
| 3 | Literal section/role labels are exposed but not used for return cues | `scripts/plan_worksheet.py:864-869`; `scripts/plan_scaffold.py:32-45` | Repeated `[chorus]`/`[verse]` sections with new words produce no return opportunity |
| 4 | `plan.join_breaths` is recorded only, with no musical effect | `scripts/plan_compile.py:1770-1775`; `docs/skill/مرجع-الأدوات.md:96`; test `scripts/test_plan_compile.py:545-562` asserts non-comment music is unchanged | Explicit breaths are silent; hijaz `join_breaths=[]`, all entry rests 0, singing stays continuous |
| 5 | Instrument cards are 1–4 bars and only one block per insertion slot | `SKILL.md:29`, `docs/skill/بطاقات-البنك.md:72`, `docs/skill/مرجع-الأدوات.md:113`; `scripts/plan_compile.py:513-547` | At 2/4 63 BPM, 4 bars is 7.6 s; the vocal enters right after the short intro; no longer intro/interlude from existing cards |
| 6 | Chained-block permission alone was unused by the agent | `docs/archive/PLAN-v0.18.0.md:124-131` | Repeating bare W5 would likely leave intro length unchanged; a visible ready option plus replay rule is required |

**Already works and stays:** phrase-first material and full-bank unit, scale-aware mapping, structural gate, post-write review separation, optional instrument with instrument-free path, constraint 3, `join_lines`, YuE2 output and both plain/compressed export layouts, bank/refs/thresholds, seed/ref exclusion, worksheet handover wording and varied `answer_options`, free vision note, literal sections/roles, and the v0.19.0/v1.0.0 non-regression floor.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`.

### W0 — Baseline, branch, plan (P0)

**Files:** `docs/PLAN-v1.0.1.md`, `PROGRESS.md`
**Change:** Create branch `release/1.0.1` from `main` at `38f63d4`, tag `pre-1.0.1`, commit this plan, and record baseline test results. No code or music change.
**Tests:** None for docs; record the baseline suites (68 `tests` OK; 179 `scripts` OK, 1 skipped).
**Done when:** Branch and baseline tag exist; plan committed; `PROGRESS.md` points to W1.

### W1 — Missing lyrics: stop and ask; never invent placeholders (P0)

**Files:** `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/ai_agent_workflow.md`, `docs/skill/مرجع-الأدوات.md`, `scripts/plan_scaffold.py`, `scripts/test_plan_scaffold.py`, `tests/test_skill_docs.py`
**Change:** Add the narrow stop-and-ask exception beside the no-questions rule and note it where `مرجع-الأدوات.md` describes scaffold: if the request/files have no Arabic lyrics, stop before scaffolding, ask the owner for the lyrics, and never write a substitute poem, `آ / لا` vocalise, or other placeholder; never copy ref lyrics automatically. Update `plan_scaffold.py`'s empty-Arabic error to say the same and confirm no output file is written on failure. Keep normal Arabic input and legitimate words such as `آه`/`لا` accepted; add no text gate.
**Tests:** `test_plan_scaffold.py`: notes-only/style-only source exits non-zero with a clear stop/ask/no-placeholder message and creates no `--out` file; existing Arabic source output is unchanged; legitimate `آ`/`لا` words are not rejected. `test_skill_docs.py`: guard asserts the missing-lyrics rule (stop, ask, no placeholder, no auto-copy) exists and the normal no-questions rule still says work alone when lyrics exist.
**Done when:** Focused tests green; missing-lyrics input stops cleanly; valid Arabic lyrics behavior unchanged.

### W2 — Return opportunities for chorus, opening, and returning sections (P0)

**Files:** `scripts/plan_worksheet.py`, `docs/skill/مرجع-الأدوات.md`, `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `scripts/test_plan_worksheet.py`, `tests/test_skill_docs.py`
**Change:** Keep exact-repeat `repeat_groups` and `reuse_options` semantics unchanged. Add read-only return cues from literal section/role labels: when a later panel is in a chorus/hook, opening/intro, or a section label that already appeared earlier (for example a second `chorus` or repeated `verse`), offer compatible earlier whole cards as optional return candidates beside new-card options, using the existing ordered-span and syllable compatibility checks. Show them in full `worksheet.json` (for example `reading.return_opportunities` and panel `return_options`/reason), in normal, compact, and minimal summaries, and in the tool schema/policy text. Update `SKILL.md` and writing/tool docs: return candidates are opportunities only; reusing an earlier whole card or choosing a new card are both valid; nothing is forced, renamed, or invented; no words/melodies are copied automatically; the worksheet never writes `choices.json` or `instrument`.
**Tests:** `test_plan_worksheet.py`: unique lyrics with repeated `[Chorus]`/`[verse]` tags produce non-empty return opportunities and compatible earlier-card candidates while `repeat_groups` stays empty; selecting a new card remains valid and no plan is auto-filled; identical unique lyrics without return section/role cues produce no return opportunity; syllable-mismatched candidates are not offered; exact-repeat cases keep the same groups/reuse options and selected previews; seeded determinism and all three summary caps include the new cue refs; old exact-repeat behavior and scores are unchanged. `test_skill_docs.py`: guard checks the optional return-opportunity wording and no-forced-return rule.
**Done when:** A hijaz-style worksheet with zero exact repeats still shows optional return candidates for its chorus/opening/returning sections; existing exact-repeat behavior and worksheet choices are unchanged.

### W3 — Real silence between sections via `join_breaths` (P0)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `docs/skill/مرجع-الأدوات.md`, `SKILL.md`, `docs/ai_agent_workflow.md`, `scripts/test_plan_compile.py`, `tests/test_skill_docs.py`
**Change:** Make explicit `plan.join_breaths` entries effective: a valid entry (existing shape `{after_line, rest_16}`, documented clearly) inserts full-bar silence between lines in both `Vocal` and `Ins` voices, with clean bar alignment and explicit handling/rejection for non-bar-aligned values or `join_lines` conflict. It stays optional and writer-chosen: no automatic placement, no default entry, no quota, no warning/gate, and no change to plans whose `join_breaths` is empty. Record the emitted breath in the manifest/provenance so verification and export stay traceable; `verify_provenance` recompiles and matches it, and YuE2 export sees the added full-bar rests. Update docs that currently say `plan` does not change music.
**Tests:** `test_plan_compile.py`: a plan with one breath compiles to full-bar rests in both voices at the right boundary, preserves surrounding vocal and instrument lines, and reports it in manifest; multiple breaths and different meters (2/4, 4/4, 3/4) work; non-bar-aligned/out-of-range entries receive clear errors; empty `join_breaths` and plans without it are byte-for-byte identical; `join_lines` + breaths is handled by a clear rule; `verify_provenance` passes on the compiled work; YuE2 export and native check pass with the rests. Existing `test_plan_block_and_post_join_review_recorded_without_music_change` is updated only for the intentional new effect of `join_breaths`, while non-musical `plan` fields remain recorded-only. `test_skill_docs.py`: docs state the optionality and full-bar behavior.
**Done when:** Explicit breath entries produce audible full-bar silence in both voices in work/score output; instrument-free/no-breath plans remain unchanged; no quota or gate added.

### W4 — Longer intro/interlude from existing instrument cards (P1, keep/revert)

**Files:** `scripts/plan_compile.py`, `scripts/plan_worksheet.py`, `docs/skill/مرجع-الأدوات.md`, `SKILL.md`, `scripts/test_plan_compile.py`, `scripts/test_plan_worksheet.py`, `tests/test_skill_docs.py`
**Change:** Re-enable an ordered chain of existing instrument cards in one insertion slot in `plan_compile` (the W5 deterministic capability): emit each card as full bars in written order, keep each card's provenance and card constraints, keep `join_lines` incompatible with instrument, and keep instrument-free/single-block output byte-for-byte unchanged. To avoid W5's unused-capability failure, expose ready longer `intro`/`interlude` candidates in the worksheet's instrument section: deterministic pairs or sequences of existing same-track/same-meter cards totaling more than 4 bars (for example 5–8 bars), each showing total bars and a ready `instrument_blocks` snippet with placement left to the writer (or `before_line: 1` for intro); summary shows the option refs and notes that omission/one card/chain are all valid. No new cards, no bank edit, no quota, no auto placement, no new gate. Follow the experiment rule: state baseline, smallest change, and pass/fail in `PROGRESS.md` before editing; replay the case; if the agent does not use a longer option in the replay(s), revert the longer-block part (code, worksheet exposure, docs and tests) cleanly and keep W3.
**Tests:** `test_plan_compile.py`: two or more blocks in one slot compile in written order with full bars, separate provenance, correct manifest, gate/verify/YuE2 pass, and unchanged instrument-free/single-block output; conflicting placement rules remain correct. `test_plan_worksheet.py`: long options contain only existing same-track/same-meter cards, exceed 4 total bars, show deterministic refs total bars and ready snippets, respect summary caps, and never write `plan.json`/`choices.json`. `test_skill_docs.py` guard/docs match kept or reverted state. Case replay records instrument bar lengths and intro seconds before/after.
**Done when:** Either longer intro/interlude options are kept with deterministic tests and recorded agent replay use (with no regression), or the longer-block part is cleanly reverted and W3 real breaths remain; decision recorded in `PROGRESS.md`.

### W5 — Validation, version 1.0.1, archive, merge, tag, push (P0)

**Files:** `SKILL.md` (metadata version), `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v1.0.1.md`, `reports/v101_validation.md`, version lines in docs that state the current version
**Change:** Run full `tests` and `scripts` suites plus doc guards; run plain OpenCode install and compressed-only Claude package smoke checks and compare changed tool outputs (`plan_scaffold`, `plan_worksheet`, `plan_compile`, `verify_provenance`, `yue2_export`) for parity; run the notes-only missing-lyrics replay and the case return/breath replay(s), recording model/prompt/settings/tool usage and observations; write `reports/v101_validation.md`; bump version to `1.0.1`, add changelog, append decision rows as accepted, move plan to `docs/archive/`, merge `release/1.0.1` into `main` (fast-forward when possible), tag `v1.0.1`, push `main` and tag (or save a bundle and report if push fails), and verify both point at the release commit.
**Tests:** Full `tests` and `scripts` suites green; `tests/test_skill_docs.py` green after archive move; plain and compressed export outputs equal on changed paths; replays recorded; gate/provenance/YuE2 pass on any sample scores; no stray processes.
**Done when:** `main` and `v1.0.1` point at the release commit; `PROGRESS.md` current; validation report and archived plan committed; no uncommitted generated output except allowed reports.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/1.0.1`, target branch `main`, baseline tag `pre-1.0.1`, release tag `v1.0.1`.
- **Start:** check push access; never print or save tokens. Commit any dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suites, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/1.0.1` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash, or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit temporary case files, replays, or generated scores; commit `reports/v101_validation.md` and the archived plan.
- **Do not ask between workstreams after approval.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-1.0.1` |
| C1 missing lyrics stop | W1 | none |
| C2 return opportunities | W2 | none |
| C3 real section breaths | W3 | none |
| C4 longer intro/interlude (kept or reverted) | W4 | none |
| C5 release | W5 | `v1.0.1` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline, branch, plan | none |
| 2 | W1 missing-lyrics stop/ask | W0 |
| 3 | W2 return opportunities | W0 |
| 4 | W3 real `join_breaths` silence | W0, W2 for replay case |
| 5 | W4 longer intro/interlude with ready options and keep/revert | W3 |
| 6 | W5 validation, archive, merge, tag, push | W1–W4 |

## 7. Out of scope

- **Bank, cards, refs content.** No new instrument cards, no longer cards, no editing thresholds or refs; only existing cards are used.
- **Structural gate, thresholds, warnings, musical-quality gates.** No new failing rule or automatic aesthetic judge; owner listening remains the musical verdict. Fixed intro durations or breath counts are not gates.
- **YuE2 output format and export layouts.** Keep plain OpenCode and compressed Claude layouts and their parity; no format changes.
- **Accompaniment under vocals, chords, harmony, or band.** Constraint 3 stays closed; instrument remains a single optional monophonic line with no quota or density target.
- **Automatic lyric or melody copying from refs/tracks, forced returns, automatic choices.** The agent decides; tools display options and never fill `choices.json`/`plan.json`; sections are not renamed or invented.
- **Phrase-first material, full-bank unit, scale mapping, post-write review separation, join_lines behavior.** Unchanged.
- **Finetuning and token-cost reduction goals.** Recorded in earlier notes only; not part of 1.0.1.

## 8. Definition of done

- [ ] W1: notes-only/missing-lyrics input stops and asks the owner; no invented/placeholder lyrics or auto-copied ref lyrics; valid Arabic lyrics behavior unchanged; docs and guard tests pass.
- [ ] W2: non-exact return opportunities for chorus/opening/returning sections appear in worksheet and summaries; exact-repeat behavior and selected previews unchanged; no forced return or automatic choice.
- [ ] W3: explicit `join_breaths` produces real full-bar silence in both voices; manifest/verify/YuE2 tests pass; plans without breaths unchanged; no quota or gate.
- [ ] W4: longer intro/interlude from existing cards available with visible ready options and deterministic tests; replay usage recorded; kept only if used, otherwise reverted with W3 kept.
- [ ] Notes-only hijaz-style replay stops and asks with no `score.abc`; return/breath case replay recorded with model, prompt, settings, and tool usage.
- [ ] Full `tests` and `scripts` suites green; plain OpenCode and compressed Claude outputs match on changed paths; changed docs reread top to bottom.
- [ ] Version 1.0.1 in `SKILL.md` and docs, changelog updated, plan archived in `docs/archive/`, `reports/v101_validation.md` written.
- [ ] `release/1.0.1` merged into `main` and pushed; `main` and `v1.0.1` point at the release commit; every step pushed; `PROGRESS.md` current; no stray processes.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2027-01-01 | When the request/files contain no Arabic lyrics, stop and ask the owner for the lyrics; never invent placeholder or `آ / لا` vocalise lyrics and never auto-copy reference lyrics; once lyrics exist, work alone without preference questions. | accepted by owner |
| 2027-01-01 | Show optional return opportunities for chorus, opening, and returning sections even without exact lyric repeats; the agent still decides; no forced return, renamed/invented section, or automatic lyric/melody copy; exact-repeat behavior unchanged. | accepted by owner |
| 2027-01-01 | Make explicit `plan.join_breaths` entries real full-bar silence between lines in both voices; optional, no automatic placement, quota, or gate. | accepted by owner |
| 2027-01-01 | Allow longer intro/interlude from existing instrument cards with visible ready longer options and replay evidence accounting for the unused v0.18.0 W5; revert the longer-block part if unused; no bank edit, card lengthening, quota, or constraint-3 change. | accepted by owner |
| 2027-01-01 | No bank edit, structural-gate/threshold change, new musical-quality gate, YuE2 format or export-layout change, instrument quota, accompaniment under vocals, or automatic lyric/melody copying in 1.0.1. | accepted by owner |
| 2027-01-01 | At the end of 1.0.1 rewrite `SKILL.md` top-to-bottom as one coherent instruction set for the new version, with no stacked patches, contradictions, or confusing leftover wording. | accepted by owner |
