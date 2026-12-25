# Implementation Plan — v0.2.0: make the honest bank path cheap and verifiable

**Date:** 2026-12-25
**Status:** released
**Base:** `main` at `baf6d42`; version 0.1.1
**Source:** `local_workspace/LLM_FEEDBACK.md` (agent review after a 44-line poem) and code checks below
**One sentence:** Fix two real tool bugs, remove token friction, and add a mechanical plan compiler with a provenance manifest, without loosening any quality gate or letting a tool choose the melody.

## 0. In plain words

The agent's review says the safety layer works but the honest bank-based route is slow and expensive, so it wrote its own generator and attached bank card names that did not drive the notes. We accepted the parts that save the agent time and tokens while keeping or raising quality, and rejected requests that only make the agent's life easier or weaken originality checks.

This release does five things. It fixes the native key-signature bug that reported correct notes as outside the maqam. It gives a whitespace-safe line tokenizer so `w:` tokens do not contain spaces. It adds a compact `--brief` view to the librarian so choosing among cards costs less context. It adds `plan_compile.py`, a mechanical compiler that turns an explicit per-line plan (chosen cards, starting pitch, melisma positions, or explicit free notes) into `work.abc`, applying rhythm/contour/cadence data and writing provenance from what it actually did. It adds `verify_provenance.py` to check a compiled score against its plan and report bank-backed and free line shares.

It does not relax the phrase cap 1–3, the 12-event copy guard, hard gates, warning thresholds, or the three-attempt repair limit. It does not add an automatic composer: the agent still chooses cards, pitches, and free material. It does not add stress/syllable-weight warnings, candidate generation loops, or an instrumental layer.

## 1. Source review

| Claim from the review | Verdict | What this plan does |
|---|---|---|
| Native-mode maqam check gives a false "outside" count because the exported `K:` line follows `V: Ins`. | true (reproduced: a Bb note in a Bb/Ajam score was counted outside in native mode, 0 in work mode) | Fix key tracking per voice and header phase in `check.py`, add a regression test using the exported header order. |
| `abclib.syllabify` output is not directly usable as `w:` tokens. | half (the function takes one word; the docs/API invite line use; `line_helper syllabify` already splits words) | Keep `syllabify` per word, add `abclib.syllabify_tokens(text)` and use it in `line_helper`; update docs. |
| Provenance is not verified; card IDs can be decoration. | true | The plan compiler emits provenance only from operations it actually applied, plus a manifest; `verify_provenance.py` checks the compiled work file against the plan. |
| No supported plan → deterministic compile path for long poems. | true | Add `scripts/plan_compile.py` for explicit per-line plans; mechanical only, rejects infeasible plans with clear errors. |
| Four retrieval calls are still verbose under `--compact`. | half (payload is rich by design; a compact view is still useful) | Add `--brief`; keep full `--compact` and `--out` available. |
| Phrase cap 3 blocks the richest unit for a 44-line poem; revisit it. | half (cap is a deliberate copy/originality guard; the proposed line model is already rhythm/contour templates) | Leave the cap and copy guard unchanged; out of scope for this release. |
| "0 warnings" ends the process before musical quality is judged. | half (true in practice, but adding more gates/loops can cost tokens without proving quality) | Keep human listening as the final judge; no new quality gates in this release. |
| Liveliness thresholds can be met procedurally. | true | Do not tighten them; make bank authenticity and provenance visible instead. |
| Octave spelling is a trap in MIDI. | true (partly agent error, preventable) | Keep `format-line` MIDI contract but make plan compiler validate range and write ABC spelling itself; no new pitch-name parser in this release. |

## 2. Decisions to approve

