# Validation record — v1.0.0

**Date:** 2027-01-01 · **Branch:** `release/1.0.0` · **Base:** `main` at `616eaa5` (v0.19.0).

**Owner request:** record v0.19.0 as the non-regression stop point, promote the version to 1.0.0, clean stale docs, and remove personal/sensitive details and absolute local paths from tracked files. Record next goals only (quality past 9/10 via finetuning; reduce ~25k–40k tokens per generated score).

## What changed

- **Stop point and version 1.0.0:** `SKILL.md` metadata is `1.0.0`; `CHANGELOG.md` records v1.0.0; `docs/skill-philosophy.md` §13 records v0.19.0 as the non-regression floor (future releases may not roll it back or return to 0.x; v0.15.0 and v0.6.0 remain checkpoints inside it); current-status lines in `README.md`, `docs/README.md`, `docs/data-inventory.md`, `docs/DECISIONS.md`, `PROGRESS.md`, and `docs/ملاحظات-الإصدار-القادم.md` say 1.0.0 and v0.19.0 without stale v0.15.0/v0.17.0 current labels.
- **Next goals recorded only:** finetuning quality past 9/10 and reducing cost from ~25k–40k tokens per generated score; not implemented.
- **Private detail and path cleanup:** owner email replaced with “ask the owner”; real GCS bucket name replaced with `gs://<bucket>` plus an ask-the-owner note; absolute local home and notebook-root paths replaced with relative or generic references across docs, reports, studies, scripts, metadata, data, and database files. Historical JSON/JSONL remain valid; the enriched dataset pickle (`audio_uri`, `alignment_uris`) and SQLite track source path were scrubbed and verified loadable.
- **New guards:** `tests/test_skill_docs.py` checks version/stop point/next goals and fails if tracked files (including binary files) contain the email, real bucket name, or absolute home/notebook-root prefixes (`git grep -a`).

## Boundaries preserved

- No change to code behavior, bank, refs content, thresholds, structural gate, music logic, phrase-first material, optional instrument, accompaniment-under-vocals constraint, `join_lines`, YuE2 output, or plain OpenCode / compressed claude.ai export layouts.
- No instrument quota, musical-quality gate, or hand-tuned score. GitHub repository URLs and model identifiers were kept as repository/model references, not private owner details.

## Suites on final release docs

- `python3 -m unittest tests.test_skill_docs` → **35 OK** (1.5 s)
- `python3 -m unittest discover -s tests -p 'test_*.py'` → **68 OK** (43.6 s, rerun after binary cleanup)
- `python3 -m unittest discover -s scripts -p 'test_*.py'` → **179 OK** (168.5 s, rerun after binary cleanup)
- Export smoke: `bash install.sh --project /tmp/opencode/lahn_v100_proj` built the plain install with 382 files; `bash install.sh --claude --out /tmp/opencode/lahn_v100.zip` built the compressed package with 29 files, 354 refs, 7.5 MB archive, and `SKILL.md` at version 1.0.0. The compressed `refs.jsonl.gz` contains no email, real bucket name, or absolute local path prefix. Full layout/parity tests passed inside the two suites above (`tests/test_install.py`, `scripts/test_compressed_layout.py`).

## Release state

- Version bumped 0.19.0 → 1.0.0 in `SKILL.md`; `CHANGELOG.md`, `README.md`, `docs/README.md`, `docs/data-inventory.md`, `docs/skill-philosophy.md`, `docs/DECISIONS.md`, `PROGRESS.md`, and `docs/ملاحظات-الإصدار-القادم.md` updated; plan archived at `docs/archive/PLAN-v1.0.0.md`.
- `release/1.0.0` merged into `main` (fast-forward); tag `v1.0.0` and `main` pushed to GitHub; a follow-up binary-cleanup commit on `main` was tagged `v1.0.0` and pushed; working branch `main`.
