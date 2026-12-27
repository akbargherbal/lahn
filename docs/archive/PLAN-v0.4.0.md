# Implementation Plan — v0.4.0: close the recurring skill gaps from the v0.3.1 trial

**Date:** 2026-12-27
**Status:** implemented and released in v0.4.0
**Base:** `main` at `a837bc1`; version 0.4.0 (from 0.3.1)
**Source:** owner request after reading `reports/v031_handoff.zip` (`analysis/findings/final_report.md`, `deviations.json`, `open_questions.md`) from the 44-line Ajam v0.3.1 trial
**One sentence:** Remove the repeatable skill and tool traps that made one v0.3.1 trial spend 62 shell calls and 560s — enforce retrieve before the worksheet, make the worksheet one-pass with partial reruns, put BPM/duration/rest and `fit:cycle` rules into the tools and `SKILL.md`, and add compact verification/schema references — with no automatic melody choice and no new quality gate.

## 0. In plain words

The v0.3.1 trial succeeded at the gates, but it spent far more calls, time, and context than the expected path. The investigation split the causes into two groups:

- **Repeatable skill/tool traps.** These will happen again on almost every poem unless we change the wording or the tools: the worksheet ran four times because nothing made the agent decide melisma/note count and `exact_len` first and there was no line filter; the skill demands manual choice but gave no small helper, so the agent wrote six runs of `build_plan.py`; the BPM/duration/rest rules were only partially in `SKILL.md`; the docs said one thing about `fit:cycle` while the compiler accepted the opposite; and `verify_provenance` had no concise summary or schema.
- **Agent and platform work.** Musical choices, arithmetic slips, unexpected line cases, and the late automatic compaction are not rules we can pre-write. This release adds information and guards, not a melody chooser.

What this release does **not** do: add an automatic card selector or plan builder, add an automatic melisma generator, change warning thresholds or blocking gates, change the bank, or judge musical quality. Harness compaction settings are a platform issue, not a skill release change.

## 1. Source review

| Claim from the v0.3.1 investigation | Verdict | What this plan does |
|---|---|---|
| `retrieve` for blueprint/motif came at seq 26 after 21 messages of worksheet work | true (seq 5–25 before seq 26) | W1 adds a real worksheet gate requiring saved blueprint and motif briefs |
| `plan_worksheet` ran 4 times (seq 5, 16, 18, 20) costing ~94s | true | W2 adds `--lines`/`--summary`, makes `--brief` real, and returns a non-exact fallback alternative; SKILL states the one-pass pre-check |
| The skill asks manual choice but offers no helper; agent wrote `make_expanded.py` and `build_plan.py` six times (~56s) | true | W2/W3 state the no-global-selector rule plainly and point to existing mechanical helpers; no auto selector is added |
| BPM swung 104→86→88→76→104 and the whole plan was rebuilt after an accepted check (~46s) | true (agent arithmetic/decision; rules were missing from quick `SKILL.md`) | W3 puts the duration formula, final-bar padding, BPM direction, and rest-share target in `SKILL.md` and tool output |
| `SKILL.md` forbids all-lines `fit:cycle`, but compiler/verifier accepted 44/44 rhythm and 16/44 contour cycles | true | W3 adds cycle counts/warnings in the manifest and aligns wording in SKILL/docs; no new blocking gate |
| `verify_provenance` output was read with wrong keys (seq 35–36) | true (agent + tool surfacing) | W4 adds `verify_provenance.py --brief` with the exact summary keys and `--schema` for tools |
| `post_join_review` was added late in seq 53 and forced a second export (~21s) | true (workflow checklist missing) | W4 puts `post_join_review` in the pre-first-export checklist and requires the `manual_provenance_unverified` note when true |
| ~99KB of docs/code were read before compile (seq 2,3,8,9,12) | true | W4 adds compact `--schema` output and a short reference path; SKILL keeps operational rules and points to schemas |
| Compaction fired at 170k and the thin summary caused re-reading in seq 45–57 | true | Out of scope for v0.4.0 (harness/platform setting; track separately, do not blame the skill) |
| Wrong `cat` filename exit 1 (seq 6), wrong arithmetic, odd-line cases | true; agent responsibility | Left to the agent; W4 reduces lookup friction only |

## 2. Decisions to approve