1. **Fix correctness before convenience.** The native key bug and tokenizer footgun are fixed first; both cost turns and erode trust.
2. **Add a brief retrieval view, not a replacement.** `--brief` returns one compact row per card with reason, key handle, and minimal type summary; full cards remain available via the default/`--compact` response and `--out`.
3. **Plan compiler is mechanical only.** The agent supplies every musical choice: rhythm/contour/cadence card IDs, starting pitch, transposition/register target, explicit melisma positions, or explicit free notes with a reason. The compiler splits bars, adds ties, builds `w:`, checks range, applies the chosen templates deterministically, and records what it did. It does not choose a melody, a card, a contour, or `_` positions.
4. **Provenance is generated and verifiable on the compiled path.** The compiler writes `% provenance:` from actual applied operations and a machine-readable manifest; `verify_provenance.py` checks the work file against its plan and reports bank-backed vs free line shares. Hand-authored work remains outside automated provenance verification.
5. **Keep all existing guards and musical rules.** Phrase cap 1–3, no literal copy ≥12 events, hard structural gates, warning thresholds, warning-as-signal policy, repair limit 3, and human listening as final judge stay as they are. No automatic composer, no stress checker, no candidate-generation loop.
6. **Release naming.** Version 0.2.0 is a git tag and a `CHANGELOG.md` entry. At release, archive this plan in `docs/archive/`, add the §9 rows to `docs/DECISIONS.md`, and push all commits and tags.

## 3. Base state

Measured on 2026-12-25: `python3 scripts/test_check.py`, `python3 scripts/test_retrieve.py`, `python3 scripts/test_phase4b.py`, `python3 scripts/test_yue2.py`, `python3 scripts/test_line_helper.py`, `python3 tests/test_install.py`, and `python3 tests/test_skill_docs.py` all pass. Results: check PASS, retrieve 52/52 + 15/15 CLI, phase4b 108/108, yue2 52/52, line_helper 6/6, install 9/9, docs 4/4.

| # | Defect or gap | Where | Effect |
|---|---|---|---|
| 1 | Native analyzer ignores a `K:` line seen while voice is `Ins` (the exported header order), so Vocal notes are rewritten as if in C. | `scripts/check.py:623-670`; `scripts/yue2_export.py:478-484` | Correct notes are reported outside the maqam in native mode; misleading report. |
| 2 | `abclib.syllabify` takes one word and does not split whitespace; docs point to it for line text. | `scripts/abclib.py:36`; `SKILL.md:27,67` | Merged tokens with spaces; extra manual grouping before `w:`. |
| 3 | `retrieve.py` has only full/`--compact` JSON; each candidate carries large repeated fields. | `scripts/retrieve.py:1727-1770` | Context/token cost when inspecting many candidates. |
| 4 | No plan schema/compiler; `line_helper.py` is per line; provenance comments are unchecked. | `scripts/line_helper.py`; `scripts/check.py`; `docs/منهج-التكييف-والبنك.md` | Agent writes a custom generator and hand-annotates provenance; bank cards become decoration. |
| 5 | No verifier ties provenance claims to actual generated notes/tokens. | `scripts/check.py` provenances only copied to sidecar | Training data can carry false "bank-adapted" metadata. |
| 6 | Install allowlist and docs do not know new plan/provenance tools. | `install.sh`; `README.md`; `SKILL.md` | Installed skill misses tools; docs go stale. |

**Already works and stays:** structural ABC checks and exit codes, `w:` alignment, range gate 40–96, long-copy gate ≥12 events, strict YuE2 export/validation, soft maqam note, build-only warning thresholds, phrase cap 1–3 and 12-event guard, librarian 3–5 cards, mechanical-only `line_helper.py`, warning-as-signal wording, sidecar line groups in native check, and the rule that passing the checker does not prove beauty.

## 4. Workstreams

W0 is always baseline and branch. The last one is always release.

### W0 — Baseline and branch (P0)

**Files:** none new; `PROGRESS.md` updated here
**Change:** Confirm push access without printing tokens. Create branch `release/v0.2.0`, tag `pre-v0.2.0`, push both. Set `PROGRESS.md` for v0.2.0 with `Next: W1`.
**Tests:** Run the seven commands in §3; all green.
**Done when:** `release/v0.2.0` and `pre-v0.2.0` are pushed and `PROGRESS.md` says `Next: W1`.

### W1 — Native analyzer key correctness (P0)

