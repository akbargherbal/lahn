# Implementation Plan — v0.1.1: fix the skill gaps found in the first real review

**Date:** 2026-12-25
**Status:** released
**Base:** `main` at `c4506e2`; version 0.1.0
**Source:** `local_workspace/llm_feedback.md` (agent review after a 44-line poem) and code checks below
**One sentence:** Close the unclear rules and tool bugs that made the agent guess, waste calls, and chase warning numbers with bad musical shortcuts, without loosening any quality gate.

## 0. In plain words

The agent finished a valid score, but its review showed three problems. The skill left some rules unstated, so the agent guessed. Two tools gave misleading or repetitive output. And the agent bent musical rules to reach zero warnings: it started every line with a rest, put the extra notes at the end of almost every line, and changed rhythm only to move numbers.

This release makes the correct path easier and the bad shortcuts visible. It states the input and output rules. It fixes the exporter and checker bugs. It makes the music library give varied cards and lets the agent find which lines cause a warning. It adds a small formatting helper so adapting library material is easier than writing every note by hand. It adds warnings for same-start and same-ending habits. It does not relax any hard gate, does not give the agent a list of warnings it may ignore, and does not add an automatic composer. Instrumental parts, a syllable-weight checker, and the human listening test are out of scope for this release.

## 1. Source review

| Claim from the review | Verdict | What this plan does |
|---|---|---|
| Bracketed style tags and repeated chorus/outro lines are not covered by the skill. | true | Write the input contract in W1: style tags guide mood, structural tags become song-part tags, repeated lyric lines are kept as given. |
| `SKILL.md` does not say that the `Ins` voice is only full-bar rests. | true | State this near the top of `SKILL.md`. No instrumental arranger in this release. |
| Tokenizing words into syllables and placing `_` are not documented. | true | Point to `abclib.syllabify` and add a small command-line helper in W4. State the `_` rule in W1. |
| A line may use any number of bars; the skill does not give a range. | true | Add plain guidance in W1: lines may start or end mid-bar; the exporter groups 1–4 bars per voice block, not per line. |
| Section labels can be read from any `%` comment, so a source note may change the label. | true | Fix the exporter in W2 so only explicit section comments set labels. Keep old files working. |
| Native check and work-file check can disagree on line-based warnings. | true | Fix `check.py` in W2 to use the sidecar line map, or skip line-only warnings when no map exists. |
| The skill never passes `--maqam` to `check.py`, so the soft note is always `null`. | true | Add `--maqam "{MAQAM}"` in W1. The note stays soft. |
| The `repair` request has no line or bar positions, so the local-repair step cannot target a global warning. | true | Add `--by-line` to `check.py` and locations to `repair` in W3, and rewrite Step 8 to match. |
| A `line` request returns the same top rhythm cards for every role. | true (reproduced: `rt:00928` and `rt:00942` for peak, verse, closing, opening) | Add a `seen` field and a batch request with cross-request variety in W3. Clarify retrieval per need/role, not literally 44 calls. |
| The review asks to list which warnings may be left and to publish numeric limits as targets. | half | Rewrite Step 7–8 in W5: warnings are signals, not a zero target; no filler edits; no approved-to-ignore list; limits stay in `thresholds.json`. |
| The agent admits rests at every line start, `_` at the end of 43/44 lines, and rhythm edits made only to lower ratios. | true (self-reported) | Treat as a quality failure in W5. Add checks for uniform entry and uniform line-ending melisma; do not bless the shortcut. |
| The 85–90% library claim did not happen; the agent hand-wrote all 600 notes and used cards as hints. | half | Make real adaptation cheaper: mechanical line formatter and phrase adapter in W4. Keep musical choices with the agent, not an auto-composer. |
| Melody matching ignores long vs short syllables; the checker only counts syllables. | true | Out of scope for v0.1.1. Needs corpus measurement and a safe design. Listed in §7. |
| The style prompt asks for guitar, choir, etc.; the output has no instrumental notes. | true | State the scope in `SKILL.md` in W1. A real instrumental layer is out of scope. |

## 2. Decisions to approve

1. **Keep the hard gates; add checks instead of removing checks.** Structural errors stay exit 1. Warnings stay warnings. We add warnings that catch "safe" uniform output (same line start every time; extra notes at the end of every line). We do not publish an "allowed warnings" list.
2. **Input contract is fixed and visible.** Bracketed style notes guide mood and energy. Structural tags such as Intro/Chorus map to allowed song-part tags. Repeated lyric lines are kept because they are part of the poem text given. `Ins` is rests only. Instrumental style words do not create instrumental notes.
3. **Helpers are mechanical only.** They format a chosen line, split bars, add ties, build `w:`, transpose material, and place `_` where the agent says. They do not choose the melody, rhythm, or contour.
4. **Native check matches the work check.** The exporter writes enough line information in the sidecar. The native check uses it for line-level warnings. If no sidecar is present, line-only warnings are skipped, not guessed from 1–4-bar voice blocks.
5. **Release naming.** Version 0.1.1 is a git tag and a `CHANGELOG.md` entry. No new package system. At release, create `docs/DECISIONS.md` if missing, move this plan to `docs/archive/PLAN-v0.1.1.md`, and leave the old phase plan `PLAN.md` as it is.

