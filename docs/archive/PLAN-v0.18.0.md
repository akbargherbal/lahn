# Implementation Plan — v0.18.0: repair cut entries and sparse instrument use one experiment at a time

**Date:** 2026-12-31
**Status:** released on 2026-12-31
**Base:** `main` at `f8f9805` (v0.17.0); study branch `study/im-qais-kurd-01` merged into `main`; version 0.17.0 → 0.18.0
**Source:** `reports/post-v0170-review.md`, owner request of 2026-12-31, and the frozen case archive `studies/v0170_sessions/im_qais_kurd_01/`
**One sentence:** Test the report's suspected causes on one known score, changing one thing at a time and keeping only changes that improve the result without weakening the skill.

## 0. In plain words

The report found two separate problems:

- **Cut entry:** an instrument block ends and singing starts at the same moment, with no short handover.
- **Sparse instrument and a fixed recipe:** instrument time is only 11–15% of the song, blocks are short, answers are usually 1–2 bars, long vocal-only stretches remain, and most songs repeat the same intro / short answer / interlude / outro pattern.

The cause is probably a mix of code limits and skill instructions: the worksheet picks the shortest answer, one position accepts only one instrument block, cards are 1–4 bars, the only worked example uses four blocks, and the skill gives no guidance on distributing an instrument or handing over to the voice. But these are **hypotheses**, not proven final diagnoses.

This plan works differently from a traditional fix plan:

| Traditional plan | This plan |
|---|---|
| Decide the final design from the report, then implement and test at the end. | Name the hypotheses and the order of tests, then change one cause, test immediately on the study case, and let the result decide what stays. |
| Keep a feature because it seems useful in theory. | Keep a change only if it gives a measured benefit and no regression; revert it if the effect is absent or the cost grows. |
| Treat one successful run as proof. | Separate deterministic tool tests from agent runs, repeat borderline runs, and leave the final musical judgment to the owner's ears. |

The plan is **living**: after each experiment, update the result and the keep/revert decision here before moving on. The final design is not written in advance.

This branch does not open accompaniment, chords, or a band under the voice. It does not force an instrument, add a quota, or turn warning numbers into gates. The aim is to make the current monophonic instrument line work better when the agent chooses to use it.

## 1. Source review

| Claim from the report | Verdict (true / half / false / out of scope) | What this plan does |
|---|---|---|
| Instrument-to-vocal transitions are cut: 22 of 23 transitions have zero gap | **true** in the measured v0.17.0 sessions; the case also starts singing immediately after the intro and answer | W2 tests whether a short handover instruction is enough; W3 tests a small mechanism only if W2 fails |
| Instrument presence is sparse: 10.8–15.1% of time in six sessions, 11.5–12.5% in owner scores 06/07; longest vocal-only stretch reaches 32 bars (89–107 s) | **true** from the recorded measurements | W1 confirms the case baseline; W4–W7 test the suspected causes and measure the same numbers |
| The shortest-answer worksheet rule contributes | **true in code** — `plan_worksheet.py` sorts by fewest bars first and exposes one ready answer; the effect on agent choice still needs a replay | W4 exposes varied answer lengths first, then removes the single default only if the agent keeps picking it |
| One block per position prevents a 15-second intro or a long interlude | **true in code** — `plan_compile.py` rejects a second block in the same slot, and cards are 1–4 bars | W5 allows ordered chained blocks in one slot; replay checks whether the agent uses them and whether 15 s becomes reachable |
| The only worked example teaches a four-block recipe | **true as a risk** — the example has 4 blocks and 11 bars over 24 lines; whether it causes copying is tested by replay | W7 tests a compact richer-length example or clearer label only after the code can support it |
| The skill gives no distribution guidance and says tags are not a trigger | **true in wording** — `SKILL.md` says instrument is optional and tags alone are not a trigger, with no distribution judgment | W6 adds one short guidance paragraph; replay checks whether presence improves without turning into a quota |
| A text change alone will fix cut entries | **unknown / hypothesis** | W2 tests the smallest change first; W3 exists only as a fallback |
| More and longer blocks automatically make the song less like recitation | **false alone** — numbers do not prove musical continuity, and mechanical filling would create a new recipe | Every experiment checks for formulaic repetition and increased work; owner listening decides the musical result |
| The 15-second intro and 10-second space are hard quotas | **false / out of scope** — they are owner examples of the desired feel, not gates | Record duration and compare; do not add a target threshold to any tool |
| Accompaniment under the voice is needed for this pass | **out of scope** — opening constraint 3 is a separate scope change | Keep constraint 3 closed; if the owner still hears recitation after this work, ask that question separately |

## 2. Decisions to approve