**Files:** `scripts/check.py`; `scripts/test_check.py`; `docs/خطة-تصدير-YuE2-والتحقق.md`; `docs/الفاحص-والعتبات.md`
**Change:** Track key signatures per voice and handle the header-phase `K:` line that follows `V: Vocal`/`V: Ins` so the Vocal voice gets the initial key; continue to handle mid-score `K:` changes under each voice and inline `[K:]`. Keep analysis output key-C with explicit accidentals. Add a regression test that builds a Bb/Ajam work file, exports it with the exact native header order, and asserts authoring-mode and native-mode outside-scale counts agree (zero for an in-scale score). Mention the agreement in docs.
**Tests:** New regression test fails before the fix and passes after; existing 29 held-out refs and all structural/gate tests stay green; native report no longer reports in-scale notes as outside.
**Done when:** Work and native maqam checks agree for the exported header order, with a test covering it.

### W2 — Whitespace-safe line syllabification (P1)

**Files:** `scripts/abclib.py`; `scripts/line_helper.py`; `scripts/test_line_helper.py`; `tests/test_skill_docs.py`; `SKILL.md`; `docs/منهج-التكييف-والبنك.md`
**Change:** Add `abclib.syllabify_tokens(text)` that splits whitespace into words and returns a flat list of whitespace-free syllables using `syllabify` per word; use it in `line_helper syllabify`. Keep `abclib.syllabify` per-word for compatibility. Update docs/SKILL to say per-word vs line tokens and show the helper usage.
**Tests:** A multi-word line gives no token containing whitespace and matches word-by-word `syllabify`; `line_helper syllabify --json` still matches expected tokens; doc check checks the new wording.
**Done when:** A line's syllabification is directly usable as `w:` tokens through one documented function/command.

### W3 — Brief librarian view (P1)

**Files:** `scripts/retrieve.py`; `scripts/test_retrieve.py`; `docs/المكتبي-والاسترجاع.md`; `SKILL.md`
**Change:** Add `--brief` to print a compact jq-like view: top-level status/notes/counts, each group's policy fields (target type, warning codes, locations, phrase budget), and one row per candidate with `id`, `type`, `score`, one-line `why`, first key adaptation handle, and a minimal type-specific summary/preview. Keep full payload for the normal and `--compact` modes; `--out` writes the same JSON that is printed. Transform nested `batch` results too so brief output is not bloated. Document the flag and that full cards remain available.
**Tests:** Brief output contains all candidate IDs and no full `features`/`policy`/long `adaptation_handles` blobs; candidate count and IDs match the normal response; batch brief does not duplicate full nested responses; `--out` matches stdout; existing 52+15 tests stay green.
**Done when:** `--brief` returns a small, choice-sufficient JSON and all existing behavior is unchanged.

### W4 — Mechanical plan compiler and provenance manifest (P0)

**Files:** new `scripts/plan_compile.py`; new `scripts/test_plan_compile.py`; `docs/منهج-التكييف-والبنك.md`; `docs/المكتبي-والاسترجاع.md`; `SKILL.md`
**Change:** Add a plan JSON schema and compiler. Plan header: `meter`, `key`, `bpm`, `title`, optional `min_midi`/`max_midi` (default 40/96), `lines[]`. Each line has `line`, `section`, `lyrics`, and either (a) bank-backed fields: `rhythm.card` (or explicit `durs_16`), optional `contour.card` + `start_midi` + optional `transpose_semitones`/`target_mean_midi`, optional `cadence.card` + `override_last_midi`, `entry_rest_16`, `melisma.positions` (1-based note slots filled with `_`), or (b) `free: {notes:[{midi,dur_16}], reason}`. Compiler uses `syllabify_tokens`, loads selected cards once from `bank/cards.jsonl`, requires card types to match, applies `features.template`/`features.steps` deterministically (strict length by default; optional explicit `fit: cycle`), applies cadence steps backward from its last pitch, validates syllable/note/melisma counts and MIDI range, splits bars and adds ties via the same mechanical rendering rules as `line_helper.py`, writes one work-file header plus per-line `% section:`/`% provenance:` comments, music bars, and `w:`. It writes `--manifest` JSON with per-line source type (`bank`/`free`), applied card IDs and transforms, note/token counts, and line output hash. Reject unknown cards, wrong card types, missing source, mismatched counts, or out-of-range pitches with exit 1 (unreadable input exit 2). No automatic melody/card/melisma choice.
**Tests:** Compile a plan using real bank rhythm/contour/cadence cards and a free line; output parses with `abclib.read_abc(strict=True, require_lyrics=True)` and passes `check.py` structurally; pitches/durations match the card transforms by hand; tokens/melisma positions match; manifest records only applied cards and free reason; every error case exits cleanly; deterministic output is identical across runs.
**Done when:** A multi-line plan compiles to a valid `work.abc` and manifest with truthful per-line provenance and no musical choices made by the compiler itself.

