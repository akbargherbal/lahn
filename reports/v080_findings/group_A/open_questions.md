# Open questions — session v0.8.0 (ses_d46d31b2affdgGdEyLibaNW6cy)

Concise list of what this single session cannot answer. Scope: one model (`deepseek-v4.1-flash-free`, variant low), one 44-line poem (Ajam/symphonic-metal style), one run; no listening; no counterfactual runs; no other session, score, or group in scope.

1. Is the score memorable / hook-like? (R3, open by design) Hook cards were offered for refrain lines — line 5: ref_039:e04 0.861 and ref_041:e61 0.835 vs chosen ref_038:e19 0.833 (role verse) — but "memorable" requires auditioning; no listening was done or permitted here.
2. Would allowing phrase-card reuse change the refrain/chorus identity? The code blocks reusing a card's segments (seq 28 exit 1); the agent conceded (seq 29) and used different cards + parts (seqs 34–35). Whether a returned chorus melody would improve cohesion is untested.
3. Does the cadence scale-map gap (M1) recur beyond this case? One observed case: D major, line 8 yt_cd:00015 yielded C natural (seqs 58–60), fixed by switching to yt_cd:00013. Scope to other keys/inputs is unknown.
4. Would a full musical review change delivery? The agent read the whole score structurally (seqs 38, 49, 51) and fixed one out-of-scale note (seqs 60–62) but ran no review.py/full check (artifact H7: 0 calls); a review's possible verdict is unknown.
5. Is context compaction (seq 47, peak 169,313 → 109,654 tokens) linked to late rework? Compaction precedes the motif/provenance scan and cadence fix (seqs 48–63); only temporal proximity is shown, not causation.
6. Why was climax_line 27 declared while global max MIDI 76 is at lines 8 and 30? The agent calls it a conscious narrative/metadata choice (seq 27); deeper intent cannot be established from the trace.
7. Do results generalize to other models, inputs, or sessions? One session only; no generalization is supported.
8. Is silent Ins (0 notes / 98 rest bars) acceptable to the owner, and should an instrumental intro exist? Skill-compliant in this session (H8); flagged as a separate owner decision, not agent failure.
9. Would removing line-end orphan tails (16 bars, 23.39% trailing padding) or allowing cross-line ties change drive? Mechanical artifact (H5); counterfactual not tested.
10. What would review.py/--compare report beyond the four advisory codes already present? The agent never ran a full check (H7); unknown.