1. **Use `im_qais_kurd_01` as the canary case.** Work only on `study/im-qais-kurd-01`; keep `main` as the clean v0.17.0 baseline. Re-run the normal agent path on the same input, model, prompt, and settings; record them. Never hand-write or hand-tune a score to make a check pass.
2. **One cause per experiment.** A change may be small enough to test cleanly; if two things change together, the result cannot say which one mattered. Revert before starting the next experiment.
3. **Keep only evidence-backed changes.** A change stays when it improves the targeted measure on the case, passes focused tests, does not regress existing behavior, and does not add needless complexity or token cost. No effect, added complexity, or regression means revert.
4. **Preserve the skill's boundaries.** Instrument remains optional. No quota, no fixed density, no gate rule for musical quality, no new warning that fails a score, no bank edits, no YuE2 format change, no `join_lines` change, and no accompaniment under vocals. Any such change needs a new owner decision and plan.
5. **Owner listening decides the musical result.** Numbers guide the experiments, but the kept branch is not promoted until the owner compares the baseline and modified case without knowing which is which.

## 3. Base state

Measured on 2026-12-31 on `main` at `f8f9805`:

- `python3 -m unittest discover -s tests -p 'test_*.py'` → **64 OK** (129.5 s).
- `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` after the branch docs edit → **31 OK** (3.0 s).
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **178 OK (1 skipped)** (550.6 s), recorded in W0 before any experiment starts.
- All six v0.17.0 agent sessions are frozen under `studies/v0170_sessions/`, copied from the temporary VM path `/tmp/v0170` on 2026-12-31; the canary is `studies/v0170_sessions/im_qais_kurd_01/`.

| # | Defect or gap | Where | Effect on the case |
|---|---|---|---|
| 1 | No instruction for handing an instrument block over to singing | `SKILL.md:29`, `SKILL.md:85`; `entry_rest_16` exists at `scripts/plan_compile.py:912-922` but is not guided | The agent sets zero entry rest and lets the voice enter on the last beat of the instrument |
| 2 | Worksheet picks one shortest same-track answer | `scripts/plan_worksheet.py:554-563`, `620-625`; `SKILL.md:70` | The case shows a 1-bar answer after line 2, about 2.8 s |
| 3 | One instrument block per insertion slot | `scripts/plan_compile.py:513-547` | Two cards cannot make a longer intro or interlude; with 1–4 bar cards, a 15 s intro is usually impossible at 86 BPM |
| 4 | No guidance for distributing instrument presence; input tags are explicitly not a trigger | `SKILL.md:29` | Instrument is either omitted or concentrated in a few short blocks; long vocal-only stretches remain |
| 5 | Only worked example has four blocks | `docs/skill/مثال-كامل.md:54`, summary at line 483 | The visible model is the same intro / short answer / interlude / outro recipe |

**Baseline for `im_qais_kurd_01`:** 26 vocal lines, 95 bars, 86 BPM, 5 instrument blocks, 11 instrument bars (11.6% of bars), 4-bar intro (about 11.2 s), 1-bar answer after line 2, two 2-bar interludes, 2-bar outro. W1 records the exact transition gaps and vocal-only stretches.

**Already works and stays:** phrase-first lines, scale-aware mapping, provenance checks, structural gate, post-write review separation, optional instrument, seed/ref exclusion, modal key export, anonymized example IDs, plain and compressed export layouts, and full-bar instrument synchronization.

## 4. Workstreams

W0 is setup and baseline. W2–W8 are experiments; W3 and W8 are conditional. W9 validates and hands off. A workstream is skipped only by its stated condition.

### W0 — Branch, rules, and preserved case (P0)

**Files:** `AGENTS.md`, `docs/archive/PLAN-v0.18.0.md`, `PROGRESS.md`, `studies/im_qais_kurd_01/README.md`, `studies/v0170_sessions/`
**Change:** Create the branch rules and this living plan. Archive all six v0.17.0 agent sessions unchanged under `studies/v0170_sessions/` because `/tmp` is temporary on the VM; the canary baseline is `studies/v0170_sessions/im_qais_kurd_01/`. Add the canary README with baseline facts and the session archive note.
**Tests:** Run both full suites after the documentation edit and record exact command and result here and in `PROGRESS.md`.
**Done when:** Branch `study/im-qais-kurd-01` is pushed, all six session archives are self-contained in the repository, and tests are recorded green.
**Result (2026-12-31):** W0 complete. `python3 -m unittest discover -s tests -p 'test_*.py'` → **64 OK** (129.5 s); `python3 -m unittest discover -s tests -p 'test_skill_docs.py'` → **31 OK** (3.1 s); `python3 -m unittest discover -s scripts -p 'test_*.py'` → **178 OK (1 skipped)** (550.6 s). All six sessions are frozen under `studies/v0170_sessions/`, branch pushed.

### W1 — Baseline replay and measurement sheet (P0)

