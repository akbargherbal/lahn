# Progress — v1.0.1 (in progress)

- **Last item:** W3 real full-bar `join_breaths`: `plan_compile.py` validates `plan.join_breaths` (`after_line`, `rest_16` as positive multiple of meter bar units; rejects non-aligned, last-line, unknown, duplicate, and `join_lines: true`), emits full silent bars in both `V: Vocal` and `V: Ins` with `% breath:` annotation and manifest/summary provenance; `verify_provenance.py` checks two-voice layout when breaths exist and reports `join_breaths`; empty/absent stays byte-identical. Focused compile/verify tests and skill docs passed.
- **Current state:** `release/1.0.1`; W0–W3 complete.
- **Next:** W4 longer intro/interlude from existing cards: chained instrument blocks in one slot, ready 5–8 bar worksheet options, deterministic tests, and agent replay keep/revert.
- **Suites:** focused tests green; full suites at W5.
- **Open questions:** final `SKILL.md` rewrite top-to-bottom remains part of W5; W4 replay must prove longer options are used or revert that part.
