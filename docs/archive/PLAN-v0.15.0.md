# Implementation Plan — v0.15.0 (working name): replace the old worked example with a good-way-vs-poor-way Qamar Baghdad contrast, not an ideal standard

**Date:** 2026-12-30
**Status:** approved by owner on 2026-12-30 (W5 optional summary fix still needs a separate yes/no before it runs)
**Base:** `main` at `5118b28`, release branch `release/v0.15.0`; version 0.14.0
**Source:** Track 2 authoring session of 2026-12-30 (own score `studies/qamar_baghdad/own_score/`, owner listening 8.5/10 but explicitly judged good, not perfect or a standard), worst prior agent score `studies/qamar_baghdad/agent_sessions/dsl_02/`, comparison in `studies/qamar_baghdad/comparison.md`, and owner directions of 2026-12-30.
**One sentence:** Align the next-release notes with the Track 2 result, replace the obsolete three-line worked example with a Qamar Baghdad **good-way-vs-poor-way** contrast, and adjust skill/document wording so the score writer treats cards and prompts as raw material and context — not a line-by-line form — without adding rules, thresholds, gates, or automatic choices.

## 0. In plain words

The Track 2 session showed that a score can pass every structural check with 24/24 bank-card lines (`bank_note_share = 1.0`) and still be judged ordinary, while another score with the same 100% bank-note share was judged good (8.5/10) after a musical shaping pass. The difference was not obedience to the style prompt or a new rule. It was the score writer's choices: stronger contrast and chorus return, an anchored ending on the home note, instrumental breathing and an attached answer, a sensible vocal register, and leaving the heavy review to the production line. The worst score (`dsl_02`) shows the opposite habits: lowered register almost everywhere without a written reason, no attached answer, very little instrumental time, lower melodic movement, and a hanging final on the fifth.

But the Track 2 score is also **not perfect and not a standard to copy**. It is one good path: it still selected a phrase card for every line, used 100% bank material, and needed a second shaping pass. The release must always present the contrast as **the good way vs the poor way**, not as “the ideal score”. The good score shows useful judgment in this case; the poor score shows habits to notice and avoid; neither becomes a rule or a target.

The next release is documentation-and-example led. It will:

1. Rewrite the temporary next-release notes so they agree with what happened in the Track 2 session and contain no stale claims.
2. Replace the old three-line “يا أيها المغتابنا / جهلا بنا / ليس الجمال بمئزر” example with a **good-way-vs-poor-way** comparison built around the 24-line Qamar Baghdad score and the worst prior score, showing concrete failure patterns beside relevant stages without treating the good score as an ideal template.
3. Revise `SKILL.md` and the production docs so the style prompt is presented as negotiable context, verse tags are guidance only, the only fixed text is the Arabic poem, inserting music between verses is encouraged, and the worksheet is a menu of bank material rather than a form that must receive one new card per line.
4. Keep every v0.6.0 checkpoint behaviour and every existing tool contract, gate, threshold, export rule, and manual-choice boundary. No auto-selection, no new warning, no new gate, no new quota, no forced register, no forced instrument or reuse, and no requirement to match a reference profile.

This plan does not claim that documentation alone guarantees beauty. The owner listens; the skill supplies a clearer contrast between good and poor habits, not a perfect model.

## 1. Source review

Measured on 2026-12-30 from the Track 2 outputs, `comparison.md`, and the current docs.