**Files:** `studies/im_qais_kurd_01/README.md`, `studies/im_qais_kurd_01/metrics.md` (or a small read-only measurement script under the case folder)
**Change:** Record the exact metrics for the frozen baseline (`studies/v0170_sessions/im_qais_kurd_01/`) and one fresh replay on unchanged `main`/v0.17.0 skill. Record transition gaps (`gap_16` between last instrument note and first vocal note), intro seconds, answer bars/seconds, block count, instrument bar share, longest vocal-only stretch in bars and seconds, block length distribution, whether answer lands after line 2, and time/tool calls. Record model, prompt, settings, and any difference between the historic run and the fresh replay. Do not edit the skill.
**Tests:** The measurement must reproduce the baseline numbers in the report for `im_qais_kurd_01`; the fresh replay must pass existing `verify_provenance.py`, `check.py --gate`, and `yue2_check.py`.
**Done when:** One fresh baseline run is saved, metrics are in the case folder, and we know the natural run-to-run variation before changing anything.
**Result (2026-12-31):** W1 complete. `measure_score.py` reproduces the frozen baseline: 95 bars, 86 BPM, 5 blocks, 11/95 instrument bars (11.58%), block lengths `[4,1,2,2,2]`, intro 11.16 s, answer 1 bar after line 2 (2.79 s), longest instrument-free 32 bars (89.3 s), all post-block `entry_rest_16=0`. Fresh replay on unchanged v0.17.0 (`opencode/deepseek-v4.1-flash-free`, standard workflow prompt, isolated workspace) passed provenance, gate, and `yue2_check`; it produced 76 bars at 76 BPM, 3 blocks `[4,1,3]`, 8/76 instrument bars (10.53%), intro 12.63 s, answer after line 10 (3.16 s), longest instrument-free 28 bars (88.42 s), all `entry_rest_16=0`. Recorded in `studies/im_qais_kurd_01/metrics.md` and `replay_baseline_v0170/run_record.md`. The two target defects persist; musical choices vary run to run, so experiments compare targeted measures and repeat borderline runs.

### W2 — Handover instruction only (P1)

**Files:** `SKILL.md` (one place near the instrument rules), `docs/skill/مرجع-الأدوات.md` only if the existing `entry_rest_16` description needs a short pointer, tests if doc guards require them
**Change:** Add a short judgment, not a hard rule: when an instrument block comes before singing, give the voice a handover — a short entry breath/rest or an ending that leads into the first vocal note; do not let the instrument stop and the voice start at the same instant with no preparation. Keep it optional and musical; no fixed rest length.
**Tests:** Focused doc tests and any existing compile/export test for a vocal line with `entry_rest_16 > 0` after an instrument block. Replay the case on the same agent settings and compare W1 metrics.
**Pass rule:** At least one observable change is measurable: zero-gap transitions decrease, or the agent chooses a card ending/entry rest with a recorded reason and the transition is no longer cut. No new gate failure, no mechanical identical rest in every line, and no extra manual work. If the metric barely moves and the answer is uncertain, repeat once before deciding.
**Decision:** If the cut entry clearly improves, keep and skip W3. If it does not, revert W2 (or record the exact wording that failed) and run W3.
**Done when:** Result and evidence are written here and in `PROGRESS.md`; commit says keep or revert.
**Result (2026-12-31):** W2 **reverted**. Two repeats on the same settings (`w2_run1`, `w2_run2`; details in `studies/im_qais_kurd_01/experiments/w2_handover.md`): run 1 set `entry_rest_16=4` only on line 11 after the interlude (gaps `[0,4]`, intro still cut; longest instrument-free 42 bars / 132.6 s; 27 tool calls / 143.1 s), run 2 set all entry rests to 0 (gaps `[0,1,0]`, the `1` from a trailing card rest; intro and interlude still cut; 42 bars / 140.0 s; 14 calls / 89.1 s). Zero-gap transitions were 1/2 and 2/3 vs W1 baseline 2/3, with the intro cut in both repeats. Gates and provenance passed. `SKILL.md` reverted; doc tests 31 OK. The field already works in syntax; the problem is salience at the handover point, so W3 tests a small visible mechanism there.

### W3 — Minimal handover mechanism, only if W2 fails (P1)

**Files:** decided after reading W2 evidence; likely `scripts/plan_compile.py`, docs and focused tests, possibly `scripts/plan_worksheet.py` if the visible choice is the blocker
**Change:** Test the smallest available mechanism that addresses the observed failure. Prefer making the existing `entry_rest_16` visible/usable at the handover point if the agent simply did not choose it. If the agent cannot express a handover because the instrument block always ends exactly where the voice starts, test one optional instrument handover field (for example a short trailing rest) with exact provenance and bar accounting. Do not add both.
**Tests:** Compile, provenance, gate, and both export layouts for the new path; a plan without an instrument must stay byte-for-byte unchanged; instrument blocks still span full bars and never overlap vocals. Replay the case and compare W1 metrics.
**Pass rule:** The mechanism removes cut transitions in the case without breaking synchronization or adding unnecessary fields. If the only gain is a new field that the agent does not choose, revert it.
**Decision:** Keep only if W2 plus this mechanism measurably fixes the cut entry. Otherwise revert and record that the problem may be musical choice, not a missing field.
**Done when:** The fallback is either kept with tests or closed with a revert; no half-added field remains.
**Result (2026-12-31):** W3 **kept**. `plan_worksheet.py` now shows each instrument card's real `trailing_rest_16` (`tr=` / `ans_tr=`) and puts one handover note beside the instrument rows and compact summary: use a card with `tr>0` or set existing `entry_rest_16>0` on the next sung line. No compile/schema change, no new rule, no quota. Both repeats on `deepseek/deepseek-flash` (the free provider hit its usage limit) removed every cut transition: 4 transitions, zero-gap `0/4`, gaps `[2,2,2,4]` and `[2,2,2,2]`, with the agent using both paths in both runs (`w3_handover.md`; `w3_run1`, `w3_run2`). A paired `main` control on the same provider kept both transitions cut (`gap_16=[0,0]`, `entry_rest_16=[0,0]`; `w3_control_main`), so the gain is not a provider side effect. Instrument bars were 13/91 (14.29%) and 11/84 (13.10%); longest vocal-only stretches 32 bars/96 s and 43 bars/129 s, so density work remains for W4–W7. `tests` 64 OK (127.2 s); `scripts` 178 OK, 1 skipped (526.5 s); `test_skill_docs.py` 31 OK (7.8 s). The redundant `handover_ready` boolean was removed before commit; only `trailing_rest_16` remains.

