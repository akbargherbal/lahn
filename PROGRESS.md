# Progress — v0.17.0 (in progress)

- **Last item:** W2 — unified modal key parsing/mapping in `abclib.py` (`parse_key_scale`, `_SCALE_MODES`, `key_alternations`, `normalize_key_field`, full `K:` in `read_abc`/`card_source_key`) and `yue2_export.native_key`; `D Kurd`/`D Nahawand`/`D Hijaz`/`Dphr` → minor, `D Ajam` → major; sidecar remap; tests/docs updated.
- **Next:** W3 — anonymize worked-example real card IDs with placeholders and doc guards; update tests via internal mapping fixture.
- **Suite:** `scripts/test_yue2.py` 66/66 PASS; focused modal compile test OK; focused worksheet tests OK; full suites pending.
- **Open questions:** usage ledger/`--ledger` worksheet wiring out of scope; owner/production-line `copy_guard` and `start_midi` reason questions unchanged.
- **Plan:** `docs/archive/PLAN-v0.17.0.md`.
