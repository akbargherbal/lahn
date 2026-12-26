# Implementation Plan — v0.3.0: fix hidden defects, then pilot four improvements

**Date:** 2026-12-26
**Status:** implemented and released in v0.3.0
**Base:** `main` at `6f53370`; version 0.3.0 (from 0.2.3)
**Source:** `docs/feasibility-study-improving-the-lahn-skill.md` and owner decisions on 2026-12-26
**One sentence:** Fix the five measured defects from item 4 first, then run small, listenable pilots of items 3, 2, 5 and 1; adopt each pilot only if the owner hears or sees a real benefit.

## 0. In plain words

The study found five real defects in how the skill works today. Those get fixed and tested first, because the later pilots depend on them being trustworthy.

Then four ideas are tried in small doses, one at a time. Each one has a stop where you listen to a before/after pair (or look at a small report) and say yes, change it, or drop it. Nothing becomes the default until you say yes.

Item 6 (maqam conversion) is dropped: the agent can already write directly in Kurd, Ajam and Hijaz. The study and decision log get one line saying so.

What this release does **not** do: change warning thresholds, add beauty metrics, add an automatic planner, or grow the bank. A passing checker is still not proof that a melody sounds good.

## 1. Source review

| Claim (from study) | Verdict | What this plan does |
|---|---|---|
| Card rests and entry offsets are not carried into compiled lines | true | W1 carries them unless the plan explicitly overrides |
| "Changed from card" only reports yes/no and lengths | true | W2 adds measurable change fields |
| An unrelated explicit list beside a cited card still reports `full_bank` | true | W2 labels it by what was actually used |
| Tier C phrases count words as syllables and are returned first | true | W3 excludes untrusted C phrases by default |
| Rest writing is not standardised | true, but the target style is a choice | W4 picks one convention and tests it |
| `SKILL.md` is long and repeats docs | true | W5 trims it and checks a fresh reader can still follow it |
| Item 2/3/5/1 benefits are untested musically | true | W6–W9 are opt-in pilots with owner checkpoints |

## 2. Decisions to approve

1. **Rest convention.** Lowercase `z`/`zN` for rests inside a bar (split at bar boundaries, as now). Uppercase `Z` only for a full-bar rest and `ZN` for multi-bar silence. Every voice ends with a full-bar `Z`. This matches what the exporter and `yue2_check.py` already require and keeps the common reference style.
2. **Pilots stay opt-in.** New search features, plan fields, ledger and copy guard are behind flags/defaults that leave current behaviour unchanged until the owner approves at the checkpoint. Pilot tools are installed with the skill so the owner can trial from `main`.
3. **Ledger location.** The optional usage log is written only when a workspace path is passed, never inside the installed skill folder. Default is off.
4. **Excluding tier C phrases.** Default phrase search drops C phrase cards whose text has no vowel marks or where syllable count equals word count. A flag `--tiers C` still shows them for inspection. Pure correction of a measured defect, not a new policy.
5. **Drop item 6.** Update the study's recommendation and add a decision row. Direct writing in non-Nahawand maqams stays as is.

## 3. Base state

Measured on 2026-12-26: the study's scripts ran read-only under `/tmp/opencode`. Suite command: the per-file test scripts listed in `CHANGELOG.md` v0.2.3, result green.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Card rests/entry not carried | `scripts/plan_compile.py:290-344,355-402` | Compiled lines lose card rests and entry offsets |
| 2 | Change measure is yes/no | `scripts/plan_compile.py:145-160,317-326,372-381,454-462` | Unrelated explicit rhythm still labelled `full_bank` |
| 3 | Untrusted C phrases returned first | `scripts/retrieve.py:67-76,408-417`; `scripts/yt500_lyrics.py:232` | 12/15 sample phrase searches picked C first |
| 4 | Rest tokens inconsistent | `scripts/line_helper.py:114-133`; `scripts/yue2_check.py:99-128` | No single rule; `Z` only at end |
| 5 | `SKILL.md` bloat | `SKILL.md:47-80,200-220,234` | 236 lines, 3,107 words, repeats docs |
| 6 | `n_syllables` does not steer rhythm search | `scripts/retrieve.py:864-913` | Same top 5 for 5/11/14/22 syllables |
| 7 | No cross-session usage memory or copy guard | no file | Repeats and exact copies possible |
| 8 | No complete single-line card | `scripts/retrieve.py:61`; `scripts/bank.py:575-633` | Agent combines one-bar rhythm + contour itself |

**Already works and stays:** plan scaffold, worksheet, compiler explicit overrides, `check.py --compare`, provenance verification flow, tier policy flags, `--brief`, all warning thresholds, phrase cap, mechanical-only rule, and the 5 phase4b A/B kit.

## 4. Workstreams

### W0 — Baseline and branch (P0)

**Files:** `docs/feasibility-study-improving-the-lahn-skill.md`, `docs/DECISIONS.md`
**Change:** Check push access. Commit the study's item 6 as "dropped by owner decision" and add its decision row. Branch `release/v0.3.0`, tag `pre-v0.3.0`. Run the full suite and record it in `PROGRESS.md`.
**Tests:** full suite green before any edit.
**Done when:** branch pushed, tag exists, baseline recorded.

