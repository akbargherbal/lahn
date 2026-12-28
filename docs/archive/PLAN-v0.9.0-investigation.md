# Investigation Plan — v0.9.0 evidence base: test the v0.8.0 session hypotheses

**Date:** 2026-12-28
**Status:** completed
**Base:** `main` at `8bc3cf9`; version 0.8.0
**Source:** owner discussion with Claude (`local_workspace/v080/claude_v080_discussion/critique.md`, `skill_critique.md`), two v0.8.0 session exports (`v080_dsl_01.json`, `v080_dsl_02.json`) and agent workspaces (`dsl_01`, `dsl_02`) in `local_workspace/v080/v080.zip`, following `docs/دليل-رصد-الجلسات.md`
**One sentence:** Test the nine hypotheses of `skill_critique.md` (plus rival explanations) against the two v0.8.0 sessions with the v0.6.0-style isolated investigation, then return one evidence-backed verdict per hypothesis as the input to the v0.9.0 plan — without changing the skill, bank, or thresholds.

## 0. In plain words

Two v0.8.0 scores were written by agents. The owner and Claude read them and wrote nine hypotheses about how the skill may have pushed the agents toward a weak song: a refrain that cannot return, song-level plans that only sit in documentation, a scaffold that offers spare parts per line, text that asks for variety, closed one-bar lines, melisma at line ends, no whole-song read before delivery, a silent instrument voice, and line-by-line register choices.

Before changing anything for v0.9.0 we test those hypotheses against what really happened in the two sessions. We work like v0.6.0: freeze the expected path and test matrix first, measure the saved outputs deterministically, export a cheap session strip, give each session to a separate isolated investigation group (A sees `dsl_01` only, B sees `dsl_02` only), read only bounded slices of thinking at decision points, and merge only after both reports are complete. Each hypothesis gets a verdict for each session and a pattern tag (`both` / `single`).

What this plan does **not** do: change `SKILL.md`, scripts, bank, thresholds, or gates; judge musical beauty; re-run the listening experiment; decide `Ins` intro/melody; implement v0.9.0. Those wait for the owner's approval of the diagnosis.

## 1. Source review

| Claim | Verdict | What this plan does |
|---|---|---|
| Both sessions ran on skill v0.8.0 | half: both session snapshots have `SKILL.md` md5 `ddadf9fe…` equal to `main` v0.8.0 and frontmatter says 0.8.0; exact snapshot-vs-commit match not yet checked | W1 hashes the whole skill snapshot against `8bc3cf9` and records the result before opening messages |
| Input poem is the same 44-line trial poem | true: both `ajam_f9cb7bf5.txt` copies are byte-identical to `local_workspace/ajam_f9cb7bf5.txt` (v0.6.0 input) | W1 records this; no cross-session blend with v0.6.0 numbers |
| H1: compiler forbids reusing a phrase card across the song | true mechanism (Claude ran a 2-segment card twice → exit 1); **causal role in these sessions unproven** | W1 rechecks the v0.8.0 snapshot; W2 measures card reuse per session; W5 searches traces for attempts, errors, and workarounds |
| H5: every line is padded into a closed bar | true mechanism in `line_helper._render_items` / `plan_compile.py`; causal role unproven | W2 measures `trailing_padding_share`, orphan tails at line boundaries vs mid-line vs source cards; W5 seeks attempts/awareness |
| H8: silent `Ins` is compliance with the skill, not agent failure | true (`SKILL.md` L50; export plan L32; no `Ins` notes in 177 refs); LoRA/other reason not found in files | W1 checks git history for `Ins`/`LoRA`; W2 confirms final scores; W5 checks whether agents considered it |
| Blind listening test preferred the original over literal refrain copy | true result, but flawed design (single listener, weaker chorus copied, lengths differ) | Record as a boundary, not as evidence that return is useless; do not start `repeat_of` from it alone and do not re-run listening here |
| H3: scaffold offers `rhythm`/`contour`/`melisma` slots and no `phrase` slot | inferred, not measured in the two sessions | W2 tests it **first** (`phrase_line_share`, per-line source distribution); if confirmed it lowers H1's weight |
| H2, H4, H6, H7, H9 | inferred from code/text/score, no trace evidence yet | W2 measures the artifact side; W5 tests each session's reasoning and edits separately |
| Rival explanations R1–R4 (model tendency; poem tags/style prompt; bank material; explicit notes ignoring cards) | open | W5 tests R1/R2/R4; W2 measures R2/R4 and factors for R3; R3's "memorable" part stays a listening question |
| Critique's fixed numbers (8 bars, `A,`–`c`, `e`/`g`) | out of scope as rules (philosophy §9) | Keep the goals only; do not import numbers into any candidate |
| Authoritative return, mandatory refrain, or a check that counts returns | rejected by owner/Claude | Out of scope; never add |