| Claim | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| The old three-line example can remain the single complete worked example | **false / superseded** — the owner asked for the authored Qamar score to be the complete example and said the old “يا أيها المغتابنا” example is no longer needed | W3 replaces it in both example docs as a good-way-vs-poor-way contrast; W4 updates tests and references |
| The notes file is aligned with the Track 2 result | **false today** — §3 still says Track 2 “لم يبدأ بعد”, points to starting it, calls 100% bank reuse an unqualified failure although the accepted own score has `full_bank_lines=24`, and its `--brief` summary remedy did not prevent the minimal-index fallback | W1 rewrites the notes cleanly, records the session result, and resolves the stale/contradictory statements |
| The own score and worst score are useful as contrast material | **true** — own: 240.0 s, 406 Vocal notes, 88 Ins notes/11 active bars (~13.7%), 4 instrument blocks including attached answer after line 2, 24/24 natural starts, final D4; worst `dsl_02`: 210.0 s, 380 Vocal notes, 46 Ins notes/6 bars (~7.0%), 3 blocks and no answer, 2/24 natural starts, final A3; both passed gates and both used bank cards 100% | W2 uses the patterns as advisory pitfalls; W3 presents the contrast as good way vs poor way without treating either as a standard or banning card IDs |
| The style prompt is an execution order to the score writer | **false** — owner clarification: it is style direction/context for the music generator, negotiable in its parts; conflicting parts require a tradeoff, and choosing one and sacrificing another is the score writer's privilege; tags are guidance, only the Arabic verses are fixed, and adding music between verses is encouraged | W2 rewrites the wording in `SKILL.md` and production craft/card docs; W3 shows the tradeoffs in the real example |
| The Track 2 score is an ideal model or perfect pattern | **false** — the owner explicitly called it good, not perfect or a standard; it still selected a phrase card for all 24 lines from the bank and needed revision; these limits must be shown honestly beside the positive lessons | W2/W3 frame the score as one good way against a poor way, never as the ideal or a template; they note its limits and leave room for freer musical shaping |
| `--summary --brief` solves the long-worksheet reading problem | **false for this input** — the 24-line worksheet summary (13,659 chars) still returned the minimal ID index despite `--brief --compact`; `--lines` gave a readable compact panel view | W1 corrects the notes; W5 proposes a small read-only summary fallback improvement only if owner approves, with no cap/threshold/selection change |
| An in-session `review.py` loop is part of authoring | **false** — both prior agent runs did it; the Track 2 session did not; heavy review stays post-write | Keep wording in W2; no code/gate change |
| Copy-guard failure alone explains the ordinary verdict | **half / unresolved** — own score also has 100% bank notes and passed owner listening at 8.5; copy-guard remains a production-line policy question, not a quality verdict by itself | W1 separates the two; W2 states `full_bank` is provenance not a target; no policy change without owner decision |
| A new musical rule, threshold, register gate, instrument quota, summary cap change, or automatic selector is needed | **false** — the evidence is about presentation, examples, and wording | Keep tools, bank, thresholds, export, and gates unchanged; add doc/example tests and guards only |

## 2. Decisions to approve

1. **Rewrite the next-release notes from the Track 2 evidence.** Replace §3 status and the stale example/copy/summary claims; record the own-score result, its limitations, and the corrected prompt/tags interpretation. Keep `docs/ملاحظات-الإصدار-القادم.md` temporary, not a history log.
2. **Use the Qamar Baghdad score only as the good side of a good-way-vs-poor-way complete example.** Remove the old three-line example from `docs/مثال-كامل.md` and `docs/skill/مثال-كامل.md`. Always frame the comparison as “a good way / a poor way”, never as the ideal score, perfection, or a standard to copy. The production example stays free of development meta-content; the development example may carry the fuller own-vs-`dsl_02` evidence. Both must be reproducible from the embedded choices and validated against current tools.
3. **Teach from the worst score as well as the good one, without card bans or numbers as rules.** Present the failure patterns as advisory warning signs: unexamined lowered register, safe/repetitive card cycle, ignored instrumental breathing/attached answer, sparse melodic movement, hanging dominant ending, and in-session review loops. State clearly that the Qamar score was judged good, not perfect, and is not a model to match.
4. **Rewrite `SKILL.md` as one clear instruction set, not a stack of patches.** State that the style prompt is negotiable direction/context, that conflicting parts may be resolved by choosing one and sacrificing another, that tags are guidance, and that only the Arabic verses are fixed. Present instrumental breathing and the score-writer's character positively without quotas or compulsory breaks. Keep phrase-first material, scale mapping, structural gate, post-write review separation, and manual choice intact. Merge overlapping passages, delete replaced wording, and remove vague or contradictory leftovers so the whole file reads as one coherent guide, not an edition history.
5. **Present the worksheet as a library, not a form.** Clarify in `SKILL.md` and the craft/card docs that panels are options, not a demand to pick a new card for every line; the writer may think in song blocks, reuse whole cards deliberately, choose attached answers where they serve, add answering/interlude/outro blocks, and use links/adaptation/free material where needed. Do not weaken phrase-first or imply free composition replaces the bank.
6. **Small worksheet-summary readability fix (P2, optional pending owner decision).** If approved, make the long-summary fallback explain why it shortened and, when it fits within the existing 24,000-character cap, keep compact one-line facts for shortlisted/reuse options and answers before falling back to the pure ID index. Keep full worksheet authoritative, all IDs present, no automatic choice, no new threshold/gate.