### W1 — Carry card rests and entry positions (P1, item 4a)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, tests
**Change:** When the plan gives no explicit entry rest/offset, read the rhythm card's `first_rest_mode_16`/`typical_rest_patterns` and contour card's `entry_offset_16`/`gap_before_16`. When the plan gives an explicit value, use it and record `override: true` in the provenance detail. Never override an explicit value.
**Tests:** known leading-rest card compiles with it; explicit override wins and is reported; contour gap carries; existing fixtures unchanged.
**Done when:** new tests green, existing plan-compile/provenance tests green.

### W2 — Real change measure and honest source label (P1, item 4b)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, docs describing provenance, tests
**Change:** Extend `_fit_effect` with changed note count, duration share changed, interval-step change share. If an explicit list replaces a card's content, the component is `explicit` (or `bank_adapted` only when it actually shares most pitches), and the line is not `full_bank` unless a bank component was used unchanged or lightly adapted. Define the threshold in one sentence in docs. Keep old fields present for compatibility.
**Tests:** same-length unrelated replacement is visibly different and not `full_bank`; one-note touch is small; provenance verify still passes on real plans.
**Done when:** tests green and one worked example in docs shows new fields.

### W3 — Exclude unreliable tier C phrases by default (P1, item 4c)

**Files:** `scripts/retrieve.py`, tests, docs
**Change:** Add the reliability check (vowel marks present; syllable count differs from word count when the text is unvocalized). Drop failing C phrase cards from default phrase candidates; expose with explicit `--tiers C` and a note. Do not delete bank files.
**Tests:** the 15 sample phrase needs no longer return failing C cards first; a trusted C card still appears; `--tiers C` still returns the excluded cards with a note.
**Done when:** default results A-first, tests green.

### W4 — Standard rest writing (P1, item 4d)

**Files:** `scripts/line_helper.py`, `scripts/plan_compile.py` if needed, `SKILL.md`/docs, tests
**Change:** Apply the approved convention from §2.1: lowercase inside-bar rests split at bar lines; `Z` for full-bar rests; `ZN` for multi-bar silence; final bar of each voice is a full-bar `Z`. Keep existing syntax accepted.
**Tests:** generated lines use the convention; `check.py`, `yue2_export.py`, `yue2_check.py` accept every fixture; exported final `Z` unchanged.
**Done when:** fixtures and new tests green.

### W5 — Trim `SKILL.md` (P1, item 4e)

**Files:** `SKILL.md`, possibly `docs/*`, `tests/test_skill_docs.py`
**Change:** Replace repeated tool descriptions and warning remedies with short pointers to the docs; keep every operational rule and command the agent needs. No new rules.
**Tests:** doc tests green; fresh-reader dry run of the quick route on one small poem with a checklist that no needed step disappeared.
**Done when:** shorter file, dry run passes, owner sees before/after size.

### W6 — Item 3 pilot: short plan block and post-join review (P2)

**Files:** `scripts/plan_scaffold.py`, `scripts/plan_compile.py` (read `plan` block only), `SKILL.md` (optional short block), tests, pilot scores under `local_workspace/` or `/tmp/opencode`
**Change:** Add optional `plan` block fields: one mood sentence, chosen climax line, calm line, motif card, motif return line numbers, intended breath at section joins. Add a post-join instruction: read `check.py --compare` and `--by-line`, adjust joins, record adjustments in provenance. Scaffold writes blanks only; it never chooses.
**Tests:** scaffold emits blank fields; compiler records them without effect on music; review adjustments recorded.
**Done when:** on 2–3 short poems there is a current version and a planned/reviewed version, blind audio pairs ready, token/size difference logged. **Owner checkpoint C2.**

### W7 — Item 2 pilot: poetry-aware search and diverse unranked candidates (P2)

**Files:** `scripts/retrieve.py`, `scripts/plan_worksheet.py`, extraction helper if needed, tests, docs
**Change:** Add soft scoring using syllable count and approximate long/short pattern for line-level cards (contour/phrase). No hard filter. Add opt-in candidate mode returning up to five candidates chosen to differ by pattern/entry/shape/reference, scores hidden or replaced by short reasons. Keep current default response unchanged.
**Tests:** 20 lines return five distinct candidates for most; rare patterns still return at least three; existing retrieve tests green.
**Done when:** comparison table of old vs new candidates and blind audio snippets on 1–2 poems ready. **Owner checkpoint C2.**

### W8 — Item 5 pilot: local ledger, exact-copy guard, variety hints (P2)

**Files:** new `scripts/copy_guard.py`, new `scripts/usage_log.py` (or one module), `scripts/retrieve.py` (opt-in ledger read), `scripts/verify_provenance.py` or `check.py` (guard call), tests, docs
**Change:** Append-only JSONL log written only to a passed workspace path: score id/session, card/reference ids, poem hash, meter, tempo, maqam. Retrieval accepts an optional ledger/avoid list for caps or penalties. Exact-copy guard compares new lines against reference pitch/duration sequences (n-grams) and rejects exact or near-exact copies; threshold documented. Variety uses recorded past ids, not randomness.
**Tests:** planted exact copy rejected; normal new line passes; three fresh workspace runs with same poem show reduced top-card repetition and no card over cap; each compiles and passes `check.py`.
**Done when:** three-session report and one blind pair ready. **Owner checkpoint C3.**