## 2. Decisions to approve

1. **Investigation only; no behavior change.** This plan adds reports, analysis tools/tests, and handoff packages. `SKILL.md`, runtime scripts, `thresholds.json`, and `bank/` stay untouched. The v0.9.0 implementation plan is written only after the owner accepts the diagnosis.
2. **Session isolation like v0.6.0.** Group A gets `dsl_01` only; group B gets `dsl_02` only. Neither knows the other session exists, its numbers, or its report. Same hypothesis list and instructions in both, but every group sheet is worded from its own session's outputs only. Merge only after both reports are complete. Every combined pattern is tagged `both` or `single`; numbers are never averaged across sessions.
3. **Verdict schema.** For each of H1–H9 and R1–R4, each group returns `confirmed` / `refuted` / `undetermined`, a confidence, and a causal role (`cause` / `contributor` / `present only` / `absent`). A mechanism that exists in code but never came up in a session is not reported as a cause of these scores. Rival explanations and any missed cause are reported too.
4. **Frozen before traces.** The expected path (`expected_path_v0.8.0.md`) is written from `SKILL.md` and docs only. The hypothesis test matrix is frozen from `skill_critique.md` before opening session messages. Then outputs are measured deterministically first; only after that are bounded trace slices read.
5. **Work runs on another machine through isolated handoff packages**, as for v0.6.0: `reports/v080_handoff_A.zip`, `reports/v080_handoff_B.zip`, and the coordinator `reports/v080_handoff.zip`; returned results are merged into `reports/v080_findings/`. The investigation runs on the other machine as subagents managed by the supervisor session there; each group's subagents see only their own group package and never receive the other group's files, numbers, or findings. Raw exports stay untracked in `local_workspace/` except inside the dedicated handoff zips (tracked like `reports/v060_handoff*.zip`).
6. **Models approved by the owner.** High effort for hypothesis/rival analysis and the final report: `opencode/deepseek-v4.1-flash-free` (DeepSeek 4.1 1214 Flash, free from OpenCode). Medium and low effort for structured workflow/cost/cross-check tasks: NVIDIA Nemotron 3.5 Super (`nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b`; use `opencode/nemotron-3.5-super-vl-free` only if the NVIDIA key is unavailable, and report it). No model for deterministic extraction/measurement. No `nvidia ultra`, no `opencode-session-skill-reviewer`.
7. **Keep the v0.6.0 checkpoint and philosophy.** Keep the phrase as primary unit, scale mapping, structural-only gate, post-writing review, multiple candidates, and the philosophy §9/§12 tests. Park refrain-candidate auditioning (owner); keep `Ins` melody/intro as a separate owner decision.

## 3. Base state

Measured on 2026-12-28 on `main` at `8bc3cf9`: `python3 -m unittest discover -s tests -p 'test_*.py'` = **30 tests OK**; v0.8.0 release validation in `reports/v080_validation.md` records scripts suite 114 OK. Session metadata (info block only, no messages read): both sessions use model `opencode/deepseek-v4.1-flash-free` variant `low`, agent `build`; ids `ses_d46d31b2affdgGdEyLibaNW6cy` (A) and `ses_d46bd0f3effejy8P1EHqX7wgkn` (B); 69 and 46 messages in the exports.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | The nine hypotheses are untested; the two v0.8.0 sessions and outputs are not analyzed | `local_workspace/v080/` | No evidence base for v0.9.0; risk of changing the skill on untested guesses |
| 2 | The source critique lives only untracked in `local_workspace` | `local_workspace/v080/claude_v080_discussion/` | Not reproducible; cannot be given to isolated groups without stripping the other session |
| 3 | No v0.8.0 expected path or freeze record | `reports/v080_findings/` absent | Can't tell process compliance from session drift |
| 4 | Workspace layouts differ (`dsl_01/work/…` vs `dsl_02/…`) and exports include full skill copies | `local_workspace/v080/v080.zip` | Packages need normalized `outputs.zip` and snapshot without the 117MB bank |
| 5 | No deterministic artifact metric script for the hypothesis tests | `tools/` | Tests would be manual/opinionated instead of reproducible |
| 6 | No v0.8.0 handoff/findings package | `reports/` | Owner cannot run isolated groups on the other machine |

