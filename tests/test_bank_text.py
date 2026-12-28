#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the v0.10.0 phrase-cap text cleanup and deterministic bank migration."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

OLD_AH = "اقتبس 1–3 مقتطفات كحد أقصى للسكور ولا تستعمله حرفيًا"
NEW_AH = ("اقتبس المقتطف وحدةً كاملة بلا حد عددي للسكور وكيّفه "
          "وأعد كتابة كلماته بأمانة، والنسخ يُفحص بعد الكتابة")
OLD_CMT = "% مقتطف لحني من طبقة A للتكييف المحدود (1–3 مقتطفات/سكور، لا نسخ حرفي طويل)"
NEW_CMT = "% مقتطف لحني من طبقة A للتكييف (وحدة كاملة بلا حد لكل سكور، لا نسخ حرفي طويل)"

STALE_PATTERNS = (
    "1–3 مقتطفات", "1–3/سكور", "محدود 1–3",
    "1-3 مقتطفات", "1-3/سكور",
)

INSTALLED_DOCS = (
    "SKILL.md",
    "bank/README.md",
    "docs/skill-philosophy.md",
    "docs/المكتبي-والاسترجاع.md",
    "docs/منهج-التكييف-والبنك.md",
    "docs/خطة-تصدير-YuE2-والتحقق.md",
    "docs/مثال-كامل.md",
    "docs/الفاحص-والعتبات.md",
    "refs/README.md",
)


class BankTextTest(unittest.TestCase):
    def test_sources_and_installed_docs_have_no_stale_phrase_cap(self):
        paths = list(INSTALLED_DOCS) + ["scripts/retrieve.py", "scripts/bank.py"]
        for rel in paths:
            text = (BASE / rel).read_text(encoding="utf-8")
            for stale in STALE_PATTERNS:
                with self.subTest(path=rel, stale=stale):
                    self.assertNotIn(stale, text)
        retrieve = (BASE / "scripts/retrieve.py").read_text(encoding="utf-8")
        self.assertIn("المقتطف وحدة كاملة بلا حد لكل سكور", retrieve)
        bank_py = (BASE / "scripts/bank.py").read_text(encoding="utf-8")
        self.assertIn(NEW_AH, bank_py)
        self.assertIn(NEW_CMT, bank_py)
        self.assertIn("usage_limit_per_score", bank_py)
        self.assertIn("وحدة كاملة بلا حد لكل سكور", bank_py)

    def test_bank_cards_have_only_intended_phrase_text_migration(self):
        expected = {
            "bank/cards.jsonl": (9204, True),
            "bank/cards_c.jsonl": (5626, False),
        }
        for rel, (expected_phrase_count, has_comment) in expected.items():
            raw = (BASE / rel).read_bytes()
            for stale in (OLD_AH, OLD_CMT if has_comment else OLD_AH):
                with self.subTest(path=rel, stale=stale):
                    self.assertNotIn(stale.encode("utf-8"), raw)
            text = raw.decode("utf-8")
            self.assertIn(NEW_AH, text)
            if has_comment:
                self.assertIn(NEW_CMT, text)
            phrase_count = 0
            with (BASE / rel).open(encoding="utf-8") as fh:
                for line in fh:
                    if '"unit_type": "phrase"' not in line:
                        continue
                    phrase_count += 1
                    card = json.loads(line)
                    self.assertEqual(card["unit_type"], "phrase")
                    self.assertEqual(card["adaptation_handles"][3], NEW_AH)
                    self.assertEqual(card["adaptation_handles"][:3],
                                     [
                                         "غيّر الطبقة/المفتاح وأعد توزيع المقاطع على النغمات",
                                         "عدّل أول وآخر نوتة وأضف/أزل ربطات وسكتات",
                                         "أدخل أو أخرج مليسما على مقطع مناسب",
                                     ])
                    self.assertEqual(card["adaptation_handles"][4],
                                     "بدّل القفلة وبعض خطوات الوسط مع حفظ الكلمات والأسطر")
                    self.assertIn("usage_limit_per_score", card)
                    if has_comment:
                        self.assertEqual(card["excerpt"].count(NEW_CMT), 1)
                        self.assertNotIn(OLD_CMT, card["excerpt"])
                    else:
                        self.assertNotIn("excerpt", card)
            self.assertEqual(phrase_count, expected_phrase_count)


if __name__ == "__main__":
    unittest.main()