### W9 — Item 1 pilot: small whole-line shelf (P2, after W8 guard)

**Files:** extraction script (e.g. `scripts/lines_pilot.py`), `bank/lines_pilot.jsonl` or `/tmp/opencode` output outside skill paths, `scripts/retrieve.py` opt-in, tests
**Change:** Extract 20–50 single sung lines (rhythm, notes, rests; no lyrics) from references, deduplicated, with source id and boundaries. Expose only through an opt-in retrieval path; never exact copy. Guard from W8 applies.
**Tests:** extraction count and dedup match study; guard flags unadapted copies; opt-in search returns shelf cards; default behaviour unchanged.
**Done when:** blind pairs of current-built vs shelf-adapted lines for two short poems ready. **Owner checkpoint C4.**

### W10 — Release and promotion decisions (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/archive/`, all changed docs, `bank/` if a pilot is promoted
**Change:** At each owner checkpoint, either promote (flip default or add card type, with tests/docs) or drop (remove pilot code and tests, keep a decision row). No pilot becomes default without the owner's listening answer recorded. Reread every changed doc top to bottom for rot, contradiction and confusion. Fresh-read `SKILL.md`. Bump version, update changelog, tag, merge into `main`, push.
**Tests:** full suite green on final release commit.
**Done when:** `main` and tag point at the release commit; decision rows added.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.3.0`, target branch `main`, baseline tag `pre-v0.3.0`, release tag `v0.3.0`.
- **Start:** check push access; never print or save tokens. Commit a dirty tree as `baseline`, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.3.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except: none (pilot scores/audio stay in `local_workspace/` or `/tmp/opencode`, listed in the checkpoint report).
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.3.0` |
| C1 after fixes (owner listens to one before/after sample) | W1–W5 | none |
| C2 plan/review and pattern-search pilots (owner listens) | W6–W7 | none |
| C3 ledger/guard pilot (owner reviews and listens) | W8 | none |
| C4 shelf pilot (owner listens; only after C3 if guard kept) | W9 | none |
| Release | W10 | `v0.3.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 rests/entry carry-over | W0 |
| 3 | W2 change measure and source label | W0 |
| 4 | W3 tier C phrase exclusion | W0 |
| 5 | W4 rest convention | W1 |
| 6 | W5 trim `SKILL.md` | W1–W4 doc changes |
| 7 | Owner checkpoint C1: listen, approve moving to pilots | W1–W5 |
| 8 | W6 plan/review pilot | C1 |
| 9 | W7 poetry-aware search pilot | C1 |
| 10 | Owner checkpoint C2: listening answers | W6–W7 |
| 11 | W8 ledger and copy-guard pilot | C2 |
| 12 | Owner checkpoint C3 | W8 |
| 13 | W9 whole-line shelf pilot | C3 |
| 14 | Owner checkpoint C4 | W9 |
| 15 | W10 release and promotion/drop decisions | C4 |

## 7. Out of scope

- **Item 6 maqam conversion.** Dropped: direct writing already works in all four maqams. Revisit only if listening says direct writing sounds wrong.
- **Repairing tier C phrases (vocalizing lyrics).** Separate future project; W3 only excludes failing cards from default results.
- **Permanent usage caps, multi-user service, database.** Only if the W8 pilot shows the ledger matters.
- **New checker metrics, threshold changes, automatic planner, bigger bank.** No evidence they solve a measured problem.

## 8. Definition of done

- [ ] W1–W5 defects fixed, each with tests; suite green.
- [ ] W6–W9 pilots built behind opt-in switches, with checkpoint reports and owner answers recorded.
- [ ] Each pilot promoted or removed per owner decision; no dead pilot code.
- [ ] Study item 6 marked dropped; decision rows added.
- [ ] Full suite is green and changed docs are reread.
- [ ] Version and changelog updated, plan archived in `docs/archive/`, release tagged.
- [ ] `release/v0.3.0` merged into `main` and pushed; `main` and the release tag point at the release commit.
- [ ] Every step pushed; `PROGRESS.md` is current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-26 | Drop maqam conversion (item 6); keep direct target-maqam writing and soft scale check. | accepted by owner |
| 2026-12-26 | Carry card rests/entry offsets automatically unless explicitly overridden; record the override. | proposed |
| 2026-12-26 | Replace yes/no change report with measurable change; don't label unrelated explicit lists `full_bank`. | proposed |
| 2026-12-26 | Exclude vowel-less/word-count tier C phrases from default results; keep them under explicit `--tiers C`. | proposed |
| 2026-12-26 | Standard rest convention: lowercase `z` inside bars, `Z` full-bar, `ZN` multi-bar, final bar `Z`. | proposed |
| 2026-12-26 | Own pilot features stay opt-in until owner listening at checkpoints; no randomness for variety. | proposed |