**Already works and stays:** v0.8.0 runtime behavior and tests, `docs/skill-philosophy.md` checkpoint, `docs/دليل-رصد-الجلسات.md`, `tools/session_strip.py`, the v0.6.0 handoff pattern and `analysis/prepare.py`/`slice.py` templates, `reports/v060_findings/` baseline.

## 4. Workstreams

W0 is baseline and branch. W7 closes, merges, and tags; there is no code release in this plan.

### W0 — Baseline, branch, and plan commit (P0)

**Files:** `docs/archive/PLAN-v0.9.0-investigation.md`, `PROGRESS.md`
**Change:** Confirm push access (never print tokens). Create branch `investigation/v0.9.0` from `main`, commit this plan, tag `pre-v0.9.0-investigation`, push branch and tag. Update `PROGRESS.md` with last/next/suite/open questions.
**Tests:** `python3 -m unittest discover -s tests -p 'test_*.py'` = 30 OK.
**Done when:** branch, tag, plan, and `PROGRESS.md` are pushed.

### W1 — Freeze inputs, version check, expected path, and hypothesis test matrix (P0)

**Files:** `reports/v080_findings/source/critique.md`, `reports/v080_findings/source/skill_critique.md`, `reports/v080_findings/inputs_check.md`, `reports/v080_findings/expected_path_v0.8.0.md`, `reports/v080_findings/hypotheses_v0.9.0.md`
**Change:**
- Extract `local_workspace/v080/v080.zip` to `local_workspace/v080/extracted/` (gitignored). Record a hash table: both session `SKILL.md` copies vs repo `SKILL.md`; all snapshot `scripts/*.py`, `docs/*.md`, `thresholds.json` vs `8bc3cf9`; input files vs `local_workspace/ajam_f9cb7bf5.txt`; layouts of the two workspaces; session info metadata only. Stop and report if any runtime file differs from the release.
- Search git history for `Ins`/`LoRA` decision history (`git log -S`, docs) and record result for H8.
- Write `expected_path_v0.8.0.md` from `SKILL.md` and docs only (before opening any session message): task, S0–S8 table with v0.8.0 tools, budget, red flags, non-deviations.
- Write `hypotheses_v0.9.0.md`: test matrix for H1–H9 + R1–R4, each with mechanism, artifact measure, trace evidence sought, and explicit refutation condition; verdict JSON schema with `verdict`, `role`, `confidence`, `evidence` (`seq` + quote ≤300 chars or artifact/code ref). Copy `critique.md` and `skill_critique.md` as frozen source (coordinator only).
- Include the H3-first check, H1 card-reuse check, and version check as the first items to run.

