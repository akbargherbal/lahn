# Implementation Plan — v0.10.0 (working name): truthful provenance, post-write checks, and clear limits

**Date:** 2026-12-28
**Status:** approved
**Base:** `main` at `6d2d17b`; version 0.9.0
**Source:** `reports/v090_findings/final_report.md`, `reports/v090_findings/v100_candidates.md`, `reports/v090_findings/verdicts.json`, `reports/v090_findings/open_questions.md`, the independent group reports, and owner approval on 2026-12-28
**One sentence:** Make the generated reports, worked example, and installed package tell the truth about what was compiled and what the tools can represent, with post-write advisories only and no new composing rules or gate changes.

> **Approved by the owner on 2026-12-28** to implement and push. The file name and tag use `v0.10.0` as the working name; the owner did not request `v1.0`.

## 0. In plain words

Two v0.9.0 sessions were studied side by side (session A and session B, same model and input). The evidence supports fixes to reporting, post-write checking, and documentation — not new rules for writing music.

Seven facts stood out in both sessions:

- The copy check missed most lines that kept a reference phrase's rhythm and melodic shape after scale mapping: 27 of 38 eligible lines in A and 30 of 44 in B.
- Generated provenance sometimes claimed things the compiled plan did not do: A said a motif was "reworked at phrase openings and cadences" while there were 0 explicit edits and 0 motif returns; B said "A3 outro ending" while line 44 ends on E4, and "8 sections preserved" while the compiled rows were 7.
- Both inputs asked for microtonal ornaments, but the output format uses only 12 semitones and neither delivery note stated that limitation.
- Both scores ended on a note other than the key tonic: A ends B2 and B ends E4 while the key is D. The tool records the pitches but has no plain post-write note comparing the last note with the tonic.
- The worked example showed no phrase line and listed `rest_share_estimate` as `0.0`; recompiling the same plan gives `0.1875`.
- The installed skill referred to files it did not copy (`bank/phrases.jsonl`, `scripts/review.py`, `docs/الفاحص-والعتبات.md`). Session B hit one missing-file error and recovered.
- The retriever and bank cards still said `1–3` phrases per score, which contradicts the accepted no-limit rule. It did not visibly change choices in these sessions.

This release does seven things:

- Generates provenance claims from compiled operations and keeps manual provenance allowed but clearly marked unverified.
- Adds a second, scale-robust copy comparison after writing. It is advisory first, preserves the existing check's output and exit codes, and is tested for false positives.
- States the semitone / YuE2 limit in the docs and adds one short delivery-note sentence when the input asks for quarter tones or microtonal ornaments. It does not block such requests.
- Adds an advisory post-write note showing the final pitch and pitch class beside the key tonic, and whether the plan records a cadence choice. It does not change exit codes or become a gate.
- Fixes the worked example's label and numbers (or replaces it with a real phrase example) so the displayed output matches a compilation of its own plan.
- Sets a clear installed-package boundary: ship `review.py` and the checker reference doc, label build-only files as repository-only, and test a fresh install for missing references.
- Removes the stale `1–3` phrase-cap text from the retriever, generator source, and affected installed card records without changing retrieval ranking.

What this release does **not** do: change the v0.6.0 checkpoint (phrase-first material, scale-aware mapping, structural gate, post-write review separation), add musical rules, change thresholds, change the export contract, force a final tonic, add quarter-tone support, change retrieval scoring/order, add melisma-run warnings, or claim musical beauty or session savings. It does not promote the new copy comparison to a gate or put any new check inside the agent's writing loop.