### W4 — Worksheet answer choices (P1)

**Files:** `scripts/plan_worksheet.py`, `scripts/test_plan_worksheet.py`, `SKILL.md`, relevant worksheet docs, `scripts/plan_compile.py` only if the block shape changes
**Change:** First show several eligible same-track, same-meter answer cards with different lengths (for example short, middle, and long where available) with all facts and ready-to-copy optional blocks, instead of exposing only the shortest answer. Keep deterministic ordering and seed behavior; do not invent or lengthen a card.
**Tests:** Worksheet with multiple eligible answer lengths shows the varied options; no answer stays valid; wrong track or meter is never offered; seed reproducibility; each offered block compiles and verifies; existing worksheet tests stay green. Replay the case and compare answer length, position, total instrument distribution, and time/tool calls.
**Pass rule:** The agent can see and choose a longer answer when the song calls for it; if it still chooses the shortest only because a single default remains, run W4b: remove the single pre-selected default and make the agent choose from the visible options. If the agent never varies even without a default, record that and revert the extra output if it adds no value.
**W4a pre-run record (2026-12-31):** Hypothesis: the single shortest same-track answer default hides longer eligible cards, so the agent cannot easily pick a 2–4 bar answer. Baseline: W1/W3 answers are 1 bar; `plan_worksheet.py` exposes only `eligible[0]` (fewest bars first). Smallest change: keep the existing `answer` field (shortest) but add `answer_options` with up to three distinct-length eligible cards (shortest, middle, longest where lengths exist), each with its own ready `instrument_block`; show their compact IDs/blocks in the summary; no new compiler behavior. Pass rule: deterministic tests show varied lengths for tracks that have them and no wrong track/meter; replay shows the agent choosing a longer answer at least once without more gate failures. If it still picks the shortest because one default remains, run W4b (remove the single default).
**Done when:** Either the worksheet exposes useful varied choices and the agent uses them, or the experiment is reverted with the evidence.
**Result (2026-12-31):** W4a **kept**; W4b not needed. `plan_worksheet.py` now adds `answer_options` beside `answer`: up to three distinct-length same-track/same-meter answer cards (shortest, lower-middle, longest) each with its own ready `instrument_block`; summary shows compact `ans_opts` (full blocks in normal mode, compact `bars:id:nat:tr` in capped fallback; full fields in `--out`). Deterministic tests cover distinct lengths, strict same-track/meter, reuse placement and cap behavior. Two replays on `deepseek/deepseek-flash` both chose longer answers: run 1 chose a **4-bar** answer after line 6 (from the instrument answer candidates; summary also exposed 19 `ans_opts`), run 2 chose **2-bar** answers after lines 2 and 10, and the second was a direct non-default `answer_options` pick (`ip:ref_034:008`, 2 bars, instead of primary `ip:ref_034:003`, 1 bar). Zero-gap transitions stayed 0 (0/2 and 0/3); gates/provenance/YuE2 passed. Instrument share stayed sparse (10/82=12.20%, 9/87=10.34%) and longest vocal-only stretches worsened to 56 bars/168 s and 49 bars/147 s, so W4 did not fix distribution; W5–W6 remain. Tests: `tests` 64 OK (167.8 s); `scripts` 179 OK, 1 skipped (554.5 s); `test_skill_docs.py` 31 OK (4.8 s).

### W5 — Chained instrument blocks at one position (P1)

