# v0.9.0 hypothesis findings (two isolated session groups)

This folder holds the complete investigation of the two v0.9.0 sessions. It was run in two **fully isolated** groups:

- **Group A** saw only session `dsl_01` (`ses_d43fc656affdOPwQDfpjV7GHsw`).
- **Group B** saw only session `dsl_02` (`ses_d43ea3e02ffdBJjfemzCqj5Ist`).
- Each group wrote only inside its own `analysis/findings/` and did not see H1–H18 or the other session. The six required deliverables per group were copied unchanged into `group_A/` and `group_B/` (hash-verified before copy).
- The merge in the root files was written only after both groups delivered their final reports. Numbers are shown per session, never averaged. Patterns are tagged `both` or `single`.

**Models.** Group A QA1 and Group B QA1/final report used `opencode/deepseek-v4.1-flash-free`; Group A/B QA2 and QA3 used `nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b`. Group A's final report hit HTTP 429 `provider.free-limit` on the OpenCode free gateway (retry after ~69 minutes), so it was completed with the same underlying model **DeepSeek V4.1 Flash 1214** through `deepseek/deepseek-flash#high`; provider fallback is disclosed here. Deterministic extraction used no model. No `nvidia ultra` or `opencode-session-skill-reviewer` was used.

**Version/input check.** Both session snapshots match v0.9.0 commit `82d5553` (384 files each; `SKILL.md` md5 `a382d31f585beeb7a6397791dc29323e`; frontmatter `version: "0.9.0"`). The 44-line input `ajam_f9cb7bf5.txt` is identical in both workspaces (SHA-256 `43aa2f43d30259e9548fa5059bac26e18269fce8926849440630b158ae1401b9`). Details: `inputs_check.md` and `handoff_check.md`.

**Scope warning.** Investigation only. No change was made to `SKILL.md`, runtime scripts, `thresholds.json`, `bank/`, inputs, `outputs.zip` or `skill_snapshot/`. There is no listening and no musical-beauty claim. H1–H18 and the expected path were frozen before the messages were opened, in `hypotheses_v0.9.0.md` and `expected_path_v0.9.0.md`.

## Files

| Path | Contents |
|---|---|
| `inputs_check.md` | Version, snapshots, input hash, session metadata |
| `expected_path_v0.9.0.md` | Frozen expected S0–S8 path and budget |
| `hypotheses_v0.9.0.md` | Recovered H1–H18 hypothesis sheet |
| `handoff_check.md` | Handoff package hashes and checks |
| `group_A/` and `group_B/` | Each group's untouched `QA1_questions.md`, `answers.json`, `QA2_workflow_cost.md`, `QA3_crosscheck_open_questions.md`, `final_report.md`, `open_questions.md` (plus the package's original `README.md`) |
| `final_report.md` | Merged report: per-group verdicts, side-by-side numbers, H1–H18 table, evidence themes, next-release view, limits |
| `verdicts.json` | Merged H1–H18 verdicts with per-group verdicts, `both`/`single`, evidence and root-cause tags |
| `open_questions.md` | What the two sessions cannot establish and what the owner needs to decide |
| `v100_candidates.md` | Ranked next-release candidates grounded in the findings and skill philosophy |

## Executive summary

- **Confirmed in both (`both`):** H1 `copy_guard` misses 27/38 (A) and 30/44 (B) exact ≥10-note diatonically mapped phrase lines; H2 adaptation is lyric/mapping/register/melisma with 0 explicit rhythm/note edits; H4 both scores end non-D and check.py has no tonic gate; H9 microtonal/quarter-tone requests are unsupported and undisclosed in both deliveries; H11 installed package misses referenced files (one recovered B read error); H14 provenance overclaims in both; H15 no melisma-run warning (latent, synthetic test); H16 quick_validate rejects frontmatter `version`; H17 worked example values disagree with compilation.
- **Partial in both (`both`):** H10 stale `1–3` cap contradicts the no-limit rule, but no behavioral reliance was observed; H18 retrieval time is multiple seconds per call and ~690 MB locally, but session memory was not measured.
- **Refuted in both (`both`):** H3 selected cards overlap only 1/11 (9.09%) and queries differ; H8 A's intro reuse was intentional and B's intro/verse differ; H12 most thinking is musical, not tool/counting.
- **Single session (`single`):** H5 and H6 appear in A only (B refutes); H13 appears in B only (one post-gate `--compare` call creating `compare_work.json`, no later score edit).
- **Undetermined:** H7 padding is present in both (0.2367/0.2591), but no `join_lines` re-render or listening comparison was done.
- **Next release:** the strongest evidence is for post-write truth/checks and documentation fixes (C1–C8 in `v100_candidates.md`). No change to phrase-first material, scale mapping, the structural gate or post-write review separation is supported by these two sessions.