1. **Brief gate before the worksheet.** `plan_worksheet.py` accepts `--blueprint-brief PATH` and `--motif-brief PATH` (or the same two keys inside the input header under `briefs`) and fails with exit 1 if either file is missing, unreadable, not `status: ok`, or has no candidates. `--allow-missing-briefs` is a clearly marked legacy/pilot escape that records `briefs_missing: true`; normal `SKILL.md` flow uses the gate. No tool chooses the blueprint or motif.
2. **One worksheet pass with partial reruns.** A full poem worksheet is run once. `--lines` accepts line numbers/ranges and filters only those lines from the input; `--summary` prints a compact per-line overview (counts, tokens/melisma positions, top ids and fit modes) while `--out` still writes the full JSON. `--brief` actually shortens candidate rows. When exact rows exist, the worksheet also returns at most one best non-exact alternative if available. Deciding melisma positions and note count before the first run is an explicit `SKILL.md` step.
3. **No global selector or rebuild script.** `SKILL.md` says in plain words not to write a script that re-selects or rebuilds all lines, and names the allowed mechanical helpers (`retrieve.py --needs-file`, `plan_worksheet.py --lines`, `line_helper.py`). We add no automatic melody/card/melisma chooser.
4. **BPM, duration, and rests are written rules plus tool facts.** `SKILL.md` states: `nominal_duration_s = total_ticks / 8 * 60 / BPM`; lowering BPM lengthens the score; final `duration_s` includes the closing-bar padding; the rest-share warning band comes from `thresholds.json` (`0.15`–`0.50`) with a short planning formula. `plan_compile.py --manifest` adds `rest_share_estimate` and accepts `--bpm-table BPM[,BPM...]` to report `duration_by_bpm` from compiled ticks without recompiling or changing BPM. Advisory only.
5. **`fit:cycle` is consistent everywhere.** Keep the compatibility path, but record it honestly: `plan_compile.py` and `verify_provenance.py` report `fit_cycle_counts` and add a non-blocking `bulk_cycle_fit` warning when a component uses `fit: cycle` on more than half the lines. `SKILL.md` and `docs/منهج-التكييف-والبنك.md` say the same thing: cycle is allowed only after per-line review; changed length is `bank_adapted`. No new blocking gate.
6. **Compact verification and tool schemas.** `verify_provenance.py --brief` prints one flat summary object (`status`, `pass`, `verified_lines`, `n_lines`, `verified_share`, `issues`, `issues_count`, `manual_provenance_unverified`, `fit_cycle_counts`, `warnings`) while the full JSON stays the default. `plan_scaffold.py`, `plan_worksheet.py`, `plan_compile.py`, and `verify_provenance.py` accept `--schema` and print a compact JSON description of their input fields and CLI flags.
7. **Pre-export checklist and honest delivery note.** `post_join_review` is listed in `SKILL.md` before the first export after reading `--compare`; if the agent skips it, the first export is still valid, but re-exporting only to add prose is discouraged. The delivery note mentions `manual_provenance_unverified: true` when present. These are documentation/test rules, not new gates.

## 3. Base state

Measured on 2026-12-27 on `main` at `a837bc1`: all 18 suites run individually green: 15 `scripts/test_*.py` (`test_retrieve.py` 71/71 + 25 CLI; `test_plan_scaffold.py` 1 skipped; `test_yue2.py` 52/52) plus `tests/test_install.py` 9/9 and `tests/test_skill_docs.py` 7/7. Trial baseline from `reports/v031_handoff.zip`: 62 shell calls, 57 assistant messages, 559.9s wall, 294.9s tools, 307,370 tool-output chars, peak context 170k; top repeatable deviations ≈248s.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No gate requires blueprint/motif briefs before worksheet | `SKILL.md:22-27,31-35`; `scripts/plan_worksheet.py:451-522` | `retrieve` arrived at seq 26 after 21 messages |
| 2 | Worksheet has no `--lines`/`--summary`; `--brief` only sets a flag; no non-exact alternative when exact exists | `scripts/plan_worksheet.py:349-356,451-467,500-501` | 4 full worksheet runs (seq 5,16,18,20), ~94s |
| 3 | No explicit pre-run melisma/note-count step; no stated ban on global selector scripts | `SKILL.md:22-24,32-35`; `docs/منهج-التكييف-والبنك.md:85-96` | `make_expanded.py`/`build_plan.py` written and run 6 times |
| 4 | Duration/BPM/rest rules not together in quick SKILL; manifest lacks planned rest estimate and BPM table | `SKILL.md:22,91`; `scripts/plan_compile.py:835-876`; `scripts/check.py:344-355`; `thresholds.json` `rest_share` 0.15–0.50 | BPM 104→86→88→76→104; two rebuilds (seq 41–42, 46.3s) |
| 5 | `fit:cycle` prohibition in SKILL vs acceptance in compiler/docs | `SKILL.md:24,33`; `docs/منهج-التكييف-والبنك.md:71`; `scripts/plan_compile.py:130-142,392-460` | 44/44 rhythm and 16/44 contour cycles accepted with no warning |
| 6 | Full verifier JSON has no flat summary; no `--schema` on authoring tools | `scripts/verify_provenance.py:136-160`; `SKILL.md:70-75` | wrong-key read at seq 35–36; ~99KB docs/code read early |
| 7 | `post_join_review` not in pre-export checklist; delivery note may omit unverified-manual flag | `SKILL.md:27,72,221` | `post_join_review` added at seq 53; second export (seq 54, 21.1s) |
| 8 | Harness compaction is late/thin | platform/session setting (outside skill files) | 170k peak at seq 43; re-reads in seq 45–57 |

