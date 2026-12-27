# AGENTS.md

## Top goal and required reading

- Read `docs/skill-philosophy.md` at the start of every session. It is the unofficial benchmark for the skill: the analogies and goals that explain why we build this way.
- Use `docs/قائمة-فحص-الفلسفة.md` to review a session against that philosophy and rank fixes.
- Any suggestion, plan or change must agree with the goals in `docs/skill-philosophy.md`. If it contradicts them, give a clear reason backed by evidence (session data, tests or owner listening); do not quietly drift from them.
- v0.6.0 is the project quality checkpoint (owner trial 7.5–8/10). Keep its winning behavior. Do not weaken or remove phrase-first material, scale-aware mapping, the structural gate, or the separation of post-write review without evidence and owner approval.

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
