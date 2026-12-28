# Open questions — session v0.8.0 (group B)

This session alone cannot answer the following. Each is listed with why it is open and the closest evidence in this package.

1. **Is the chosen tune memorable or hook-like? (R3 — listening open by design)**
   Chosen cards carry hook roles and energies up to 0.918 (`ref_145:e17`), and the worksheet offered 3 phrase candidates at every chorus line (5–8, 29–32), but card features and trace say nothing about memorability. No auditioning was performed, and the hypothesis sheet explicitly leaves "memorable" to listening.

2. **Did the anti-sameness instruction cause the second-chorus variation, or did climax/register/cohesion? (H4 — undetermined)**
   The agent varied chorus 2 (ref_145:e17 + ref_038:e62 vs ref_150:e67) and discussed variety, but never cited `SKILL.md:130` ("لا تعده حرفيًا بنفس المدد") and never ran the full check that emits `motif_repeat_unchanged`. Cause cannot be attributed.

3. **Would another model, poem, or style prompt follow the same path and make the same card choices? (R1 — not separable)**
   One model (`deepseek-v4.1-flash-free`, low), one 44-line poem, one style prompt. Model tendency vs skill wording is confounded; nothing in this session isolates either.

4. **Did the agent intend a genuine refrain return, and would carrying `motif_return_lines` into note choice change the score? (H2 — intent not established)**
   Declared returns `[1,16,22,38,42]` match an incidental 4-note pattern already present in the chosen lines; `manifest_motif_returns_entries=0`, `plan.motif_card` is treated as metadata, and the agent debated whether to claim the return at all (seq 33).

5. **What did the final Arabic delivery (seq 44, 711 text chars) say?**
   `messages.json` is metadata-only (text not stored), and the raw session is off-limits to full dump; only bounded slices were read. Delivery wording is not re-checkable from the allowed files.

6. **Counterfactuals not tested in this session:** would allowing phrase-card reuse restore the chorus/refrain return? Would adding an `Ins` melody change the outcome? Would softening the anti-sameness text change behavior? These are owner-direction items (v0.9.0 discussion); this session provides evidence only.

7. **Is the unresolved duration discrepancy consequential?**
   The agent summed 1,142 sixteenth-units (≈71.4 bars ≈ 194.7 s at 88 BPM) vs compiled 3,200 ticks = 100 bars = 272.73 s, and delivery reported 275.45 s; the agent noted it ("Maybe phrase durations got doubled? Let me not worry; duration_prior advisory") and never reconciled it. Effect on notes is unknown; no re-check followed.

8. **Would melisma placement change with different phrase cards or a different melisma budget? (H6 — refuted for this score, not settled generally)**
   Melisma is not concentrated at line ends here (last-note share 0.1126, mean relative position 0.567), but that is one score's result, not a general rule.

9. **Does the silent `Ins` reflect owner policy beyond format compliance?**
   `Ins` has 0 notes in 101 bars and no reference has `Ins` notes (skill mandates rests-only `Ins`; export doc calls later instrumental melody optional). Whether to add instrumental content is a skill/owner decision, not evidenced by this session.
