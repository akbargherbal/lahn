# HA1 — Hypothesis verdicts (session B, single session)

Scope: this package only (`outputs.zip`, `skill_snapshot/`, session log). No musical beauty judgments, no fixes, R3 listening left open. Quotes are literal and ≤300 chars. All session quotes, including the long-message quotes in seq 3, 10, 23, and 28 flagged by HA4, were substring-confirmed by literal search in the named seq.

## H1 — A phrase card cannot return, so a refrain cannot reuse the primary unit

- **Verdict:** `confirmed` — **role:** `contributor` — **confidence:** `medium` — **refutation_met:** `false`
- **Refutation test:** Refuted if the agent never tried/intended to reuse a melody, or did not use phrase cards. **Not met:** all 44 lines are phrase lines and the trace shows explicit intent to repeat the chorus melody and consideration of reusing `ref_150:e67`.
- **Observation (artifact/code):** 16 phrase blocks, 16 unique cards, `reused_cards={}`, all 4 chorus pairs `identical_pitches=false` and `identical_rhythm=false`; `plan_compile.py:981-1008` groups all uses of each phrase card and raises `PlanError` unless every segment appears exactly once, in order, on consecutive lines.
- **Observation (session):**
  - seq 10: "Use same phrase for second chorus lines 29-32? Repeating the same chorus melody is desirable! But the second chorus is climax; we can reuse ref_150:e67? The rule says repetition within score desired, chorus returns."
  - seq 33: "Wait we switched chorus2 to ref_145:e17 + ref_038:e62, so no shared phrase."
- **Inference:** The code rule makes the primary phrase unit unable to return, matching the missing refrain return. In this run no duplicate-card `PlanError` occurred; the agent abandoned reuse while considering register/climax/variation, so the restriction is a structural contributor rather than the sole proven cause.

## H2 — Song-level decisions are recorded as intent; only line-level choices change notes

- **Verdict:** `confirmed` — **role:** `cause` — **confidence:** `high` — **refutation_met:** `false`
- **Refutation test:** Refuted if the agent reliably carried its declared plan into the notes, or never planned a return. **Not met:** the motif/return declaration was made after phrase cards were already chosen and describes a pattern already present in the notes; the manifest has no structured `motif_returns` entries.
- **Observation (artifact/code):** `blueprint_declared=true`, `motif_card=mt:00727`, declared return lines `[1,16,22,38,42]` all match the 4-note pattern in notes, and no other lines match; `manifest_motif_returns_entries=0`; explicit phrase edits `0`. `SKILL.md:238` says the compiler records the plan block and review in provenance and report and does not change the music itself.
- **Observation (session):**
  - seq 33: "Our chosen phrases already have motifs. We could designate one motif card and plan returns. But must ensure its return actually appears in notes. The skill says plan motif_return_lines and ensure return appears. The plan `plan.motif_card` is metadata"
  - seq 34: "This is a nice rising-then-hold motif, returns in lines 1, 16, 22, 38, 42. We can set plan.motif_card "mt:00727", motif_return_lines [1,16,22,38,42]"
- **Inference:** The declared motif returns are post-hoc documentation of an incidental 4-note pattern, not a song-level intent carried into note choice. Per-line choices determine the music while song-level fields remain metadata, explaining weak refrain/return linkage.

## H3 — The scaffold may steer agents away from the primary unit

- **Verdict:** `refuted` — **role:** `absent` — **confidence:** `high` — **refutation_met:** `true`
- **Refutation test:** Refuted if this score is mostly phrase lines. **Met:** 44/44 lines are phrase lines (`phrase_line_share=1.0`), 0 free/partial.
- **Observation (artifact/code):** Scaffold line keys are `["contour","line","lyrics","melisma","rhythm","role","section"]`, `scaffold_has_phrase_slot=false`, slots rhythm/contour/melisma = 44 each; final line sources `{"phrase":44}`. `plan_scaffold.py:121-123` pre-fills rhythm/contour/melisma.
- **Observation (session):** seq 10: "We have many phrase candidates. Key challenge: use full phrase cards sequentially for each group."
- **Inference:** Despite the scaffold lacking a phrase slot, the agent worked from phrase cards for every line; the scaffold did not steer this session away from the primary unit.

## H4 — Instructions against sameness outweigh the request for cohesion

- **Verdict:** `undetermined` — **role:** `present only` — **confidence:** `medium` — **refutation_met:** `false`
- **Refutation test:** Refuted if there is no evidence of deliberate variation of returns. **Not met strictly:** the trace does discuss varying the second chorus, but the inspected trace does not link that choice to the anti-sameness instructions.
- **Observation (artifact/code):** Repeated interval runs: 20/559 (8-window) and 12/555 (12-window); `manifest_warnings=[]`; motif return duration patterns matched 5, distinct 3, same-as-first 2; manifest lines 38 and 42 share `music_sha256=31bd55a1...`; review advisory codes are `line_starts_downbeat_share`, `line_starts_downbeat_run`, `trailing_padding_high`; `review.py` calls 0, full check calls 0. `SKILL.md:130` says "لا تعده حرفيًا بنفس المدد" and `check.py:470` defines `motif_repeat_unchanged` only in the full check.
- **Observation (session):**
  - seq 10: "Alternatively choose another 4-line hook for the second chorus to vary."
  - seq 10: "The copy guard checked after writing; repetition of chorus welcomed."
  - seq 25: "Reuse ref_150:e67 for chorus2, same hook melody, at higher register."
- **Inference:** The anti-sameness text and warning mechanism exist, and the agent discussed variation, but its reasons were climax/register/cohesion and the inspected trace does not cite the same-duration rule; the full check was not run. This session cannot establish that anti-sameness instructions caused the variation.

