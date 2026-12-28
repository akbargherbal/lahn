# skill_critique.md: how the `lahn` skill may have produced the behaviour in `critique.md`

**For:** the maintenance supervisor agent (and its trace-reading sub-agents)
**Goal:** confirm or refute each hypothesis, then plan v0.9.0
**Written:** 2026-12-28 · **Skill version read:** `SKILL.md` frontmatter says 0.8.0

## 0. Read this first

Everything causal here is a **hypothesis**. Try to break it.

**I had:** `critique.md`; two final scores (`ai_agent_01.abc`, `ai_agent_02.abc`, written in separate sessions); the skill zip. I read `skill-philosophy.md`, `منهج-التكييف-والبنك.md` (first 140 lines of output), most of `SKILL.md` (roughly the first 230 lines), and targeted parts of `plan_compile.py`, `plan_scaffold.py`, `line_helper.py`, `check.py`, `retrieve.py` and the YuE2 export plan.

**I did not have:** session traces, `plan.json`, `choices.json`, manifests, sidecars, `.lahn/tool_trace.*`, the poem and its section tags, git history. I also did not confirm that both sessions ran version 0.8.0. Check that first.

**Line numbers** refer to the files in the zip I was given. Re-locate by content if your tree differs.

## 1. What was measured in the two scores

| Measure | Score 01 | Score 02 |
|---|---|---|
| Tempo / key | 100 / D | 88 / F |
| Vocal range (MIDI) | 50–76 | 60–81 |
| Bars containing 1–2 notes then a rest of half a bar or more (regex heuristic) | 15 | 15 |
| Repeated 8-note interval runs | 99 of 555 | 50 of 559 |
| `V: Ins` | rests only | rests only |

- Score 01: the two `% chorus` sections differ (9 bars / 48 notes against 7 bars / 45 notes).
- Score 02: the verses reach MIDI 81, the same ceiling as the chorus.
- The mapping of `% chorus` to the refrain «ليس الجمال بمئزر» comes from `critique.md`. I could not verify it without lyrics.

## 2. Hypotheses

Labels: **Verified** = the mechanism was observed in code or by running it. **Inferred** = a reading of the text or code. In every case, that the mechanism *drove these two sessions* is **unproven**.

### H1. A phrase card cannot return, so a refrain cannot reuse the primary unit
*Explains critique §1, §2, and the "new melody for each piece" pattern.*

- **Mechanism (Verified):** `plan_compile.py` ~L981–1000 groups all uses of a card across the whole plan and requires `len(items) == total_segments`. I ran it: `ref_001:e01` used once exits 0; used twice exits 1.
- **Consequence:** cards span 2–4 lines, so a poem of N lines sung on phrase cards needs at least N/4 different cards.
- **Tension:** philosophy §8 (repetition inside a score is required); `SKILL.md` L102.
- **Workaround that exists:** `free` or explicit note lists can repeat a melody by hand. It is costly and runs against "the phrase is the unit".
- **Test:** in traces, look for a second use of a card, a `PlanError` about segments, and what the agent did next. In plans, compare the sources of the two refrain occurrences.
- **Refuted if:** the agents never tried or intended to reuse a melody, or did not use phrase cards (see H3).

### H2. Song-level decisions are recorded as intent; only line-level choices change notes
*Explains §1, §2, §3.*

- **Mechanism (Inferred):** the skill does have song-level steps (blueprint, motif plan, "the refrain returns"). But the blueprint lands in `provenance`, motif returns in `provenance`/`motif_returns` (documentation only), while music comes from per-line entries in `choices.json`. No field makes "these lines reuse that melody" enforceable.
- `plan_scaffold.py` maps `chorus` to role `hook` (L35), yet `design_order` (~L134) pins only the climax line and the calm line, not the refrain.
- A phrase card arrives with its own notes, so a chosen motif enters it only by hand editing.
- **Test:** compare each session's declared blueprint, motif and refrain plan with the compiled notes.
- **Refuted if:** the agents reliably carried their declared plan into the notes, or never planned a return at all.
- **Note:** earlier in discussion I said "every decision is line-level". That was too strong. The narrower claim above is the one to test.

### H3. The scaffold may steer agents away from the primary unit
*Could explain the small ready-made formulas in §2.*

- **Mechanism (Inferred):** `plan_scaffold.py` ~L121 pre-fills every line with `rhythm` / `contour` / `melisma` slots and no `phrase` slot, while `SKILL.md` says the phrase card is primary and the others are spare parts.
- **Test:** `phrase_line_share` in both manifests. Did the agent fill the skeleton as given?
- **Refuted if:** both scores are mostly phrase lines.
- **Run this test early.** It changes how much H1 matters.

### H4. Instructions against sameness outweigh the request for cohesion
*Explains §2, §3.*