**Already works and stays:** scaffold and `duration_prior`, read-only worksheet policy, retrieve `--needs-file`/`--brief`/`--pool-top`, mechanical compiler strict defaults and provenance shares, `verify_provenance` full report and exit codes, checker thresholds/warnings, export/YuE2 checks, all existing tests and example music.

## 4. Workstreams

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.4.0.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Confirm push access; create branch `release/v0.4.0`; commit this plan and index entry; tag `pre-v0.4.0`; push. Leave untracked session exports and `local_workspace/` out of git; keep historical `reports/v031_handoff.zip` tracked.
**Tests:** baseline 18 suites green as measured above.
**Done when:** branch and baseline tag pushed.

### W1 — Require blueprint and motif briefs before worksheet (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `tests/test_skill_docs.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`
**Change:**
- Add `--blueprint-brief PATH` and `--motif-brief PATH` options and header `briefs: {blueprint, motif}` (CLI wins). Validate both files: readable JSON, `status == "ok"`, and at least one candidate/group item; otherwise return exit 1 with `error.code == "briefs_missing"` or `"briefs_invalid"` and a short message naming the missing side.
- Add `--allow-missing-briefs` legacy/pilot escape; when used, the output header/record has `briefs_missing: true` and a warning. The worksheet remains read-only and never chooses a blueprint/motif.
- Update `SKILL.md` fast path: after scaffold, run `retrieve.py --need '<blueprint>' --brief --out blueprint_brief.json` and the same for `motif`, then pass both to `plan_worksheet.py`; record paths/ids in `plan.json` provenance. Update `docs/مثال-كامل.md` so its example starts with the two retrieve calls and saves the brief files.
**Tests:** valid brief fixtures pass; missing/invalid/wrong-status files fail with the right code; `--allow-missing-briefs` succeeds with warning; example commands still run; doc tests assert the order phrases.
**Done when:** worksheet refuses a run without valid briefs unless explicitly bypassed, and docs/example show the exact retrieve commands.

### W2 — One-pass worksheet with real summary, brief, partial rerun, and fallback alternative (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/مثال-كامل.md`
**Change:**
- Add `--lines SPEC` (`5,16-18,29`): validate line numbers against the input, run and return only selected lines; echo `header.lines_filter`. Input can remain the full poem needs file.
- Add `--summary`: print a compact JSON overview to stdout: header + per line (`line`, `section`, `n_notes`, `syllable_count`, `melisma_positions`, `exact_preference`, top rhythm/contour/cadence ids and their fit modes, candidate counts). With `--out`, the full worksheet JSON is still written to the file (same pattern as retrieve `--brief` + `--out`). Without `--out`, summary is stdout.
- Make `--brief` meaningfully shorter: keep ids, type, fit mode/list lengths, score, and one-line reason/summary; drop long preview/policy lists. Keep full rows unchanged without `--brief`.
- In exact-preference mode, when exact rows exist and a non-exact row exists, append at most one best non-exact alternative per type after the exact rows, marked `fit.mode != "exact"` and `fallback_alternative: true`; update expected row-count tests.
- `SKILL.md`: decide melisma positions and note count using tokens/syllables before the first worksheet; run one full worksheet; if the count changes, rerun only affected lines with `--lines`. `exact_len` choice is explicit; no loop over all 44 lines for more samples.
**Tests:** `--lines` returns exactly the requested lines and rejects bad specs; `--summary --out` writes full file and prints compact summary; `--brief` output is smaller and has the documented keys; non-exact alternative appears when available and never when none; all existing worksheet tests updated with brief fixtures.
**Done when:** tests green, example shows one worksheet call with briefs and `--summary`, and no CLI path requires editing 44-line input to rerun one line.