## 1. Source review

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| H1: `copy_guard` misses diatonic copies | **true, confirmed in both (`both`), high**: A 27/38 and B 30/44 exact ≥10-note phrase lines are unflagged; exact mode needs identical pitches+durations and near mode depends on semitone intervals | W2 adds a scale-robust comparator as a post-write advisory; existing exact/near behavior and exit codes stay unchanged |
| H2: adaptation was lyric/scale/register/melisma, not note/rhythm edits | **true, confirmed in both (`both`), high**: 39/39 A and 44/44 B phrase lines keep source durations and direction; 0 explicit phrase edits in both | W1 reports the actual adaptation operations without forcing edits or inventing changes |
| H14: provenance contains unsupported claims | **true, confirmed in both (`both`), high**: A motif claim with 0 edits and 0 returns; B "A3 outro ending" vs E4 end, and 8 sections vs 7 compiled rows | W1 generates claims from compiled facts and flags manual provenance as unverified |
| H4: final cadence is not compared with tonic | **true, confirmed in both (`both`), high**: A ends B2 (MIDI 47), B ends E4 (MIDI 64), key D; `check.py` records final pitch but has no advisory note | W4 adds an advisory post-write final-cadence note only; no gate or exit-code change |
| H9: quarter-tone requests are unsupported and undisclosed | **true, confirmed in both (`both`), high**: docs say YuE2/ABC use semitones only; both inputs request microtonal ornaments; neither delivery note discloses it | W3 makes the scope explicit and adds the conditional delivery-note sentence; no blocking and no new representation |
| H17: worked example has no phrase line and wrong numbers | **true, confirmed in both (`both`), high**: compiled `phrase_lines=0`, `rest_share_estimate=0.1875` vs shown `0.0` | W5 labels the example as legacy/no-phrase or shows a real phrase line, corrects every displayed value, and tests the embedded plan |
| H11: installed package omits referenced files | **true, confirmed in both (`both`), high**: allowlist omits `review.py`, `docs/الفاحص-والعتبات.md`, `bank/phrases.jsonl`, build scripts; B seq 21 hit missing `phrases.jsonl` | W6 ships `review.py` and the checker doc, labels build-only files as repository-only, and adds an install smoke test |
| H10: stale `1–3` phrase-cap text contradicts the no-cap rule | **half, confirmed in both (`both`), medium**: contradiction is real in retriever and 9,204 + 5,626 phrase cards; observable choice effect was not established | W7 removes the stale text from source and affected card records; ranking and scores stay unchanged |
| H18: retrieval is slow and uses about 690 MB locally | **half, partial both (`both`), medium**: session retrieval calls took 5,984–9,078 ms; local RSS was measured; in-session RAM was not | Out of scope; revisit with profiling and byte-identical output tests if prioritized |
| H16: `quick_validate` rejects `version` in frontmatter | **true at repository level (`both` identical snapshot), platform need unknown** | Out of scope unless the owner confirms the publisher requires it |
| H15: no melisma-run warning | **true latent (`both`), real max run was 4** | Out of scope; no observed harm and no agreed limit; future advisory only |
| H5/H6: chorus peak / wide range | **single A; refuted in B** | No new rules from one session; revisit with more sessions or owner review only |
| H7: `join_lines` perceptual effect | **undetermined; present in both but not listened to** | Owner listening only; no change from numbers alone |
| H13: B ran `--compare` in the loop | **single B; no later score edit** | Keep the review separation; no extra agent-loop warning |
| H3/H8/H12: same material / literal intro copy / tool-driven thinking | **refuted in both (`both`)** | No change |

## 2. Decisions to approve

1. **Release scope and theme.** Implement C2 + C1 + C4 + C3 + C5 + C6 + C8 as W1–W7. Keep the v0.6.0 checkpoint, thresholds, structural gate, export contract, manual choice, bank content rules, and post-write review separation. This is a truth-and-checking release, not a composing-rule release.
2. **Target version name.** Use `v0.10.0` as the working name in this draft, or choose `v1.0` before W0. Once chosen, use that one name for the branch, tags, changelog, docs, tests, and validation report; do not keep two names.
3. **C1 stays advisory first.** Add the scale-robust copy comparison as a separate advisory result in `copy_guard`/`review.py`. Preserve the existing exact/near `ok`, `matches`, CLI exit codes, and `review.py --fail-on-copy` behavior. Do not put it in `check.py --gate` or the agent loop. Promotion to a failing check requires the measured false-positive report and a later owner decision.
4. **C2 provenance rule.** Generated provenance may state only operations found in the compiled plan/manifest. Keep manual `plan.provenance` allowed, but keep `manual_provenance_unverified` visible and do not present manual claims as generated facts. Do not force extra musical edits or add fields the agent must fill.
5. **C4 scope and disclosure.** State plainly that the pipeline and YuE2 export use 12 semitones and four approximate 12-TET maqam scales; quarter tones and microtonal ornaments are not represented. Accept inputs that ask for them, but tell the delivery note to add one short limitation sentence in that case. Do not block such inputs or add a new maqam engine.
6. **C3 advisory only.** Show the final pitch/pitch class beside the key tonic in post-write review, plus whether the plan records a cadence choice. Never fail, transpose, or change exit codes because of it; never add a target inside the agent loop.
7. **C5 example truth.** Either show a real phrase line with actual compiled values, or keep the short example with an explicit legacy/no-phrase label and correct all values (including `rest_share_estimate`). In either case the embedded plan, displayed summary, and displayed ABC must agree. Prefer the small corrected legacy example unless a real phrase line remains concise.
8. **C6 package boundary.** Ship `scripts/review.py` and `docs/الفاحص-والعتبات.md` because installed docs reference them and their code dependencies already ship. Keep `scripts/bank.py`, `scripts/intake.py`, `bank/phrases.jsonl`, and `bank/excerpts.jsonl` repository-only/build inputs and label them that way in installed docs. Add a fresh-install smoke test for every referenced path and run the installed review tool.
9. **C8 cap cleanup.** Remove the stale `1–3` wording from `scripts/retrieve.py`, generator source (`scripts/bank.py`), and affected phrase records in `bank/cards.jsonl` and `bank/cards_c.jsonl`. Keep the legacy `usage_limit_per_score` field only as documented compatibility metadata. Preserve retrieval scoring, candidate IDs/order, and all other card bytes. Stage the bank migration as its own deterministic verified commit if the diff is large.
10. **Evidence limits.** Record session A and B results side by side, never averaged. Do not claim a false-positive rate, delivery-note compliance, or musical improvement without the tests/report or owner trial that supports it. No listening or beauty judgments are part of this plan.