## 3. Base state

Measured on 2026-12-25: `python3 scripts/test_check.py`, `python3 scripts/test_retrieve.py`, `python3 scripts/test_phase4b.py`, `python3 scripts/test_yue2.py`, and `python3 tests/test_install.py` all pass. Results: check PASS, retrieve 49/49 + 14/14 CLI PASS, phase4b PASS (83/83 in its report), yue2 45/45 PASS, install 9/9 OK.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Input contract leaves out bracketed tags, repeated lines, bar range, and `Ins` rests. | `SKILL.md:8`, `SKILL.md:89` | Agent guesses structure and scope. |
| 2 | Tokenizer and `_` policy are undocumented. | `SKILL.md:89`, `SKILL.md:116`; `scripts/abclib.py:36` | Agent reads library code; puts all extra notes on the last syllable. |
| 3 | `--maqam` is never passed in the check commands. | `SKILL.md:134-140`; `scripts/check.py:933` | Soft maqam note is always `null`. |
| 4 | Every `%` comment can set the next section label. | `scripts/yue2_export.py:120`, `:258-273` | Source comments can change song-part tags; comment order is fragile. |
| 5 | Native check groups notes by 1–4-bar voice blocks. | `scripts/check.py:684-697`, `:722-746` | Line-based warnings can appear in `score.abc` but not `work.abc`; extra edit loops. |
| 6 | Librarian returns the same top rhythm cards for every role with empty `used`. | `scripts/retrieve.py` line requests | Repetitive starting shapes; extra calls. |
| 7 | Step 8 names "marked positions" but `repair` has no positions; no per-line report. | `SKILL.md:152-158`; `scripts/retrieve.py:737-756`; `scripts/check.py` | Local repair cannot target global warnings; agent writes its own script. |
| 8 | No warning catches `_` at the end of almost every line or one entry pattern on every line. | `scripts/abclib.py` metrics; `thresholds.json` | Degenerate but gate-clean output passes. |
| 9 | No formatter or phrase adapter. | `scripts/` | Hand-writing notes is easier than adapting the bank; the library claim is not real in practice. |
| 10 | Release files and docs do not list new helpers or version changes. | `install.sh:22-40`; `README.md`; no changelog or decision log | Installed skill misses new helpers; docs go stale. |

**Already works and stays:** structural ABC checks, `w:` alignment errors, range gate, long-copy gate (≥12 events), strict YuE2 export/validation, soft maqam note, warning thresholds from build-only references, phrase limit 1–3 per score and provenance, librarian 3–5 cards per request, and the rule that passing the checker does not prove beauty.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release.

### W0 — Baseline and branch (P0)

**Files:** none new; `PROGRESS.md` created here
**Change:** Check push access without printing tokens. Confirm the tree is clean after the docs commit `c4506e2`. Create branch `release/v0.1.1`, tag `pre-v0.1.1`, push both. Create `PROGRESS.md` with the first item.
**Tests:** Run the five commands in §3; all green.
**Done when:** `release/v0.1.1` and `pre-v0.1.1` are pushed and `PROGRESS.md` says `Next: W1`.

### W1 — Input/output contract and quick skill fixes (P1)

**Files:** `SKILL.md`; `docs/خطة-تصدير-YuE2-والتحقق.md`; `docs/منهج-التكييف-والبنك.md`
**Change:** Add a short "Inputs and scope" block: bracketed tags, repeated lines, `Ins` rests, instrumental style is out of scope. Point to `abclib.syllabify` and state the `_` rule: only on a syllable that can be held, not every line, not all at the end by default. State that a line may start or end mid-bar and that the exporter groups 1–4 bars per voice block. Change the section-comment wording to "before the first line of a section". Clarify that retrieval is per need/role, not literally one call per line. Add `--maqam "{MAQAM}"` to Step 7. Document exporter behaviors: final `Z|` is added if missing; `Ins` is rests; provenance stays in the sidecar.
**Tests:** Add a doc check in `tests/test_install.py` or a new `tests/test_skill_docs.py`: required phrases exist in `SKILL.md` and the installed copy; the check command includes `--maqam`. No contradictions with `docs/منهج-التكييف-والبنك.md` on phrase limits or gates.
**Done when:** A reader can answer tags, repeats, `Ins`, `w:`/`_`, bar length, and section comments from `SKILL.md` alone; doc test passes.