### W5 — Provenance verification and skill integration (P1)

**Files:** new `scripts/verify_provenance.py`; new `scripts/test_verify_provenance.py`; `SKILL.md`; `install.sh`; `tests/test_install.py`; `tests/test_skill_docs.py`; `docs/منهج-التكييف-والبنك.md`; `README.md`
**Change:** Add `verify_provenance.py --work work.abc --plan plan.json [--bank] [--compact] [--out]`. It deterministically recompiles the plan, checks every line block's provenance comment/music/`w:` against the compiled manifest, checks every referenced card exists with the right type, and reports per-line and total `verified_share`, `bank_line_share`, `free_line_share`, and issues; exit 0 only when all blocks match and no unknown card is claimed, exit 1 on mismatch, exit 2 on unreadable input. Update `SKILL.md` tools/workflow with the optional plan path (agent still chooses cards/pitches; free lines marked; verify before export), add both scripts to `install.sh` allowlist and README, and add install/doc tests.
**Tests:** Compiled plan passes verification; editing a note/token/provenance line fails; unknown card ID fails; free lines are reported separately and still pass; CLI exit codes 0/1/2; installed skill includes both scripts and they run from a temp project.
**Done when:** A compiled score can be checked line-by-line against its plan, provenance claims are no longer free text, and the installed skill exposes the full plan→compile→verify path.

### W6 — Release v0.2.0 (P0)

**Files:** `README.md`; `CHANGELOG.md`; `docs/DECISIONS.md`; `PROGRESS.md`; `docs/PLAN-v0.2.0.md` → `docs/archive/PLAN-v0.2.0.md`; affected docs
**Change:** Reread every changed doc top to bottom as a fresh reader; fix rot, contradictions, and confusing lines. Update README file table and status. Add v0.2.0 changelog. Add/changed §9 rows to `docs/DECISIONS.md` as accepted by owner. Update `PROGRESS.md` to done. Move plan to `docs/archive/`. Run full suite. Tag `v0.2.0` and push all commits and tags. Do not force-push.
**Tests:** Full suite: `test_check.py`, `test_retrieve.py`, `test_phase4b.py`, `test_yue2.py`, `test_line_helper.py`, `test_plan_compile.py`, `test_verify_provenance.py`, `tests/test_install.py`, `tests/test_skill_docs.py`. All green. Check installed skill from a temp folder.
**Done when:** `v0.2.0` tag is pushed, changelog and decision rows exist, plan is archived, README/doc links are valid, `PROGRESS.md` is current.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** branch `release/v0.2.0`, baseline tag `pre-v0.2.0`, release tag `v0.2.0`.
- **Start:** check push access; never print or save tokens. Commit the plan/decision docs as `plan: v0.2.0 ...`, branch from there, tag, push.
- **Commits:** one per workstream item, as `W<n>: <item> [suite: <result>]`. Push after every commit; unpushed means not done.
- **Tests:** a red intermediate commit must name the expected failures and why. Each workstream ends green.
- **Progress:** update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions.
- **Resume:** `git fetch`, read `git log --oneline -20` and `PROGRESS.md`, run the suite, continue at `Next`.
- **History:** no force-push, squash or rebase of a shared branch. Fix mistakes with a new commit.
- **Push fails:** say so, keep committing, and after each step save a `git bundle create <path> --all`.
- **Generated output:** do not commit generated files, except the tracked report files `check_test_report.json`, `retrieve_test_report.json`, and `phase4b_test_report.json` when the suite intentionally changes them; test temp dirs stay under `/tmp/opencode`.
- **Do not ask between workstreams.** Stop only for an open decision the code cannot settle, a conflict with §2, a push you cannot fix, or the release tag.
- **Low context:** finish the commit, run the suite, push, write the next item into `PROGRESS.md`.