## 3. Base state

Measured on 2026-12-28 on `main` at `6d2d17b` (v0.9.0): `python3 -m unittest discover -s tests -p 'test_*.py'` = **38 tests OK**; `python3 -m unittest discover -s scripts -p 'test_*.py'` = **120 tests OK**.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Copy guard compares only exact pitches+durations or semitone-interval grams | `scripts/copy_guard.py` (`MIN_EXACT_NOTES`, `MIN_NEAR_NOTES`, `guard_text`); `scripts/review.py:77-80` | New scale-mapped copies escape: A 27/38 and B 30/44 exact ≥10-note lines unflagged |
| 2 | Generated provenance and manual provenance are not clearly separated from compiled facts | `scripts/plan_compile.py:448-595`, `:954-1067`, `:1180-1232`, `:1388-1404`; `scripts/verify_provenance.py:154-166` | A claimed motif rework with 0 edits/0 returns; B claimed an A3 ending for an E4 line and 8 sections for 7 compiled rows |
| 3 | Quarter-tone scope is buried in one doc and missing from the delivery-note step | `docs/خطة-تصدير-YuE2-والتحقق.md:35`; `SKILL.md:29-30,93-94`; `scripts/check.py:37-42` | Both inputs ask for microtonal ornaments; neither delivery discloses the semitone/YuE2 limit |
| 4 | No advisory compares the final pitch with the key tonic | `scripts/check.py:867-868`, `:1096-1105`; `scripts/review.py` output | A ends B2 and B ends E4 in D; pitches are recorded but no plain post-write cadence note exists |
| 5 | Worked example is an unlabeled old chromatic/no-phrase plan and shows wrong metrics | `docs/مثال-كامل.md` (plan block and `:146`); recompiled value is `rest_share_estimate=0.1875`, `phrase_lines=0` | The shown `0.0` and lack of phrase line mislead readers; example no longer matches its own plan |
| 6 | Installed package references files that are not shipped | `install.sh` allowlist; `bank/README.md:3,13,62,70,114-118`; `SKILL.md:29-30,93-94`; `docs/الفاحص-والعتبات.md` mentions build/test tools | B seq 21 failed reading `bank/phrases.jsonl`; `review.py` and checker doc are referenced but absent |
| 7 | Stale `1–3` phrase-cap text remains in retriever, generator, and cards | `scripts/retrieve.py:1282`; `scripts/bank.py:9,160,218`; 9,204 phrase cards in `bank/cards.jsonl`; 5,626 in `bank/cards_c.jsonl` | Installed cards and retrieval advice contradict `SKILL.md`/`bank/README.md` no-limit rule |

**Already works and stays:** v0.9.0 workflow and suites; v0.6.0 phrase-first, diatonic mapping, design order, structural gate, and post-write review separation; `plan_assemble` manual-choice mechanics; `plan_worksheet` candidate sets/order; `plan_compile` mechanical compilation and manifest shape except intentional provenance text changes; `verify_provenance` recompile check and exit codes; `check.py --gate` structural-only behavior; `review.py`/`copy_guard` production-line separation and exact/near checks; YuE2 export contract; bank tiers and no-cap decision; retrieval scoring/rank order; manual choice; existing checkpoint tests; no musical beauty claims.

## 4. Workstreams

W0 is baseline and branch. The last workstream releases and merges into `main`. Do not start W0 until the owner approves §2.

### W0 — Baseline, plan approval, branch (P0)

**Files:** `docs/archive/PLAN-v0.10.0.md` (rename if another version name is chosen), `docs/README.md` (archive entry), `PROGRESS.md`
**Change:** Confirm the owner-approved version name and push access (never print or save tokens). From `main` at `6d2d17b`, create branch `release/<version>`, mark this plan approved, add its archive/index entry, and reset `PROGRESS.md` (last/next/suite/open questions). Commit W0, tag `pre-<version>`, and push branch and tag.
**Tests:** Baseline suites green (`tests` 38 OK; `scripts` 120 OK); `tests/test_skill_docs.py` green.
**Done when:** branch, baseline tag, approved plan, archive entry, and `PROGRESS.md` are pushed.