## 3. Base state

Measured on 2026-12-30 on `study/qamar-baghdad-own-score` at `c632450`:
- `python3 -m unittest discover -s tests -p 'test_*.py'` — must be rerun before implementation; docs/example tests currently pin the old three-line example and must be updated by W4.
- Study evidence exists in `studies/qamar_baghdad/own_score/` (`choices.json`, `plan.json`, `plan_002.json`, `work.abc`, `score.abc`, `score.sidecar.json`, `worksheet.json`, `session-log.md`) and `studies/qamar_baghdad/agent_sessions/dsl_02/`.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Notes still say Track 2 has not started and point to starting it | `docs/ملاحظات-الإصدار-القادم.md` §3 | Contradicts the completed session and the owner's 8.5 verdict |
| 2 | Notes treat 100% bank-note share as failure without qualification | `docs/ملاحظات-الإصدار-القادم.md` §3 | Contradicts the accepted own score, which also has `full_bank_lines=24` |
| 3 | Notes say style prompt is not an order but do not capture the owner's negotiable-direction/tradeoff nuance | `docs/ملاحظات-الإصدار-القادم.md` §1 | Leaves a misleading absolute reading or misses the writer's privilege to sacrifice conflicting style parts |
| 4 | Old three-line example is still the canonical example and uses outdated cards/text | `docs/مثال-كامل.md`, `docs/skill/مثال-كامل.md` | Loses the real good-way-vs-poor-way contrast; does not show pitfalls from the worst score |
| 5 | Production skill wording does not yet say “cards are raw material, not a form” or give positive breathing/personality guidance | `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md` | Agents can still read the flow as one-card-per-line form filling and leave instrument spaces unused |
| 6 | Tags are still listed as a trigger for showing instrument options | `SKILL.md` line describing instrument option display | Conflicts with “tags are guidance for the generator, not directives to the writer” |
| 7 | `--brief --compact` still falls back to the minimal ID index on the 24-line worksheet | `scripts/plan_worksheet.py` summary fallback; session log | Comparing options required ad hoc reading of the 1.66 MB worksheet; notes' `--brief` advice alone is insufficient |
| 8 | Tests and README/index references pin the old example and its cards/strings | `tests/test_skill_docs.py`, `README.md`, `docs/README.md`, `docs/skill/مرجع-الأدوات.md` | Must be updated with the new example so tests stay meaningful and docs do not rot |

**Already works and stays:** v0.6.0 phrase-first material and scale mapping; worksheet cards/panels/reuse/answers/duration facts; manual `choices.json`; structural gate; post-write `review.py`/`copy_guard` separation; optional `Ins`; `join_lines`; export contract; 12-TET disclosure; bank/refs/thresholds; existing study artifacts and score outputs.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release and merges the release branch into `main`. While this remains a study-branch proposal, no `main` change happens; the study branch may be pushed only to preserve drafted work when the owner asks. After owner approval create `release/v0.15.0` from `main` and apply the approved commits there.

### W0 — Baseline, approval, branch (P0)

**Files:** `docs/PLAN-v0.15.0.md`, `docs/README.md`, `PROGRESS.md`
**Change:** Obtain owner approval on §2 decisions (especially W5 optional summary fix). Verify the current branch/tree and run the relevant baseline suites. After approval, create `release/v0.15.0`, tag `pre-v0.15.0`, update `PROGRESS.md`, and keep the study branch untouched for evidence. During the study phase, only the draft plan/notes may be updated on the study branch; push that branch only to preserve work when the owner asks, never `main`.
**Tests:** Full existing suites green before editing; record baseline counts and any expected old-example assertion failures.
**Done when:** plan is approved, branch/tag state is clear, and baseline results are recorded.

