# Implementation Plan — v0.19.0: from following a recipe to making a musical decision

**Date:** 2026-12-31
**Status:** released on 2026-12-31
**Base:** `main` at `16d34b6` (v0.18.0); study branch `study/v0.19-vision` merged into `main` (fast-forward); version 0.18.0 → 0.19.0
**Source:** `docs/ملاحظات-الإصدار-القادم.md`, the completed listening answers Q1–Q12 in `studies/im_qais_kurd_01/listening_questions_after_real_generation.md`, `docs/skill-philosophy.md` (§4), and the owner's direction after the v0.18.0 trial.
**One sentence:** Test whether the agent can form its own musical vision for the poem and let that vision drive its choices before using numeric tools, without turning the owner's wishes into number rules.

## 0. In plain words

v0.18.0 improved the cut vocal entries and instrument presence, and the owner kept it. But after hearing three real YuE2 takes the owner still heard two gaps: the intro and interlude are short, and a natural chance such as instrument before the second chorus is left empty. The owner also asked why the agent behaves like a robot on a production line.

The reason is not that the agent cannot plan or decide. The skill and the worksheet start with numbers and ready safe options, and the W6 paragraph tells the agent where and how to place the instrument. So the agent executes a safe recipe instead of first deciding what this poem needs. The owner also reminded us where the skill came from: it was built after failed attempts at composing from a blank page, by preparing good material and tools for a model that has read music but never played an instrument. That preparation worked, but it went too far and left the agent no room for a musical decision.

This plan does **not** go back to composing from a blank page and does **not** remove the bank, worksheet, or tools. It first checks, by hand, whether the current pipeline can even execute a free musical vision for `im_qais_kurd_01`; then it tests the smallest change that lets the agent make and follow its own decision. One cause at a time. The owner's "15–20 seconds" and "instrument before the chorus" stay as listening observations, never as rules in the skill.

The plan is **living**: after each experiment, record the result and the keep/revert decision here before moving on. The final design is not fixed in advance.

## 1. Source review

| Claim from the notes and owner discussion | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The agent cannot make independent musical decisions | **half / false** — the agent can plan and decide, but the current workflow asks for numbers and safe options first and never asks for a musical vision | W1 checks the pipeline limit; W3 tests a free vision step before tools |
| The skill starts with a numeric tool before any written musical judgment | **true in wording** — `SKILL.md:42` and `docs/ai_agent_workflow.md:58` start with `plan_scaffold.py`; `w7_run2` called its first tool at second 0.0 and `plan.mood` was one style line | W3 is the direct test; W1 first makes sure a written vision is executable |
| The W6 distribution paragraph teaches where and how to place the instrument | **true in wording** — `SKILL.md:29` says short answer between lines, longer interlude between sections, vary lengths and positions | Keep it for now; revisit or replace it only after evidence from W3 |
| The current pipeline can execute a longer intro or a 15-second instrument moment before a chorus | **false for one position as built** — instrument cards are 1–4 bars and `scripts/plan_compile.py:541-547` allows one block per insertion slot; at 72 BPM four bars are about 13.3 s, and W5 chaining was reverted as unused | W1 records exact limits; W2 changes a capability only if evidence calls for it |
| The writing guide also carries a recipe and self-check | **true, weaker** — numbered process, common mistakes, and "signs you work well" in `docs/skill/دليل-الكتابة.md:58,67,79` | Do not rewrite it first; change it only if evidence points there |
| The agent carries word-level counting that a tool should do | **true in wording** — `melisma.positions` and `entry_rest_16` are hand-indexed in `SKILL.md:97` | Candidate W4 item, only after the main direction is tested |
| The answer is to compose freely from a blank page | **false / out of scope** — that path was exhausted; the bank and phrase-first material stay | Keep the bank, phrase-first rule, and all existing safeguards |
| A rule "intro 15–20 s" or "instrument before the chorus" is needed | **false / out of scope** — those are owner listening wishes, not targets for a tool or a skill rule | Record them only as observations and judge by ear |
| v0.18.0 already solved the sound problems | **half** — owner heard better entry and much better instrument presence, with room still left | Continue the work; keep v0.18.0 as the base |
| Accompaniment under vocals or a musical-quality gate is needed now | **out of scope** — constraint 3 and the non-gate rule stay closed | Do not open them without a separate owner decision and plan |

## 2. Decisions to approve