### W1 — Truthful provenance from compiled operations (C2, P0)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py`, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `tests/test_checkpoint_v060.py`, `SKILL.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md`, `tests/test_skill_docs.py`
**Change:**
- Build generated `% provenance:` text and generated score-level provenance from the compiled line data and manifest facts. Record actual adaptation categories separately: lyrics/syllables, diatonic scale mapping (including snapped notes and source/target key), register/octave shift, melisma/entry rests, and any explicit note/rhythm/cadence override. Do not claim motif reworking, a line ending, section count, or preserved section count unless the compiled operations/rows support it.
- Make motif facts come only from actual `motif_returns` entries and explicit operations; do not emit a generic motif-edit narrative when there are no returns/edits. Keep accurate phrase-card/source/scale facts that already work.
- Keep manual `provenance` text allowed. Never mix it into generated facts; keep `manual_provenance_unverified` (and the verification report flag/count) visible wherever manual text exists. Do not add new fields the agent must fill and do not require extra musical edits.
- Preserve `verify_provenance` exit semantics (0 verified, 1 mismatch/invalid, 2 unreadable); only adjust what counts as a generated fact. Keep default `warnings: []` and `--review` advisory behavior.
- Update the method/checker docs and the short mention in `SKILL.md`: generated provenance records actual operations, manual provenance is allowed but unverified.
**Tests:**
- Control phrase plan with a card, diatonic mapping, register anchor, melisma, and entry rest: provenance states only those operations; verify passes with `manual_provenance_unverified=false`.
- Manual provenance remains accepted and visible: a plan with manual text gets `manual_provenance_unverified=true`, manual count is reported, and generated text stays separate.
- A-style overclaim fixture: 0 explicit phrase edits and 0 motif returns plus a manual claim about motif reworking. Generated provenance contains no unsupported motif claim; verify flags manual text as unverified and never presents the claim as generated; accurate phrase facts remain.
- B-style overclaim fixture: a final line that actually ends E4 with 7 compiled section rows, plus manual claims of "A3 outro ending" and "8 sections preserved". Generated provenance reflects the actual line end/rows or omits unsupported counts; verify flags manual text as unverified; no unsupported generated claim appears.
- Existing `test_plan_compile.py`, `test_verify_provenance.py`, and `test_checkpoint_v060.py` provenance/manifest tests stay green (manifest keys not lost).
**Done when:** generated provenance cannot assert an operation absent from compiled facts; manual claims remain allowed and visibly flagged; both known overclaims are regression fixtures.

### W2 — Scale-robust copy comparison, advisory only (C1, P0)

**Files:** `scripts/copy_guard.py`, `scripts/review.py`, `scripts/test_copy_guard.py`, `scripts/test_review.py`, `docs/الفاحص-والعتبات.md`, `tests/test_skill_docs.py`
**Change:**
- Keep the existing exact and near comparison, thresholds, output keys, `ok` meaning, and exit behavior unchanged. Add a second comparison aimed at diatonic mapping: compare normalized durations (1/16 units) and melodic direction/scale-degree step patterns (or an equivalent key-aware representation robust to scale mapping) for lines of at least 10 notes, using each line's/source's key scale when available. Do not simply loosen the semitone interval rule.
- Return the new matches in a clearly separate advisory section (for example `scale_robust_matches` with its own thresholds/count) and expose them in `review.py` output/advisory codes. Do not set `ok=false` from the new section, do not change `copy_guard` exit codes 0/1/2, and do not change `review.py --fail-on-copy` semantics in this release.
- Keep the check post-write only: no `check.py --gate`, no agent-loop requirement, no automatic fixes. Document that it is an advisory production-line signal and why exact/near behavior is unchanged.
- Build the reference/session regression fixtures as sanitized line patterns (notes/durations/keys, no raw transcript or poem dump) from the saved A/B workspaces. Include the 27 A and 30 B previously unflagged exact ≥10-note lines. Also assemble a false-positive control set from known composed/good scores and a small independently written control line.
**Tests:**
- All 27 A and 30 B previously unflagged fixtures are reported by the new comparator; existing 11 A / 14 B exact/near flags remain reported by the old logic.
- False-positive counts are measured on the composed control set and pinned/reported; choosing the final matching threshold must keep the control report honest and deterministic.
- A known-good control fixture produces no new advisory flag; exact/near original tests still pass.
- Advisory isolation: a work file with only a scale-robust match still has old `ok=true` and exit 0 from `copy_guard`; `review.py` default exits 0 and `--fail-on-copy` only reflects the existing exact/near `ok`; `check.py --gate` output/exit is unchanged.
- Output includes counts/thresholds and is deterministic across repeated runs; `--schema`/docs updated if new output keys are added.
**Done when:** the scale-robust comparison catches the saved A/B regression lines as advisory, false positives are measured and recorded, and existing copy-check/gate/review exit behavior is unchanged.

