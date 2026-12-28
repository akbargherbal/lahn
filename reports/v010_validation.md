# v0.10.0 validation — deterministic replay, checks, and limits

**Date:** 2026-12-28
**Branch / base:** `release/v0.10.0` at W7 commit `36d30b7` (forked from `main` at `6d2d17b`, v0.9.0).
**Scope:** deterministic tool replay, fixture checks, and test results only. No model trial, no listening, and no raw session exports or extracted workspaces are committed. No musical-quality or session-savings claim is made.

## 1. Suites and commands

| Command | Result |
|---|---|
| `python3 -m unittest discover -s tests -p 'test_*.py'` | **48 tests OK** |
| `python3 -m unittest discover -s scripts -p 'test_*.py'` | **129 tests OK** (`skipped=1`) |
| `python3 scripts/test_retrieve.py` | **71/71 tests + 25/25 CLI PASS** (`reports/retrieve_test_report.json` remains the repository report; temporary output used during validation) |

The suites include the new W1–W7 regression fixtures: truthful
provenance and manual-flag separation, scale-robust copy advisory behavior,
quarter-tone non-blocking compile/export/gate, final-cadence advisory,
worked-example compile match, fresh-install smoke test, and bank-card text
migration.

## 2. Deterministic replay of saved v0.9.0 final plans (A and B)

Sanitized workspace outputs were copied to `/tmp/opencode/v010_replay` (outside
the repository). The saved final `plan_002.json` for each session was compiled
with the v0.10.0 `scripts/plan_compile.py`, exported with `yue2_export.py`, and
checked with `verify_provenance.py --brief --compact`, `check.py <work.abc>
--gate --compact`, and `review.py --work <work.abc> --plan <plan_002.json>
--compact`.

| Check | A | B |
|---|---|---|
| Compile `plan_002.json` | rc 0 | rc 0 |
| `work.abc` musical/lyric/pitch lines vs saved | identical after removing `% provenance` comments | identical after removing `% provenance` comments |
| `manifest.json` top-level `format` / `plan` / `summary` / `warnings` | identical | identical |
| `manifest.json` line differences | `provenance`, `block_sha256`, and new `adaptation` field only (44/44 lines) | same (44/44 lines) |
| Generated provenance comments | 44 line provenance comments; manual provenance lines marked `% provenance manual (unverified):` (4) | 44 line provenance comments; manual provenance lines marked `% provenance manual (unverified):` (3) |
| `verify_provenance.py --brief` | rc 0, `pass=true`, `verified_share=1.0`, `manual_provenance_unverified=true` | rc 0, `pass=true`, `verified_share=1.0`, `manual_provenance_unverified=true` |
| `yue2_export.py` + `yue2_check.py` | rc 0, native check `ok=true` | rc 0, native check `ok=true` |
| `score.abc` vs saved | byte-identical | byte-identical |
| `score.sidecar.json` vs saved | differs only in `hashes` and `provenance_comments` | same two keys |
| `check.py --gate` | rc 0, `status=accepted`, `blocking_errors=0`, `n_bars=94`, `duration_s=268.57` | rc 0, `status=accepted`, `blocking_errors=0`, `n_bars=96`, `duration_s=274.29` |

**Reading:** the v0.10.0 compiler changes provenance/manifest metadata as
intended (W1) without changing the compiled music, lyrics, export, or
structural gate result. Manual provenance remains visible and is not presented
as generated fact.

## 3. A/B advisory results (side by side, no averaging)

### Copy guard (W2)

| Measure | A | B |
|---|---:|---:|
| Candidate lines checked | 44 | 44 |
| Existing exact/near matches (`matches`) | 11 | 14 |
| Scale-robust matches (`scale_robust_count`) | 38 | 44 |
| Newly flagged advisory lines (`scale_robust` minus old) | 27 | 30 |
| `copy_guard.ok` / `review.py --fail-on-copy` | unchanged (old logic only) | unchanged (old logic only) |

Chosen advisory thresholds: `min_scale_notes=10` and
`scale_match_mode=scale_degree_plus_duration`; scale-robust matches are
reported separately and never change `ok`, exit codes, `check.py --gate`, or
the agent loop.

**False-positive control set:** 81 composed control lines (40 new + 40 old
phase4b lines and 1 independent control line) gave **0 scale-robust matches**
(fixture `scripts/fixtures/copy_guard_scale_regression.json`,
`expected.false_positive_control_lines=81`,
`expected.false_positive_matches=0`). The fixture's legacy exact/near counts
remain 11 for A and 14 for B.

