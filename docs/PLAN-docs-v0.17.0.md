# Implementation Plan — docs-v0.17.0: plain-language agent workflow and main-docs freshness

**Date:** 2026-12-30
**Status:** approved (owner request in chat)
**Base:** `main` at `b21987c` (tag `v0.17.0`); version 0.17.0 unchanged
**Source:** Owner request: add a file like `ai_agent_workflow.md` explaining how the agent produces a score from the user prompt to delivery for a newcomer, and make the main docs match v0.17.0.
**One sentence:** Add one plain-Arabic walkthrough of the agent's work and remove stale or contradictory wording from the main docs, without changing the skill, runtime behavior, bank, thresholds, gates, or version.

## 0. In plain words

A newcomer cannot currently follow the whole journey from `@@lahn Given the lyrics and style ...` to the agent's delivery message; the closest material is `SKILL.md` (written to the agent) and the worked example. This plan adds `docs/ai_agent_workflow.md` in plain Arabic, naming the script and output at each stage. It also fixes old claims found in the main development docs (old summary behavior, old install scope, old checkpoint/remaining-work wording) and moves two old expectations docs to the archive. This is documentation only. It does not bump the version, change music logic, touch the bank/thresholds/gates, or weaken v0.15.0/v0.6.0 checkpoints.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| No dedicated plain-language file goes from the user's `@@lahn ...` prompt to delivery | true | W1 adds `docs/ai_agent_workflow.md` and links it from the main doc indexes |
| `docs/post_v0130_expectations.md` and `docs/post_v0140_expectations.md` are listed as active docs though they describe old releases as current | true | W2 moves both under `docs/archive/` and updates references |
| `docs/منهج-التكييف-والبنك.md` describes the old long-summary fallback | true | W2 replaces it with the current facts-then-index fallback within the 24,000-character cap |
| `docs/خطة-تصدير-YuE2-والتحقق.md` says `install.sh` installs that doc | true | W2 keeps the runtime tools installed and states the doc is repository-only |
| `docs/data-inventory.md` calls v0.6.0 the current checkpoint and says packaging remains | true | W2 states v0.15.0 as the current checkpoint, v0.17.0 as the release, and packaging as done |
| Root `README.md` history bullets are out of order and the remaining-work line still lists packaging | true | W2 orders the release history and removes the completed packaging item |
| Version facts (v0.17.0 in `SKILL.md`, changelog, README indexes) and document guards are otherwise current | true (no mismatch found) | Preserve them; W3 adds guards for the new doc and the fixed stale lines |

## 2. Decisions to approve

1. **Create `docs/ai_agent_workflow.md`.** Arabic, plain words, for a newcomer; it names the agent's stages, the script(s) used, the output file, and when delivery happens. It is a repository development guide under `docs/`, not part of the installed `docs/skill/` bundle.
2. **No version bump or release tag.** Runtime, bank, thresholds, gates, and export are unchanged, so the version stays 0.17.0. This is a docs maintenance branch merged into `main`, with a baseline tag `pre-docs-v0.17.0` and no new release tag.
3. **Archive old expectation docs.** Move `post_v0130_expectations.md` and `post_v0140_expectations.md` to `docs/archive/` and update links; remove them from the active-doc table.

## 3. Base state

Measured on 2026-12-30 on `main` at `b21987c` (tag `v0.17.0`): tree clean; `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` → 30 OK.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | No plain prompt-to-delivery walkthrough | `docs/` | Newcomer must infer the flow from agent instructions |
| 2 | Old expectations docs indexed as active | `docs/README.md:26-27` | Old releases described as current; confusion |
| 3 | Old summary fallback text | `docs/منهج-التكييف-والبنك.md:105` | Contradicts current worksheet summary behavior |
| 4 | Old install scope text | `docs/خطة-تصدير-YuE2-والتحقق.md:96` | Claims a repository-only doc is installed |
| 5 | Old checkpoint/remaining text | `docs/data-inventory.md:182` | Calls v0.6.0 current and packaging unfinished |
| 6 | History order + packaging in remaining | `README.md:142-146` | Reads as stale status and out-of-order history |

**Already works and stays:** v0.17.0 release facts, `SKILL.md` and production docs in `docs/skill/`, phrase-first material, scale mapping, structural gate, post-write review separation, optional instrument, 12-TET note, bank/refs/thresholds, and the plain OpenCode / compressed claude.ai exports.

## 4. Workstreams

W0 is always baseline and branch. The last one is always verification, merge and push.

### W0 — baseline and branch (P0)

**Files:** `docs/PLAN-docs-v0.17.0.md`, `PROGRESS.md`
**Change:** Check push access without printing tokens; create `docs/v0.17.0-freshness` from `main` at `b21987c`, tag that base commit `pre-docs-v0.17.0`, commit this plan and reset `PROGRESS.md` to the docs-maintenance task, push branch and tag.
**Tests:** Baseline `tests/test_skill_docs.py` 30 OK (already measured).
**Done when:** Branch, plan, progress, and baseline tag are pushed.

