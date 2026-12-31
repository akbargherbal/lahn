# Progress — study/im-qais-kurd-01

- **Last item:** W3 **kept** — worksheet now shows each instrument card's `trailing_rest_16` (`tr=`/`ans_tr=`) and one handover note pointing to a card with `tr>0` or existing `entry_rest_16>0` on the next sung line; no compile/schema change, no new rule. Two repeats on `deepseek/deepseek-flash` both had **0/4 cut transitions** (gaps `[2,2,2,4]` and `[2,2,2,2]`, using both handover paths); paired `main` control on the same provider kept both cuts (`gap_16=[0,0]`, `entry_rest_16=[0,0]`). Detail: `studies/im_qais_kurd_01/experiments/w3_handover.md`. Instrument share 14.29%/13.10%; longest vocal-only 32/43 bars, so density work remains.
- **Next:** W4 — expose varied same-track answer lengths in the worksheet instead of one shortest default; replay and compare answer length/position and distribution.
- **Suite:** `tests` 64 OK (127.2 s); `test_skill_docs.py` 31 OK (7.8 s); `scripts` 178 OK, 1 skipped (526.5 s).
- **Plan:** `docs/PLAN-study-im-qais-kurd-01.md`.
- **Open questions:** none for W3; owner listening comes after experiments. The free OpenCode model hit its usage limit on 2026-12-31, so W3 and its paired control used `deepseek/deepseek-flash`; record the provider if future runs use the free model again. Run-to-run variation remains large (3–5 blocks, longest vocal-only 32–44 bars).
