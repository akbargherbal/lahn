# Next-release (v1.0) candidates — grounded in the two v0.9.0 sessions

**Rule.** A candidate enters only from a result in `final_report.md` and `verdicts.json`. `both` evidence is stronger than `single`, but still only two sessions on one model and one input. This is a decision sheet for the owner, not an implementation. Treat v0.6.0 as the quality checkpoint: keep phrase-first material, scale-aware mapping, the structural gate and the separation of post-write review unless new evidence and owner approval say otherwise. No candidate below changes `SKILL.md`, code, thresholds or bank now.

## Ranking

| # | Candidate | Evidence and tag | Priority | Expected files |
|---:|---|---|---|---|
| C1 | Scale-robust copy comparison in post-write guard | H1 confirmed both (A 27/38, B 30/44 exact lines missed) | High | `scripts/copy_guard.py`, `scripts/review.py` (or call site), tests |
| C2 | Make provenance report actual operations, not overclaims | H2 + H14 confirmed both (100% source duration/direction, 0 explicit edits; A motif claim 0 returns; B A3/8-section mismatches) | High | `scripts/plan_compile.py`, `scripts/verify_provenance.py`, tests/docs as needed |
| C3 | Advisory final-cadence note in post-write review | H4 confirmed both (A B2, B E4; no tonic gate; neither explains) | Medium-high | `scripts/check.py` compare/review output, `scripts/review.py`, docs/tests |
| C4 | Document and disclose supported quarter-tone/maqam scope | H9 confirmed both (both inputs ask microtonal; docs say semitones only; neither delivery warns) | Medium-high | `SKILL.md`, `docs/خطة-تصدير-YuE2-والتحقق.md`, delivery-note template/tests |
| C5 | Fix the worked example's plan values and show a real phrase line | H17 confirmed both (compiled phrase_lines 0, rest_share_estimate 0.1875 vs shown 0.0) | Medium (small, clear) | `docs/مثال-كامل.md`, docs test if present |
| C6 | Align installed docs/allowlist with shipped files | H11 confirmed both (missing `bank/phrases.jsonl`, `review.py`, docs/الفاحص; B failed once and recovered) | Medium | `install.sh`, `bank/README.md`, `SKILL.md`/`docs/`, packaging tests |
| C7 | Profile and reduce retrieval time/memory without changing output | H18 partial both (5,984–9,078 ms per call; local 14.37 s/705,724 KB; session RAM unmeasured) | Medium | `scripts/retrieve.py`, cache path, benchmarks/tests |
| C8 | Remove stale `1–3` cap text under the captured no-cap decision | H10 partial both (contradiction confirmed; no behavioral effect observed) | Medium-low | `scripts/retrieve.py:1282`, `scripts/bank.py` / generated card handles, tests/checksums |
| C9 | `quick_validate` frontmatter compatibility | H16 confirmed at repo level; publisher requirement unknown | Conditional | `SKILL.md` frontmatter only if owner confirms platform needs it |
| C10 | Melisma-run advisory | H15 confirmed both latent gap; real max run 4 both | Deferred | `scripts/check.py` advisory only if owner chooses a calibrated limit |

## Candidate details

### C1 — Scale-robust copy comparison (post-write only)

- **Evidence:** H1 confirmed both, high. A had 38/39 phrase lines with ≥10 notes matching source rhythm+direction; `copy_guard` flagged 11 and missed 27 (320 notes). B had 44/44 matching and 14 flagged, missing 30 (363 notes). Exact mode requires identical pitches+durations; near mode requires ≥90% of 5-note interval/duration windows; diatonic mapping changes intervals while preserving rhythm/direction, so the check fails on the common case. `review.py:34,80` calls `copy_guard` only.
- **Change:** add a second, scale-invariant comparison using duration and direction/scale-degree patterns robust to diatonic mapping; include the A/B unflagged lines as regression fixtures; keep the check in `review.py`/post-write production path, not in the agent loop or as a gate.
- **Keep:** copy checking stays outside the agent loop; no block or auto-fix; phrase-first and adaptation freedom unchanged.
- **Risk/measure:** test false-positive rate on known good/composed scores (owner already asked for this in the hypothesis); compare new warnings against old on both sessions; no numeric score target or beauty claim.
- **Philosophy:** machine does the checking after writing; less burden on the agent; no new rule in `SKILL.md` beyond clarifying the production-line check.

### C2 — Truthful provenance and actual adaptation record