**Files:** `scripts/plan_compile.py`, `scripts/verify_provenance.py` if it duplicates parsing, `scripts/test_plan_compile.py`, `scripts/test_verify_provenance.py`, `SKILL.md`, `docs/skill/مرجع-الأدوات.md` as needed
**Change:** Allow several instrument blocks in the same insertion slot, preserving their written order. Compile them consecutively with full bars, keep each card's provenance, and keep one block per slot valid as before. The feature is for longer intros and interludes (for example two 3–4 bar cards forming a 6–8 bar intro), not for accompaniment under lyrics.
**Tests:** Two blocks before line 1 compile in order; `after_line N` and `before_line N+1` share a slot safely; each card's provenance is reported; gate and both export layouts pass; `join_lines` remains incompatible with instrument; plans without instrument are byte-for-byte unchanged. Unit-test an 8-bar intro at 86 BPM is about 22 s. Replay the case and measure intro seconds, block lengths, and whether the agent actually uses a chain.
**Pass rule:** Chaining works deterministically and the agent uses it when a longer intro or interlude is appropriate, without repeating the same recipe. If the agent never learns to use it from the skill, revert the unused capability rather than keeping dead code.
**Done when:** Either chained blocks are kept with replay evidence or reverted cleanly.
**Result (2026-12-31):** W5 **reverted**. The code accepted ordered blocks in one slot and focused tests covered an 8-bar intro + 6-bar interlude chain, provenance, full bars and unchanged vocal lines (8 focused tests OK); the skill/doc sentence told the agent it could stack blocks. Two replays on `deepseek/deepseek-flash` (`w5_run1`, `w5_run2`; details in `studies/im_qais_kurd_01/experiments/w5_chain.md`) used **zero chained slots**: run 1 had 4 single blocks `[2,2,2,2]` (8/87=9.20%, intro 2 bars/6.32 s, longest vocal-only 48 bars/151.58 s), run 2 had 6 single blocks `[3,1,2,2,1,4]` (13/93=13.98%, intro 3 bars/8.57 s, longest 33 bars/94.29 s). Both passed provenance/gate/YuE2. The plan pass rule says revert a capability the agent never uses; code, tests and the doc sentence were restored to the W4 checkpoint. Document tests after revert: 31 OK.
**W5 pre-run record (2026-12-31):** Hypothesis: the one-block-per-slot rejection prevents the agent from making a longer intro/interlude out of 1–4 bar cards. Baseline: W4 intros were 3 bars/9 s and 3 bars/9 s (12 s in W3), blocks max 4 bars, longest vocal-only 56/49 bars. Smallest change: allow several blocks in the same insertion slot in written order (remove the slot conflict rejection in `plan_compile._parse_instrument_blocks`; emit all blocks for a slot consecutively; keep each card's provenance); add one sentence to `SKILL.md` and update `docs/skill/مرجع-الأدوات.md` so the capability is usable. No bank edit, no quota, no accompaniment under vocals. Pass rule: deterministic compile/provenance tests show ordered chained blocks, full bars, both export layouts, and byte-identical instrument-free output; replay shows a chained block or longer intro/interlude in the case without a repeated recipe. If the agent never uses a chain, revert the capability.

### W6 — Short distribution guidance and instrument tags (P1)

**Files:** `SKILL.md` (one place), maybe one pointer in `docs/skill/دليل-الكتابة.md`; doc tests
**Change:** If the agent uses instrument, tell it to distribute the instrument across the song instead of only decorating the start and end, to avoid long vocal-only stretches, and to vary short answers with longer intros/interludes. Mention that instrument words or mood in the input may guide presence and length, while tags are not commands. Repeat no text in several files; add no quota or line spacing rule.
**Tests:** Doc tests. Replay the case and measure block count, instrument share, longest vocal-only stretch, intro, block length spread, recipe repetition, and time/tool calls.
**Pass rule:** Presence or distribution improves in the direction the owner described, with varied placement and lengths rather than fixed spacing. Reject if the agent fills mechanically, adds many weak blocks, or costs much more time for little gain. If the wording has no effect, revert; do not stack a second paragraph.
**W6 pre-run record (2026-12-31):** Hypothesis: the skill lists instrument roles as optional but gives no distribution judgment, so the agent tends to decorate the start/end with few short blocks and leave long vocal-only stretches. Baseline: W4/W5 instrument share 9.2–14.3%, 3–6 blocks, intros 6.3–9 s, longest vocal-only 33–56 bars. Smallest change: one short conditional paragraph in `SKILL.md` only (no quota, no gate, no fixed spacing): if using instrument, distribute it across the song instead of only start/end, avoid long vocal-only stretches, vary short answers with longer intros/interludes, and let instrument words/mood in the input suggest presence/length while tags are not commands. Pass rule: replay improves presence or distribution (share, block placement/length variety, shorter longest vocal-only) without mechanical filling, many weak blocks, or much more time; otherwise revert and do not stack another paragraph.
**Done when:** Wording is kept with replay evidence or reverted; no quota or gate exists.
**Result (2026-12-31):** W6 **kept**. One conditional paragraph in `SKILL.md` (near the instrument rules) asks the agent, when it uses instrument, to spread it across the song, avoid long vocal-only stretches, vary block lengths/positions, and treat instrument words/mood as guidance rather than commands; no quota, fixed spacing, or gate. Doc tests 31 OK (2.9 s). Two replays on `deepseek/deepseek-flash` (`w6_run1`, `w6_run2`; details in `studies/im_qais_kurd_01/experiments/w6_distribution.md`): both used 6 blocks, 13/88=14.77% and 19/91=20.88% instrument bars, varied lengths/positions (`[3,2,3,1,1,3]` and `[3,2,3,4,4,3]`), longest vocal-only 28 bars/90.81 s and 24 bars/72.00 s (best so far), zero-gap transitions 1/5 and 0/5; gates/provenance/YuE2 passed. Run 2 had a manual provenance note (`manual_provenance_unverified: true`, not a gate failure) and higher tool cost (29 calls/118.28 s); run 1 was cheaper than W4 (9 calls/46.48 s). Tests: `tests` 64 OK (168.2 s); `scripts` 179 OK, 1 skipped (556.8 s); `test_skill_docs.py` 31 OK (2.9 s).

### W7 — Worked example no longer teaches one recipe (P2)

**Files:** `docs/skill/مثال-كامل.md`, references to it in `SKILL.md` / docs, docs tests
**Change:** First, label the current example clearly as one simple valid choice, not a template. If W4–W6 show that the example still anchors the agent, add a compact contrast with a different block count, length, and position using existing single blocks (no chained blocks; W5 was reverted). Prefer a short excerpt over duplicating a huge full score; keep anonymized IDs; do not introduce real card IDs or canned "ideal" numbers.
**Tests:** Docs/ID guard tests; check example commands still run; replay the case and check whether planning behavior changes without large context/token growth. If the example does not change behavior, keep only the clearer label and drop the extra example.
**W7 pre-run record (2026-12-31):** Hypothesis: the only worked example shows four blocks (intro, answer after line 2, interlude after line 10, outro) and may still read as the expected default even though the prose says it is not a template. Baseline: W4–W6 replays already varied the shape on their own (W4: 3 blocks; W6: 6 blocks each with lengths `[3,2,3,1,1,3]` and `[3,2,3,4,4,3]`), so the example is not strongly anchoring them; no contrast example is added first. Smallest change: clarify in `docs/skill/مثال-كامل.md` that this is one simple valid choice, not a template or required recipe, and that its four-block shape and positions belong to this choice only (fewer/more blocks, other lengths/positions, or no instrument remain valid). Update the one-line pointer in `SKILL.md` from "مثال محقق" to "اختيار واحد محقق". No new example, no code change, no quota or gate. Pass rule: label is unambiguous and all doc/ID/example-command guards pass; replay shows no regression in instrument presence/distribution or gate results and no large context/token growth; if behavior is unchanged, keep only the clearer label.
**Done when:** The example is honest about its scope and any added example earns its size with evidence.
**Result (2026-12-31):** W7 **kept label only**. `docs/skill/مثال-كامل.md` now labels the good path explicitly as **اختيارًا واحدًا صالحًا بسيطًا** (one simple valid choice), not a complete example/template/standard, and says its four-block shape is this poem's choice, not a fixed template (fewer/more blocks, other lengths/positions, or leaving the instrument out remain valid); the closing paragraph repeats that it is one valid choice among others. The `SKILL.md` pointer now says `اختيار واحد محقق`. No contrast example was added: W4–W6 already varied shapes (3 blocks in W4; 6 blocks in W6), and W5's chained blocks were reverted, so no chained-block contrast was possible. Doc/ID guards and the production example compile/gate/export test: 31 OK (1.2 s). Two replays on `deepseek/deepseek-flash` (`w7_run1`, `w7_run2`; details in `studies/im_qais_kurd_01/experiments/w7_example.md`) again used varied shapes (6 blocks `[2,1,2,2,4,2]` and 5 blocks `[4,2,4,2,3]`), instrument share 13/69=18.84% and 15/79=18.99%, zero-gap transitions 0/5 and 0/4, longest vocal-only 16 bars/54.86 s and 27 bars/90.00 s; provenance/gate/YuE2 passed. The example did not anchor the agent, so only the clearer label stays; net doc change +4 lines. Tests: `tests` 64 OK (46.8 s); `scripts` 179 OK (166.0 s); `test_skill_docs.py` 31 OK (1.2 s).

### W8 — Advisory measurements in review, conditional (P2)

**Files:** `scripts/review.py`, `scripts/test_review.py`, review docs if present
**Change:** Optionally add simple read-only numbers for handover gaps and instrument distribution (block count, instrument bar share, longest vocal-only stretch, block lengths). Keep them as display/advisory information only: no pass/fail status change, no gate rule, and no requirement for the agent to chase a target. If the same numbers are already available cheaply or the addition bloats review output, skip this and keep measurement in the study folder.
**Tests:** Review shows numbers for a score with and without instrument; `status`, pass/fail, and gate results are unchanged; plain and compressed layouts agree. Replay is not needed for a read-only report, but confirm output size and runtime are reasonable.
**Done when:** Either the advisory output is kept with tests and no behavior change, or the workstream is closed as unnecessary.
**Decision (2026-12-31):** W8 **skipped as unnecessary**. `scripts/review.py` already emits an informational `instrument` block (`info_only: true`) with `n_notes`, `n_bars`, `n_active_bars`, `rest_share`, pitch range, and `source` (`n_blocks`, roles, tiers, cards, placements, summary) plus per-work/per-score stats; active-bar share and block count are already visible there. Handover gaps, longest vocal-only stretch, and block lengths remain in `studies/im_qais_kurd_01/measure_score.py`, where the study compares them. Adding those derived numbers would enlarge the production review JSON for advisory-only values no gate or workflow consumes, so review output, tests, and review docs stay unchanged.

### W9 — Cross-case check, blind listening, and handoff (P1)

**Files:** `studies/im_qais_kurd_01/`, `PROGRESS.md`, this plan; other selected case inputs under `studies/`
**Change:** Run the kept branch on at least one more case archived under `studies/v0170_sessions/` and compare with its v0.17.0 baseline; check all gates, provenance, exports, and runtime. Produce a short comparison of baseline vs branch for `im_qais_kurd_01` and an anonymized listening pair for the owner. Record which changes were kept and which were reverted, with the evidence. Do not merge into `main`.
**Tests:** Full `tests` and `scripts` suites, plain/compressed export parity, targeted gates/provenance/export checks on all replayed cases.
**Done when:** Owner has listened and answered whether to promote the kept changes into a future release plan; `PROGRESS.md` and this plan are current; branch is pushed.
**Result so far (2026-12-31, waiting on owner listening):** Cross-case `dsl_hijaz_01` replayed on `deepseek/deepseek-flash` with the same settings/prompt as W3–W7 and compared with its frozen v0.17.0 baseline: blocks 4→6, instrument share 11.63%→**18.48%**, block lengths `[4,1,3,2]`→`[4,1,4,3,2,3]`, zero-gap transitions 3/3→**1/5**, longest vocal-only 34→**30 bars** (107.37→100.00 s), tool calls 16→15 (95.65→19.18 s); provenance 28/28, gate, YuE2 native check all passed (`studies/im_qais_kurd_01/validation/dsl_hijaz_01/report.md`). Plain vs compressed exports: 11/11 checks equal, including compile, manifest, provenance, work/native gates, YuE2 export/check, review, and instrument-free compile (`validation/export_parity.md`), extracted compressed package ran without plain files or `__pycache__`. Full suites on the final kept skill/docs/code state: `tests` 64 OK (42.3 s), `scripts` 179 OK (167.1 s), `test_skill_docs.py` 31 OK (1.2 s). Anonymized blind pair (`A.mp3`/`B.mp3` from archived baseline and W7 run 2), answer template, hidden map, and plain-language summary are in `studies/im_qais_kurd_01/blind_listening/` and `studies/im_qais_kurd_01/handoff.md`. **Owner response (2026-12-31):** The owner identified `B` as the old v0.17.0 baseline **before opening `blind_map.json`**, from its distinctive intro and abrupt singer entry. The synth A/B pair was therefore not blind for the canary and is not used as the promotion judgment; it does confirm the cut-entry defect is audible in the baseline, but says nothing about the branch. The owner set the next judgment: test the score in a **real YuE2 track generation** to see whether the problems are gone. This VM has CPU-only PyTorch and no NVIDIA GPU, so real YuE2 generation runs on the owner's GPU/Colab side (the repo's generation pipeline is `/home/akbar/Jupyter_Notebooks/OpenCode/arabmaqamrock`, which requires a CUDA GPU). Scores ready: branch `studies/im_qais_kurd_01/experiments/w7_run2/score.abc`, archived baseline `studies/v0170_sessions/im_qais_kurd_01/score.abc`, second-case branch `studies/im_qais_kurd_01/validation/dsl_hijaz_01/branch/score.abc`. **Not yet done:** owner's real-generation listening and decision whether to promote kept changes (W3, W4, W6, W7) into a future release plan; no merge or release before that. The owner has generated 3 real YuE2 takes from `w7_run2/score.abc`. Next-session agenda and exact listening questions with timestamps: `studies/im_qais_kurd_01/listening_questions_after_real_generation.md` (short agenda in `PROGRESS.md`). **Owner decision (2026-12-31):** after hearing the 3 real YuE2 takes, the owner judged the branch changes better than v0.17.0 and asked to merge once into `main`. Q1 was answered: the vocal entry after the intro is better and not sudden, but the intro is short; Q2–Q12 remain open notes for v0.19. Kept W3/W4a/W6/W7 became v0.18.0; W2 and W5 stayed reverted and W8 stayed skipped. The study branch was merged into `main` (fast-forward) and the working branch switched to `main`.

