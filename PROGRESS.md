# Progress — v1.0.2 (in progress)

- **Last item:** W4 conditional tool follow-up: skipped with no code change. W2 replay conceptions asked for standard intro/answer/interlude/outro blocks within existing 1–4-bar cards and used one block per slot; no longer-chain or duplicate-slot request, no hidden/blocked tool need, all tool calls exit 0. Recorded in `docs/PLAN-v1.0.2.md` §4 W4.
- **Current state:** `release/1.0.2`; W0–W4 complete (W2 reverted on evidence, W4 skipped), next W5 coherent rewrite + full-set replay + partial-fix audit.
- **Next:** W5 rewrite `SKILL.md` top-to-bottom as one coherent instruction set for 1.0.2, align `docs/skill/*.md` and doc guards, rerun the ordinary-agent case set with full W1 measures and audit each category-B defect, reread changed docs.
- **Suites:** baseline `tests` 71 OK (41.327 s); `scripts` 183 OK (169.395 s); after W3 `tests` 71 OK (42.138 s), `scripts` 185 OK (174.767 s). W4 no code change.
- **Open questions:** none blocking; recurrence/partial-fix risk recorded as an open question for future discussion. W1 baseline table is the full set every later experiment reports. W2 wording reverted; defect 1 stays open until W5. W3 `review_visibility` now reports form measures without warning/exit-code effect.