- **Evidence:** H2 confirmed both, high: 39/39 and 44/44 phrase lines preserve source durations and direction, explicit phrase edits 0, no `durs_16/steps/notes/cadence`; actual changes are lyrics, diatonic mapping, register, melisma, entry rests. H14 confirmed both, high: A provenance says motif “reworked at phrase openings and cadences (lines 3, 7, 23, 31, 34, 41, 43)” while explicit edits 0 and `motif_returns_entries` 0; B provenance says “A3 outro ending” while line 44 starts A3 and ends E4, and “8 sections preserved” while compiled rows are 7. Both also had accurate phrase claims, so the problem is unverified wording, not every provenance line.
- **Change:** derive/verify claims from compiled operations and flag manual assertions that have no matching operation; separate lyric/scale/register/melisma adaptation from note/rhythm/cadence edits. Keep a short explicit `manual_provenance_unverified` notice where applicable instead of hiding uncertainty.
- **Keep:** manual choice remains allowed; no forced extra edits; phrase-first material and the ability to adapt freely remain (especially per H2).
- **Risk/measure:** avoid turning provenance into a scoring game or adding fields the agent must fill; test that emitted provenance matches manifest/artifacts for both sessions and rejects the two known overclaims.
- **Philosophy:** accurate record lets the owner inspect what happened; automation does the cross-check; no new musical rule.

### C3 — Final-cadence advisory in post-write review

- **Evidence:** H4 confirmed both, high. A ends B2 (MIDI 47), B ends E4 (MIDI 64), tonic is D; `check.py:867-868` records final pitch and `:1091-1097` reports cadence distribution, but there is no tonic gate or warning; neither delivery explains the final note.
- **Change:** add an advisory post-write review note showing final note/pitch class vs key tonic and whether the plan documents a cadence choice; no blocking error, no automatic transposition and no inside-loop target.
- **Keep:** structural gate unchanged; musical decision remains with the agent/owner; no forced tonic.
- **Risk/measure:** some valid phrases cadence on non-tonic degrees; keep it advisory and test that it never changes exit codes. Check the two sessions show clear notes without judging their beauty.
- **Philosophy:** the tool reports a fact after writing; the agent is not asked to chase a rule or number.

### C4 — Supported quarter-tone/maqam scope and delivery disclosure

- **Evidence:** H9 confirmed both, high. `docs/خطة-تصدير-YuE2-والتحقق.md:35` says YuE2 supports semitones only and no quarter-tone representation; `check.py:37-42` has four 12-TET maqam scales; both inputs request `microtonal ornaments`, both use diatonic mapping and `K:D` without quarter-tone syntax; neither A seq 27 nor B seq 45 discloses the limitation.
- **Change:** make the supported scope explicit near the quick path/export note and add one short limitation sentence to the delivery note when the input asks for quarter tones/ornaments not represented; evaluate whether a mechanical helper can supply the sentence to avoid agent memory burden.
- **Keep:** no claim of quarter-tone support; no change to `check.py` maqam softness or gate behavior; do not block a request just because it mentions microtonal.
- **Risk/measure:** check it does not turn into apology noise for every input; test delivery note content on both sessions after a trial. Owner decision on wording.
- **Philosophy:** honest capability boundary; if a tool can emit the fact, agent should not have to remember a checklist.

### C5 — Fix the worked example

- **Evidence:** H17 confirmed both at repo level (both groups read `docs/مثال-كامل.md` at seq 2). Recompiling the example gives `phrase_lines=0`, `phrase_line_share=0.0`, `rest_share_estimate=0.1875`; the document shows no phrase line and `"rest_share_estimate": 0.0` (line 146).
- **Change:** update the example to either show a real phrase line and the actual compiled numbers, or explicitly mark it as an old chromatic/no-phrase example and replace the wrong `rest_share_estimate`. Add a doc test that compiles any embedded plan JSON and checks displayed metrics.
- **Keep:** the example stays short and illustrative; no new musical rule.
- **Risk/measure:** small doc edit; ensure line numbers/links stay coherent. Both sessions spent early reads on this doc, so accuracy helps.
- **Philosophy:** remove misleading text instead of adding caveats around it.

### C6 — Align installed package with referenced files