## 5. Housekeeping: checkpoints, pushes, resume

- **Names:** study branch `study/im-qais-kurd-01`; base `main` at `f8f9805`; no release tag; `main` stays untouched and is not replaced.
- **Start:** Branch created from clean `main`; do not print or save tokens.
- **Commits:** one commit per experiment or setup item, as `W<n>: <change> [keep|revert; suite: <result>]`. A failed experiment may be committed then reverted with a new commit; never rewrite shared branch history with force-push, squash, or rebase.
- **Push:** push only `study/im-qais-kurd-01` after each checkpoint with `GIT_TERMINAL_PROMPT=0 timeout 90s git push origin study/im-qais-kurd-01`. Never push `main` from this branch. If push fails, keep committing and save a bundle with `git bundle create /tmp/opencode/im-qais-kurd-01.bundle --all`.
- **Tests:** After each kept change run focused tests plus both suites: `python3 -m unittest discover -s tests -p 'test_*.py'` and `python3 -m unittest discover -s scripts -p 'test_*.py'`. Each checkpoint ends green; a red intermediate commit, if any, names the expected failure.
- **Progress:** Update `PROGRESS.md` in the same commit: last item, next item, suite result, open questions, experiment decision. Update this plan's experiment decision and its status when an item closes.
- **Resume:** `git fetch`, read `AGENTS.md`, this plan, `PROGRESS.md`, `git log --oneline -20`, run the suite, continue at the first unfinished item.
- **Do not ask between experiments.** Stop only for a decision the experiment cannot settle, a conflict with §2, a failed push that cannot be fixed, or owner listening. Keep the owner informed in short plain updates at checkpoints.
- **Generated output:** Commit case inputs, compact plans/choices/scores/reviews, measurement tables, and provenance/gate results. Do not commit full tool traces, large worksheet dumps, or temporary `/tmp` files unless needed as evidence.

