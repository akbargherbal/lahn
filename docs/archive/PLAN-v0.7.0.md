# Implementation Plan — v0.7.0: checkpoint, philosophy, trace log, and docs housekeeping

**Date:** 2026-12-27
**Status:** released
**Base:** `main` at `77f2ab6`; version 0.6.0
**Source:** owner trial review of v0.6.0 (two sessions, score 7.5–8/10) and owner request for v0.7.0 (2026-12-27)
**One sentence:** Freeze v0.6.0 as the quality checkpoint, make `docs/skill-philosophy.md` required reading, add a cheap automatic tool/script trace strip, record the two v0.6.0 trials, and remove documentation rot — without changing the musical workflow.

## 0. In plain words

The owner tried v0.6.0 in two sessions and got the best scores so far (7.5–8/10). The next release is mostly housekeeping. It must not change how the skill picks music or gates a score; it protects what just worked.

This release does six things:

- Writes v0.6.0 down as a checkpoint with a small regression test, so later releases cannot quietly undo it.
- Makes the philosophy file required reading in every coding session and every skill session, and records that rule in `AGENTS.md`.
- Adds a cheap session trace: skill scripts append one short line to a local `.lahn/tool_trace.jsonl` and update `.lahn/tool_trace.md` (a readable strip). It costs no model tokens and needs no helper agents.
- Adds a deterministic offline extractor for exported OpenCode session JSON so a session can be reviewed without subagents.
- Records the two v0.6.0 trial sessions using the monitoring guide (owner exports are supplied after the plan is written; nothing is hunted on this machine).
- Cleans stale text in `README.md` and the docs, and adds a docs check so the index and current version do not rot.

What it does **not** do: change `SKILL.md` workflow commands except adding the required philosophy pointer and trace note, change thresholds or gates, change bank data, add an automatic selector, or judge musical beauty. Cost reduction itself (fewer tokens/faster) is the next release's goal; v0.7.0 gives us the cheap evidence base for it.

## 1. Source review

| Claim | Verdict | What this plan does |
|---|---|---|
| v0.6.0 trials scored 7.5–8/10 in two sessions | owner report; not verifiable on this machine | Record as owner-reported checkpoint score in DECISIONS/philosophy; session numbers come from exports |
| `docs/skill-philosophy.md` is not read every session and is not installed with the skill | true (not in `install.sh` allowlist; not named in `AGENTS.md`) | W1 adds it to the install allowlist, `SKILL.md`, and `AGENTS.md` |
| There is no cheap tool/script trace log for an ordinary session | true (`usage_log.py` records card usage across scores; `cheap_extract.py` exists only in local handoff material) | W2 adds runtime trace logging in skill scripts plus a strip renderer and an offline session JSON extractor |
| Docs contain stale statements beside current ones | true (`README.md` still says phrase cap 3, old test counts, old install list; monitoring guide points to external-only extractor) | W4 audits and rewrites active docs, adds docs index/link/version tests |
| A session cannot prove musical quality or generalize to other models | true (guide rule) | W3 and final report state limits; no listening claim |

## 2. Decisions to approve

1. **v0.6.0 is the checkpoint.** Preserve its behavior (phrase-first plans, diatonic `scale_map`, default warning-free compile/verify, `--gate` vs `review.py`, optional briefs, no in-song variety rule). Add a checkpoint regression test and record the checkpoint in `docs/DECISIONS.md` and `docs/skill-philosophy.md`. v0.7.0 makes no musical-behavior change.
2. **`docs/skill-philosophy.md` is the unofficial benchmark and required reading.** Every repo session reads it at start (recorded in `AGENTS.md`); every skill session is told to read it before work (in `SKILL.md`); `install.sh` ships it with the runtime docs. A proposal that contradicts it needs evidence and an explicit reason.
3. **Cheap trace inside the work folder, no agents.** Running `plan_scaffold.py` starts `.lahn/tool_trace.jsonl` beside the output plan; every installed skill script appends its name, short args, duration, and exit code if that log exists; a readable `.lahn/tool_trace.md` strip is refreshed automatically. No model tokens are added and no harness plugin is required. Add `tool_trace.py strip/summary` to read it. Also keep an offline `tools/session_strip.py` for exported OpenCode session JSON.
4. **v0.6.0 trial reports use deterministic extraction first.** The two owner-provided exports are processed with `tools/session_strip.py` into `reports/v060_findings/` (summary, timeline, tool table, short final report) following `docs/دليل-رصد-الجلسات.md`; subagents are used only if a specific unanswered question needs one, and then bounded.
5. **Docs housekeeping without a second version.** Update current docs in place, remove old statements, update root README status and docs index, add tests that active docs links exist and version headings match. No behavior or workflow rewrite.