- **Evidence:** H11 confirmed both at package level, one recovered impact in B. `install.sh` allowlist omits `scripts/review.py`, `docs/الفاحص-والعتبات.md`, `scripts/bank.py`, `scripts/intake.py`, `bank/phrases.jsonl`, `bank/excerpts.jsonl`, while `SKILL.md:29-30,93-94` mentions `review.py`/`docs/الفاحص-والعتبات.md` and installed `bank/README.md` lists `phrases.jsonl`; B seq 21 failed on `.opencode/skills/lahn/bank/phrases.jsonl` and recovered, A had no failed read.
- **Change:** decide the package boundary clearly: keep `review.py` production-only if intended, but label it and `phrases.jsonl`/`excerpts.jsonl` as repository-only/build inputs in installed docs; either ship `docs/الفاحص-والعتبات.md`/`review.py` if SKILL requires them, or change the reference text. Add an install smoke test that checks every path an installed doc tells the agent to read.
- **Keep:** agent loop unchanged; no bank sharding or adding 22 MB/50 MB data unless really needed; do not make the handoff snapshot pretend to be the full runtime.
- **Risk/measure:** package size and doc links; verify fresh `bash install.sh --project` contains no broken references and B's failed command cannot recur.
- **Philosophy:** clear tools and docs reduce wasted exploration without giving the agent more rules.

### C7 — Retrieval performance and memory

- **Evidence:** H18 partial both. Session tool timings: A 8,645 + 5,984 ms, B 9,078 + 7,307 ms for two retrieval calls each (heavier than the ~4 s claim); local blueprint run 14.37 s wall, max RSS 705,724 KB (~690 MB), user+sys 9.6 s, exit 0. Session memory was not measured.
- **Change:** profile `retrieve.py`/cache paths and reduce repeated bank parsing/memory where measurable, preserving output order/scores/byte-identical determinism; add a benchmark that records wall/RSS on a fixed environment without making performance a gate.
- **Keep:** retrieval scoring/order and candidate sets unchanged; cache fallback deterministic; no new choice automation.
- **Risk/measure:** caching can hide stale data bugs; use fingerprint/atomic fallback tests as existing patterns; compare outputs on both sessions before/after.
- **Philosophy:** mechanical speed improves workflow cost without touching musical decisions or the agent's required thinking.

### C8 — Remove stale `1–3` phrase-cap text (medium-low)

- **Evidence:** H10 partial both. `SKILL.md:27` says “بلا حد عددي لكل سكور”; `retrieve.py:1282` says “(1–3 مقتطفات/سكور)”; `bank/cards.jsonl` has 9,204 lines and `bank/cards_c.jsonl` 5,626 lines containing `1–3` (many with `usage_limit_per_score: 3`). Both sessions used 11 unique phrase cards; neither QA reason search shows reliance on the cap. The contradiction is high-confidence; the effect is not established.
- **Change:** remove stale cap wording from `retrieve.py:1282` and the generator source (`scripts/bank.py`), then regenerate or patch affected bank card adaptation handles under the existing owner decision that lifted the cap. If regenerating the large bank files is too heavy for a docs release, stage the generator/source fix and a deterministic migration separately.
- **Keep:** no behavior change to retrieval ranking or phrase usage; owner's no-cap rule; `copy_guard` remains post-write.
- **Risk/measure:** bank files are large and checksum-sensitive; review diff volume and regenerate deterministically; add a test that no installed card/doc contradicts the no-limit rule.
- **Philosophy:** remove contradictory old text rather than adding another warning; no new choice rule.

## Conditional / deferred

- **C9 — H16 conditional:** `quick_validate.py` rejects `SKILL.md` frontmatter key `version` (exit 1; allowed keys include `metadata`). Both sessions used identical snapshots, so this is repo-level. Do nothing unless the owner confirms the target publisher actually uses this validator; if yes, decide between moving version into `metadata` (frontmatter still canonical) or adjusting the publishing path. Do not drop version from a canonical place casually.
- **C10 — H15 deferred:** gate/full check have no melisma consecutive-run warning; synthetic 33-note/32-underscore line passes gate exit 0 with no warning; real scores max run 4 in both (histogram A 1:79,2:5,3:6,4:8; B 1:92,2:10,4:1). Needs owner decision on limit and calibration; at most a post-write advisory, not a gate, and no observed harm in these sessions.
- **H5/H6 (`single A`) deferred:** A chorus below verse peak and 29-semitone range; B refutes both. Do not make new musical rules from one session; discuss whether post-write review should surface range/chorus register as advisory information.
- **H7 listening deferred:** `join_lines` already exists; no blind re-render/listen was done. Owner listening is the next step before any default/guidance change.
- **H13 (`single B`) note only:** `--compare` ran inside B's loop and created `compare_work.json`; no score edit followed. Consider a clearer delivery check/trace review, but do not add more agent-loop warnings.
- **H3/H8/H12 refuted:** no change. Do not force material variety, do not forbid intentional repetition, and do not rewrite instructions to stop tool thinking that is already a minority.