| Checkpoint | Items | Marker |
|---|---|---|
| S0 setup | W0 | branch pushed with plan and rules |
| S1 baseline | W1 | fresh baseline replay and metrics recorded |
| S2 handover | W2, W3 (if needed) | cut-entry decision recorded |
| S3 density | W4, W5, W6 | answer/length/distribution decisions recorded |
| S4 presentation | W7, W8 (if needed) | example/review decisions recorded |
| S5 validation | W9 | cross-case check and owner listening handoff |

## 6. Execution order

| Step | Work | Depends on |
|---|---|---|
| 1 | W0 branch, rules, preserved baseline | none |
| 2 | W1 baseline replay and metrics | W0 |
| 3 | W2 handover text | W1 |
| 4 | W3 handover fallback | W2 fails; otherwise skip |
| 5 | W4 answer choices | W1; W2/W3 decision recorded |
| 6 | W5 chained blocks | W4 and W1 |
| 7 | W6 distribution guidance | W5; W1 metrics ready |
| 8 | W7 example | W4–W6 decisions known |
| 9 | W8 advisory review metrics | W4–W6; skip if unnecessary |
| 10 | W9 cross-case check and owner listening | all kept work; full suite green |

## 7. Out of scope

- **Opening constraint 3 (instrument under vocals, chords, band, accompaniment):** separate scope decision; revisit only if the owner still hears recitation after this branch and asks for it.
- **Constraint 4 (`join_lines` with instrument):** not needed for the observed defects; keep the current rejection and tests.
- **Bank and card edits:** keep cards and source data unchanged; do not invent longer cards.
- **Quotas, fixed density, or gate rules for musical quality:** would turn the fix into the "strict recipe" the owner complained about.
- **`copy_guard` policy, onset repetition, ending melisma, padding, and other report observations:** record separately if seen; not part of this focused study unless an experiment shows they block the two target problems.
- **Release merge or tag:** this branch is evidence for a future release plan, not the release itself.