## 3. Base state

Measured on 2026-12-27 on `main` at `77f2ab6`: `python3 -m unittest discover -s tests -p 'test_*.py'` = **19 tests OK** (install 9, docs 10). v0.6.0 release commit `77f2ab6` had all 20 suites green.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | v0.6.0 checkpoint is only a release tag; no guard test or owner score record | `docs/DECISIONS.md`, `tests/` | Future edits could silently undo phrase-first/gate flow |
| 2 | Philosophy is not required reading in repo or skill, and not installed | `AGENTS.md`, `SKILL.md`, `install.sh` | Skill sessions can miss the top goal and analogy-based judgment |
| 3 | No cheap live log of tool/script use during a session | runtime scripts; only `local_workspace` handoff scripts | Session review needs export + manual parsing or costly agents |
| 4 | Monitoring guide references `local_workspace` helpers for extraction | `docs/دليل-رصد-الجلسات.md` | Not usable from the repo as a standard cheap step |
| 5 | Root README and some docs have stale phrases/numbers | `README.md`, `docs/المكتبي-والاسترجاع.md`, `docs/دليل-رصد-الجلسات.md` | Reader sees old rules beside current ones |
| 6 | Two v0.6.0 trials are not documented | `reports/` | Stage record and cost baseline missing |

**Already works and stays:** all v0.6.0 runtime behavior, plan path, scale mapping, gate/review split, export contract, thresholds, bank, tests, 177 refs, existing examples.

## 4. Workstreams

W0 is baseline and branch. The last one is release and merges the release branch into `main`.

### W0 — Baseline, plan, branch (P0)