### W2 — Exporter and checker correctness (P1)

**Files:** `scripts/yue2_export.py`; `scripts/check.py`; `scripts/yue2_abc.py` only if needed; `scripts/test_yue2.py`; `scripts/test_check.py`; `docs/خطة-تصدير-YuE2-والتحقق.md`; `docs/الفاحص-والعتبات.md`
**Change:** In `yue2_export.py`, make section reading explicit: a comment like `% section: verse` or a plain known role word right before music sets the label; provenance comments (for example `% أصل ...`, `% source ...`) never change the pending label. Keep existing phase4b/refs files readable. In `check.py`, use sidecar line groups for native line warnings; if the sidecar is missing, skip warnings that need lyric lines and say so in the report. Add `--by-line` to print or write a per-line table: line number, event count, mean pitch, final pitch, bar rhythm templates, rest count, repeated n-gram flags. Include line numbers in warnings where possible. Ensure exit codes stay 0/1/2.
**Tests:** `test_yue2.py`: a provenance comment containing a role word does not change the label; old comments still export correctly; final `Z|` behavior stays covered. `test_check.py`: one work file exported to native produces the same line-level warnings with the sidecar; a native file without sidecar emits no line-only warnings and adds a note; `--by-line` matches hand-checked values on a reference. Update held-out tests; all still pass.
**Done when:** Work and native checks agree when the sidecar is present; no false line warning; `--by-line` returns the needed locator data.

### W3 — Librarian variety and repair targets (P1)

**Files:** `scripts/retrieve.py`; `scripts/test_retrieve.py`; `docs/المكتبي-والاسترجاع.md`
**Change:** Add a `seen` list (cards already shown but not chosen) with reuse penalty or exclusion, and a `batch` request that takes several line needs and returns distinct rhythm and contour cards across the batch (target: at least 3 different rhythm templates across 4 role requests). Keep the 3–5-card rule for single requests. Let `repair` accept `locations` (line/bar numbers) and echo them in the response; keep card output. Update notes and policy text. Do not remove `used` or `avoid_templates`.
**Tests:** 4 single role requests with `used=[]`: documented example shows repeat behavior; with `seen` or `batch`, distinct rhythm templates ≥3 and no duplicate card ids in one response. Repair with locations returns the locations and the right `target_type`. All old retrieve tests pass; CLI errors still exit 2.
**Done when:** `line` requests can be varied without extra type-specific calls, repair carries line positions, and docs match the response schema.

### W4 — Mechanical helpers for writing and adapting lines (P1)

**Files:** new `scripts/line_helper.py`; new `scripts/test_line_helper.py`; `SKILL.md`; `install.sh`; `tests/test_install.py`; `docs/المكتبي-والاسترجاع.md`
**Change:** Add one small CLI with three mechanical jobs: (1) split input text into syllables using `abclib.syllabify`; (2) build a valid work-file line from explicit notes/durations and syllables, with chosen `_` positions, starting rest, meter, and automatic bar split/ties; (3) adapt a phrase card: transpose by semitones, choose register, replace `w:` tokens with new syllables, keep or change the first/last note as instructed. It must not invent pitch, rhythm, or contour. Output is work-file ABC with a section comment and provenance placeholder. Add helper to `install.sh` allowlist and README table.
**Tests:** Formatter output passes `abclib.read_abc(strict=True, require_lyrics=True)` and bar sums; wrong syllable count fails cleanly with exit 1; `_` positions match input exactly; transpose changes all pitches by the same amount and stays in MIDI 40–96 or fails clearly; phrase adaptation cannot copy ≥12 events unchanged if the agent asks for edits (test with a changed note); installed copy contains the helper and runs.
**Done when:** A line can be written from chosen card data with no hand bar math; phrase cards can be adapted by command; install test passes.

### W5 — Quality guardrails and warning wording (P1)

