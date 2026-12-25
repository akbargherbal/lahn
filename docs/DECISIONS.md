# Decisions

| Date | Decision | Status |
|---|---|---|
| 2026-12-25 | Keep hard gates and warning thresholds; add opposite-side warnings for uniform line starts and line-ending melisma instead of relaxing checks. | accepted by owner |
| 2026-12-25 | Fix the input contract: bracketed style tags guide mood; structural tags map to song-part tags; repeated lines are kept; `Ins` is rests only. | accepted by owner |
| 2026-12-25 | Helpers are mechanical only: format, syllabify, transpose/adapt chosen material; no automatic melody choice. | accepted by owner |
| 2026-12-25 | Native check uses sidecar line groups and skips line-only warnings when no sidecar exists. | accepted by owner |
| 2026-12-25 | Release v0.1.1 gets a changelog, a decision log, and a release tag; no new package version file. | accepted by owner |
| 2026-12-25 | Before any release, read `SKILL.md` top to bottom as a fresh reader. It must read as one clear instruction set, not a patch history or log. Rewrite overlaps instead of stacking fixes. | accepted by owner |
| 2026-12-25 | English tags and the style prompt are advisory only; the Arabic lyric lines are fixed in wording, count, and order/place. | accepted by owner |
| 2026-12-25 | Fix native key tracking so authoring and native maqam checks agree for the exported header order. | accepted by owner |
| 2026-12-25 | Keep `abclib.syllabify` per word and add whitespace-safe `syllabify_tokens` for lines and `w:`. | accepted by owner |
| 2026-12-25 | Add `retrieve.py --brief` as an opt-in compact view; keep full retrieval responses unchanged. | accepted by owner |
| 2026-12-25 | Add a mechanical plan compiler; the agent chooses all musical material and the compiler only formats, applies chosen cards, checks, and records provenance. | accepted by owner |
| 2026-12-25 | Plan-compiled provenance is emitted from actual operations and verified against the plan; free lines are marked as free. | accepted by owner |
| 2026-12-25 | Keep the phrase cap, copy guard, hard gates, warning thresholds, repair limit, and human listening gate unchanged; defer phrase expansion, new quality gates, and candidate loops. | accepted by owner |