### W3 — Put BPM/duration/rest and `fit:cycle` rules into tools and SKILL (P1)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md`, `tests/test_skill_docs.py`
**Change:**
- `plan_compile.py`: in `manifest.summary` add `rest_share_estimate` computed from the same final ABC metrics/definition as `check.py` (note time vs span; keep precision consistent with `check.py`). Add optional `--bpm-table BPM[,BPM...]` (1–240 range validation) that adds `duration_by_bpm` to the manifest (and prints it once to stderr when `--manifest` is absent) using `total_ticks_32 / 8 * 60 / BPM`; it never changes the score BPM.
- `plan_compile.py` and `verify_provenance.py`: add `fit_cycle_counts` (rhythm/contour/other counts per line) to summary/output and an advisory `warnings` list entry `bulk_cycle_fit` when a component uses `fit: "cycle"` on more than half of lines. Exit codes stay unchanged; no new blocking gate.
- `SKILL.md`: put in the quick path/planning section: BPM formula, “lower BPM lengthens duration”, closing-bar padding is included in final exported `duration_s`, `plan_compile --bpm-table` usage, rest-share band `15%–50%` from `thresholds.json` and the planning rule “total rest units ≥ 0.176 × note units” (documented as approximate, checker remains authority). State plainly: never rebuild the whole plan just to change BPM after measurement; use the formula/local line edit.
- Align `SKILL.md` and `docs/منهج-التكييف-والبنك.md` on `fit:cycle`: allowed only after per-line review; changed length is `bank_adapted`; bulk use is warned by the tools; update/remove contradictory wording.
- Add explicit SKILL paragraph banning scripts that re-select/rebuild all lines; list allowed mechanical helpers (`retrieve.py --needs-file`, `plan_worksheet.py --lines`, `line_helper.py`).
**Tests:** manifest `rest_share_estimate` matches `check.py` metric on fixture ABC; `--bpm-table 76,88,104` converges with `nominal_duration_s` at current BPM and scales linearly; invalid BPM rejected; bulk-cycle fixture reports warning and exit 0; below-half fixture has no warning; docs tests assert new phrases and no contradictory `cycle` sentence.
**Done when:** tests green, a plan with only BPM change can be evaluated without rewriting all lines, and `cycle` wording agrees across SKILL/docs/tools.

### W4 — Compact verification, schemas, and pre-export checklist (P1)

**Files:** `scripts/verify_provenance.py`, `scripts/plan_compile.py`, `scripts/plan_worksheet.py`, `scripts/plan_scaffold.py`, `scripts/test_verify_provenance.py`, `scripts/test_plan_compile.py`, `scripts/test_plan_worksheet.py`, `scripts/test_plan_scaffold.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:**
- `verify_provenance.py`: add `--brief` printing one flat JSON object with `status`, `pass`, `verified_lines`, `n_lines`, `verified_share`, `issues` (short list/count), `issues_count`, `manual_provenance_unverified`, `fit_cycle_counts`, `warnings`. Keep full JSON as default and `--compact` as minified full.
- Add `--schema` to `plan_scaffold.py`, `plan_worksheet.py`, `plan_compile.py`, `verify_provenance.py`: print concise JSON schema-like help (accepted top-level keys per input object + CLI flags + exit codes), exit 0, no bank load needed where possible. Point `SKILL.md` tool section to `--schema`/docs instead of listing every field inline.
- `SKILL.md` restructure into one clear instruction set: quick path (with retrieve-before-worksheet and one-pass worksheet), common costly mistakes (no global selector, no BPM rebuild), planning rules (duration/rest/cycle), pre-export checklist (`post_join_review` after `--compare`, before first export; verify `--brief`; final `yue2_check` and `--compare`), delivery note includes `manual_provenance_unverified` if true. Keep detailed tool fields in docs/`--schema`; no rot/duplicate versions.
- Update `docs/مثال-كامل.md` command/output excerpts for `--brief`, `--summary`, `--schema`, `rest_share_estimate`, and `fit_cycle_counts` where relevant; keep example music unchanged.
**Tests:** `verify_provenance --brief` returns one object with all required keys and same pass status as full; `--schema` returns 0 and expected key names for each tool; doc tests assert revised SKILL phrases; example commands still work.
**Done when:** tests green, changed docs reread for rot/contradiction/confusion, and `SKILL.md` reads as one instruction set.

### W5 — Release v0.4.0 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `docs/archive/PLAN-v0.4.0.md`
**Change:** Reread every changed doc and `SKILL.md` top to bottom as a fresh reader. Add changelog entry, decision rows, plan status `released`. Run full suite. Replay the saved 44-line trial inputs (extract from `reports/v031_handoff.zip` into `/tmp/opencode`, do not commit generated files) through the new order gate/worksheet/compile/verify path to confirm the gate works and record call/cost metrics against the 62-call baseline. Tag `v0.4.0`, merge `release/v0.4.0` into `main` fast-forward, push `main` and tag, verify both point at the release commit.
**Tests:** full suite green on release commit; replay gate fixture passes; docs tests green.
**Done when:** release merged and pushed, `PROGRESS.md` current, and the owner has the replay metrics (no listening claim).

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.4.0`, target branch `main`, baseline tag `pre-v0.4.0`, release tag `v0.4.0`.
- **Start:** check push access; never print or save tokens. Keep `local_workspace/` ignored and leave untracked session export files untracked. Branch from `main` at the baseline commit; commit this plan and index update; tag `pre-v0.4.0`; push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.4.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except historical archive `reports/v031_handoff.zip` stays tracked; replay/verification scratch files live in `/tmp/opencode` and are not committed.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.4.0` |
| C1 repeatable fixes | W1–W4 | none |
| Release | W5 | `v0.4.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 brief order gate | W0 |
| 3 | W2 one-pass worksheet | W0 (docs example overlaps W1) |
| 4 | W3 planning rules and `fit:cycle` | W1, W2 (manifest/verify tests share fixtures) |
| 5 | W4 compact verification, schemas, checklist | W2, W3 |
| 6 | W5 release and replay | W1–W4 |

