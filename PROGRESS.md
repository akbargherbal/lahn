# Progress — study/im-qais-kurd-01

- **Last item:** W5 **reverted** — allowed ordered chained instrument blocks in one slot, updated the skill/reference sentence, and passed focused compile/assemble/provenance tests, but two replays on `deepseek/deepseek-flash` used **zero chained slots** (4 single blocks `[2,2,2,2]` and 6 single blocks `[3,1,2,2,1,4]`; both passed gates/provenance). Capability, tests and doc sentence restored to W4; evidence in `studies/im_qais_kurd_01/experiments/w5_chain.md`. Docs tests after revert: 31 OK.
- **Next:** W6 — add one short distribution guidance in `SKILL.md` (spread instrument across the song, avoid long vocal-only stretches, vary short answers with longer intros/interludes), no quota/gate, then replay and compare presence/distribution.
- **Suite:** `tests` 64 OK (167.8 s); `test_skill_docs.py` 31 OK (5.8 s after W5 revert); `scripts` 179 OK, 1 skipped (554.5 s) on W4 checkpoint.
- **Plan:** `docs/PLAN-study-im-qais-kurd-01.md`.
- **Open questions:** none for W5; owner listening comes after experiments. The free OpenCode model hit its usage limit on 2026-12-31, so W3–W5 used `deepseek/deepseek-flash`; record the provider if future runs use the free model again. W4/W5 both failed to improve distribution (instrument share 9.2–14.0%, longest vocal-only 33–56 bars).