### W1 — Align next-release notes with Track 2 results (P0)

**Files:** `docs/ملاحظات-الإصدار-القادم.md`
**Change:** Rewrite the temporary notes cleanly (no version history). Include:
- The owner's full style-prompt clarification: generator-oriented context, negotiable parts, conflict tradeoffs and sacrificing one part are the writer's privilege; tags are guidance; only Arabic verses are fixed; inserting music between verses is encouraged.
- The resolved direction for the example: replace the old three-line example with a **good-way-vs-poor-way** comparison using the Qamar score as one good path (not ideal, not a standard) and `dsl_02` as the poor path; include pitfalls where relevant; point to this plan.
- Track 2 result: 24 lines, 4:00 final, 406 Vocal notes, 88 Ins notes in 11 active bars (~13.7%), 4 blocks including attached answer after line 2, natural starts 24/24, final D4, owner listening 8.5; first pass was near the ordinary pattern and revised musically; no hard blocker or skill-code fix made in-session.
- Reconciliation: own score also has 100% bank notes; bank reuse alone does not explain the ordinary verdict; `copy_guard` stays a production-line/policy question; quality difference came from selection/shape/breathing/ending; own score still selected a card per line, is good rather than perfect, and is not a template; frame the lesson as good way vs poor way, never as an ideal standard.
- Summary finding corrected: `--brief --compact` still returned the minimal ID index on the 24-line input at 13,659 chars; advice alone is insufficient; record the optional W5 tool follow-up.
- Update stale Antara/example references only where they contradict the new example decision; keep unresolved bank/register questions clearly marked as unresolved.
**Tests:** Reread the whole file as a fresh reader; no stale “لم يبدأ” / old-example / absolute style-prompt contradictions; no false claim that the own score solved bank reuse or instructions.
**Done when:** every statement agrees with the Track 2 artifacts, the owner's clarification, and this plan.

### W2 — Rewrite `SKILL.md` as one coherent guide and align production docs (P1)

**Files:** `SKILL.md`, `docs/skill/دليل-الكتابة.md`, `docs/skill/بطاقات-البنك.md`, `docs/skill/مرجع-الأدوات.md` (and same facts in dev docs only if needed for consistency: `docs/منهج-التكييف-والبنك.md`, `docs/المكتبي-والاسترجاع.md`)
**Change:**
- Treat `SKILL.md` as one instruction set to rewrite, not a file to patch. Read the whole current file first; reorganize or rewrite sections as needed so each idea appears once, old wording is replaced rather than duplicated, and no sentence contradicts another. Remove vague or confusing filler and any patch-history tone. The result must read top-to-bottom as one coherent guide with no archaeological leftovers from earlier versions.
- Rewrite the style-prompt wording with the owner's nuanced position: direction/context, negotiable parts, conflicting parts may be traded off by the writer, not a forced transposition or instruction to write instrument notes; tags are guidance only; only Arabic verses are fixed; adding music between verses is encouraged. Remove tags as a trigger for displaying instrument options; tie option display to explicit request, clear section division, or the writer's own decision.
- Present positive, non-mandatory wording for score-writer personality and breathing: intro/answer/interlude/outro and instrumental space are legitimate shaping choices; leaving them out remains valid; no quota/warning/obligation. Keep optionality explicit and make sure it agrees with every other section.
- State clearly that cards are raw material and “الورقة مكتبة خيارات لا استمارة”: think of the song's blocks and breathing before/while consulting cards; panels offer candidates; not every panel needs a fresh card; reuse, adaptation, attached answers and free links are available where they serve. Keep the phrase card as the core bank unit and do not promote `free` above it or weaken v0.6.0.
- Add a concise advisory “أخطاء شائعة” passage in the craft brief (evidence from the worst score, no card ban, no numbers as thresholds): lowered register without a musical reason; cycling the same safe opening/chorus/ending without shaping; ignoring available instrumental breathing/answers; thin melodic movement; ending on a hanging fifth; using `review.py` as an in-session correction loop; choosing from an ID-only summary without reading details.
- Whenever the docs or example mention the Qamar score or another good score, frame it as **the good way vs the poor way**, never as the ideal, perfect, or obligatory standard.
- Note honestly (craft brief/example, not as a rule) that using bank cards for every line is permitted and can work, but is not by itself evidence of a strong arrangement; document `full_bank` remains provenance not a target.
- Update `مرجع-الأدوات.md` summary guidance to say that long inputs may still return the minimal ID index even with `--brief`; use `--lines`/`--more` or inspect `worksheet.json`, and repeat the optional W5 behavior only if implemented.
- Align the production docs with the rewritten `SKILL.md`; do not leave an old rule in one file and its replacement in another.
**Tests:** `tests/test_skill_docs.py` guards for production docs (no dev meta, no banned forced-rule phrases, required terms still present); doc guards green after W4 test updates; no new field/warning/threshold/gate. Record a fresh-reader top-to-bottom pass over `SKILL.md` for coherence, contradictions, rot, and confusing wording.
**Done when:** `SKILL.md` reads as one coherent instruction set, not a patch history or log; a fresh reader would understand the prompt/tags as negotiable context, see the worksheet as a menu, see the Qamar score as one good way rather than an ideal standard, and find no contradiction, stale rule, or rule-like absolute that conflicts with optionality.

