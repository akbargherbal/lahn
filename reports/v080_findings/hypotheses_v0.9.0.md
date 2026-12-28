# Hypothesis test matrix — v0.9.0 evidence base (frozen 2026-12-28)

Frozen from the owner–Claude discussion (`reports/v080_findings/source/skill_critique.md`, `source/critique.md`) before opening session messages. Coordinator copy only: it mentions both sessions. Each isolated handoff package gets a derived `hypotheses_group.md` with the same mechanisms/tests but numbers and references from its own session only, with no mention or numbers of the other session.

## Verdict schema (returned by each group)

```json
{
  "hypothesis": "H1",
  "verdict": "confirmed|refuted|undetermined",
  "role": "cause|contributor|present only|absent",
  "confidence": "high|medium|low",
  "refutation_met": true,
  "evidence": [
    {"kind": "artifact|code|session|history", "ref": "file or command", "seq": 12, "quote": "<=300 chars"}
  ],
  "note": "one or two sentences: observation vs inference"
}
```

Rules: a mechanism that exists in code but never came up in either session is **present only**, not a cause of these scores. Every claim needs a `seq` + literal quote (≤300 chars) or an artifact/code number. Distinguish observation (seen in log/output) from inference (interpretation). "Undetermined" is valid when the session does not answer the question.

## H1 — A phrase card cannot return, so a refrain cannot reuse the primary unit

- **Mechanism (verified in code by Claude):** `plan_compile.py` groups uses of a `phrase_card` across the whole plan and requires each card's segments once, complete, in order, contiguous; using a 2-segment card twice exits 1. A phrase card spans 2–4 lines, so N lines need at least N/4 cards. This conflicts with philosophy §8 (repetition inside a score is required).
- **Artifact measure (W2):** cards used per block and repeated cards; `phrase_line_share`; explicit/`free` lines; chorus/refrain section note similarity; any schema field for reuse.
- **Trace evidence sought (W5):** attempts to reuse a card, `PlanError` about segments, workaround with `free`/explicit note lists repeated by hand, stated intent to repeat a melody.
- **Refuted if:** the agent never tried or intended to reuse a melody, or did not use phrase cards.
- **Explains:** critique §1 (refrain not returning), §2 (scattered memory), "new melody for each piece".

## H2 — Song-level decisions are recorded as intent; only line-level choices change notes

- **Mechanism (inferred):** the skill has song-level steps (blueprint, motif, refrain returns in `provenance`/`motif_returns`), but music comes from per-line entries in `choices.json`; no field binds a line to a previous line's melody.
- **Artifact measure:** declared blueprint/motif/`motif_returns`/provenance vs actual notes in the named lines (scale-degree/interval search); fields that enforce return in schema/compiler.
- **Trace evidence sought:** whether a song-level plan (return/motif/climax) was carried into choices; whether a return was planned at all.
- **Refuted if:** the agents reliably carried their declared plan into the notes, or never planned a return.
- **Explains:** critique §1, §2, §3.

## H3 — The scaffold may steer agents away from the primary unit

- **Mechanism (inferred):** `plan_scaffold.py` pre-fills each line with `rhythm`/`contour`/`melisma` slots and no `phrase` slot, while `SKILL.md` says the phrase card is primary and the others are spare parts.
- **Artifact measure:** scaffold slots per line in `plan.json`; final line sources from `choices.json`/`plan_002.json`; `phrase_line_share` in manifest; phrase vs rhythm/contour/free counts.
- **Trace evidence sought:** whether the agent filled the skeleton as given or worked from phrase candidates.
- **Refuted if:** both scores are mostly phrase lines.
- **Run this test early. It changes how much H1 matters.**

## H4 — Instructions against sameness outweigh the request for cohesion

- **Mechanism (inferred):** `SKILL.md` asks a returning motif not to repeat literally with the same durations; text pushes varied entry, cadence degrees, non-recurring cadences; `check.py` warns `motif_repeat_unchanged`. Counter-lines say repetition inside the score is wanted (L41, L102).
- **Artifact measure:** repeated interval runs; manifest warnings; same-duration motif returns; which gates/full checks were run.
- **Trace evidence sought:** reasoning about varying/avoiding repeat, edits made only to make a return differ; whether the full check was run (gate hides warnings).
- **Refuted if:** no evidence of deliberate variation of returns.
- **Not a suspect:** diversity among retrieved candidates (`retrieve.py`) serves philosophy §4 and stays.

## H5 — Every line is closed into whole bars

- **Mechanism (verified in code by Claude):** `line_helper._render_items` pads any partial bar with rests; `plan_compile.py` calls it once per line. A line cannot start in the previous line's last bar and no tie can cross lines, although `SKILL.md` L181 says a line may start/end inside a bar.
- **Artifact measure:** `trailing_padding_share`; bars with 1–2 notes then a rest of half-bar or more, classified at line end vs mid-line vs from source card; cross-line ties.
- **Trace evidence sought:** attempts to write partial bars/cross-line ties, awareness of orphan tails.
- **Refuted if:** tails are mostly mid-line or come from the source cards.
- **Explains:** critique §5, §6.