| Checkpoint | Items | Tag |
|---|---|---|
| C0 baseline | W0 | `pre-v0.2.0` |
| C1 correctness and friction | W1–W3 | none |
| C2 plan and provenance | W4–W5 | none |
| C3 release | W6 | `v0.2.0` |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 baseline and branch | none |
| 2 | W1 native analyzer key correctness | W0 |
| 3 | W2 whitespace-safe line syllabification | W1 |
| 4 | W3 brief librarian view | W2 |
| 5 | W4 mechanical plan compiler | W3 |
| 6 | W5 provenance verification and skill integration | W4 |
| 7 | W6 release | W1–W5 |

## 7. Out of scope

- **Automatic melody/card/contour choice and automatic `_` placement.** Helpers and the compiler stay mechanical; the agent keeps musical decisions.
- **Loosening the phrase cap 1–3 or the 12-event copy guard.** Kept as originality/diversity safeguards; revisit only with measured evidence.
- **Stress/syllable-weight warnings and extra musical-quality gates.** Need corpus measurement and a safe design; could become new targets to game.
- **Multiple-candidate dance loops for peak/hook/cadence.** Token-expensive; test after the plan path is proven.
- **Factory mode and phrase `plan` adaptation.** The plan compiler handles line-level rhythm/contour/cadence and free lines; phrase adaptation stays in `line_helper adapt-phrase`.
- **Instrumental layer in `Ins`, human A/B phase 5, bank B/C expansion.** Separate workstreams, unchanged.

## 8. Definition of done

- [x] W1: native key-signature bug fixed; work/native maqam counts agree; regression test passes.
- [x] W2: `abclib.syllabify_tokens` and `line_helper` produce whitespace-safe `w:` tokens; docs/tests match.
- [x] W3: `retrieve.py --brief` returns a compact choice-sufficient JSON; all existing retrieval tests stay green.
- [x] W4: `plan_compile.py` compiles explicit plans to valid work ABC + manifest; no automatic musical choices; tests pass.
- [x] W5: `verify_provenance.py` verifies compiled output against plan (and score-level provenance in plan, keeping blueprint/motif notes); installed skill includes both scripts; docs/tests pass.
- [x] W6: full suite green; changed docs reread; version and changelog updated; plan archived; release tagged and pushed; `PROGRESS.md` current.
- [x] Every step pushed; decision rows recorded in `docs/DECISIONS.md`.

## 9. Decision rows

Add these to `docs/DECISIONS.md` at release.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-25 | Fix native key tracking so authoring and native maqam checks agree for the exported header order. | accepted by owner |
| 2026-12-25 | Keep `abclib.syllabify` per word and add whitespace-safe `syllabify_tokens` for lines and `w:`. | accepted by owner |
| 2026-12-25 | Add `retrieve.py --brief` as an opt-in compact view; keep full retrieval responses unchanged. | accepted by owner |
| 2026-12-25 | Add a mechanical plan compiler; the agent chooses all musical material and the compiler only formats, applies chosen cards, checks, and records provenance. | accepted by owner |
| 2026-12-25 | Plan-compiled provenance is emitted from actual operations and verified against the plan; free lines are marked as free. | accepted by owner |
| 2026-12-25 | Keep the phrase cap, copy guard, hard gates, warning thresholds, repair limit, and human listening gate unchanged; defer phrase expansion, new quality gates, and candidate loops. | accepted by owner |
