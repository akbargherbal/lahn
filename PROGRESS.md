# Progress — v0.17.0 (in progress)

- **Last item:** W1 — seeded deterministic diversification (tie-break only) + own-poem ref exclusion in `plan_worksheet.py`; seed in header/`--seed`, `header.excluded_refs` recorded, refs read via `RefReader` (plain or `refs.jsonl.gz`), tests and docs updated.
- **Next:** W2 — unified modal key parsing/mapping in `abclib.py` and `yue2_export.py` (`D Kurd` → `Dm`, `D Ajam` → `D`), full `K:` preservation, sidecar remap, focused tests/docs.
- **Suite:** focused worksheet tests OK (full `scripts/test_plan_worksheet.py` ran 39 with one corrected test expectation; targeted 4 OK); full suites pending.
- **Open questions:** usage ledger/`--ledger` worksheet wiring out of scope; owner/production-line `copy_guard` and `start_midi` reason questions unchanged.
- **Plan:** `docs/archive/PLAN-v0.17.0.md`.