| Hyp. | Artifact measure (W2) | Trace evidence sought (W5) | Refuted if |
|---|---|---|---|
| H1 | card-use blocks per card, repeated cards, `phrase` vs non-phrase lines, refrain section similarity | attempted reuse, `PlanError` about segments, workaround with free/explicit notes, intent to return | no attempt/intent to reuse a melody, or phrase cards not used |
| H2 | declared blueprint/motif/`motif_returns` vs actual notes; enforceable return fields in schema | whether song-level plan was translated into choices; return planned at all | plan reliably carried into notes, or no return ever planned |
| H3 | scaffold slots per line; final source mix; manifest `phrase_line_share` | whether agent filled the given skeleton, ignored phrase candidates | phrase lines dominate both scores |
| H4 | literal repeated runs; warnings; same-duration motif returns | reasoning about avoiding repeats; edits made only to vary a return | no evidence of deliberate variation of returns |
| H5 | `trailing_padding_share`; tails at line end vs mid-line vs source card; cross-line ties | attempts to cross line boundary; awareness of dead tails | tails mostly mid-line or from source cards |
| H6 | melisma positions histogram by relative index; share at last 1–2 notes | melisma placement reasoning; example influence | melisma not concentrated at line ends |
| H7 | full `review.py`/full-check usage; edits after assembled read | whole-score read/revise before delivery | agents did read whole score and revise musically |
| H8 | `Ins` all rests; refs with Ins notes; doc lines; history | whether agents considered instrument melody | not applicable to agent failure (decision is skill-level) |
| H9 | section register (mean/min/max/median), global max line, chorus vs verse ceiling | section-register reasoning vs per-line `start_midi` | agents reasoned about section registers consistently |
| R1 | — | safe/local choices evidence in reasoning; can't be isolated fully | marked as competing explanation, not fully testable |
| R2 | intro bars, first vocal time, poem tags, style prompt instruments | intro/voicing decisions and tag influence | tags/style prompt explicitly caused intro choice |
| R3 | card factors for chosen/offered refrain cards (features, counts) | card choice reasoning | "memorable" requires listening: remains open |
| R4 | `phrase_line_share`, free/explicit line counts | whether cards were consulted/chosen | cards mostly ignored for explicit notes |

**Tests:** hash table has no mismatches (or stops); each hypothesis has non-empty refutation; no session message text appears in any W1 file (grep session ids/quotes); expected path cites only skill docs.
**Done when:** W1 files are committed and pushed before any message body is opened.

### W2 — Deterministic artifact measurements (P0)

**Files:** new `tools/artifact_checks.py` (or `tools/v080_artifact_checks.py`), new `tests/test_artifact_checks.py`, `reports/v080_findings/outputs_check.md`, `reports/v080_findings/artifact_metrics.json`, per-session `used_cards.json`
**Change:** Read the selected session's artifacts from the extracted workspace: `plan.json`, `plan_002.json`/`choices.json`, `lines.json`, worksheet summaries, `manifest.json`, `work.abc`, `score.abc`, `score.sidecar.json`, `.lahn/tool_trace.*`. Compute per session, with no model and no network:
- H1: card-use blocks, reuse count, segment completeness, phrase/rhythm/contour/free counts, repeated interval runs (8/12-note), chorus-section note similarity.
- H2: declared blueprint/motif/`motif_returns` and provenance vs actual note intervals in the named lines (match via scale degrees/intervals); grep schema/compiler fields that could enforce return.
- H3: scaffold slot counts in `plan.json` lines; final line sources and `phrase_line_share` from manifest; `choices.json` source distribution.
- H4: repeated interval runs; manifest warnings; literal same-duration motif returns.
- H5: `trailing_padding_share`; classify bars with 1–2 notes then a rest of half-bar or more at line end vs mid-line vs source card; count cross-line ties.
- H6: melisma-position histogram (relative index), share in final 1–2 notes, trailing long notes.
- H7: number/order of compile/export/full-check runs from tool trace; edits after first compiled read (artifact timestamps only).
- H8: `Ins` notes count in score; refs with `Ins` notes; doc lines; history result from W1.
- H9: per-section MIDI mean/min/max/median and max-note line; compare with declared `climax_line`/`calm_line`; chorus vs verse ceiling; intro/outro registers.
- R2: intro bars, first vocal note time, poem tags in input, style-prompt instrument words; R3: features/counts for chosen phrase cards and candidates offered for refrain lines from worksheet (extract referenced card records from repo bank into `used_cards.json`); R4: phrase vs non-phrase share.
Write per-session sections plus a JSON payload; never an averaged row. Do not include raw session text.
**Tests:** run twice → identical JSON; sum of line sources = 44 per session; values agree with `manifest.summary`; H9 numbers match the critique table within rounding or record the difference; unit tests for register/padding/repeat-run helpers on a small inline ABC fixture; script fails clearly on missing artifact.
**Done when:** `outputs_check.md`, `artifact_metrics.json`, `used_cards.json` are committed and reproducible from the saved artifacts in `/tmp/opencode` or `local_workspace` (not committed).