- `SKILL.md` L130: a returning motif should not be repeated literally with the same durations. This is the most direct conflict with a memorable refrain.
- L176–177 and L203: shift the entry if it repeats; change cadences so they do not recur; vary cadence degrees.
- L41 and L102 say the opposite (do not force variety), but give no operation for returning.
- `check.py` ~L449 raises `motif_repeat_unchanged` for literal repeats. The `--gate` path hides it, so it affects an agent only if it ran the full check or a reviewer acted on it.
- **Not a suspect:** diversity *among retrieved candidates* (`retrieve.py`) serves philosophy §4 and should stay.
- **Test:** search reasoning for "vary", "avoid repeating", «نوّع», «لا أكرر», or edits made only to make a return differ.

### H5. Every line is closed into whole bars
*Explains §5, §6.*

- **Mechanism (Verified):** `line_helper._render_items` (L101 onwards) pads any partial bar with rests, and `plan_compile.py` ~L973 calls it once per line. A line therefore cannot start in the previous line's last bar, and no tie can cross lines.
- **Conflict:** `SKILL.md` L181 and the export plan say a line may start or end inside a bar.
- **Test:** in compiled `work.abc`, locate each orphan tail and check whether it sits at the end of a line block. Check `trailing_padding_share`.
- **Refuted if:** the tails are mostly mid-line, or come from the source cards themselves.

### H6. Fixed note counts plus the melisma example may push extensions to line ends
*May contribute to §6 and to long trailing notes.*

- **Mechanism (Inferred, low confidence):** a phrase segment needs exactly `syllables + melisma` notes. The `SKILL.md` example (L145) puts positions `[9, 10, 11, 12]`, a run at the end, although L182 advises distributing melisma.
- **Test:** histogram of `melisma.positions` relative to line length.

### H7. No whole-song musical read before delivery
*Explains why §1–§3 and §6 survive to the output.*

- **Mechanism (Inferred):** the agent's gate is structural only; section comparisons and warnings go to `review.py` after delivery (L93).
- This was a deliberate choice against number-chasing. Do not undo it by putting metrics back in the loop.
- **Test:** did either agent read the assembled `work.abc` as a whole and revise for musical reasons?

### H8. The silent instrument is compliance, not agent failure
*Explains §4.*

- **Mechanism (Verified):** `SKILL.md` L50 mandates rests only in `Ins`. None of the 177 `refs/*.abc` has an `Ins` note.
- The YuE2 export plan (2026-12-25) scopes this to format compatibility, calls instrumental melody optional for later, and says it needs new material. `SKILL.md` words it as permanent.
- YuE2's own `abc-editing.md` says `Ins` can carry an instrumental theme or solo.
- **Check:** git history for any other reason (the owner thinks a LoRA-related decision may exist; I found no mention in the files I searched).
- **Related owner observation:** YuE2 renders start singing within the first seconds. Score 02 starts on the first beat; score 01 after half a bar.

### H9. Register and climax are chosen line by line
*Explains §3, §7.*

- **Mechanism (Inferred):** `start_midi` is set per line; "one climax" is a line, and nothing relates refrain register to verse register.
- **Test:** did the agents reason about section register, or only per line?
- **Do not** turn the critique's note names into rules.

## 3. Rival explanations to rule out

1. The model's own tendency toward safe, local choices (philosophy §2), regardless of skill text.
2. The poem's tags or style prompt caused the long sung intro in score 02 and the absent instrumental.
3. The bank material itself is not memorable or hook-like. Philosophy §11 asks this first, and **I did not examine it**.
4. The agents ignored the cards and wrote explicit notes.

## 4. One listening result, against my own expectation

I copied score 01's first chorus section over its second and played both blind as synthetic tones without lyrics. **The owner preferred the original.** One listener, one score, and a flawed design: the copied chorus enters lower than the one it replaced, the lengths differ, and identical lyrics were assumed. So literal repetition alone is **not shown** to improve anything.

## 5. Direction agreed with the owner for v0.9.0 (conditional on your findings)

| Step | Change | Depends on |
|---|---|---|
| A (own release) | Opt-in plan setting that lets a line start in the previous line's remaining bar. Old plans compile unchanged. | H5 |
| B (with C) | Allow a phrase card to be used again, each time with all segments in order. Permit, never require. A new `repeat_of`-style field only if this is not enough. | H1 |
| C (with B) | Remove the ban on literal return; soften in-score variation advice; add one sentence: if the poem has a refrain, start with it and pick a melody worth returning to. | H2, H4 |

**Keep:** the whole phrase as primary unit, scale mapping, the structural-only gate, post-writing review, multiple candidates.

**Acceptance:** at least two poems per release, old against new, blind listening by the owner. Adopt only if better, or equal with no new fault. Otherwise revert that release alone.

**Do not:**
- import the critique's numbers (8 bars, `A,`–`c`, `e`/`g`) as rules (philosophy §9);
- require a refrain or motif, or add a check that counts them;
- reopen composition from a blank page.

**Parked by the owner:** auditioning refrain candidate excerpts. **Left separate:** instrumental melody and intro.

## 6. What your report should return

For each of H1–H9: **confirmed / refuted / undetermined**, evidence from code, artifacts and each session separately, and whether it was a cause, a contributor, or merely present. Then name any cause I missed. A mechanism that exists in the code but never came up in either session should not be reported as a cause of these scores.