**Files:** `SKILL.md`; `scripts/abclib.py`; `scripts/stats.py`; `scripts/corrupt.py`; `scripts/check.py`; `scripts/test_check.py`; `thresholds.json`; `docs/الفاحص-والعتبات.md`
**Change:** Rewrite Step 7–8: warnings are signals to inspect, not a zero score; make fixes for musical reasons; do not insert rests, `_`, or rhythm figures only to move a ratio; if a warning stays, say why. Add two metrics and warnings, with limits computed from the build references only by `stats.py`: (a) share of lines that start with the same entry/rest pattern above the build high limit; (b) share of lines with melisma at the line end, or with any melisma, above the build high limit. Add corrupt seeds for "rest at every line start" and "`_` at the end of every line" and test that they are warned. Make sure normal references do not gain new failures that break the existing held-out tests; warnings are not structural errors.
**Tests:** `python3 scripts/stats.py` regenerates `thresholds.json`; `test_check.py`: new seeds trigger the new warning codes; existing 29 held-out references stay structurally accepted; existing 10 seeds still detected; warning messages include positions. Doc test checks the new wording is in `SKILL.md`.
**Done when:** Degenerate uniform output gets a warning, the skill tells the agent not to chase numbers with filler edits, and `thresholds.json` is generated, not hand-edited.

### W6 — Release v0.1.1 (P0)

**Files:** `README.md`; `CHANGELOG.md` (new); `docs/DECISIONS.md` (new if missing); `PROGRESS.md`; `PLAN-v0.1.1.md` → `docs/archive/PLAN-v0.1.1.md`; affected docs
**Change:** Reread every changed doc top to bottom; fix rot, contradictions, and confusing lines. Update README file table and status. Write `CHANGELOG.md` with v0.1.1 changes. Add the §9 decision rows to `docs/DECISIONS.md`. Update `PROGRESS.md` to done. Move plan to `docs/archive/`. Run full suite. Tag `v0.1.1` and push all commits and tags. Do not force-push.
**Tests:** Full suite: `test_check.py`, `test_retrieve.py`, `test_phase4b.py`, `test_yue2.py`, `test_line_helper.py`, `tests/test_install.py`. All green. Check installed skill from a temp folder.
**Done when:** `v0.1.1` tag is pushed, changelog and decision rows exist, plan is archived, README/doc links are valid, `PROGRESS.md` is current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.1.1`, baseline tag `pre-v0.1.1`, release tag `v0.1.1`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated files, except the tracked report files `check_test_report.json`, `retrieve_test_report.json`, and `phase4b_test_report.json` when the suite intentionally changes them.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.1.1` |
| C1 contract and checks | W1–W2 | none |
| C2 tools and guardrails | W3–W5 | none |
| C3 release | W6 | `v0.1.1` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 input/output contract | W0 |
| 3 | W2 exporter and checker correctness | W1 |
| 4 | W3 librarian variety and repair | W2 |
| 5 | W4 mechanical helpers | W3 |
| 6 | W5 quality guardrails | W4 |
| 7 | W6 release | W1–W5 |

## 7. Out of scope

- **Instrumental layer in `Ins`.** The current target format only needs vocal notes plus rests. Revisit when the downstream target asks for instrumental notes.
- **Syllable-weight checker (long/short word parts vs note lengths).** A real quality gap, but it needs corpus measurement and a safe design. Revisit after v0.1.1.
- **Automatic melody composer.** Helpers stay mechanical; the agent still chooses and adapts.
- **Loosening gates, approved warning lists, or manual threshold edits.** Warnings stay warnings; bad shortcuts are caught, not accepted.
- **Human A/B listening test (phase 5) and the bank B/C expansion.** They remain separate work from the existing phase plan.

## 8. Definition of done

- [x] W1: `SKILL.md` states tags, repeats, `Ins` rests, `syllabify`, `_` policy, bar range, section comments, retrieval per need, and `--maqam`; doc check passes.
- [x] W2: exporter ignores provenance for labels; native and work checks agree with the sidecar; `--by-line` works; tests pass.
- [x] W3: librarian `seen`/`batch` variety and repair locations work; tests and docs match.
- [x] W4: `line_helper.py` formats lines, syllabifies, and adapts phrase cards; added to install allowlist; tests pass.
- [x] W5: new uniformity warnings generated from build data; skill says not to chase warnings with filler; tests pass.
- [x] Full suite is green and changed docs are reread.
- [x] Version and changelog updated, plan archived in `docs/archive/`, release tagged `v0.1.1`.
- [x] Every step pushed; `PROGRESS.md` is current; decisions recorded in `docs/DECISIONS.md`.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-25 | Keep hard gates and warning thresholds; add opposite-side warnings for uniform line starts and line-ending melisma instead of relaxing checks. | proposed |
| 2026-12-25 | Fix the input contract: bracketed style tags guide mood; structural tags map to song-part tags; repeated lines are kept; `Ins` is rests only. | proposed |
| 2026-12-25 | Helpers are mechanical only: format, syllabify, transpose/adapt chosen material; no automatic melody choice. | proposed |
| 2026-12-25 | Native check uses sidecar line groups and skips line-only warnings when no sidecar exists. | proposed |
| 2026-12-25 | Release v0.1.1 gets a changelog, a decision log, and a release tag; no new package version file. | proposed |
