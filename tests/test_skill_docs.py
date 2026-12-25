import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent


class SkillDocsTest(unittest.TestCase):
    def test_input_contract_terms(self):
        text = (BASE / "SKILL.md").read_text(encoding="utf-8")
        required = [
            "الوسوم المربعة",
            "الأسطر المكررة",
            "سكتات كاملة فقط",
            "abclib.syllabify",
            "1–4 مازورات لكل مجموعة صوت",
            "قبل أول سطر من كل قسم",
            "--maqam \"{MAQAM}\"",
            "سيمفونيك ميتال",
            "التحذيرات ليست هدف صفر",
            "لمجرد تحريك رقم إحصائي",
            "--by-line",
            "line_helper.py",
        ]
        for phrase in required:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_check_command_passes_maqam(self):
        text = (BASE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn('check.py" work.abc --compact --maqam "{MAQAM}"', text)
        self.assertIn('check.py" score.abc --compact --maqam "{MAQAM}"', text)

    def test_export_doc_states_contract(self):
        text = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        for phrase in ["عقد المدخلات", "سكتات كاملة فقط", "تعليقات الأصل", "Z|"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