**Files:** `docs/archive/PLAN-v0.7.0.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Confirm push access; create branch `release/v0.7.0`; add plan to archive index; reset `PROGRESS.md` for v0.7.0; commit, tag `pre-v0.7.0`, push. Keep `local_workspace/` ignored and scratch in `/tmp/opencode`.
**Tests:** baseline tests above green.
**Done when:** branch and baseline tag pushed.

### W1 — Philosophy as required reading and checkpoint record (P1)

**Files:** `AGENTS.md`, `docs/skill-philosophy.md`, `docs/DECISIONS.md`, `SKILL.md`, `install.sh`, `tests/test_install.py`, `tests/test_skill_docs.py`
**Change:**
- `AGENTS.md`: add a standing section: every session starts by reading `docs/skill-philosophy.md`; it is the unofficial benchmark; suggestions must agree with its goals or cite evidence and say why they differ; v0.6.0 is the quality checkpoint and must not be weakened without evidence and owner approval.
- `docs/skill-philosophy.md`: add a short checkpoint note (v0.6.0, owner trial 7.5–8/10, not a rule list) and keep analogies.
- `SKILL.md`: add one concise line in the opening section to read `docs/skill-philosophy.md` before starting; mention the automatic `.lahn/` trace strip once in the quick path/docs tools (no new required command).
- `install.sh`: add `docs/skill-philosophy.md` to the runtime allowlist; update install tests and forbidden/allowed lists.
**Tests:** install tests pass with philosophy shipped; docs test asserts philosophy is named in SKILL/AGENTS requirement and install allowlist.
**Done when:** fresh skill install includes philosophy; repo and skill instructions require reading it.

### W2 — Cheap tool/script trace strip and offline session strip (P1)

**Files:** new `scripts/tool_trace.py`, new `scripts/test_tool_trace.py`, new `tools/session_strip.py`, `scripts/plan_scaffold.py`, all installed runtime CLI scripts with `__main__`, `install.sh`, `tests/test_install.py`, `docs/README.md`, `docs/دليل-رصد-الجلسات.md`, `SKILL.md`
**Change:**
- `scripts/tool_trace.py`: find an existing `.lahn/tool_trace.jsonl` from `LAHN_TRACE_LOG` env, cwd ancestors, or ancestors of path arguments; append one JSONL event per CLI run (`t`, `script`, `argv` shortened, `cwd`, `exit`, `duration_ms`); refresh `.lahn/tool_trace.md` after each event (compact table/strip: totals, per-script counts/failures/time, ordered call lines). `run_cli(script, main, create_from_arg=None)` wrapper logs exit code/duration even on error and never breaks the tool on logging failure. `strip`/`summary` CLI prints the strip or compact JSON; `--log` optional. `plan_scaffold.py` creates the log next to `--out` on first run (so a normal session starts tracing with no extra command/flag).
- Instrument runtime CLI scripts (`retrieve`, `check`, `yue2_export`, `yue2_check`, `line_helper`, `plan_scaffold`, `duration_prior`, `plan_worksheet`, `plan_assemble`, `plan_compile`, `verify_provenance`, `copy_guard`, `usage_log`, `lines_pilot`, plus `review`) to use `tool_trace.run_cli`. No logging when no trace log exists (except scaffold which starts it); no behavior/music changes. Add `.lahn/` to `.gitignore`; add `tool_trace.py` to install allowlist.
- `tools/session_strip.py` (dev/production tool, not installed): deterministic reader for exported OpenCode session JSON (v1 `messages` format like prior investigations), writing `messages.json`, `tool_calls.json`, `summary.json`, `timeline.md`, `strip.md`; no model calls, no reasoning read; optional `--out-dir`. Keeps the guide's cheap extraction available inside the repo.
- Docs: monitoring guide adds these deterministic first steps and says trace log covers skill-script calls while full session verification still uses the export; root README/docs index lists tools.
**Tests:** scaffold creates trace log + self event; subsequent script logs and updates strip; no-log script run creates nothing; error exit still logs; `strip`/`summary` output stable; session_strip extracts synthetic session with tool calls/exit codes/totals and leaves raw session untouched; install includes `tool_trace.py`; existing suites green (update scaffold exact-file test for `.lahn`).
**Done when:** a normal scaffold→retrieve→compile→check run leaves a readable `.lahn/tool_trace.md` with all calls and exits; exported session JSON produces a cheap strip; tests green.

### W3 — Full baseline monitoring of the two v0.6.0 trial sessions (P1)

**Files:** `reports/v060_findings/` (`expected_path_v0.6.0.md`, `README.md`, `cheap_report.md`, per-session `analysis_A/`/`analysis_B/` outputs, `deviations.json`, `SA*.md` when subagents are used, `final_report.md`, `open_questions.md`), `docs/README.md`, `README.md`, `CHANGELOG.md`
**Change:**
- Inputs: two session exports supplied by the owner in `local_workspace/v060/` (raw session JSON; optional output zips and skill snapshot). Do not search other machines or upload raw sessions.
- Follow **الطريقة الثانية: التحقيق الشامل** in `docs/دليل-رصد-الجلسات.md`, treating v0.6.0 as the baseline for v0.8.0: expected path was written before opening sessions (step 0, tracked now); collect sessions/outputs; deterministic extraction with `tools/session_strip.py` and optional parser; cheap report first (totals, context curve, S0–S8 table, script/command counts, repeat counts, candidate deviations); bounded decision-point tracing with `slice.py`/bounded prompts (subagents only where a hot message needs explanation, each ≤150 lines, every claim with `seq` and observation vs inference); deviations JSON with cost, cause (`skill`/`tool`/`agent`/`harness`), proposed edit, confidence; final report ≤200 lines + `open_questions.md`.
- The final report must state the v0.6.0 baseline numbers (tool calls, wall/tool time, tokens new/cached, output/reasoning, tool output chars, context peak/compaction if any, per-stage S0–S8), compare them with the expected path and with v0.3.1/v0.5.0 where relevant, and translate the remaining cost drivers into candidate v0.8.0 fixes with evidence. No fix is implemented here; owner approves diagnosis before v0.8.0 plan.
- Use subagents only if a specific decision point remains unexplained after deterministic extraction; prefer deterministic output when the question is just counting/routing. Keep raw sessions out of git; track only sanitized reports.
**Tests:** `tools/session_strip.py` exits 0 for both sessions and numbers cross-check against session totals; every deviation has `seq` evidence; no raw session or output zip committed (unless sanitized and owner-approved); docs point to findings.
**Done when:** both v0.6.0 sessions fully monitored per guide with baseline + deviations + open questions ready for v0.8.0 planning; no claim beyond exports.

### W4 — Docs housekeeping and rot removal (P1)

**Files:** `README.md`, `docs/README.md`, `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`, `docs/الفاحص-والعتبات.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/مثال-كامل.md`, `docs/دليل-رصد-الجلسات.md`, `docs/skill-philosophy.md`, `tests/test_skill_docs.py`
**Change:**
- Audit active docs against current code/SKILL and remove rot (old phrase cap, old test counts, old install list, stale "optional" vs default statements, references to non-existent commands). Update root README tool/script table to include `plan_assemble.py`, `review.py`, `tool_trace.py`, `tools/session_strip.py`, current version/status, and current workflow (`--gate`, `review.py` after writing). Replace outdated bullets instead of appending duplicates.
- Ensure docs/README lists all active docs, archive plans through v0.7.0, reports including v060 findings, and marks `docs/skill-philosophy.md` as required first reading. Add a short "how docs stay fresh" rule: each release updates README status, docs index, and tests; no second version of old text.
- Add tests: every local Markdown link/path mentioned in `docs/README.md` exists; root README and docs/README current version matches SKILL/CHANGELOG; stale phrases absent; active docs name philosophy/checkpoint/trace.
**Tests:** docs tests green; fresh read of changed docs finds no rot/contradiction/confusion.
**Done when:** README/docs tell one current story; tests guard version/index links.

### W5 — Checkpoint v0.6.0 regression test (P1)

**Files:** new `tests/test_checkpoint_v060.py`, `docs/README.md`
**Change:** Add a compact behavioral test that pins the v0.6.0 checkpoint without adding new product behavior: scaffold sets `scale_map: diatonic` and `design_order` anchors first; a tiny phrase plan compiles/verifies with phrase provenance and no default warnings; `check.py --gate` returns structural-only keys and exit 0; `review.py` returns full report with copy check; worksheet briefs optional; no phrase cap; `plan_assemble.py` rejects a missing musical choice. Use existing tiny fixtures/tmp dirs; keep runtime fast. Reference it in docs as the checkpoint guard.
**Tests:** new checkpoint test passes with existing suite.
**Done when:** checkpoint behaviors fail loudly if future changes remove them.

### W6 — Release v0.7.0 (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `SKILL.md` (frontmatter version), `docs/archive/PLAN-v0.7.0.md`
**Change:** Read every changed doc and `SKILL.md` top to bottom as a fresh reader; fix rot, contradiction, confusion. Add changelog entry, decision rows from §9, plan status `released`, docs README current version/archive entry, root README status line, SKILL frontmatter `version: "0.7.0"`. Run full suite. Tag `v0.7.0`, merge `release/v0.7.0` into `main` fast-forward, push `main` and tag, verify both point at the release commit.
**Tests:** all suites green on release commit; trace/session tool tests included.
**Done when:** release merged and pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.7.0`, target branch `main`, baseline tag `pre-v0.7.0`, release tag `v0.7.0`.
- **Start:** check push access; never print or save tokens. Branch from `main` at `77f2ab6`; commit this plan + archive index + progress; tag `pre-v0.7.0`; push. Leave `local_workspace/` ignored.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when last workstream is green and tagged, merge `release/v0.7.0` into `main` (fast-forward when possible), push `main` and tag, verify both point at release commit. Owner always trials from `main`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save `git bundle create <path> --all`.
- **Generated output:** do not commit raw sessions, scratch, replay files, or production review reports; keep `reports/v050_findings/` and `reports/v060_findings/` tracked as documentation; raw sessions stay in ignored `local_workspace/` or outside git.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a missing owner input that blocks W3/W6, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.7.0` |
| C1 guardrails and trace | W1–W2 | none |
| C2 sessions and docs | W3–W5 | none |
| Release | W6 | `v0.7.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 philosophy and checkpoint record | W0 |
| 3 | W2 trace log and session strip | W0 |
| 4 | W4 docs housekeeping | W1–W2 |
| 5 | W5 checkpoint regression test | W1–W2 |
| 6 | W3 two v0.6.0 sessions (needs owner exports) | W2 (tool can run before) |
| 7 | W6 release | W1–W5 |