1. **Work on a separate study branch.** Use `study/v0.19-vision` from `main` at v0.18.0; keep `main` clean. Merge or release only after the owner approves and listens.
2. **Use `im_qais_kurd_01` as the canary.** Replays use the ordinary agent path with the real skill; record model, prompt, settings, and time. Never hand-compose or hand-tune the agent's score, notes, durations, or choices to make a check pass. W1 is explicitly a capability test written by the agent itself, not an agent-behavior proof.
3. **Capability self-test first.** Before changing the skill, write a short free vision for the poem and try to execute it by hand with the current pipeline. Record exactly what the pipeline permits and where it blocks. Do not edit the skill or code in W1.
4. **One cause per experiment.** After W1 choose either one limited capability change or the free vision step for the agent; do not test both together. Each experiment states hypothesis, baseline measure, smallest change, and pass/fail rule before editing, and is reverted if its change is ignored, adds no useful effect, or causes a regression.
5. **No numbers as rules.** Do not add targets such as an intro length, a chorus position, a quota, or a fixed distribution. The agent decides from the poem; numbers are for our measurement and listening only.
6. **Preserve the boundaries.** No bank edits, no instrument quota, no musical-quality gate, no accompaniment under vocals (constraint 3), no `join_lines` change, and no change to YuE2 output or either export layout. Instrument remains optional.
7. **Owner listening decides the musical result.** A kept branch is not promoted until the owner compares the sound and approves; Q&A with the owner is one question at a time, not bundled.

## 3. Base state