## H6 — Fixed note counts plus the melisma example may push extensions to line ends

- **Mechanism (inferred, low confidence):** a phrase segment needs exactly `syllables + melisma` notes; the `SKILL.md` example puts positions `[9,10,11,12]` (a run at the end) although L182 advises distributing melisma.
- **Artifact measure:** histogram of `melisma.positions` relative to line length; share in final 1–2 notes; trailing long notes.
- **Trace evidence sought:** melisma placement reasoning; example influence.
- **Refuted if:** melisma is not concentrated at line ends.
- **May contribute to:** critique §6 and long trailing notes.

## H7 — No whole-song musical read before delivery

- **Mechanism (inferred):** the agent gate is structural only; section comparisons/warnings go to `review.py` after delivery. This was deliberate against number-chasing.
- **Artifact measure:** full `review.py`/`--review`/`--compare` usage; edits after assembled score read.
- **Trace evidence sought:** whether either agent read the assembled `work.abc` as a whole and revised for musical reasons.
- **Refuted if:** agents did read the whole score and revise musically.
- **Do not** undo the gate/review split by putting metrics back into the loop.

## H8 — The silent instrument is compliance, not agent failure

- **Mechanism (verified):** `SKILL.md` L50 mandates rests only in `Ins`; no ref has `Ins` notes. The YuE2 export plan scopes the restriction to format compatibility, calls instrumental melody optional for later; YuE2 docs allow an instrumental theme or solo. Repo history has no LoRA reason recorded.
- **Artifact measure:** `Ins` notes count in final score; refs with `Ins` notes; doc lines; history result (`inputs_check.md`).
- **Trace evidence sought:** whether agents considered instrumental parts; how they treated instrument words in the style prompt.
- **Verdict note:** not agent failure; decision is skill-level. `Ins` melody/intro is a separate owner decision.
- **Explains:** critique §4.

## H9 — Register and climax are chosen line by line

- **Mechanism (inferred):** `start_midi` is set per line; "one climax" is a line; nothing relates refrain register to verse register.
- **Artifact measure:** section MIDI mean/min/max/median; global max line; chorus vs verse ceiling; compare with declared `climax_line`/`calm_line`; intro/outro registers.
- **Trace evidence sought:** section-register reasoning vs per-line choices.
- **Refuted if:** agents reasoned about section registers consistently.
- **Do not** turn critique note names (`A,`–`c`, `e`/`g`) into rules.
- **Explains:** critique §3, §7.

## Rival explanations to rule out

- **R1 — Model tendency** toward safe, local, equally-valid choices regardless of skill text. Trace-only; may not be separable from skill wording; report as competing explanation.
- **R2 — Poem tags or style prompt** caused the long sung intro in score 02 or the absent instrumental. Measure intro bars, first vocal time, poem tags, style-prompt instrument words; trace intro/voicing decisions.
- **R3 — Bank material itself** is not memorable or hook-like (philosophy §11 asks this first). Artifact: chosen and offered refrain card features/counts. "Memorable" cannot be proven without listening; report as open listening question, no auditioning in this investigation.
- **R4 — Agents ignored cards** and wrote explicit notes. Measured by `phrase_line_share` and free/explicit line counts; trace card consultation/selection.

## Already-known measurements (from Claude; to verify/reproduce in W2, not final)

| Measure | Score 01 | Score 02 |
|---|---|---|
| Tempo / key | 100 / D | 88 / F |
| Vocal range (MIDI) | 50–76 | 60–81 |
| Bars with 1–2 notes then rest ≥ half bar (regex heuristic) | 15 | 15 |
| Repeated 8-note interval runs | 99 of 555 | 50 of 559 |
| `V: Ins` | rests only | rests only |

- Score 01: the two `% chorus` sections differ (9 bars / 48 notes vs 7 bars / 45 notes).
- Score 02: verses reach MIDI 81, same ceiling as the chorus.
- Claude's blind listening test (score 01 original vs copied chorus): owner preferred the original; design flawed (single listener, weaker chorus copied, lengths differ). Recorded as a boundary, not as proof that repetition does not help.

## What to do with the verdicts later

Only supported findings become v0.9.0 candidates. Current owner/Claude direction (conditional on these findings): (A) opt-in line joining inside the bar; (B+C) allow phrase-card reuse (complete segments in order, permit never require) + text cleanup (remove literal-return ban, soften in-score variation advice, add one refrain sentence). Do not import critique numbers (8 bars, `A,`–`c`, `e`/`g`) as rules; do not require a refrain/motif or add a counting check; do not reopen composition from a blank page; keep the v0.6.0 checkpoint. Parked by owner: auditioning refrain candidates. Separate: instrumental melody/intro.
