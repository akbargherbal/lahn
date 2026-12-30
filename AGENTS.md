# AGENTS.md

## Top goal and required reading

- Read `docs/skill-philosophy.md` at the start of every session. It is the unofficial benchmark for the skill: the analogies and goals that explain why we build this way.
- Use `docs/قائمة-فحص-الفلسفة.md` to review a session against that philosophy and rank fixes.
- Any suggestion, plan or change must agree with the goals in `docs/skill-philosophy.md`. If it contradicts them, give a clear reason backed by evidence (session data, tests or owner listening); do not quietly drift from them.
- v0.15.0 is the current project quality checkpoint. Keep its winning behavior. It preserves the v0.6.0 checkpoint (owner trial 7.5–8/10); do not weaken or remove phrase-first material, scale-aware mapping, the structural gate, or the separation of post-write review without evidence and owner approval.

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
