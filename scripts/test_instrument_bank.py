import json
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))

import abclib  # noqa: E402
import instrument_bank as IB  # noqa: E402


def make_abc(ins_blocks: list[str], vocal_blocks: list[str], *,
             labels: list[str] | None = None, chords: str = "") -> str:
    """يبني ABC أصليًا صالحًا (Vocal + Ins) لمازورات متساوية في كل مجموعة."""
    assert len(ins_blocks) == len(vocal_blocks)
    labels = labels or [f"sec{i + 1}" for i in range(len(ins_blocks))]
    lines = [
        "X:1",
        "T:",
        "M:4/4",
        "L:1/32",
        "Q:1/4=120",
        'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"',
        'V: Ins clef=treble name="Ins Melody" snm="Inst."',
        "K:C",
    ]
    for label, ins, voc in zip(labels, ins_blocks, vocal_blocks):
        lines.extend([
            f"% {label}",
            "V: Vocal",
            f"{chords}{voc}",
            "V: Ins",
            ins,
        ])
    return "\n".join(lines) + "\n"


# مجموعات من مازورتين: مقدمة (Ins فعّال)، مقطع (غناء)، فاصل (Ins فعّال)،
# مقطع ثانٍ (غناء)، جواب (غناء + Ins)، سكتة فاصلة، خاتمة (Ins فعّال).
ACTIVE = "C8 D8 E8 F8|G16 z16|"
ACTIVE2 = "E8 F8 G8 A8|B16 z16|"
VOCAL = "C8 D8 E8 F8|G16 z16|"
REST = "z32|z32|"

GOOD_ABC = make_abc(
    ins_blocks=[ACTIVE, REST, ACTIVE2, REST, ACTIVE, REST, ACTIVE2],
    vocal_blocks=["Z2|", VOCAL, "Z2|", VOCAL, VOCAL, "Z2|", "Z2|"],
    labels=["intro", "verse", "interlude", "verse2", "verse3", "gap", "outro"],
)

CHORD_ABC = make_abc(
    ins_blocks=[ACTIVE, REST, ACTIVE2, REST, ACTIVE, REST, ACTIVE2],
    vocal_blocks=["Z2|", VOCAL, "Z2|", VOCAL, VOCAL, "Z2|", "Z2|"],
    labels=["intro", "verse", "interlude", "verse2", "verse3", "gap", "outro"],
    chords='"C:min"',
)

REST_INS_ABC = make_abc(
    ins_blocks=["Z2|", "Z2|"],
    vocal_blocks=[VOCAL, VOCAL],
    labels=["verse", "verse"],
)