## 7. Out of scope

- **Automatic card selector, plan builder, or automatic melisma/note expansion generator.** Rejected: the agent chooses music; helpers stay mechanical.
- **Changing warning thresholds, blocking gates, phrase cap, or bank data.** The trial showed friction, not a threshold defect.
- **Harness compaction threshold/summary format.** Platform setting, not a skill file; handle in a separate OpenCode/session configuration task.
- **BPM choice and musical judgment (key, motif, cadence, melisma placement, acceptance of `--compare` trade-offs).** The agent owns these; v0.4.0 gives formulas and facts, not taste.
- **Agent arithmetic/coding mistakes and rare input anomalies.** Tests and clearer output reduce them; the agent remains responsible.
- **Audio listening and quality evaluation.** Outside automated gates; remains owner listening.

## 8. Definition of done

- [ ] Worksheet refuses missing/invalid blueprint+motif briefs unless the marked legacy escape is used; docs/example show retrieve first.
- [ ] `--lines`, `--summary`, real `--brief`, and one non-exact alternative work; one full worksheet + partial reruns replace 4 full runs.
- [ ] `SKILL.md` clearly bans global selector/rebuild scripts and points to allowed mechanical helpers; no auto selector added.
- [ ] `plan_compile` reports `rest_share_estimate`, `--bpm-table` scales duration without changing BPM, and SKILL documents BPM/duration/rest rules.
- [ ] `fit:cycle` wording matches across SKILL/docs/tools; bulk cycle warning is advisory and exit codes unchanged.
- [ ] `verify_provenance --brief` gives the flat summary keys; authoring tools expose `--schema`; SKILL includes pre-export checklist and `manual_provenance_unverified` delivery note.
- [ ] Full suite is green and changed docs are reread for rot/contradiction/confusion.
- [ ] Version and changelog updated, plan archive status updated, `release/v0.4.0` merged into `main` and pushed with `v0.4.0` tag; `PROGRESS.md` current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-27 | Require saved blueprint and motif briefs before `plan_worksheet`; legacy bypass records missing briefs. | accepted by owner |
| 2026-12-27 | Worksheet supports `--lines`, `--summary`, real `--brief`, and one non-exact fallback alternative; no automatic choice. | accepted by owner |
| 2026-12-27 | Add no global selector or melisma generator; state the ban and list mechanical helpers in SKILL. | accepted by owner |
| 2026-12-27 | Put BPM/duration/rest formulas in SKILL and `rest_share_estimate`/`--bpm-table` in compiler; advisory only. | accepted by owner |
| 2026-12-27 | Keep `fit:cycle` compatibility but report counts and add non-blocking `bulk_cycle_fit` warning; align docs. | accepted by owner |
| 2026-12-27 | `verify_provenance --brief` flat summary; `--schema` on authoring tools; `post_join_review` before first export. | accepted by owner |
| 2026-12-27 | Do not change warning thresholds, gates, bank, or add automatic selectors in v0.4.0. | accepted by owner |
