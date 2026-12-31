# AGENTS.md

## Top goal and required reading

- Read `docs/skill-philosophy.md` at the start of every session. It is the unofficial benchmark for the skill: the analogies and goals that explain why we build this way.
- Use `docs/قائمة-فحص-الفلسفة.md` to review a session against that philosophy and rank fixes.
- Any suggestion, plan or change must agree with the goals in `docs/skill-philosophy.md`. If it contradicts them, give a clear reason backed by evidence (session data, tests or owner listening); do not quietly drift from them.
- v0.15.0 is the current project quality checkpoint. Keep its winning behavior. It preserves the v0.6.0 checkpoint (owner trial 7.5–8/10); do not weaken or remove phrase-first material, scale-aware mapping, the structural gate, or the separation of post-write review without evidence and owner approval.

## Study record: just-in-time skill repair (`im_qais_kurd_01`, released in v0.18.0)

The `study/im-qais-kurd-01` experiment is finished and merged into `main` as v0.18.0. Its plan is archived at `docs/archive/PLAN-v0.18.0.md`; keep its evidence and keep/revert decisions.

- Work on a separate study branch for v0.19 (for example `study/v0.19-vision`) created from `main`; keep `main` clean at v0.18.0. Do not merge or release without owner approval.
- Start v0.19 planning from `docs/ملاحظات-الإصدار-القادم.md` and the completed listening answers Q1–Q12 in `studies/im_qais_kurd_01/listening_questions_after_real_generation.md`. Ask the owner one question at a time when new listening feedback is needed; do not bundle questions.
- Use `im_qais_kurd_01` as the study case when testing v0.19 ideas. Use the skill the way an ordinary agent will; do not hand-compose or hand-tune its score, notes, durations, or choices to make a check pass.
- Change one cause at a time. State the hypothesis, baseline measure, smallest change, and pass/fail rule before editing. Run focused tests, replay the case, compare the same measures, and record exact evidence before deciding.
- Keep only a change with measured benefit and no regression. Revert a change that gives no useful effect, adds complexity without evidence, or causes regression. Do not keep unused code "for later".
- Separate deterministic tool behavior from stochastic agent behavior. One run is not proof; repeat borderline results and record the model, prompt, settings, time, and tool usage.
- Preserve the v0.15.0 and v0.17.0 checkpoints, instrument optionality, the structural gate, YuE2 output, and both plain/compressed export layouts. Keep the v0.18.0 scope: do not change the bank, add instrument quotas, add musical-quality gates, or open accompaniment under vocals (constraint 3) without a new owner decision and plan.
- If a push fails, keep committing and save a local bundle. Leave no stray processes.
- Stop for the owner only when a decision cannot be settled by the experiment, or when owner listening is needed.

## Exports: OpenCode vs claude.ai

- The source repository keeps the bank and refs plain and unchanged. Do not compress the source bank to satisfy claude.ai.
- `install.sh --project` and `--global` are the OpenCode exports: they install the plain runtime files exactly as in v0.15.0 (plain `bank/*.jsonl` and individual `refs/ref_*.abc` / `refs/ref_*.json`).
- `install.sh --claude` is a separate upload package (`lahn.zip`) for claude.ai. It compresses `cards.jsonl`, `cards_c.jsonl`, and `instrument_cards.jsonl` as `.gz`, and stores only the runtime refs (`ref_*.abc` and `ref_*.json`) in one gzip JSONL data file `refs.jsonl.gz`. This is needed because claude.ai rejects uploads over 30MB uncompressed, more than 200 files, or any ZIP inside the package (a nested `refs.zip` was rejected on upload).
- Scripts support both layouts through shared readers: read the plain file or directory when present; otherwise read the compressed form. Do not change music logic, data content, or tool output for either export.
- When changing bank/ref readers, install packaging, or docs, keep both exports working and aligned. Test the plain OpenCode install and the compressed-only Claude package and compare their tool outputs.

## How to talk to the owner

- Use plain English: short sentences, everyday words, no jargon. Explain a needed term in the same sentence.
- One idea at a time. Do not bundle questions.
- The owner is not a musician. Translate music terms into plain process or ear terms.
- Keep answers short enough to read on a phone. Summarize anything longer.
- The test: the owner should never have to ask what a sentence means.

## Plans

- Write every plan, including docs-only plans, in the shape of `docs/PLAN.example.md`.
- Keep its housekeeping section and follow it while you carry out the plan.

## Shell commands

- Give network commands a timeout shorter than the tool timeout: `GIT_TERMINAL_PROMPT=0 timeout 90s git push origin <branch>`.
- Never run `git push` or `git fetch` in the background. Use background mode only for servers and other long-running processes.
- If a command moves to the background, check it, and kill it if it is stuck. Leave no stray shells when the turn ends.

## Before you push

- After finishing a plan, merge it into the main branch (`main`) before pushing or releasing.
- Before any release, read `SKILL.md` top to bottom as a fresh reader. It must read as one clear instruction set, not a patch history or a log. Fix overlaps by rewriting, not by stacking another patch.
- Reread every doc you changed in this session, top to bottom. A clean diff is not proof.
- Fix **rot** (old text beside new), **contradiction** (two sentences that cannot both be true) and **confusion** (a sentence the owner would ask about).
- Replace old text; never add a second version.
- If a fix changes a settled decision, say so in your reply and add a row to the decision log.