class InstrumentBankTest(unittest.TestCase):
    def _tracks(self, abc: str, tier: str = "A", ref: str = "ref_001") -> list[dict]:
        return [{
            "tier": tier, "ref": ref, "source_track_id": "track-1",
            "pkl_row": 0 if tier == "A" else None,
            "video_id": None if tier == "A" else "vid1",
            "title": "t", "artist": "a", "abc": abc,
        }]

    def test_extracts_complete_phrases_and_roles(self):
        cands, stats = IB.extract_candidates(self._tracks(GOOD_ABC))
        self.assertEqual(stats["tracks_ok"], 1)
        self.assertEqual(stats["rejections"], {})
        self.assertTrue(cands)
        roles = {c["features"]["role"] for c in cands}
        # كل دور من الأدوار الأربعة متوفر في النص الصناعي
        self.assertEqual(roles, {"intro", "interlude", "answer", "outro"})
        for c in cands:
            self.assertIn(c["features"]["role"], IB.ROLES)
            self.assertGreaterEqual(c["n_bars"], 1)
            self.assertLessEqual(c["n_bars"], 4)
            self.assertNotIn('"', c["excerpt"])
            self.assertNotIn("\nw:", c["excerpt"])
            p = abclib.read_abc(c["excerpt"], strict=True, require_lyrics=False)
            self.assertTrue(p["ok"], p["errors"])
            self.assertEqual(len(p["bars"]), c["n_bars"])
            self.assertEqual(p["n_notes"], c["features"]["n_notes"])
            self.assertGreater(p["n_notes"], 0)
            self.assertGreaterEqual(c["features"]["rest_share"], 0.0)
            self.assertLessEqual(c["features"]["rest_share"], 1.0)
            self.assertEqual(c["validation"]["ok"], True)
            self.assertEqual(c["validation"]["chords"], 0)

    def test_balanced_split_of_long_runs(self):
        self.assertEqual(IB._split_run(1), [1])
        self.assertEqual(IB._split_run(4), [4])
        self.assertEqual(sorted(IB._split_run(5)), [2, 3])
        self.assertEqual(IB._split_run(6), [3, 3])
        self.assertEqual(IB._split_run(9), [3, 3, 3])
        self.assertEqual(sorted(IB._split_run(10)), [3, 3, 4])
        for n in range(5, 20):
            self.assertTrue(all(1 <= x <= 4 for x in IB._split_run(n)))
            self.assertEqual(sum(IB._split_run(n)), n)

    def test_c_chords_are_stripped_safely(self):
        cleaned = IB._clean_c_abc(CHORD_ABC)
        self.assertIn('V: Vocal clef=treble name="Vocal Melody" snm="Vocal"', cleaned)
        self.assertNotIn('"C:min"', cleaned)
        cands, stats = IB.extract_candidates(self._tracks(CHORD_ABC, tier="C", ref="yt_vid1"))
        self.assertEqual(stats["tracks_ok"], 1)
        self.assertEqual(stats["rejections"], {})
        self.assertTrue(cands)
        self.assertTrue(all(c["tier"] == "C" for c in cands))

    def test_duplicate_phrases_collapse_and_keep_sources(self):
        tracks = [
            {**self._tracks(GOOD_ABC, ref="ref_001")[0]},
            {**self._tracks(GOOD_ABC, ref="ref_002")[0],
             "source_track_id": "track-2", "pkl_row": 1},
        ]
        cands, _ = IB.extract_candidates(tracks)
        cards, stats = IB.dedupe_candidates(cands)
        self.assertGreater(stats["duplicate_groups"], 0)
        self.assertGreater(stats["deduped_away"], 0)
        self.assertTrue(all(c["card"]["occurrences"] == 2 for c in cards))
        self.assertTrue(all(c["card"]["n_refs"] == 2 for c in cards))
        for it in cards:
            self.assertEqual(len(it["card"]["sources"]), 2)
            self.assertEqual(len(it["detailed"]["examples"]), 2)
            self.assertEqual({e["ref"] for e in it["detailed"]["examples"]},
                             {"ref_001", "ref_002"})

    def test_deterministic_output_and_ids(self):
        tracks = self._tracks(GOOD_ABC)
        a, _ = IB.extract_candidates(tracks)
        b, _ = IB.extract_candidates(tracks)
        self.assertEqual(json.dumps(a, ensure_ascii=False, sort_keys=True),
                         json.dumps(b, ensure_ascii=False, sort_keys=True))
        ca, _ = IB.dedupe_candidates(a)
        cb, _ = IB.dedupe_candidates(b)
        self.assertEqual([x["card"]["id"] for x in ca], [x["card"]["id"] for x in cb])
        ids = [x["card"]["id"] for x in ca]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(i.startswith("ip:ref_001:") for i in ids))

    def test_empty_or_invalid_inputs_rejected(self):
        cands, stats = IB.extract_candidates(self._tracks(REST_INS_ABC))
        self.assertEqual(cands, [])
        self.assertGreaterEqual(stats["rejections"].get("no_ins_notes", 0), 1)
        bad = [{"tier": "A", "ref": "ref_001", "source_track_id": "bad",
                "pkl_row": 0, "video_id": None, "abc": "not abc"}]
        cands2, stats2 = IB.extract_candidates(bad)
        self.assertEqual(cands2, [])
        self.assertEqual(stats2["tracks_ok"], 0)
        self.assertGreaterEqual(stats2["rejections"].get("parse_error", 0), 1)
        _, validation, why = IB._validate_excerpt(
            "X:1\nT:x\nM:4/4\nL:1/32\nQ:1/4=120\nK:C\n\"C\"C32|\n", [], {})
        self.assertIsNone(validation)
        self.assertTrue(why)

    def test_validate_rejects_wrong_events(self):
        cands, _ = IB.extract_candidates(self._tracks(GOOD_ABC))
        c = cands[0]
        _, validation, why = IB._validate_excerpt(
            c["excerpt"], [{"start": 0, "dur": 1, "midi": 0}],
            {"meter": c["features"]["meter"], "key": c["features"]["key"],
             "bpm": c["features"]["bpm"], "total_ticks": c["n_bars"] * 32,
             "n_bars": c["n_bars"]})
        self.assertIsNone(validation)
        self.assertIn("events_mismatch", why)

    def test_main_fixture_writes_only_instrument_outputs(self):
        try:
            import pandas as pd
        except Exception:  # noqa: BLE001
            self.skipTest("pandas needed to unpickle tier A pkl")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            pkl = root / "a.pkl"
            pd.DataFrame([
                {"track_id": "track-1", "ABC_SCORE": GOOD_ABC},
            ]).to_pickle(pkl)
            shards = root / "shards"
            shards.mkdir()
            (shards / "shard-01.json").write_text(json.dumps({
                "tracks": [{
                    "track_id": "YT500/shard-01/0001_vid1", "video_id": "vid1",
                    "title": "t", "artist": "a", "transcribe_status": "ok",
                    "abc": CHORD_ABC,
                }]
            }), encoding="utf-8")
            bank = root / "bank"
            bank.mkdir()
            sentinel = bank / "cards.jsonl"
            sentinel.write_text("sentinel\n", encoding="utf-8")
            sample = root / "sample.md"
            rc = IB.main([
                "--pkl", str(pkl), "--shards", str(shards),
                "--bank-dir", str(bank), "--sample", str(sample),
            ])
            self.assertEqual(rc, 0)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "sentinel\n")
            self.assertEqual(sorted(p.name for p in bank.iterdir()),
                             ["cards.jsonl", "instrument_bank_report.json",
                              "instrument_cards.jsonl", "instrument_phrases.jsonl"])
            report = json.loads((bank / "instrument_bank_report.json").read_text(encoding="utf-8"))
            self.assertGreater(report["by_tier"]["A"], 0)
            self.assertGreater(report["by_tier"]["C"], 0)
            md = sample.read_text(encoding="utf-8")
            self.assertIn("| A |", md)
            self.assertIn("| C |", md)
            cards = [json.loads(l) for l in (bank / "instrument_cards.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertTrue(cards)
            for c in cards:
                self.assertEqual(c["unit_type"], "instrument_phrase")
                self.assertIn(c["tier"], ("A", "C"))
                self.assertTrue(abclib.read_abc(c["excerpt"], strict=True, require_lyrics=False)["ok"])

    def test_missing_shards_fails(self):
        with tempfile.TemporaryDirectory() as td:
            rc = IB.main([
                "--pkl", str(BASE / "data" / "177_abc_lyrics_dataset_enriched.pkl"),
                "--shards", str(Path(td) / "missing"),
                "--bank-dir", td, "--sample", str(Path(td) / "s.md"),
            ])
            self.assertEqual(rc, 2)
            self.assertFalse((Path(td) / "instrument_cards.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