### W3 — Replace the old example with a good-way-vs-poor-way Qamar Baghdad walkthrough (P1)

**Files:** `docs/skill/مثال-كامل.md`, `docs/مثال-كامل.md`, `docs/README.md`, `README.md` if wording changed
**Change:**
- Remove the old three-line “يا أيها المغتابنا / جهلا بنا / ليس الجمال بمئزر” example from both example docs; no leftover `ref_037:e01`, `ref_004:e26`, `مثال توضيحي قصير`, or old step assertions.
- Rewrite the production `docs/skill/مثال-كامل.md` as a complete, compact walkthrough of the good path beside the poor one: poem/inputs summary, scaffold settings (`4/4`, `Dm`, `80`, climax 21, calm 3), worksheet command/reading note, full embedded `choices.json` (24 lines, 4 instrument blocks, melismas, register), assembly/compile/verify/gate/export commands with actual key results, and brief excerpts of output. At each relevant stage, put the good habit beside the poor habit: all 24 natural starts vs 2/24; attached answer + interlude + outro vs no answer; final D4 vs A3; more melisma/two-line chorus return vs thin movement; no in-session review loop. Explicitly say this is **one good way, not the ideal or a standard**, and keep it free of rules or auto-selection and of development meta and repo-only paths.
- Rewrite `docs/مثال-كامل.md` as the repo development example using the same good-vs-poor contrast with the fuller evidence table from `studies/qamar_baghdad/` (own vs `dsl_02`, first-pass vs revised pass) and explicit statement of limits (good not perfect, 100% bank lines, selected one card per line, 12-TET tradeoff, summary friction). Keep useful tool-format examples that tests/docs still need (e.g. optional brief fields, `target_last_midi`, `--compare` reading, scale map) only where they serve an action; do not re-inflate with duplicated legacy outputs.
- Make sure any embedded JSON parses and compiles with the current tools; do not copy stale numbers; any computed summary/brief/gate/export values in docs must match actual execution.
**Tests:** Replace old hardcoded assertions in `tests/test_skill_docs.py` (and any other test referencing old example strings) with structure-aware tests: extract embedded example choices, assemble/compile/verify/gate/export against the bank; assert documented summary/brief/gate results and key decisions (natural starts, attached answer, final pitch, instrument blocks); doc guards clean; old example strings absent from production docs. Keep semantic guards for required fields/terms; no new behavior tested beyond docs consistency.
**Done when:** both examples present the Qamar score as one good way against the poor score, verified by deterministic tests; the good score is never presented as ideal/perfect/standard; the worst-score pitfalls are visible without turning them into rules.