### W1 — plain-language agent workflow doc (P1)

**Files:** `docs/ai_agent_workflow.md`, `README.md`, `docs/README.md`
**Change:** Write a short Arabic guide for someone who does not know the skill: the example prompt, what the agent reads, the six stages (scaffold → read-only worksheet → manual choices + assemble → compile + provenance → structural gate → export + final checks), the script and output at each stage, the delivery message (the agent's "Done"), and the after-delivery review/listening separation. Link it from the main indexes. Use no real card IDs, no music jargon without a plain explanation, and no claims of musical quality.
**Tests:** New doc exists, references every main script, is linked in both indexes, and has no real bank IDs.
**Done when:** A newcomer can follow the file from prompt to delivery and every named script exists.

### W2 — main docs freshness and archive of old expectations (P2)

**Files:** `docs/README.md`, `README.md`, `docs/منهج-التكييف-والبنك.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/data-inventory.md`, `docs/archive/post_v0130_expectations.md`, `docs/archive/post_v0140_expectations.md`, `docs/archive/PLAN-v0.14.0.md`, `reports/v013_findings/final_report.md`
**Change:** Update the summary fallback, install-scope, and checkpoint/remaining text; order the root README history; move the two old expectations docs to `docs/archive/` and fix their references; update "last updated" dates on changed docs. Replace old text rather than stacking a second version.
**Tests:** Docs guards stay green; moved paths exist; active index no longer lists old expectations as current; stale phrases are gone.
**Done when:** Changed docs are reread top to bottom and no stale or contradictory claim from the base-state table remains.

### W3 — guards, final checks, merge and push (P3)

**Files:** `tests/test_skill_docs.py`, `docs/archive/PLAN-docs-v0.17.0.md`, `PROGRESS.md`, `docs/README.md`, `docs/DECISIONS.md`
**Change:** Add a documentation guard for the workflow guide and the fixed stale statements. Run the docs test and the `tests` suite. Update progress and decision log, archive this plan under `docs/archive/`, merge the maintenance branch into `main` (fast-forward when possible), push `main`, and verify remote refs.
**Tests:** `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` and `python3 -m unittest discover -s tests -p 'test_*.py'` are green; `install.sh --list` still excludes the new repo-only doc.
**Done when:** `main` and origin/main point at the final commit and every step is pushed.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `docs/v0.17.0-freshness`, target branch `main`, baseline tag `pre-docs-v0.17.0`; no release tag because the version stays 0.17.0.
- **Start:** check push access; never print or save tokens. Tree is clean at `b21987c`; create branch and baseline tag, commit plan + progress, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** each workstream ends green; no red intermediate commit.
- **Progress:** update `PROGRESS.md` in the same commit as the work; last item, next item, suite result, open questions.
- **Final merge:** when W3 is green, merge `docs/v0.17.0-freshness` into `main` (fast-forward when possible), push `main`, and verify local and remote point at the final commit.
- **History:** no force-push, squash, or rebase. Fix mistakes with a new commit.
- **Generated output:** none committed; no new bank/refs/score files.
- **Do not ask between workstreams.** Stop only for a decision the code cannot settle, a push failure that cannot be fixed, or an owner stop.
- **Low context:** finish the commit, run the docs test, push, and record the next item in `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-docs-v0.17.0` |
| C1 workflow | W1 | none |
| C2 freshness | W2 | none |
| C3 final | W3 | none |


## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 branch/plan/progress | none |
| 2 | W1 workflow doc | W0 |
| 3 | W2 stale-doc fixes and archive | W1 |
| 4 | W3 guards, tests, merge, push | W2 |

## 7. Out of scope

- **Skill/runtime/version changes.** No change to scripts, `SKILL.md`, production docs, bank, refs, thresholds, gates, export, or version metadata.
- **Installing the workflow doc.** It is a repository-only development guide; `docs/skill/` remains the installed production bundle.
- **Rewriting historical reports beyond broken path references.** Only path references to moved files are updated.
- **A new listening or agent trial.** No musical or quality claims.

## 8. Definition of done

- [ ] W1: `docs/ai_agent_workflow.md` explains prompt → delivery in plain Arabic with scripts at each stage, linked from `README.md` and `docs/README.md`.
- [ ] W2: stale statements fixed, old expectations archived, changed docs reread top to bottom.
- [ ] W3: doc guards added and all `tests` pass; `install.sh --list` excludes the new dev doc.
- [ ] Plan archived in `docs/archive/`; `PROGRESS.md` current; decision row recorded.
- [ ] `docs/v0.17.0-freshness` merged into `main`, all commits pushed, `main`/origin verified.

## 9. Decision rows

Add this to `docs/DECISIONS.md` at completion.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-30 | Add a repo-only plain-Arabic `docs/ai_agent_workflow.md` from user prompt to delivery, archive the two old expectations docs, and fix stale main-doc statements without changing v0.17.0 runtime or version. | accepted by owner |