### W3 — Deterministic session extraction and cheap reports (P1)

**Files:** new `tools/session_slice.py` (generalized from the v0.6.0 handoff `analysis/slice.py`), new `tests/test_session_slice.py`, per-session scratch `analysis/session/*`, `analysis/cheap_report.md`, `analysis/cheap_timeline.md`, `analysis/session_metadata.md`
**Change:** Run `tools/session_strip.py` on each export (no model, no thinking read). Normalize each session's `.lahn/tool_trace.jsonl` into a tool table. Build a cheap report per session: totals, context curve, S0–S8 stage table, skill-script execution counts, repeated commands, non-zero exits, peak outputs, and the comparison to the v0.6.0 baseline kept side by side (not averaged). Adapt `prepare.py` from the v0.6.0 package for v0.8.0 naming.
**Tests:** extracted totals equal a fresh `session_strip` run; `session_slice.py` prints bounded output; prepare/slice run from inside each unzipped handoff package after W4; `test_session_slice.py` covers a small synthetic envelope.
**Done when:** per-session cheap reports exist and pass the extraction checks.

### W4 — Build isolated handoff packages A/B and coordinator zip (P0)

**Files:** `reports/v080_handoff_A.zip`, `reports/v080_handoff_B.zip`, `reports/v080_handoff.zip` (coordinator guide only)
**Change:** Each group package is self-contained and mentions only its own session:
- `README.md` (group-specific: purpose, files, run steps, allowed models, isolation reminders);
- `sessions/session_v080_<a|b>.json` (one export only);
- `outputs.zip` (that session's workspace as exported, keeping its relative paths, excluding `.opencode/skills/lahn/` copy and `__pycache__`, with `MANIFEST.md` mapping paths);
- `analysis/prepare.py`, `analysis/slice.py`, `analysis/findings/README.md` (required filenames), `analysis/session/*`, `analysis/cheap_report.md`, `analysis/cheap_timeline.md`, `analysis/session_metadata.md`, `analysis/outputs_check.md`, `artifact_metrics.json`, `used_cards.json`;
- `expected_path_v0.8.0.md`, `hypotheses_group.md` (same H1–H9/R1–R4 mechanisms and tests, numbers/refs only from its own session, **no mention or numbers of the other session**), `subagent_plan.md`;
- `skill_snapshot/` (SKILL, docs, scripts, thresholds, bank/README, refs/README, VERSION + commit; no full bank/refs/worksheets), `inputs/ajam_f9cb7bf5.txt`, `tools/session_strip.py`, `tools/session_slice.py`.
Coordinator `reports/v080_handoff.zip` contains only `README.md` (how to run two isolated groups, model allocation, return files) + the two zips.

`subagent_plan.md` assigns (same text for both groups, own session only):
- **HA1 — H1–H9 verdicts** (high effort): per hypothesis verdict + role + confidence + evidence (`seq` + quote ≤300 chars or artifact/code number); state the refutation test outcome.
- **HA2 — Rival explanations and missed causes** (high effort): R1–R4 plus any new cause.
- **HA3 — Workflow, gates, and cost** (medium): S0–S8 vs expected, gates order, repeats, cost; connect only deviations relevant to the hypotheses.
- **HA4 — Cross-check and open questions** (medium): verify numbers, check quotes, list what the session cannot show, top 5 quotes.
Required outputs in `analysis/findings/`: `HA1_hypotheses.md`, `verdicts.json`, `HA2_rivals_new_causes.md`, `HA3_workflow_cost.md`, `HA4_crosscheck_open_questions.md`, `final_report.md` (≤200 lines), `open_questions.md`. Rules: use Python/slices, never print or read the full transcript/thinking, no executing session commands, distinguish observation from inference, no edits to inputs/snapshot, each output ≤150 lines except final ≤200.

**Tests:** unzip each package in a fresh temp dir and run `python3 analysis/prepare.py` and `python3 analysis/slice.py 0 --reason 200 --out 0`; grep each package for the other session's id/folder/score numbers → none; no file >20MB; package lists only expected files; coordinator README passes zips intact.
**Done when:** both packages and coordinator zip are built, tested, and committed.

### W5 — Isolated group investigations A and B (executed externally) (P0)

**Files:** returned group outputs are copied untouched into `reports/v080_findings/group_A/` and `reports/v080_findings/group_B/`
**Change:** On the other machine, the supervisor session dispatches subagents for each group (HA1–HA4 per `subagent_plan.md`) in separate child sessions; each subagent reads only its own group's package and never receives the other group's files, numbers, or findings, and the two groups' findings are not compared before both are complete. Use the model allocation from §2.6. Do not modify inputs or skill snapshots. No code fixes during the investigation.
**Tests:** coordinator acceptance check on each returned group: required 7 files present; every H1–H9 + R1–R4 has a verdict with seq/quote or artifact number; every claim tagged observation/inference; artifact numbers reconcile with W2; no cross-session mention; line limits respected; no full-transcript dump.
**Done when:** both groups' reports are complete and accepted.

### W6 — Merge, verdicts, and v0.9.0 recommendation (P0)

**Files:** `reports/v080_findings/final_report.md` (≤200 lines), `reports/v080_findings/verdicts.json`, `reports/v080_findings/v090_candidates.md`, `reports/v080_findings/open_questions.md`, `reports/v080_findings/README.md`
**Change:**
- Report each group separately first (numbers/verdicts per session), then the combined H1–H9 table: per-session verdict, pattern `both`/`single`, role (cause/contributor/present/absent), confidence, best evidence. Address R1–R4 and any missed cause. State the version check result and what the sessions cannot prove.
- Answer `skill_critique.md` §6 explicitly: for each H1–H9, confirmed/refuted/undetermined with code, artifact, and session evidence separately; name any cause Claude missed; a mechanism never encountered in either session is not a cause.
- Convert only supported findings into `v090_candidates.md`: evaluate the owner/Claude direction (A: opt-in line joining in the bar; B+C: allow phrase-card reuse + remove the literal-return ban/soften variation advice/add the refrain sentence), re-prioritize if evidence changes it (e.g. H3 confirmed reduces H1 weight; H4 not driving weakens text cleanup), and list what stays out (no numeric critique rules, no mandatory refrain, no counting check, no blank-page composition, keep v0.6.0 checkpoint and philosophy §9/§12 tests).
- `verdicts.json` mirrors the group schema and adds `groups: ["A"]|["B"]|["A","B"]` and `pattern: "both"|"single"`.
**Tests:** coordinator spot-checks 5 random evidence claims against artifacts/session slices; merged verdicts agree with both group reports; no averaged numbers; every candidate cites a supported finding; grep group reports for cross-session leakage; philosophy check on each candidate (needs? tool vs agent vs production; what can be removed instead).
**Done when:** owner can accept or reject the diagnosis and approve/reject a v0.9.0 scope without re-investigation.

### W7 — Close investigation, docs, merge, and tag (P1)

**Files:** `docs/README.md` (add investigation reports), `PROGRESS.md`, `docs/archive/PLAN-v0.9.0-investigation.md` (status)
**Change:** Add the `reports/v080_findings/` and `reports/v080_handoff.zip` entries to the docs index; reread changed docs; run full suite; set plan status `completed`; tag `v0.9.0-investigation`; merge `investigation/v0.9.0` into `main` fast-forward when possible; push `main` and tag; verify both point at the tag commit. No version bump and no CHANGELOG release entry (not a skill release).
**Tests:** full `python3 -m unittest discover -s tests -p 'test_*.py'` green (30+ new tests); `tests/test_skill_docs.py` green; changed docs links valid.
**Done when:** main and tag point at the closing commit, pushed; `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `investigation/v0.9.0`, target branch `main`, baseline tag `pre-v0.9.0-investigation`, closing tag `v0.9.0-investigation` (evidence tag, not a skill release).
- **Start:** check push access; never print or save tokens. Commit the draft plan, branch, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **External step:** W5 runs outside this branch/repo; stop after W4 until the owner returns both group reports. Do not merge or compare before both are complete.
- **Final merge:** when W7 is green and tagged, merge `investigation/v0.9.0` into `main` (fast-forward when possible), push `main` and the tag, verify both point at the closing commit.
- **History:** no force-push, squash, or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit scratch or extracted workspaces in `local_workspace/` or `/tmp/opencode`. Do commit `reports/v080_findings/**` (reports, source copies, group outputs), `reports/v080_handoff*.zip` (like v060), the new analysis tools/tests, and the plan; raw session exports enter git only inside the handoff zips.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, the external W5 handoff, or a version/snapshot mismatch found in W1.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.9.0-investigation` |
| C1 frozen inputs | W1 | none |
| C2 measurements | W2, W3 | none |
| C3 packages ready | W4 | none |
| C4 groups returned | W5, W6 | none |
| C5 closed | W7 | `v0.9.0-investigation` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline, branch, plan commit | none |
| 2 | W1 freeze inputs, version check, expected path, hypothesis matrix | W0 |
| 3 | W2 deterministic artifact measurements | W1 |
| 4 | W3 deterministic session extraction and cheap reports | W1 |
| 5 | W4 isolated handoff packages A/B + coordinator zip | W2, W3 |
| 6 | W5 isolated group investigations A and B (external) | W4 |
| 7 | W6 merge, verdicts, v0.9.0 recommendation | W5 |
| 8 | W7 docs, merge, tag | W6 |

## 7. Out of scope

- **Implementing v0.9.0 changes.** Separate plan after the owner accepts the diagnosis and this plan's recommendation.
- **Editing `SKILL.md`, runtime scripts, `thresholds.json`, `bank/`, or gates.** Investigation only; new code is limited to `tools/` analysis helpers and their tests.
- **Judging musical beauty, new listening tests, or auditioning refrain candidates.** Parked by the owner; the previous blind result is a boundary, not proof.
- **Instrumental `Ins` melody/intro decision.** Separate owner decision; this plan only verifies the mechanism/doc history and whether agents considered it.
- **Generalizing beyond these two sessions.** Same model variant, same input; patterns are candidates from two sessions, not laws.
- **Numeric critique targets** (8 bars, `A,`–`c`, `e`/`g`), **mandatory refrain/motif**, or checks that count returns.
- **Unavailable models / session-skill-reviewer.** Use only the models in §2.6.
- **Raw session data in git outside handoff zips.** Keep `local_workspace` untracked.

## 8. Definition of done

- [ ] W0 branch/tag/push and plan committed; `PROGRESS.md` current.
- [ ] Version/snapshot/input check recorded with no mismatch; expected path and hypothesis test matrix frozen before opening messages.
- [ ] `tools/artifact_checks.py` + tests reproduce `outputs_check.md` and `artifact_metrics.json` per session (numbers never averaged).
- [ ] `tools/session_slice.py` + tests and per-session cheap reports generated deterministically.
- [ ] `reports/v080_handoff_A.zip`, `_B.zip`, and coordinator zip built and runnable after unzip; no cross-session leakage.
- [ ] Both isolated groups return complete required outputs with `seq` + quote/number evidence and verdicts for H1–H9 + R1–R4; accepted by coordinator check.
- [ ] `final_report.md`, `verdicts.json`, `v090_candidates.md`, `open_questions.md` merged with `both`/`single` tags; missed causes named; what sessions cannot prove listed.
- [ ] Docs index updated, changed docs reread, plan status completed, full suite green, `investigation/v0.9.0` merged into `main` and both `main` and `v0.9.0-investigation` tag pushed.
- [ ] No change to `SKILL.md`, runtime scripts, thresholds, or bank.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at closing.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-28 | Test `skill_critique.md` hypotheses H1–H9 with isolated per-session groups (A/B) like v0.6.0; merge only after both; tag patterns `both`/`single`; no skill/code behavior change during the investigation | proposed |
| 2026-12-28 | The earlier blind listening result (original preferred over copied refrain) is recorded as inconclusive due to design limits; no `repeat_of` or reuse change is started from it alone | proposed |
| 2026-12-28 | v0.9.0 scope (line joining, phrase-card reuse, text cleanup, or alternatives) is decided only after the owner accepts the merged hypothesis verdicts | proposed |