## 7. Out of scope

- **Token/speed cost reduction itself.** v0.7.0 only builds the cheap measurement base; optimization starts in the next release using W3 evidence and the trace strip.
- **Musical workflow changes, thresholds, gates, bank data, auto selectors.** Unchanged from v0.6.0.
- **OpenCode harness plugin or global capture of non-skill shell commands.** The trace log records skill tool invocations started after scaffold; harness-level capture is deferred until it proves needed and portable.
- **Musical quality judgment or blind listening.** Owner ears only; sessions cannot prove beauty.
- **Searching for the two trial sessions on this machine or other machines.** Owner supplies exports explicitly.

## 8. Definition of done

- [x] v0.6.0 checkpoint recorded (DECISIONS/philosophy) and guarded by `tests/test_checkpoint_v060.py`.
- [x] `docs/skill-philosophy.md` is required reading in `AGENTS.md` and `SKILL.md`, and shipped by `install.sh`.
- [x] A normal skill run leaves `.lahn/tool_trace.jsonl` + readable `.lahn/tool_trace.md`; no extra model call/flag needed; tests green.
- [x] `tools/session_strip.py` converts exported session JSON to cheap strip/timeline/summary; guide updated.
- [x] Both v0.6.0 sessions recorded in `reports/v060_findings/` using the monitoring guide and owner exports; raw sessions not committed.
- [x] `README.md`, `docs/README.md`, and active docs updated for current state; docs link/version/stale tests green; fresh read done.
- [x] Full suite green; version/changelog/decisions/README/plan archive updated; release branch merged into `main`, pushed, `v0.7.0` tag points at release commit; `PROGRESS.md` current.