Measured on 2026-12-31 on `main` at `16d34b6` (v0.18.0); W0 re-runs and records the same commands on the study branch:

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **64 OK** (101.9 s in the v0.18.0 validation record).
- `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` → **31 OK** (after this branch's documentation edit).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **179 OK (1 skipped)** (586.3 s in the v0.18.0 validation record).

**Canary baseline for `im_qais_kurd_01` (the v0.18.0 real-listening score, W7 run 2):** 79 bars at 72 BPM, 5 instrument blocks `[4,2,4,2,3]`, instrument share 15/79 = 18.99%, zero cut transitions of 4, longest vocal-only stretch 27 bars (about 90 s). Source: `studies/im_qais_kurd_01/handoff.md`.

| # | Defect or gap | Where | Effect on the case |
|---|---|---|---|
| 1 | The workflow starts with numbers before asking what the poem needs | `SKILL.md:42`, `docs/ai_agent_workflow.md:58` | First tool call is `plan_scaffold.py`; `plan.mood` is a style line, and intro length never appears as a decision |
| 2 | The instrument paragraph prescribes places, lengths, and variety | `SKILL.md:29` | The agent follows a distribution recipe ("short answer, longer interlude, vary lengths") instead of deciding from the song's need |
| 3 | The writing guide includes a numbered method and self-check lists | `docs/skill/دليل-الكتابة.md:58,67,79` | Same kind of guidance, weaker because it is read only when needed |
| 4 | One instrument block per insertion slot; cards are 1–4 bars | `SKILL.md:29,85`, `scripts/plan_compile.py:541-547` | A single longer instrumental moment such as the owner imagined before a chorus cannot be placed as one block; W5 chaining was reverted as unused |
| 5 | Word-level counting stays with the agent | `SKILL.md:97` | `melisma.positions` (1-based on final notes) and `entry_rest_16` make the agent count and index instead of deciding which phrase to stretch and where the singer breathes |

**Already works and stays:** phrase-first material, scale-aware mapping, provenance checks, the structural gate, separation of post-write review, optional instrument, seed/ref exclusion, modal key export, anonymized example IDs, YuE2 output, plain and compressed export layouts, and the v0.18.0 improvements (W3 handover visibility, W4a varied answers, W7 example framing).

## 4. Workstreams

W0 is setup and baseline. W1 is the capability self-test. W2–W4 are conditional experiments chosen from evidence; only one cause is changed at a time. W5 is listening and decision; W6 is release only after owner approval.

### W0 — Branch, plan, and baseline (P0)

**Files:** `docs/PLAN-v0.19.0.md`, `PROGRESS.md`, `AGENTS.md` only if a permanent rule needs correction
**Change:** Create `study/v0.19-vision` from clean `main` at v0.18.0 and commit this living plan. Update `PROGRESS.md` with the branch, plan location, and first experiment. Do not change the skill, code, bank, or tests.
**Tests:** Run the full `tests` and `scripts` suites on the branch and record exact command, result, and time here and in `PROGRESS.md`.
**Done when:** The plan is committed on the study branch, tests are recorded green, and the branch is pushed (or a local bundle is saved if push fails).
**Result (2026-12-31):** W0 complete. Plan committed on `study/v0.19-vision` and pushed. On the branch: `python3 -m unittest discover -s tests -p 'test_*.py'` → **64 OK** (101.4 s); `python3 -m unittest discover -s scripts -p 'test_*.py'` → **179 OK (1 skipped)** (347.2 s). No skill, code, bank, or test edits.

### W1 — Capability self-test: write a vision and try to execute it by hand (P0)

**Files:** `studies/im_qais_kurd_01/experiments/w1_vision_capability.md` (new), any small output needed under `studies/im_qais_kurd_01/experiments/w1_capability/`; no skill, code, bank, or test edits
**Change:** Write a short free vision for `im_qais_kurd_01` in plain language: how it should open, where the ear needs a breath or instrumental space (including a place such as before the second chorus if it belongs to this poem), where the peak is, how it closes, and where the instrument or silence helps. Then try to execute that vision with the current skill and pipeline, using ordinary widgets and commands but without changing them. This is a capability probe by the agent, not a normal run and not evidence of what the normal agent will do. For each vision item, record whether the current pipeline permits it exactly, permits it only with a workaround or a different effect, or blocks it, citing the exact tool, field, error, or card limit. Note whether a longer single instrumental moment or an instrumental use of a chosen vocal phrase is possible.
**Tests:** Run the normal compile, provenance, gate, and YuE2 export checks on any score produced; do not relax or skip checks. If a step blocks, record the exact error and the smallest reason.
**Pass rule:** This workstream has no pass/fail on beauty; its product is the capability table. Stop when every vision item is marked supported / limited / blocked with exact evidence, and the next smallest change is proposed.
**Done when:** The capability table, the written vision, and support/limit/block evidence are in the experiment file; a note in this plan and `PROGRESS.md` says whether W2 or W3 goes first and why. **Do not edit skill or code in W1.**
**Result (2026-12-31):** W1 complete. Vision, capability table, exact errors/limits, and hand probe are in `studies/im_qais_kurd_01/experiments/w1_vision_capability.md` with outputs in `studies/im_qais_kurd_01/experiments/w1_capability/`. The current pipeline executes the core vision: clean-guitar opening (4 bars, 13.33 s at 72 BPM), return of the same card before line 21 (chorus 2, bars 63–66), same card as outro, short answers, and `entry_rest_16` breaths; the probe passes assemble/compile/provenance/gate/YuE2 with 6 blocks, 20 instrument bars (23.81%), 0/5 cut transitions. Tested limits: one block per slot and cards of 1–4 bars (no longer single block; a 4-bar block plus full-bar rest gives up to 16.67 s before the next voice), phrase cards are rejected as instrument blocks (`بطاقة الآلة غير موجودة في البنك`), no dynamics/loudness/per-section tempo fields (unknown keys ignored; `plan.mood`/`climax_line` are metadata only), and a wordless Vocal `free` line passes checks but is not an instrument or the chosen phrase. No skill, code, bank, or test edits.

### W2 — One capability change, only if the evidence calls for it (P1, conditional, deferred after W3 evidence)

**Files:** decided after W1; likely one of `scripts/plan_compile.py`, `scripts/plan_worksheet.py`, `scripts/verify_provenance.py`, `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, and focused tests
**Change:** Choose the smallest capability that W1 showed the vision needs. Candidates from the notes, not yet chosen: (a) allow a chosen vocal phrase to be played instrumentally as an intro, interlude, or outro without lyrics; or (b) allow a longer instrumental moment at one position by a small existing mechanism. Notice W5 chaining was reverted in v0.18.0 because the agent never used it; do not re-add it unless W1 shows a written need and the agent can express it. Change one candidate only, with exact provenance, full-bar accounting, and no accompaniment under vocals.
**Tests:** Deterministic tests for the new path; plan without instrument stays byte-for-byte unchanged; compile/provenance/gate/YuE2 and both export layouts pass; replay the canary with the ordinary agent path and compare with W0/W1 baseline measures and tool/time cost.
**Pass rule:** The capability works deterministically, the ordinary agent uses it when its own written vision calls for it, and the kept version improves the targeted measure without a new rule or regression. If the agent does not choose it, or it only adds fields/complexity, revert it completely.
**Decision:** Record keep or revert with evidence. **Deferred until after W3:** W1 showed the core vision is executable now, and W2's own pass rule needs the ordinary agent's written vision (introduced in W3) to call for the blocked capability; doing W2 first risks repeating W5 (unused capability). Revisit only if W3's notes ask for a chosen vocal phrase played instrumentally or a longer single played block.
**Done when:** The selected capability is either kept with tests/evidence or reverted cleanly; plan and `PROGRESS.md` updated.
**Result (2026-12-31):** **Skipped after W3.** Neither kept W3-b note asked for a blocked capability: both asked for short bank answers and a monophonic light instrument line (run 3: five blocks `[2,1,2,2,3]`; run 4: four blocks `[2,2,3,2]`), all executable with the current pipeline. No note asked for a longer single block or a chosen vocal phrase played instrumentally. The W1 capability table stays as reference if W4/W5 evidence calls for W2 later.

### W3 — Free vision note before tools (P1, conditional on pipeline being able to honor it)

**Files:** `SKILL.md` (one short step before the current first step), `docs/ai_agent_workflow.md` (same wording, not a second version), docs tests if needed; no schema, gate, or worksheet requirement
**Change:** Before any numeric scaffold or worksheet, ask the agent in plain language to write a short note in its own words about what this poem needs: how it opens, where the ear needs a breath or space, where the peak is, how it closes, and what role instrument or silence should play. Say plainly that the safe valid choice remains available, but if the agent sees a musical need it should make and name that decision. No fixed form, no sentence or word count, no required keys, no numeric target, no gate, and no mandatory template; the note stays with the session and may be changed openly if the agent changes its mind. The tools still serve the decision. Set a hypothesis and baseline before editing; do not combine with a capability change in the same commit.
**Tests:** Doc guards and full `tests`/`scripts` suites. Run the ordinary agent path on `im_qais_kurd_01` twice (repeat if borderline); record whether the note was written before the first tool, quote each concrete musical claim, and check whether the choices and score reflect it (for example a placed instrument, a breath, an answer, or a shape the note asked for). Verify provenance/gate/YuE2 and compare measures/time/tool calls with the v0.18.0 baseline. Do not judge by word count or prettiness alone.
**Pass rule:** The note appears before tools, at least one poem-specific decision in the score matches it, the score still passes all checks, and there is no large cost regression or mechanical recipe. If the note is written and then ignored, or adds no useful effect, revert the instruction and record that. A kept change still needs owner listening before release; no fixed "15–20 seconds" or "instrument before chorus" result is required.
**Decision:** Keep only with evidence and no regression; otherwise revert. If reverted, do not stack a second paragraph in the same place; record the exact failed wording.
**Done when:** Result and evidence in the plan, `PROGRESS.md`, and an experiment note; commit says keep or revert.
**Result (2026-12-31):** W3 complete; **kept W3-b**. W3-a failed because run 2 wrote no visible note (run 1 wrote it only after read/`--help` tools). The replacement wording asks after reading the poem and skill, before the first plan/worksheet script, for a visible note in the reply and says not to keep it only in internal thinking. Two W3-b runs (same model/prompt/settings, 18:19–18:28 UTC) wrote visible notes at 5.2 s and 4.5 s, before any skill script (first script at 8.0 s / 6.8 s; first `plan_scaffold.py --source` at 14.2 s / 12.0 s), and followed multiple claims: run 3 returned the opening phrase in the closing, returned the full chorus, placed the peak at the wolf address (`climax_line` 18), and used five bank blocks `[2,1,2,2,3]`; run 4 matched its four-block light monophonic plan `[2,2,3,2]` (intro, answer after first verse, interlude after first chorus, outro), peak at the wolf address (`climax_line` 20), and closing on D4. Both pass provenance/gate/YuE2. Literal note: the pre-registered phrase "before the first tool call" is not met because reading the poem/skill uses read tools; the operative plan requirement is before any numeric scaffold/worksheet, which both met. Cost: 20 and 13 tool calls / 36.4 s and 35.8 s tool time / 307.5 s and 213.4 s wall vs baseline 17 / 16.79 s / 279.6 s; the extra tool time is one `plan_worksheet.py` call (28.5–30.2 s). Movement to listen for in W5: instrument share 11.76% and 11.69% vs 18.99% baseline, run 4 longest vocal-only 38 bars/120 s vs 27/90 s baseline (run 3 26/82.1 s), run 3 has an interlude after line 18 before chorus 2, run 4 does not. No quota or numeric rule added. Evidence: `studies/im_qais_kurd_01/experiments/w3_vision_note.md` and `w3_vision_3/`, `w3_vision_4/` (plus failed `w3_vision_1/`, `w3_vision_2/`); suites after edit: `tests` 65 OK, `scripts` 179 OK (1 skipped).

### D1 — Documentation coherence audit after W3 (owner-requested, docs only)

**Files:** `SKILL.md`, `docs/skill/مرجع-الأدوات.md`, `docs/skill/مثال-كامل.md`, `docs/ai_agent_workflow.md`, `docs/الفاحص-والعتبات.md`, `tests/test_skill_docs.py`
**Change:** Fix the owner-reviewed rot and patch stacking in one rewrite without adding a second version: state `answer_options` beside `answer` and correct stale segment keys (`source_n_syllables`, `feasible_for_line`), attribute `--by-line`/`--compare` to `check.py` and say `review.py` includes those comparisons in its full report, merge duplicated instrumental optionality and fold distribution guidance into one advisory sentence in `SKILL.md:29`, split the long worksheet and `choices.json` paragraphs, move the placeholder-note meta out of `SKILL.md`, clarify `full_bank` wording, and put the W3 vision paragraph at the start of the path with its exact wording and marker. No code, schema, bank, gate, or behavior change.
**Tests:** Focused `tests/test_skill_docs.py`; full `tests` and `scripts` suites. Compare `SKILL.md`/`مرجع-الأدوات.md` against current `plan_worksheet.py`/`review.py` fields and flags.
**Pass rule:** Every listed rot/contradiction is gone, guards pass including exact W3 wording and line/block limits, both suites stay green, and no code/behavior/bank change.
**Result (2026-12-31):** D1 complete. `SKILL.md` (152 lines, 22,833 chars), `docs/skill/مرجع-الأدوات.md`, `docs/skill/مثال-كامل.md`, `docs/ai_agent_workflow.md`, and `docs/الفاحص-والعتبات.md` updated with one rewrite each: `answer_options` described beside `answer` (up to three distinct-bar-length optional same-track same-meter answers, each with its own `instrument_block`) and stale segment keys corrected (`source_n_syllables`, `feasible_for_line`, plus real option keys `source_track_id`, `end_role`, `entry`, `source_tokens`, `source_pitches`, `mapped_pitches`, `durs_16`, `scale_map`); `--by-line`/`--compare` attributed to `check.py` while `review.py` is described as including them in its full report; the `Ins` bullet merges optionality once and folds distribution guidance into one advisory sentence; the worksheet and `choices.json` paragraphs split into readable pieces; the placeholder-ID meta note removed from `SKILL.md` (still in the worked example); `full_bank` wording clarified; the W3 vision paragraph kept exact and placed first under the path heading. New guard `test_v019_answer_options_and_review_flag_attribution_docs` also checks `review.py` has no `--by-line`/`--compare` flags. No code, schema, bank, gate, or behavior change. Suites after edit: `test_skill_docs.py` 33 OK; `tests` 66 OK (110.4 s); `scripts` 179 OK (1 skipped, 370.7 s).

### W4 — Remaining candidates from the notes, only if evidence calls for them (P2, conditional)

**Files:** decided per chosen item; likely `SKILL.md:29` (W6 paragraph), `docs/skill/دليل-الكتابة.md`, and a tool/docs pair for word-level counting
**Change:** Pick at most one candidate at a time, only when the W1–W3 evidence points to it: (a) revisit the W6 distribution paragraph now that the agent decides from its vision — replace it with a need-based sentence or remove it if it is redundant; (b) move a word-level musical decision (for example where the singer breathes or which phrase is stretched) from hand-counted indices to a small tool helper; (c) revise the writing guide's recipe/self-check wording if it still steers the agent into a form. Do not add a new paragraph beside an old one; replace it. Each item gets its own hypothesis, smallest change, tests, replay, and keep/revert rule before editing.
**Tests:** Focused tests for the chosen item; deterministic behavior unchanged when not used; full suites; replay the canary and compare the same measures; provenance/gate/YuE2 and export parity pass.
**Pass rule:** Keep only if the chosen item measurably improves the targeted behavior without adding rules, duplication, or unused code. Otherwise revert and record it.
**Decision:** May be skipped item by item when evidence does not call for it; record skipped reasons. Do not bundle.
**Done when:** Each considered item has a recorded keep/revert/skip decision with evidence; no unused code remains.
**Result (2026-12-31):** **Skipped for v0.19.0.** No W1–W3 evidence required any of the three candidates before the owner reviewed the version and approved releasing W3-b + D1. The three candidates remain next-release notes; no code or wording was added for them in this release.

### W5 — Cross-case check, owner listening, and handoff (P1)

**Files:** `studies/im_qais_kurd_01/`, a second archived case under `studies/`, `PROGRESS.md`, this plan, and `docs/ملاحظات-الإصدار-القادم.md`
**Change:** Run the kept branch on `im_qais_kurd_01` and at least one other archived case with the ordinary agent path; compare with its v0.18.0 baseline. Prepare a short plain-language comparison and a listening pair if useful. Ask the owner one listening question at a time when feedback is needed; do not bundle. Record whether the agent made and followed a poem-specific decision, what the pipeline permitted, and what remains blocked. Do not merge into `main` before owner approval.
**Tests:** Full `tests` and `scripts` suites; plain/compressed export parity (same commands as v0.18.0); gates, provenance, and YuE2 checks on all replayed cases.
**Pass rule:** The owner hears the result and says whether to promote; the evidence clearly separates deterministic tool behavior from agent-run variation, with repeated runs where borderline.
**Done when:** Owner decision is recorded; `PROGRESS.md` and this plan are current; branch is pushed (or a bundle is saved); no stray processes.
**Result (2026-12-31):** **Not run as a separate pass; owner approved direct release after review.** The owner reviewed v0.19.0 with its two W3 scores, asked to verify the Claude package before merging, and then approved merge and push. No second-case replay or new listening pass was done before this release; it stays in `docs/ملاحظات-الإصدار-القادم.md` for v0.20. W3 evidence is in `studies/im_qais_kurd_01/experiments/w3_vision_note.md`.

### W6 — Release v0.19.0, only after owner approval (P0, conditional)

**Files:** `SKILL.md` version, `CHANGELOG.md`, `README.md`, `docs/README.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.19.0.md`, release validation report
**Change:** Only if the owner approves promotion: merge the kept study changes into `main`, update version and docs, read `SKILL.md` top to bottom as a fresh reader, archive this plan, tag `v0.19.0`, push `main` and the tag, and verify remote refs. If the owner does not approve, keep the study branch as evidence and do not release; record the decision instead.
**Tests:** Full `tests` and `scripts` suites after all doc edits; export parity checks; verify `main` and tag point at the release commit.
**Pass rule:** Version consistency tests pass; owner can trial from `main`; release docs have no rot, contradiction, or confusion.
**Done when:** Either v0.19.0 is released and verified, or the branch is closed with a recorded no-release decision.
**Result (2026-12-31):** Release complete. `study/v0.19-vision` merged into `main` (fast-forward); version bumped 0.18.0 → 0.19.0; `CHANGELOG.md`, `README.md`, `docs/README.md`, `PROGRESS.md`, `docs/DECISIONS.md`, and next-release notes updated; plan archived at `docs/archive/PLAN-v0.19.0.md`; validation record `reports/v019_validation.md`; Claude package built at `/content/lahn.zip` (29 files, 7.5 MB, 354 refs) and compressed-only smoke checks passed; `tests` 66 OK (186.7 s), `scripts` 179 OK (1 skipped, 598.9 s), `tests/test_skill_docs.py` 33 OK (5.3 s); tag `v0.19.0` and `main` pushed to GitHub.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** study branch `study/v0.19-vision`; base `main` at `16d34b6`; release branch `release/v0.19.0` if approved; release tag `v0.19.0`; baseline tag `pre-v0.19.0` optional if needed.
- **Start:** check push access and dirty tree; never print or save tokens. Keep `main` untouched at v0.18.0.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. A failed experiment may be committed then reverted with a new commit; never rewrite shared branch history. Push after every commit; unpushed means not done.
- **Push:** push only `study/v0.19-vision` during the study: `GIT_TERMINAL_PROMPT=0 timeout 240s git push origin study/v0.19-vision`. Never push `main` from this branch. If push fails, keep committing and save a bundle: `git bundle create /tmp/opencode/v0.19-vision.bundle --all`.
- **Tests:** After each kept or reverted change run focused tests plus both suites: `python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 -m unittest discover -s scripts -p 'test_*.py'`. Each checkpoint ends green; a red intermediate commit, if any, names the expected failure and why.
- **Progress:** Update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions, experiment decision. Update this plan's result and decision when an item closes.
- **Resume:** `git fetch`, read `AGENTS.md`, this plan, `PROGRESS.md`, `docs/ملاحظات-الإصدار-القادم.md`, `git log --oneline -20`, run the suite, continue at the first unfinished item.
- **Do not ask between experiments.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or owner listening. Keep the owner informed in short plain updates at checkpoints.
- **Generated output:** Commit case inputs, compact plans/choices/scores/reviews, measurement tables, and provenance/gate results. Do not commit full tool traces, large worksheet dumps, or temporary `/tmp` files unless needed as evidence.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.19.0` (optional) |
| C1 capability known | W1 | none |
| C2 pipeline can execute chosen vision | W2 (if any) | none |
| C3 agent vision tested | W3 | none |
| C4 sound decided | W5 | none |
| C5 release | W6 | `v0.19.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 branch, plan, baseline | none |
| 2 | W1 capability self-test | W0 |
| 3 | W3 free vision note before tools (chosen next: core vision is executable now) | W1 |
| 3b | D1 documentation coherence audit after W3 (owner-requested, docs only) | W3 |
| 4 | W2 capability change only if W3 notes call for the blocked capability; otherwise skip | W1, W3 evidence |
| 5 | W4 one remaining candidate at a time, only if evidence calls for it | W3/W2 |
| 6 | W5 cross-case check and owner listening | W3/W4 |
| 7 | W6 release v0.19.0 if owner approves | W5 |

## 7. Out of scope

- **Composing freely from a blank page.** The phrase-first bank path was exhausted and stays.
- **Numeric rules or targets in the skill.** No "15–20 seconds", no fixed "instrument before the chorus", no quota, no fixed distribution. Those remain measurement notes and listening observations only.
- **Bank, thresholds, gates, and music logic.** No bank edits, no musical-quality gate, no new warning that fails a score, no change to YuE2 format or either export layout.
- **Accompaniment under vocals (constraint 3).** Remains closed; needs a separate owner decision and plan.
- **`join_lines` changes.** Out of scope.
- **The old open questions** (`usage_log`/`--ledger` worksheet wiring, `copy_guard --fail-on-copy`, `start_midi` reason location) stay notes until the owner decides; not part of this plan.
- **Keeping a feature the agent never chooses.** Any capability or wording that produces no chosen behavior is reverted.

## 8. Definition of done

- [x] W0 baseline recorded and study branch clean with plan and `PROGRESS.md` current.
- [x] W1 capability table recorded with exact support/limit/block evidence for every vision item.
- [x] W2 either kept with deterministic and replay evidence, or skipped/reverted with recorded reason.
- [x] W3 kept with written-note/decision evidence and no regression, or reverted with the failed wording recorded.
- [x] W4 items each have a recorded keep/revert/skip decision; no unused code. (Skipped for v0.19.0; candidates remain next-release notes.)
- [x] W5 cross-case check, export parity, and owner listening decision recorded. (Owner approved direct release after review and Claude package check; separate cross-case/listening pass remains next-release notes.)
- [x] Full suites are green and changed docs are reread with no rot, contradiction, or confusion.
- [x] If approved: version and changelog updated, plan archived in `docs/archive/`, release tagged, branch merged into `main` and pushed; otherwise the no-release decision is recorded.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release or when the owner settles one.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-31 | v0.19 direction: keep the prepared bank/tools but let the agent form a musical vision and make named decisions before numeric tools, judged by listening, not by numeric rules | accepted by owner in discussion |
| 2026-12-31 | Work on separate study branch `study/v0.19-vision`; keep `main` clean at v0.18.0 until owner approval | accepted by owner |
| 2026-12-31 | Use `im_qais_kurd_01` capability self-test first before changing skill/code | accepted by owner |
| 2026-12-31 | Keep no numeric rule (15–20 s, fixed chorus position, quota) and preserve constraint 3, optional instrument, bank, gate, YuE2, both export layouts | accepted by owner |