## 8. Definition of done

- [x] Every workstream W0–W9 is either completed with evidence or explicitly skipped by its condition. (Owner approved promotion after the 3 real YuE2 takes; Q2–Q12 remain v0.19 listening notes.)
- [x] Every experiment has a hypothesis, before/after measurement, keep/revert decision, and updated plan/PROGRESS record.
- [x] Every kept change has focused tests and the full `tests` + `scripts` suites are green.
- [x] Plain/compressed exports still agree; instrument-free plans are unchanged byte-for-byte.
- [x] No bank edit, no instrument quota, no new gate rule, no accompaniment under vocals, and no `join_lines` change.
- [x] The case has a fresh baseline and modified replay; the owner heard 3 real YuE2 takes from the modified score and answered Q1. (The synth pair was not blind and was discarded as a verdict; the owner judged the branch better and approved the merge; Q2–Q12 remain for v0.19.)
- [x] Branch was pushed at the last checkpoint; merged into `main` (fast-forward) and working branch switched to `main`; handoff notes say what future release work should carry forward.

## 9. Decision rows

Added to `docs/DECISIONS.md` when the owner promoted this study into v0.18.0.

| Date | Decision | Status (accepted by owner / proposed) |
|---|---|---|
| 2026-12-31 | Use just-in-time single-cause experiments on `study/im-qais-kurd-01`, reverting changes without evidence | accepted by owner direction |
| 2026-12-31 | Keep instrument optional and keep constraint 3 closed during this study | accepted by owner |
| 2026-12-31 | Merge the kept W3/W4a/W6/W7 changes into `main` as v0.18.0; W2/W5 stay reverted, W8 skipped; Q2–Q12 listening answers remain v0.19 notes | accepted by owner |