## 9. Decision rows

These rows are recorded in `docs/DECISIONS.md` (the independent two-group monitoring decision is also recorded there).

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-27 | Treat v0.6.0 as the project quality checkpoint (owner trial 7.5–8/10); v0.7.0 and later may not weaken its phrase-first/gate behavior without evidence and owner approval; add a checkpoint regression test. | accepted by owner |
| 2026-12-27 | Make `docs/skill-philosophy.md` the unofficial benchmark and required reading in `AGENTS.md` and `SKILL.md`; ship it with the installed skill; proposals that contradict it need evidence and an explicit reason. | accepted by owner |
| 2026-12-27 | Add zero-token local tool/script trace logging in the work folder (`.lahn/tool_trace.jsonl` + `.lahn/tool_trace.md`), auto-started by `plan_scaffold.py`; add offline `tools/session_strip.py` for exported session JSON; no harness plugin or subagents needed for a cheap review. | accepted by owner |
| 2026-12-27 | Record the two v0.6.0 trial sessions from owner-supplied exports in `reports/v060_findings/` using deterministic extraction first and the monitoring guide; raw sessions stay out of git. | accepted by owner |
| 2026-12-27 | v0.7.0 is docs/housekeeping/observability only: no change to the musical workflow, thresholds, gates, bank, or export contract; cost reduction is the next release's goal. | accepted by owner |