### W4 — Update tests, references, and doc guards (P1)

**Files:** `tests/test_skill_docs.py`, `tests/test_bank_text.py`, `tests/test_install.py` if needed, `docs/README.md`, `README.md`, `docs/PLAN-v0.15.0.md` index if added
**Change:** Update all references to the old example; keep install-boundary tests (development example not shipped, production example shipped); add/adjust guards that production docs remain free of development-only meta and forced-rule wording and that the example is framed as a good-way-vs-poor-way comparison rather than an ideal/perfect standard; ensure required production terms previously enforced by tests are either still present or deliberately removed from the guard for obsolete example-specific fields; add a lightweight consistency check that the doc's embedded Qamar choices match the committed `studies/qamar_baghdad/own_score/choices.json` or compile equivalently. Keep `test_checkpoint_v060.py` unchanged and green.
**Tests:** `tests/test_skill_docs.py`, `tests/test_install.py`, `tests/test_bank_text.py`, `tests/test_checkpoint_v060.py` green.
**Done when:** tests describe the new example and still protect the production boundary and v0.6.0 checkpoint.

### W5 — Optional worksheet long-summary readability follow-up (P2; only if owner approves)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, docs references (if behavior changes)
**Change:** When the normal/compact summary exceeds the existing 24,000-character cap, keep a useful intermediate compact layout before the minimal ID index: a clear header explaining that detail was shortened to stay under the cap, compact one-line facts for shortlisted/reuse options and answers where they fit, then all remaining IDs deterministically. All IDs must remain present; full worksheet stays authoritative; no selection/ranking/threshold/warning/gate changes. If no intermediate layout can fit reliably within cap, simply make the reason explicit and document `--lines`/`--more`; do not extend the cap.
**Tests:** Rich multi-panel fixture returns ≤24,000 chars, preserves all IDs, retains helpful facts for shortlisted/reuse/answer fields when expected, deterministic output, no automatic choice, existing summary tests green.
**Done when:** a long-input summary is either usefully readable or clearly explains the fallback, with no behavior change outside summary formatting.

### W6 — Validation, release prep, and merge (P0)

**Files:** `reports/v015_validation.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/archive/PLAN-v0.15.0.md`, `docs/README.md`, `README.md`, `PROGRESS.md`, `SKILL.md` frontmatter/version, docs dates/status lines
**Change:** Run full `tests` and `scripts` suites; validate both examples (embedded choices compile, verify provenance, gate both work and exported score, yue2_check; production docs clean); read `SKILL.md` top to bottom as a fresh reader and confirm it reads as one clear instruction set, not a patch history or log, with no overlap, contradiction, stale wording, or confusing filler; fix any problem by rewriting the affected part, not by stacking another patch. Reread every other changed document top to bottom and confirm no rot/contradiction/confusion and that the score is framed as a good-way-vs-poor-way contrast, never as perfect/ideal/standard; record evidence and owner listening result separately from deterministic checks; update changelog/decisions (including new decisions for example replacement, prompt/tags wording, cards-as-raw-material wording, optional summary fix if used); archive plan; tag `v0.15.0`; merge release branch into `main` and push only after owner approval.
**Tests:** Full suites green; focused doc/example/checkpoint tests green; validation report records all commands/results.
**Done when:** changed docs reread, examples verified, release tagged/merged/pushed, `PROGRESS.md` current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** current study branch `study/qamar-baghdad-own-score` (only owner-approved preservation pushes during study); after owner approval, release branch `release/v0.15.0`, target `main`, baseline tag `pre-v0.15.0`, release tag `v0.15.0`.
- **Start:** check push access before approved pushes; never print or save tokens. Preserve the study branch commits as evidence. Commit dirty study work before branching; create release branch from `main` at approval time and cherry-pick/apply the approved doc changes.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every release-branch commit; unpushed means not done. Push the study branch only when the owner asks to preserve drafted work; never push `main` without owner approval.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **Final merge:** when the last workstream is green and tagged, merge `release/v0.15.0` into `main` (fast-forward when possible), push `main` and the tag, and verify both point at the release commit. The owner always trials from `main`; an unmerged release is not done.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit it, except the existing documented examples/test fixtures and reports explicitly named in the workstreams; keep raw agent outputs out of git.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag. In particular stop for owner approval on W5 (summary fix) and before any merge/push to `main`.
- **Low context:** finish the commit, run the suite, push (only approved release branch), write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.15.0` |
| C1 docs | W1–W4 | none |
| C2 optional summary | W5 | none |
| C3 release | W6 | `v0.15.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline/approval/branch | none |
| 2 | W1 notes alignment | W0 |
| 3 | W2 skill wording | W1 |
| 4 | W3 good-way-vs-poor-way example rewrite | W1, W2 |
| 5 | W4 tests/references/guards | W2, W3 |
| 6 | W5 optional summary readability | W0 owner approval |
| 7 | W6 validation/release | W4, W5 |

