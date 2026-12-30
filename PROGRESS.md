# Progress — v0.16.0 (release prepared; merge/tag and live check pending owner)

- **Last item:** W4 validation record, version `0.16.0`, changelog, decision rows, docs index/README, next-release notes reset, archived plan; then post-upload fix W5 replaced nested `refs.zip` with `refs.jsonl.gz` (claude.ai rejected nested ZIP). OpenCode/source path unchanged.
- **Next:** owner live claude.ai upload/smoke check on the rebuilt `lahn.zip`; owner approval to merge `release/v0.16.0` into `main` and tag `v0.16.0`.
- **Suite:** final post-fix `tests` 62 OK (106.0 s), `scripts` 175 OK / 1 skipped (448.8 s); focused `tests/test_install.py` 13 OK, `scripts/test_compressed_layout.py` 11 OK; validation 18/18 commands and 11/11 work files byte-identical; plain OpenCode install still 382 files matching source.
- **Open questions:** live claude.ai support unverified until owner upload/run of the new package; copy_guard policy and `start_midi` reason location remain open from v0.15.0.
- **Plan:** archived at `docs/archive/PLAN-v0.16.0.md`; report at `reports/v016_validation.md`; package copy at `/tmp/opencode/lahn-v0.16.0.zip`.