### W3 — Quarter-tone scope and delivery disclosure (C4, P1)

**Files:** `SKILL.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, `docs/منهج-التكييف-والبنك.md`, `docs/الفاحص-والعتبات.md` (only if scope wording belongs there), `tests/test_skill_docs.py`
**Change:**
- Near the quick path and the YuE2/export note, state the supported scope in plain language: the pipeline and YuE2 export use 12 semitones; the four `check.py` maqam scales are approximate 12-TET scales, not quarter-tone representation. Quarter-tone and microtonal ornaments asked for by an input are not represented in the ABC output.
- In the delivery-note step, add a conditional instruction: when the input requests quarter tones, microtonal ornaments, or similar unsupported decoration, include one short limitation sentence, for example: `ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون أو الزخارف الميكروتونية المطلوبة.` Do not add this sentence unconditionally to every delivery.
- Keep such requests accepted by the normal pipeline; do not reject, add a gate, change `MAQAM_SCALES`, or attempt pitch rounding/representation changes. Keep the soft maqam note behavior as is.
**Tests:**
- Docs tests assert the 12-TET/semitone/YuE2 limitation, the conditional delivery-note instruction, and the exact short limitation phrase in `SKILL.md` and the export doc.
- A compile/export fixture whose input text mentions quarter tones/microtonal ornaments still completes with the same exit codes and structural gate behavior (no new blocking).
- Existing maqam soft-note tests and skill phrase tests stay green. Actual delivery-note compliance in a real session is verified later in an owner trial, not claimed here.
**Done when:** the limit is clear near the quick path/export note, the delivery-note condition exists, and quarter-tone requests are not blocked.

### W4 — Advisory final-cadence note in post-write review (C3, P2)

**Files:** `scripts/check.py`, `scripts/review.py`, `scripts/test_check.py`, `scripts/test_review.py`, `docs/الفاحص-والعتبات.md`, `tests/test_skill_docs.py`
**Change:**
- In the full/comparison path used by post-write review, add an advisory object showing the final sounding pitch and pitch class beside the key tonic/pitch class (or an explicit unknown-key value), whether they match, and a short explanatory note that non-tonic cadences are allowed. Do not imply a required cadence or grade it.
- In `review.py`, when `--plan` is supplied, add whether the final line records a cadence choice (for example `cadence.card`, `cadence.override_last_midi`, or explicit cadence steps/notes) as informational context; if no plan is supplied, report that it is unknown/not checked. Never require a cadence card or ask the agent to add one.
- Put the note in comparison/review output, not in structural errors or gate output. Do not alter `check.py --gate`, `review.py` default exit 0, or `--fail-on-copy` behavior. Do not add an inside-loop target or automatic transposition.
**Tests:**
- A-style fixture ending B2 in D and B-style fixture ending E4 in D both show the final pitch/class, tonic D, `matches_tonic=false`, and an advisory note; `--gate` exit and output do not gain the note; `review.py` default exit stays 0.
- A tonic-ending fixture (for example D in D) shows `matches_tonic=true`.
- With `--plan` and a final line containing a cadence card/override, review reports a documented cadence choice; without one it reports false/unknown without an error; missing plan/key does not crash.
- Existing warning counts and exit-code tests stay green; `check.py --compare` remains advisory and deterministic.
**Done when:** post-write review plainly reports final note vs tonic and plan cadence context, with no gate/exit/loop change.

### W5 — Truthful worked example (C5, P2)

**Files:** `docs/مثال-كامل.md`, `tests/test_skill_docs.py`
**Change:**
- Extract/compile the plan embedded in the worked example and reconcile every displayed result with the actual compilation. Correct `rest_share_estimate` from `0.0` to the actual value `0.1875` (and any other stale metric).
- Preferred small fix: keep the short legacy chromatic/no-phrase plan, label it explicitly as an old/no-phrase example (so it does not look like a phrase-first recommendation), and keep all displayed values exact. Alternative: replace it with a short example using a real phrase card/line and show actual compiled values. Do not leave an unlabeled no-phrase example or a value that differs from the compiler.
- Preserve the example's teaching flow, required tool names/terms, and links/line references.
**Tests:**
- Add a docs test that extracts the embedded plan and displayed summary/ABC from the example, runs `plan_compile.compile_plan`, and checks displayed metrics (`rest_share_estimate`, line/phrase counts, BPM, duration where shown) and displayed ABC/verify result match compilation.
- If the example has no phrase line, the doc must contain the explicit legacy/no-phrase label and must display `phrase_lines: 0`/`phrase_line_share: 0.0`; if it has a phrase line, the test asserts `phrase_lines > 0` and the phrase provenance/ABC.
- Existing doc-term tests stay green.
**Done when:** the worked example and its compiled result agree, and a no-phrase plan is clearly labeled or replaced.

### W6 — Installed package boundary and smoke test (C6, P1)

**Files:** `install.sh`, `bank/README.md`, `SKILL.md`, `docs/الفاحص-والعتبات.md`, `docs/README.md` (only if installed-file wording changes), `tests/test_install.py`, `tests/test_skill_docs.py`
**Change:**
- Add `scripts/review.py` and `docs/الفاحص-والعتبات.md` to the install allowlist so installed references resolve; confirm their runtime imports/files (`check.py`, `copy_guard.py`, `plan_compile.py`, `usage_log.py`, `tool_trace.py`, `thresholds.json`, `refs/`, bank data) are shipped.
- Keep `scripts/bank.py`, `scripts/intake.py`, `bank/phrases.jsonl`, and `bank/excerpts.jsonl` out of the install. In `bank/README.md`, separate the installed runtime table from "repository-only/build files" and label `phrases.jsonl`, `excerpts.jsonl`, `bank.py`, `intake.py`, and their rebuild commands as not present in an installed skill. Audit installed `SKILL.md` and docs for any unqualified command/path telling the agent to read or run a repository-only file; either mark it repository-only or point to the installed equivalent. Label build/test-only references in `docs/الفاحص-والعتبات.md` similarly if that doc is shipped.
- Keep the package compact: do not ship the large phrase/excerpt source files just to satisfy old wording. Update `tests/test_install.py` expected allowlist/forbidden list and docs/path assertions.
**Tests:**
- Fresh `bash install.sh --project <tmp>` contains every allowlisted file, including `scripts/review.py` and `docs/الفاحص-والعتبات.md`; no build/raw files leak.
- New smoke test scans installed `SKILL.md`, installed docs, and installed `bank/README.md` for local paths (`scripts/`, `docs/`, `bank/`, `refs/`): every path must exist in the installed tree or be clearly labeled repository-only/build-only in a known section; `bank/phrases.jsonl` is not presented as an installed runtime file.
- Run installed `review.py --schema` and a minimal `review.py --work` on a fixture (and `--plan` if feasible) from a project outside the repo to prove its dependencies resolve.
- Existing program/global/force/path/read/check/export/line_helper/plan compile install tests stay green.
**Done when:** fresh install is self-consistent, the installed review tool runs, and the kind of missing `phrases.jsonl` failure B hit cannot recur from installed instructions.

### W7 — Remove stale `1–3` cap text and migrate affected cards (C8, P2)

**Files:** `scripts/retrieve.py`, `scripts/bank.py`, `bank/README.md` (if wording needs alignment), `bank/cards.jsonl`, `bank/cards_c.jsonl`, `scripts/test_retrieve.py`, `tests/test_skill_docs.py` / a focused bank-text test
**Change:**
- Replace the stale `1–3` phrase-limit wording at `scripts/retrieve.py:1282` with wording consistent with the accepted no-cap rule: adapt the phrase, rewrite its lyrics honestly, and reuse a complete phrase without a numeric score cap; copying is checked after writing. Update generator source `scripts/bank.py` docstring/`ADAPT['phrase']`/phrase ABC comment to the same rule. Keep `usage_limit_per_score` only as the old compatibility field, documented as non-enforcing; no behavior or retrieval filter changes.
- Deterministically migrate affected phrase records in `bank/cards.jsonl` and `bank/cards_c.jsonl` (9,204 + 5,626 affected phrase records): update only the stale adaptation-handle text and the embedded `1–3` comment in `abc`/`excerpt` strings. Preserve all other fields, order, formatting/encoding as far as possible, candidate IDs, features, and scores. Do not run a full bank rebuild if it rewrites unrelated records; if migration produces an unreviewably large or non-deterministic diff, stage it as a separate commit in this workstream and do not tag release until it is verified. Record the migration command/counts/checksums in the W8 validation report.
- Do not add a new cap, numeric limit, or copy gate; keep the no-cap decision and post-write copy check.
**Tests:**
- No installed doc/source/bank card or retrieval adjustment text contains `1–3`/`1-3` phrase-cap wording; count of phrase records stays 9,204 + 5,626 and JSON remains valid.
- Retrieval output/ranking on fixed needs is unchanged except the updated human-readable handle text; compare candidate IDs, scores, and order against a saved before fixture. Existing retrieval tests and no-cap/used-count tests stay green.
- Migration preserves all non-target fields/values (parse both before/after, assert changed paths are only the intended string fields/excerpt comment).
**Done when:** stale cap text is gone from retriever, generator, and cards; retrieval ranking/features are unchanged; tests and migration verification pass.

### W8 — Deterministic replay, false-positive report, and validation record (P1)

**Files:** `reports/v010_validation.md` (sanitized; working name), any test fixtures needed from W1/W2, `PROGRESS.md`
**Change:**
- In `/tmp/opencode`, extract saved workspace outputs from committed handoff zips (or existing sanitized saved workspaces); never commit raw session transcripts/inputs. Recompile saved v0.9.0 plans with the new code and record:
  - note/rhythm/section/export invariants where they should stay unchanged (e.g., `score.abc` musical output and structural gates), and the expected provenance/comment differences from W1;
  - A/B session numbers side by side, no averaging;
  - W2 regression counts (A 27/38, B 30/44 newly advisory) and false-positive counts on the composed control set, with chosen thresholds;
  - W3 no-block check for a quarter-tone-worded input and W4 A/B final-cadence advisory results (B2 and E4 vs D);
  - W5 embedded-example compile match; W6 fresh-install smoke result; W7 retrieval-rank identity and bank migration counts/checksums.
- Run full `tests` and `scripts` suites; record commands, dates, git SHA, and exact results. Explicitly state limits: two sessions, one model/input, no listening, no musical quality claim, actual agent delivery-note compliance not yet tested.
**Tests:** full suites green; report exists and contains no raw session text; regression fixtures are deterministic; no claim exceeds the measured evidence.
**Done when:** `reports/v010_validation.md` records the deterministic evidence and limits, and full suites pass before release.

### W9 — Release `<version>` (P0)

**Files:** `CHANGELOG.md`, `PROGRESS.md`, `docs/DECISIONS.md`, `docs/README.md`, `README.md`, `SKILL.md` (frontmatter version), `docs/archive/PLAN-v0.10.0.md` (status/final name), `tests/test_skill_docs.py` if index terms change
**Change:** Reread every changed doc and `SKILL.md` from top to bottom as a fresh reader; fix rot, contradictions, and confusing sentences rather than appending caveats. Add the changelog entry for the chosen version, append the §9 decision rows to `docs/DECISIONS.md`, update current version/archive/index/README and `SKILL.md` frontmatter, set plan status released. Run full suites. Tag the chosen version; merge `release/<version>` into `main` (fast-forward when possible), push `main` and the tag, verify both point at the release commit, and keep `PROGRESS.md` current.
**Tests:** full `tests` and `scripts` suites green on the release commit; docs/version/link checks green; `reports/v010_validation.md` present; no raw sessions, scratch, caches, or generated score artifacts committed.
**Done when:** `main` and the release tag point at the release commit and are pushed; owner can trial from `main`.

## 5. Housekeeping: checkpoints, pushes, resume

- **Approval:** The owner approved implementation and pushing on 2026-12-28; this file is `Status: approved`. No implementation starts before that approval.
- **Names:** branch `release/<version>`, target branch `main`, baseline tag `pre-<version>`, release tag `v<version>`. Below `<version>` is assumed to be `v0.10.0` until the owner chooses otherwise.
- **Start:** check push access; never print or save tokens. From `main` at `6d2d17b`, commit this plan/archive entry/`PROGRESS.md` as W0 on the release branch, tag `pre-<version>`, and push branch and tag.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green. Run both suites (`tests` and `scripts`) at every checkpoint.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run both suites, continue at `Next`.
- **Final merge:** when W9 is green and tagged, merge `release/<version>` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash, or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit raw sessions, extracted handoff workspaces, scratch, caches, or generated score artifacts. Do commit `reports/v010_validation.md` (sanitized evidence), source/tests/docs/plan/changelog, and the intentional `bank/cards.jsonl`/`bank/cards_c.jsonl` text migration.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suites, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-<version>` |
| C1 provenance and post-write advisories | W1–W4 | none |
| C2 docs, package, bank truth | W5–W7 | none |
| C3 validation | W8 | none |
| Release | W9 | `v<version>` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline, approval, branch | owner approval |
| 2 | W1 truthful provenance | W0 |
| 3 | W2 scale-robust copy advisory | W0 (uses sanitized A/B fixtures) |
| 4 | W3 quarter-tone scope/disclosure | W0 |
| 5 | W4 advisory final-cadence note | W0 |
| 6 | W5 worked example truth | W3 (scope wording if example mentions limits) |
| 7 | W6 install boundary and smoke test | W0 |
| 8 | W7 stale cap cleanup and bank migration | W0 |
| 9 | W8 replay, false-positive report, validation | W1–W7 |
| 10 | W9 release | W8 |