### Final cadence advisory (W4)

| Measure | A | B |
|---|---|---|
| Final line | 44 | 44 |
| Final sounding pitch / pitch class | B2 / B (MIDI 47, pitch class 11) | E4 / E (MIDI 64, pitch class 4) |
| Key / tonic | D (tonic pitch class 2) | D (tonic pitch class 2) |
| `matches_tonic` | false | false |
| `cadence_context.status` / `has_cadence_choice` | `checked` / false | `checked` / false |
| Exit code change from cadence note | none (rc 0) | none (rc 0) |

The cadence note is advisory post-write output only; it does not fail,
transpose, or add an agent-loop target.

## 4. W3, W5, W6, and W7 verification

- **W3 quarter-tone non-blocking fixture:**
  `test_quarter_tone_request_compiles_exports_and_passes_gate` passed. A
  quarter-tone/microtonal-worded request plan compiles (rc 0), exports to
  YuE2 (rc 0), passes `yue2_check.py` (`ok=true`), and passes
  `check.py --gate` (`status=accepted`, `exit_code=0`,
  `blocking_errors=0`). Docs state the 12-TET/semitone/YuE2 limit and the
  conditional one-sentence delivery-note disclosure; actual agent
  delivery-note compliance has not yet been tested.
- **W5 worked example:** `test_worked_example_matches_compiled_plan` passed.
  The embedded `docs/مثال-كامل.md` plan compiles to the displayed summary/ABC
  and verify brief. The legacy/no-phrase example is labeled
  `phrase_lines=0`, `phrase_line_share=0.0`; the corrected
  `rest_share_estimate` is `0.1875` (nominal duration `8.73`, total ticks
  `128`, trailing padding `16` ticks / `0.125`).
- **W6 install boundary / fresh-install smoke:**
  `test_fresh_install_smoke_paths_bank_boundary_and_review` passed.
  `scripts/review.py` and `docs/الفاحص-والعتبات.md` are shipped; installed
  docs scan found no unlabeled repository-only path references;
  `bank/phrases.jsonl`, `refs/excerpts.jsonl`, `scripts/bank.py`, and
  `scripts/intake.py` are absent from the installed package; installed
  `review.py --schema` and a minimal `--work/--plan` review run from a
  temporary project succeeded.
- **W7 stale cap cleanup and card migration:** deterministic text migration
  changed only the intended phrase fields:
  - `bank/cards.jsonl`: 9,204 phrase records; before SHA-256
    `1fce17e2642239109ab1bb0e5cdb51203fdf3f56ddbe4f02321b25b6f2c3cac5`,
    after SHA-256
    `cb42fe6e9297e9a776a997028e8034934b047279cbba6539da17cdc0161757d0`;
    changed `adaptation_handles[3]` and the embedded phrase comment in
    `excerpt` only; all 9,204 retain `usage_limit_per_score`.
  - `bank/cards_c.jsonl`: 5,626 phrase records; before SHA-256
    `39b75c809275317e18b7e99b2a3daa4ec1792057be1960c8356f16c231b831ab`,
    after SHA-256
    `6b23493f367489e0ddbcf3105e144724c09c8dbd14c8f446a7c1dc0f64020e3c`;
    changed `adaptation_handles[3]` only; all 5,626 retain
    `usage_limit_per_score`.
  - Other fields, record order, IDs, features, and counts are unchanged;
    all JSONL remains valid. Retrieval on the five fixed needs in
    `/tmp/opencode/retrieve_before.json` produced identical candidate IDs,
    scores, and order; only six plain-language phrase adjustment strings
    changed to the no-cap wording.

## 5. Limits

- Evidence comes from two sessions (A and B), one model/input pair, sanitized
  saved outputs, and deterministic tool replay. It is not a new model trial.
- No listening or musical-quality judgment is included; beauty and listening
  remain with the owner.
- Actual agent compliance with the conditional delivery-note sentence is not
  yet measured.
- No claim is made about session token/time savings, new musical rules, a
  quarter-tone engine, a final-tonic gate, or promotion of any advisory to a
  gate.
- Scratch, raw sessions, extracted workspaces, caches, and generated score
  artifacts stay outside the committed repository.