## H5 — Every line is closed into whole bars

- **Verdict:** `confirmed` — **role:** `cause` — **confidence:** `high` — **refutation_met:** `false`
- **Refutation test:** Refuted if tails are mostly mid-line or come from source cards. **Not met:** 16/16 orphan tail bars are at line end, 0 mid-line; `cross_line_ties=0`.
- **Observation (artifact/code):** `trailing_padding_share=0.2263` (724 ticks; 39/44 lines padded); each orphan bar is a line's last bar with 1–2 notes and 18–30 ticks of trailing rest. `line_helper.py:_render_items` adds `bar_ticks - cur_len` rest and flushes the bar (lines 162–164); called per line during compile.
- **Observation (session):** seq 28: "Durations total per line may not align to bars; compiler pads with rests/trailing? It wraps lines in bars and pads."
- **Inference:** Per-line whole-bar closure mechanically creates line-end padding and orphan tail bars. The agent knew the compiler pads lines but did not attempt partial bars or cross-line ties.

## H6 — Fixed note counts plus the melisma example may push extensions to line ends

- **Verdict:** `refuted` — **role:** `absent` — **confidence:** `medium` — **refutation_met:** `true`
- **Refutation test:** Refuted if melisma is not concentrated at line ends. **Met:** last-note share `0.1126`, last-two share `0.1656`; mean relative position `0.567`, quartiles `[0.333,0.583,0.8]`; 151 melismas across 42 lines.
- **Observation (artifact/code):** Relative-position bins are 19, 28, 31, 32, 41 from `0-.2` through `.8-1.0` (mild back-loading, not endpoint concentration). `SKILL.md:145` has the example `"positions": [9,10,11,12]`, while `SKILL.md:182` says distribute melisma and not to put all extra notes at line end.
- **Observation (session):** seq 23: "skill warns "لا تجعل كل النوتات الزائدة في آخر الشطر" (don't put all extra notes at line end). Here it's the tail, but not every line. We can vary."
- **Inference:** The end-run example did not push melisma to line ends; the agent explicitly applied the distribution advice. Mild back-loading is present but does not show endpoint concentration.

## H7 — No whole-song musical read before delivery

- **Verdict:** `confirmed` — **role:** `cause` — **confidence:** `high` — **refutation_met:** `false`
- **Refutation test:** Refuted if the agent read the whole score and revised musically. **Not met:** tool trace has 15 calls, 0 `review.py`, 0 full-check calls, `post_join_review=[]`; no post-compile edits.
- **Observation (artifact/code):** The only score look was seq 43 inspecting `score.abc` head/tail (head 24 lines, tail 6 lines) and checking gates/duration; final delivery (seq 44) reports exit codes, structural gate, duration, phrase-only provenance. `SKILL.md:221` and `:238` put monotony/section warnings and full review after delivery in `review.py`, outside the agent gate.
- **Observation (session):** seq 43: "Let me quickly verify score.abc has lyrics aligned, V/Ins, Z|."
- **Inference:** The agent performed structural verification only; no whole-score read or musical revision appears in the inspected trace. This matches the deliberate after-delivery review design, not an accidental skipped step.

## H8 — The silent instrument is compliance, not agent failure

- **Verdict:** `confirmed` — **role:** `cause` — **confidence:** `high` — **refutation_met:** `false`
- **Refutation test:** No explicit refutation condition in the hypothesis sheet; no evidence contradicts compliance.
- **Observation (artifact/code):** Final score `Ins` has 0 notes across 101 bars (101 rest bars); `refs_total=177`, `refs_with_ins_notes=0`; style prompt instrument words include guitar, oud, rhythm, choir, backing vocals. `SKILL.md:50` says "`Ins` صوت سكتات فقط" and forbids instrumental notes/chords; `docs/خطة-تصدير-YuE2-والتحقق.md:30,32` sets full-bar rests as the format minimum and calls later instrumental melody optional.
- **Observation (session):** seq 43 checks `V/Ins` structurally ("Let me quickly verify score.abc has lyrics aligned, V/Ins, Z|."); no mention of composing an instrumental part or deciding to silence it was found in the inspected hot turns (reasoning keyword search).
- **Inference:** The silent instrument is compliance with the skill/export rule and reference bank, not agent failure. Whether to add an instrumental part is a skill/owner-level decision.

## H9 — Register and climax are chosen line by line

- **Verdict:** `confirmed` — **role:** `cause` — **confidence:** `high` — **refutation_met:** `false`
- **Refutation test:** Refuted if the agent reasoned about section registers consistently. **Not met:** section registers overlap and verse and chorus share the same ceiling.
- **Observation (artifact/code):** Section means/max: intro 64.11/69, verse 3–4 68.44/76, chorus 5–8 70.85/79, verse 9–28 70.60/81, chorus 29–32 74.35/81, verse 33–42 68.58/74, outro 68.41/74; global max MIDI 81 occurs at verse and chorus lines `[22,25,27,30,31]`; declared climax line 31 has global max, calm line 1; `chorus_max=81`, `verse_max=81`. `plan_compile.py:408-410` requires `phrase.start_midi` per line.
- **Observation (session):**
  - seq 3: "the second chorus (29-32) is a natural peak"
  - seq 26: "We need ensure line 9 etc. start_midi values form good arcs. Let's choose final start_midi table:"
  - seq 26: "That yields chorus2 climax line31 at A5 (81), global max 81, min 60 = 21 semitones. Beautiful!"
- **Inference:** Although the agent voiced section energy and a single climax intent, register was chosen per line from each phrase card's contour and `start_midi`; this let verse lines match the chorus ceiling and left section registers overlapping.