## 7. Out of scope

- **Reference matching as a rule.** Do not add targets from the reference audio (duration, meter, tempo, instrument percentage, note counts) as gates or requirements.
- **Automatic card/pitch selection or auto-instrument.** Docs and tests must preserve manual choice and optional `Ins`.
- **Changing `copy_guard`/`--fail-on-copy` policy.** Remains an open production-line decision; this release does not change it.
- **Changing bank cards, refs, thresholds, structural gate, export format, or the 12-TET contract.**
- **Forcing register, breaks, reuse, motif returns, or a second shaping pass.** Only wording/examples may recommend judgment; no enforcement.
- **Rewriting historical Track 2 artifacts or the study log.**

## 8. Definition of done

- [ ] Owner approves the decisions in §2 (including whether W5 runs).
- [ ] `docs/ملاحظات-الإصدار-القادم.md` agrees with the Track 2 results, the owner clarification, and the new example decision.
- [ ] `SKILL.md` is rewritten as one coherent instruction set, not a stack of patches or a log: no overlap, contradiction, stale rule, vague filler, or old-version leftovers; it is read top-to-bottom as a fresh reader before release.
- [ ] Skill/production wording treats style prompt/tags as negotiable guidance, states only Arabic verses are fixed, encourages breathing/character positively, presents the worksheet as a menu, and preserves phrase-first and v0.6.0 checkpoint behavior.
- [ ] Both example docs present a good-way-vs-poor-way contrast using the Qamar score as one good path (not ideal/perfect/standard) against `dsl_02`; the old three-line example is gone; the worst-score pitfalls are included where relevant and not turned into rules.
- [ ] Tests validate the new example end-to-end and all doc/install guards.
- [ ] Optional W5 behavior, if approved, passes its tests and docs match actual behavior.
- [ ] Full suites are green; changed docs are reread top to bottom; validation report records results.
- [ ] Version/changelog/decisions/plan archive updated; release branch merged into `main`, tagged, and pushed only after owner approval.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-30 | Replace the three-line example with a good-way-vs-poor-way comparison in the installed and repository example docs: the Qamar Baghdad score is one good path, not ideal or a standard, against the worst prior score; include common pitfalls without card bans or new rules. | proposed |
| 2026-12-30 | State in skill/production docs that the style prompt is negotiable direction/context, tags are guidance, only Arabic verses are fixed, and adding music between verses is encouraged; remove tags as an instrument-option trigger. | proposed |
| 2026-12-30 | Rewrite `SKILL.md` top-to-bottom as one clear instruction set, not stacked patches: remove overlaps, stale wording, contradictions, and vague filler; read it as a fresh reader before release. | proposed |
| 2026-12-30 | Present bank cards as raw material and the worksheet as a menu rather than a form, with positive non-mandatory encouragement for breathing/character; preserve phrase-first, optional instrument/reuse, and v0.6.0 checkpoint. | proposed |
| 2026-12-30 | Keep production-line `copy_guard` policy unresolved; accept that 100% bank-note use alone is not a quality verdict; document the own score's limits honestly. | proposed |
| 2026-12-30 | Optionally improve the long-worksheet summary fallback readability within the existing 24,000-character cap without changing selection, gates, thresholds, or full worksheet authority. | proposed |
