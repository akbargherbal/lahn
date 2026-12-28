# Open questions after the two v0.9.0 sessions

**Rule.** These are two sessions only, same model (`opencode/deepseek-v4.1-flash-free`, variant `low`), same 44-line Ajam input, same style prompt, same v0.9.0 snapshot. Nothing here is a general law, and no listening or beauty judgment exists. Per-group details are in `group_A/open_questions.md` and `group_B/open_questions.md`.

## Questions needing owner action, listening or an experiment

| # | Question | What the sessions show | What is still needed |
|---:|---|---|---|
| 1 | Does `join_lines: true` sound better than the default padded version? (H7) | Padding present in both: A 0.2367 (20 orphan tail bars), B 0.2591 (19); neither agent enabled `join_lines`; no re-render | Blind owner listening of original vs `join_lines` on the same choices; no claim from numbers alone |
| 2 | Should lyric replacement on a phrase card count as sufficient adaptation? (H2) | Both sessions: 100% source rhythm/direction, 0 explicit edits; adaptation was lyrics, diatonic mapping, register, melisma | Owner answer against `docs/skill-philosophy.md`; do not silently force more edits or weaken phrase-first |
| 3 | Is attribution in provenance acceptable as manual wording, or must it be verified? (H14) | A claims motif “reworked…” with 0 explicit edits and 0 motif returns; B claims “A3 outro ending” while ending E4, and 8 sections vs 7 rows | Decide whether to generate provenance from operations only and mark manual claims clearly |
| 4 | Does the stale `1–3` cap affect future agents after cleanup? (H10) | Contradiction confirmed in both repo texts; both agents used 11 cards and no visible reliance on the cap | Pilot after cleaning retrieve/bank text; measure choices with the same input |
| 5 | Does the target publishing platform require Anthropic `quick_validate.py`? (H16) | Validator rejects frontmatter `version` with exit 1; both snapshots identical | Owner decision whether to keep `version` in SKILL frontmatter or move it into `metadata`; do not change blindly |
| 6 | How much time/memory does retrieval use inside a real session? (H18) | Retrieval calls took 8,645+5,984 ms (A) and 9,078+7,307 ms (B); local blueprint run 14.37 s / 705,724 KB; session RAM was not measured | Profile in-session memory and time on repeated runs; optimize only with byte-identical output tests |
| 7 | What false-positive rate would a scale-robust copy check have? (H1) | 27/38 A and 30/44 B exact ≥10-note phrase lines are missed today; review.py has no second check | Build prototype and measure on known good/composed scores before choosing it; keep checking post-write only |
| 8 | What is the right warning for excessive melisma runs? (H15) | No run-length check in check.py; synthetic 33-note/32-underscore line passes gate; real sessions max run 4 | Decide whether an advisory post-write warning is worth adding and at what limit; not supported as a gate yet |
| 9 | Should a quarter-tone request require an explicit delivery warning? (H9) | Both inputs ask for microtonal ornaments; docs say YuE2 uses semitones only; neither delivery discloses | Owner approves the wording/placement; check it in a new trial rather than assuming compliance |
| 10 | Are H5 (A chorus not peak) and H6 (A 29-semitone range) worth tool changes or only review notes? | A only: chorus means 63.04/63.13 vs verse 66.84, max 71 vs 76; range 47–76 = 29; B refutes both (chorus +1.70 mean, range 21) | More sessions/models and owner view on whether register should be a machine check or advisory; no rule from one session |
| 11 | Why did A choose `mt:01270` over higher-scored `mt:01007`, and B choose phrase card `ref_040:e17` as motif? | Both made deliberate motif-related choices; no inspected reasoning gives a complete rationale | Hidden intent cannot be established from text; ask owner/agent or observe more sessions |
| 12 | Why final B2 (A) / E4 (B) and why no tonic reason? (H4) | Both end non-D; check.py has no final-tonic rule; delivery does not explain cadence | Owner/listening judgment plus decision whether an advisory final-pitch note is useful; do not make it a gate |
| 13 | Should installed docs stop implying missing files? (H11) | install allowlist omits `phrases.jsonl`, `review.py` and docs/الفاحص; B hit one FileNotFoundError and recovered; A had none | Fix docs/allowlist references in a docs candidate and add an install check; decide whether review.py stays production-only |
| 14 | Does `copy_guard` exit 1 or `--compare` affect behavior if run differently? (H13/H7 context) | copy_guard is artifact-only in both; B's `--compare` ran once and changed no score; A had none | Pilot with/without post-write review; keep the rule that these checks stay outside the agent loop |
| 15 | Does the two-session pattern generalise to other models, inputs, maqams or style prompts? | One model (variant low), one 44-line poem, one style prompt, two sessions | Repeat on other models/poems/lengths; tag new patterns `both`/`single` and never average before evidence |

## Explicit limits

- No listening or audio comparison exists, so beauty, “hooking” quality, and the perceptual benefit of any fix are untested.
- Hidden intent is not recoverable from traces (why quiet choices, register anchors, or provenance wording were chosen).
- Causal links beyond timing/artifacts are not proven; no counterfactual experiment was run in these sessions.
- `single` findings (H5, H6, H13) may be session chance and must not be promoted to general rules without more evidence.