## 7. Out of scope

- **C7 retrieval performance/memory.** Profile and optimize only if prioritized; preserve byte-identical ranking/scores and test cache freshness first. Revisit with in-session memory measurement and an owner decision.
- **C9 `quick_validate` frontmatter.** Do nothing until the owner confirms the publishing platform requires that validator; then decide whether to move `version` into `metadata` or adjust the publishing path.
- **C10 melisma-run advisory.** No observed harm (real max run 4) and no agreed limit; future post-write advisory only, never a gate.
- **H5/H6 chorus peak and range, H13 B-only compare-in-loop, H3/H8/H12 refuted claims.** No new rules from single-session evidence or refuted hypotheses; revisit only with more sessions/owner evidence.
- **H7 `join_lines` listening.** Requires blind owner listening; no change based on counts alone.
- **Quarter-tone representation, new maqam scales, microtonal pitch engine.** Only disclosure in W3; a separate project decision if ever wanted.
- **Promoting the scale-robust copy check to a gate/failing exit, changing existing exact/near thresholds, or moving checks into the agent loop.** Requires the W8 false-positive report and later owner approval.
- **Final-tonic gate, automatic transposition, forced cadence card, or new agent-loop targets.** Keep cadence advice post-write/advisory.
- **Changing `scripts/usage_limit_per_score` semantics, adding a phrase cap, or changing retrieval/ranking/scoring/bank data beyond stale card text.** Keep the no-cap decision and legacy field documentation.
- **Threshold, gate, export contract, bank flavor, or composition-rule changes; automatic card selection; melisma generators; blank-page composition.**
- **Claiming musical beauty, session token/time savings, or actual delivery-note compliance before an owner trial.** W8 records deterministic evidence and explicit limits only.
- **Rewriting historical archives or old investigation reports.** Only current docs/source/tests/packaged references change; archive history stays historical.

## 8. Definition of done

- [ ] W0: owner approved scope/version; branch `release/<version>`, baseline tag `pre-<version>`, plan/archive/`PROGRESS.md` pushed.
- [ ] W1: generated provenance states only compiled operations; manual provenance stays allowed and flagged; A/B overclaim fixtures and control tests pass.
- [ ] W2: scale-robust comparator catches A 27/38 and B 30/44 regression lines as advisory; false positives measured; existing `ok`/exit/`--fail-on-copy`/gate behavior unchanged; post-write only.
- [ ] W3: 12-TET/semitone/YuE2 limit and conditional delivery-note sentence are documented; quarter-tone requests remain accepted; tests green.
- [ ] W4: post-write review shows final pitch vs tonic and plan cadence context for B2/E4 fixtures; no gate or exit-code change.
- [ ] W5: worked example compiles and matches all displayed metrics; no-phrase plan is labeled legacy or replaced by a real phrase line.
- [ ] W6: fresh install ships `review.py` and checker doc, labels build-only files, runs smoke test, and has no missing referenced paths.
- [ ] W7: `1–3` cap wording removed from retriever/generator/phrase cards; bank valid; retrieval ranking/features unchanged; migration verified.
- [ ] W8: `reports/v010_validation.md` records deterministic replay, A/B evidence side by side, false-positive counts, and limits; full `tests` and `scripts` suites green; no raw sessions committed.
- [ ] W9: all changed docs reread; version/changelog/decision rows/README/docs index updated; plan status released; `release/<version>` merged into `main`; `main` and release tag point at release commit and are pushed; `PROGRESS.md` current.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-28 | Next release implements C2 truthful provenance, C1 scale-robust post-write copy advisory, C4 quarter-tone scope/disclosure, C3 advisory final-cadence note, C5 worked-example truth, C6 install boundary, and C8 stale cap cleanup; preserve v0.6.0 checkpoint, thresholds, gate, export, and review separation. | proposed |
| 2026-12-28 | Generated provenance records compiled operations only; manual provenance remains allowed and visibly marked `manual_provenance_unverified`; no forced musical edits. | proposed |
| 2026-12-28 | Add a scale-robust copy comparison as a post-write advisory only; preserve existing exact/near `ok`, exit codes, `--fail-on-copy`, and gate behavior; promote only after false-positive evidence and owner approval. | proposed |
| 2026-12-28 | Document 12-TET/semitone/YuE2 scope and add one conditional delivery-note limitation sentence for quarter-tone/microtonal requests; never block such input. | proposed |
| 2026-12-28 | Show final pitch/pitch class vs tonic and plan cadence context as post-write advice only; no final-tonic gate, transposition, exit-code change, or inside-loop target. | proposed |
| 2026-12-28 | Worked example must match its compiled plan; label legacy/no-phrase use explicitly or show a real phrase line. | proposed |
| 2026-12-28 | Install `scripts/review.py` and `docs/الفاحص-والعتبات.md`; keep build-only bank/scripts repository-only and label them; add fresh-install path smoke test. | proposed |
| 2026-12-28 | Remove stale `1–3` phrase-cap wording from retriever/generator and affected phrase cards; keep legacy `usage_limit_per_score` metadata only; preserve retrieval ranking and no-cap rule. | proposed |
| 2026-12-28 | Defer C7 retrieval performance, C9 `quick_validate`, C10 melisma advisory, H5/H6/H13 single-session items, and H7 listening; make no new musical rules or beauty/savings claims. | proposed |
