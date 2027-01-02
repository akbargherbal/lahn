import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))

import plan_assemble as A  # noqa: E402
import plan_compile as P  # noqa: E402
import plan_scaffold as S  # noqa: E402
import verify_provenance as V  # noqa: E402


PLACEHOLDER_CARDS = {
    "P1": "ref_001:e01",
    "P2": "ref_012:e08",
    "P3": "ref_016:e04",
    "P4": "ref_002:e02",
    "P5": "ref_009:e68",
    "P6": "ref_011:e10",
    "P7": "ref_005:e65",
    "P8": "ref_004:e02",
    "P9": "ref_014:e01",
    "P10": "ref_007:e74",
    "P11": "ref_003:e29",
    "I1": "ip:ref_004:001",
    "I2": "ip:ref_001:005",
    "I3": "ip:ref_003:004",
    "I4": "ip:ref_001:023",
}
REAL_TO_PLACEHOLDER = {v: k for k, v in PLACEHOLDER_CARDS.items()}
_REAL_ID_RE = re.compile(
    r"(?:bp:ref_\d+|ct:ref_\d+:L\d+|ip:ref_\d+:\d+|ref_\d+(?::[A-Za-z0-9_]+)?|"
    r"rt:\d{5}|mt:\d{5}|cd:\d{5}|ml:\d{5}|br:\d+)")


def _expand_placeholders(choices):
    out = json.loads(json.dumps(choices, ensure_ascii=False))
    for block in out.get("instrument") or []:
        card = block.get("card")
        if card in PLACEHOLDER_CARDS:
            block["card"] = PLACEHOLDER_CARDS[card]
    for line in out.get("lines") or []:
        phrase = line.get("phrase")
        if isinstance(phrase, dict) and phrase.get("card") in PLACEHOLDER_CARDS:
            phrase["card"] = PLACEHOLDER_CARDS[phrase["card"]]
    return out


def _assert_placeholder_choices(test, choices):
    for block in choices.get("instrument") or []:
        with test.subTest(instrument=block.get("card")):
            test.assertIn(block.get("card"), PLACEHOLDER_CARDS)
    for line in choices.get("lines") or []:
        card = (line.get("phrase") or {}).get("card")
        with test.subTest(line=line.get("line"), card=card):
            test.assertIn(card, PLACEHOLDER_CARDS)


def _anonymize_brief(brief):
    out = json.loads(json.dumps(brief, ensure_ascii=False))
    inst = out.get("instrument")
    if isinstance(inst, dict):
        for block in inst.get("blocks") or []:
            card = block.get("card")
            if card in REAL_TO_PLACEHOLDER:
                block["card"] = REAL_TO_PLACEHOLDER[card]
    return out


def _real_id_hits(text):
    hits = []
    for m in _REAL_ID_RE.finditer(text):
        if text[m.end():m.end() + 1] == "…":
            continue
        hits.append(m.group(0))
    return hits


V013_DEV_DOCS = (
    "bank/README.md",
    "docs/skill-philosophy.md",
    "docs/المكتبي-والاسترجاع.md",
    "docs/منهج-التكييف-والبنك.md",
    "docs/خطة-تصدير-YuE2-والتحقق.md",
    "docs/مثال-كامل.md",
    "docs/الفاحص-والعتبات.md",
    "refs/README.md",
)

V014_PRODUCTION_DOCS = (
    "SKILL.md",
    "docs/skill/دليل-الكتابة.md",
    "docs/skill/مرجع-الأدوات.md",
    "docs/skill/بطاقات-البنك.md",
    "docs/skill/مثال-كامل.md",
)

V014_DEV_META_PATTERNS = (
    "checkpoint",
    "محطة التوقف",
    "skill-philosophy",
    "فلسفة المهارة",
    "الميزان غير الرسمي",
    "المستودع",
    "مستودع",
    "اختبارات",
    "unittest",
    "pytest",
    "tests/",
    "reports/",
    "AGENTS.md",
    "bank/README.md",
    "refs/README.md",
    "scripts/bank.py",
    "scripts/intake.py",
    "scripts/instrument_bank.py",
    "docs/الفاحص-والعتبات.md",
    "docs/منهج-التكييف-والبنك.md",
    "docs/المكتبي-والاسترجاع.md",
    "docs/خطة-تصدير-YuE2-والتحقق.md",
    "docs/مثال-كامل.md",
    "فرضية",
    "فرضيات",
    "تجربة",
    "تجارب",
    "قائمة فحص",
    "خطة الإصلاح",
    "أولويات إصلاح",
    "أي اقتراح أو تغيير",
    "مرجع الحكم",
    "python3 scripts/bank.py",
    "python3 scripts/intake.py",
)

V013_FORBIDDEN_PATTERNS = (
    "role_fit",
    "spacious_max",
    "ornament_min",
    "strong_min",
    "calm_max",
    "build_menu.py",
    "جمال خفي",
    "جمالي خفي",
    "ترشيح خفي",
    "اختيار خفي",
    "تصفية خفية",
    "عتبة خفية",
    "وزن خفي",
    "استخدم الآلة دائمًا",
    "استعمل الآلة دائمًا",
    "يجب استخدام الآلة",
    "ألزم إعادة",
    "إعادة إلزامية",
    "يجب إعادة استعمال البطاقة",
    "اختر الفسيح دائمًا",
    "اختر البطاقة الفسيحة",
    "must use instrument",
    "always use the instrument",
    "always choose spacious",
    "force_reuse",
    "forced_instrument",
    "forced_reuse",
)


def _v013_doc_violations(text):
    low = text.lower()
    return [pattern for pattern in V013_FORBIDDEN_PATTERNS
            if pattern.lower() in low]


OLD_EXAMPLE_STRINGS = (
    "يا أيها المغتابنا",
    "المغتابنا",
    "مئزر",
    "جهلا بنا",
    "ref_037:e01",
    "ref_004:e26",
    "مثال توضيحي قصير",
    "rt:01030",
    "ct:ref_147:L14",
    "G4A2B4=c4",
)


def _qamar_choices_from_doc(text):
    section = text.split("## 2)", 1)[1].split("## 3)", 1)[0]
    blocks = re.findall(r"```json\s*\n(.*?)\n```", section, re.S)
    if not blocks:
        raise AssertionError("no embedded choices JSON block in section 2")
    return json.loads(blocks[0])


def _assert_good_vs_poor_framing(test, text):
    for phrase in ("الطريق الجيد", "الطريق الضعيف", "dsl_02",
                   "لا مثالًا كاملًا", "معيار", "100%"):
        with test.subTest(framing_phrase=phrase):
            test.assertIn(phrase, text)
    for phrase in ("المثال المثالي", "السكور المثالي", "الطريق المثالي",
                   "نموذج مثالي", "المعيار المعتمد", "يجب نسخ"):
        with test.subTest(bad_framing=phrase):
            test.assertNotIn(phrase, text)


def _v014_production_doc_violations(text):
    found = list(_v013_doc_violations(text))
    if re.search(r"(?<![A-Za-z0-9])v\d+\.\d+", text):
        found.append("version-history")
    low = text.lower()
    for pattern in V014_DEV_META_PATTERNS:
        if pattern.lower() in low:
            found.append(pattern)
    return found


def _frontmatter_version(front: str) -> str | None:
    meta = re.search(r"^metadata:\s*\n((?:[ \t]+[^\n]*(?:\n|$))*)", front, re.M)
    if not meta:
        return None
    m = re.search(r'^[ \t]+version:\s*"?([0-9][^"\s]*)"?\s*$', meta.group(1), re.M)
    return m.group(1) if m else None


class SkillDocsTest(unittest.TestCase):
    def test_skill_frontmatter_has_release_version(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---", 2)[1]
        self.assertIsNone(re.search(r'^version:', front, re.M),
                          "SKILL.md must not use a top-level version field")
        version = _frontmatter_version(front)
        self.assertTrue(version, "SKILL.md frontmatter must carry metadata.version")
        changelog = (BASE / "CHANGELOG.md").read_text(encoding="utf-8")
        latest = re.search(r'^## v([^\s—]+)', changelog, re.M)
        self.assertTrue(latest, "CHANGELOG.md must have a version heading")
        self.assertEqual(version, latest.group(1))

    def test_input_contract_terms(self):
        text = (BASE / "SKILL.md").read_text(encoding="utf-8")
        required = [
            "الأبيات العربية هي النص الثابت",
            "الوسوم المربعة بالإنجليزية إرشادية فقط",
            "تعارضًا بين أنواع",
            "خط آلة اختياري من البنك",
            "لا كوردات",
            "بلا مصاحبة متزامنة",
            "لا حصة ولا تحذير ولا عقوبة",
            "abclib.syllabify",
            "abclib.syllabify_tokens",
            "1–4 مازورات لكل مجموعة صوت",
            "قبل أول سطر من كل قسم",
            "--maqam \"{MAQAM}\"",
            "--by-line",
            "line_helper.py",
            "plan_compile.py",
            "verify_provenance.py",
            "plan_scaffold.py",
            "plan_worksheet.py",
            "--needs-file",
            "full_bank",
            "partial_bank",
            "manual_provenance_unverified",
            "motif_returns",
            "المسار من القصيدة إلى السكور",
            "الأدوات تتحقق وتنفّذ ولا تختار",
            "متوسط طبقة الذروة",
            "سماع المالك",
            "% section:",
            "% provenance:",
            "مساعد السطر",
        ]
        for phrase in required:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_v023_clarity_and_advisory_terms(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ["duration_prior", "--compare", "مثال-كامل.md",
                       "syllable_weights", "pitch_span_semitones", "range_semitones",
                       "18–24", "ترتيب التصميم", "لا يوجد حقل منفصل لبطاقة النَّفَس",
                       "قائمة النوتات النهائية"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        checker = (BASE / "docs" / "الفاحص-والعتبات.md").read_text(encoding="utf-8")
        for phrase in ["--compare", "duration_s", "pitch_span_semitones",
                       "vocal_range", "prosody", "24 نصف تون"]:
            with self.subTest(doc_phrase=phrase):
                self.assertIn(phrase, checker)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for phrase in ["duration_prior", "--compare", "syllable_weights",
                       "مثال-كامل.md", "target_last_midi"]:
            with self.subTest(method_phrase=phrase):
                self.assertIn(phrase, method)
        export = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        self.assertIn("--compare", export)
        self.assertIn("metrics.duration_s", export)

    def test_check_command_passes_maqam(self):
        text = (BASE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn('check.py" work.abc --gate --compact', text)
        self.assertIn('check.py" score.abc --gate --compact --sidecar score.sidecar.json --maqam "{MAQAM}"', text)

    def test_no_old_provenance_role_example(self):
        text = (BASE / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("% أصل السطر", text)
        self.assertIn("لا تجعل تعليق الأصل قسمًا", text)
        self.assertNotIn("تحسّها منسوخة", text)

    def test_worked_example_doc_complete(self):
        p = BASE / "docs" / "مثال-كامل.md"
        self.assertTrue(p.is_file())
        text = p.read_text(encoding="utf-8")
        for phrase in ["plan_scaffold.py", "plan_worksheet.py", "plan_assemble.py",
                       "plan_compile.py", "verify_provenance.py", "yue2_export.py",
                       "yue2_check.py", "check.py", "--compare", "melisma.positions",
                       "target_last_midi", "work.abc", "score.abc", "full_bank",
                       "duration_prior", "blueprint_brief.json", "motif_brief.json",
                       "partial_bank_lines", "bank_note_share", "exact_preference",
                       "fallback_alternative", "default_legacy", "phrase_cards",
                       "natural_start_midi", "`answer` اختياري", "إعادة اللوحة السابقة",
                       "return/reuse opportunity", "duration_profile", "short16_share",
                       "instrument_block", "--more", "24,000", "240.0", "406", "88",
                       "24/24", "2/24", "D4", "A3", "70", "44"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        for phrase in OLD_EXAMPLE_STRINGS:
            with self.subTest(old_example=phrase):
                self.assertNotIn(phrase, text)
        _assert_good_vs_poor_framing(self, text)
        self.assertIn("100% بطاقات بنكية", text)
        self.assertIn("حدود الطريق الجيد", text)
        self.assertIn("12-TET", text)
        self.assertIn("copy_guard", text)
        self.assertIn("start_midi", text)
    def test_doc_rot_cleanup_and_melisma_index_base(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        example = (BASE / "docs" / "مثال-كامل.md").read_text(encoding="utf-8")
        for name, text in (("SKILL.md", skill), ("منهج", method), ("مثال", example)):
            with self.subTest(doc=name):
                self.assertIn("melisma.positions` 1-based", text)
        self.assertIn("أول نوتة = الموضع 1", skill)
        for rel in ("docs/منهج-التكييف-والبنك.md", "docs/الفاحص-والعتبات.md"):
            with self.subTest(stale_status=rel):
                self.assertNotIn("حتى v0.10.0", (BASE / rel).read_text(encoding="utf-8"))
        refs_readme = (BASE / "refs" / "README.md").read_text(encoding="utf-8")
        self.assertIn("المستودع فقط — غير مثبت", refs_readme)
        self.assertIn("بلا حد عددي", refs_readme)
        self.assertNotIn("1–3", refs_readme)
        for rel in ("SKILL.md", "docs/منهج-التكييف-والبنك.md",
                    "docs/المكتبي-والاسترجاع.md", "docs/مثال-كامل.md"):
            with self.subTest(scale_map_doc=rel):
                self.assertIn("default_legacy", (BASE / rel).read_text(encoding="utf-8"))

    def test_worked_example_matches_compiled_plan(self):
        text = (BASE / "docs" / "مثال-كامل.md").read_text(encoding="utf-8")
        choices_doc = _qamar_choices_from_doc(text)
        _assert_placeholder_choices(self, choices_doc)
        choices = _expand_placeholders(choices_doc)
        expected = json.loads((BASE / "studies" / "qamar_baghdad" / "own_score"
                               / "choices.json").read_text(encoding="utf-8"))
        self.assertEqual(choices, expected)
        self.assertEqual(len(choices["lines"]), 24)
        self.assertEqual(len(choices["instrument"]), 4)

        poem = (BASE / "studies" / "qamar_baghdad" / "poem.txt").read_text(encoding="utf-8")
        plan = S.scaffold_from_text(
            poem, meter="4/4", key="Dm", bpm=80,
            title="أستودع الله في بغداد", climax_line=21, calm_line=3)
        committed_plan = json.loads((BASE / "studies" / "qamar_baghdad" / "own_score"
                                     / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan, committed_plan)
        assembled, meta = A.assemble_plan(plan, choices, BASE / "bank")
        self.assertEqual(meta["status"], "ok")
        self.assertTrue(meta["complete"])
        compiled_text, manifest = P.compile_plan(assembled, BASE / "bank")
        summary = manifest["summary"]
        self.assertEqual(summary["n_lines"], 24)
        self.assertEqual(summary["full_bank_lines"], 24)
        self.assertEqual(summary["partial_bank_lines"], 0)
        self.assertEqual(summary["free_lines"], 0)
        self.assertEqual(summary["phrase_lines"], 24)
        self.assertEqual(summary["bank_note_share"], 1.0)
        self.assertEqual(summary["nominal_duration_s"], 237.0)
        self.assertEqual(summary["total_ticks_32"], 2528)
        self.assertEqual(summary["rest_share_estimate"], 0.1872)
        self.assertEqual(summary["trailing_padding_share"], 0.1258)
        inst = manifest["instrument"]["summary"]
        self.assertEqual(inst["n_blocks"], 4)
        self.assertEqual(inst["n_bars"], 11)
        self.assertEqual(inst["n_notes"], 88)
        self.assertEqual(inst["bank_note_share"], 1.0)

        section3 = text.split("## 3)", 1)[1].split("## 4)", 1)[0]
        blocks3 = re.findall(r"```json\s*\n(.*?)\n```", section3, re.S)
        self.assertEqual(json.loads(blocks3[0]), summary)
        actual_verify = V.verify(compiled_text, assembled, BASE / "bank")
        self.assertTrue(actual_verify["pass"], actual_verify["issues"])
        brief = V._brief_report(actual_verify)
        self.assertEqual(json.loads(blocks3[1]), _anonymize_brief(brief))
        self.assertEqual(brief["verified_lines"], 24)
        self.assertEqual(brief["instrument"]["n_blocks"], 4)
        self.assertEqual(brief["instrument"]["verified_blocks"], 4)

        worksheet = json.loads((BASE / "studies" / "qamar_baghdad" / "own_score"
                                / "worksheet.json").read_text(encoding="utf-8"))
        natural = {}
        for panel in worksheet["phrase_cards"]["panels"]:
            for opt in panel["options"] + panel.get("reuse_options", []):
                for seg in opt.get("segments", []):
                    natural[(opt["id"], seg["segment"])] = seg["natural_start_midi"]
        matched = 0
        for line in choices["lines"]:
            ph = line["phrase"]
            if natural.get((ph["card"], ph["segment"])) == ph["start_midi"]:
                matched += 1
        self.assertEqual(matched, 24)
        self.assertEqual(len({line["phrase"]["card"] for line in choices["lines"]}), 9)
        self.assertEqual(sum(len(line["melisma"]["positions"])
                             for line in choices["lines"]), 70)
    def test_v031_clarity_terms(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ["exact_preference", "bank_note_share", "16 وحدة = مازورة 4/4",
                       "plan.json", "ليست إصلاحًا موسيقيًا"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for phrase in ["bank_rhythm_share", "bank_pitch_share", "bank_note_share",
                       "exact_preference", "bank_adapted"]:
            with self.subTest(doc_phrase=phrase):
                self.assertIn(phrase, method)
        example = (BASE / "docs" / "مثال-كامل.md").read_text(encoding="utf-8")
        for phrase in ["exact_preference", "bank_note_share", "partial_bank_lines"]:
            with self.subTest(example_phrase=phrase):
                self.assertIn(phrase, example)

    def test_v040_brief_order_and_worksheet_terms(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ["blueprint_brief.json", "motif_brief.json",
                       "--lines", "--summary", "fallback_alternative", "rest_share_estimate",
                       "--bpm-table", "bulk_cycle_fit", "fit_cycle_counts", "0.176",
                       "total_ticks_32", "لا تكتب سكربتًا يختار بطاقة/نغمة",
                       "duration_far_from_prior", "trailing_padding_share",
                       "trailing_padding_high", "candidate_total_note_units_16",
                       "`full_bank` وسم أصل"]:
            with self.subTest(skill_phrase=phrase):
                self.assertIn(phrase, skill)
        example = (BASE / "docs" / "مثال-كامل.md").read_text(encoding="utf-8")
        for phrase in ["blueprint_brief.json", "motif_brief.json"]:
            with self.subTest(example_phrase=phrase):
                self.assertIn(phrase, example)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for phrase in ["blueprint_brief.json", "motif_brief.json", "briefs_missing",
                       "--lines", "--summary", "fallback_alternative",
                       "rest_share_estimate", "bulk_cycle_fit", "--bpm-table",
                       "fit_cycle_counts", "--brief", "--schema", "post_join_review",
                       "قبل التصدير الأول", "manual_provenance_unverified"]:
            with self.subTest(method_phrase=phrase):
                self.assertIn(phrase, method)
        checker = (BASE / "docs" / "الفاحص-والعتبات.md").read_text(encoding="utf-8")
        for phrase in ["rest_share = 1 - note_time / span", "0.176", "duration_s",
                       "--gate", "review.py"]:
            with self.subTest(checker_phrase=phrase):
                self.assertIn(phrase, checker)
        for phrase in ["--brief", "--schema", "post_join_review", "قبل التصدير الأول",
                       "manual_provenance_unverified"]:
            with self.subTest(skill_w4_phrase=phrase):
                self.assertIn(phrase, skill)
        export = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        for phrase in ["--brief", "post_join_review", "قبل التصدير الأول",
                       "manual_provenance_unverified", "--gate", "review.py"]:
            with self.subTest(export_w4_phrase=phrase):
                self.assertIn(phrase, export)

    def test_scale_robust_copy_guard_docs(self):
        checker = (BASE / "docs" / "الفاحص-والعتبات.md").read_text(encoding="utf-8")
        for phrase in ["scale_robust_matches", "scale_robust_count",
                       "scale_degree_plus_duration", "min_scale_notes",
                       "copy_guard_scale_robust", "0 إنذار كاذب", "--fail-on-copy"]:
            with self.subTest(checker_phrase=phrase):
                self.assertIn(phrase, checker)

    def test_final_cadence_advisory_docs(self):
        checker = (BASE / "docs" / "الفاحص-والعتبات.md").read_text(encoding="utf-8")
        for phrase in ["final_cadence", "final_pitch_name", "tonic_pc",
                       "matches_tonic", "--gate", "cadence_context",
                       "has_cadence_choice", "not_checked",
                       "لا يشترط بطاقة قفلة ولا يغيّر رمز الخروج"]:
            with self.subTest(checker_phrase=phrase):
                self.assertIn(phrase, checker)

    def test_install_boundary_docs(self):
        allow = set(subprocess.check_output(
            ["bash", str(BASE / "install.sh"), "--list"], text=True,
            encoding="utf-8").splitlines())
        for shipped in ("scripts/review.py", "docs/skill/*.md"):
            self.assertIn(shipped, allow)
        for repo_only in ("scripts/bank.py", "scripts/intake.py",
                          "bank/phrases.jsonl", "refs/excerpts.jsonl",
                          "bank/README.md", "refs/README.md",
                          "docs/skill-philosophy.md",
                          "docs/الفاحص-والعتبات.md",
                          "docs/المكتبي-والاسترجاع.md",
                          "docs/منهج-التكييف-والبنك.md",
                          "docs/خطة-تصدير-YuE2-والتحقق.md",
                          "docs/مثال-كامل.md"):
            self.assertNotIn(repo_only, allow)
        checks = {
            "bank/README.md": ["### ملفات التشغيل المثبتة",
                               "### ملفات المستودع فقط",
                               "المستودع فقط — غير مثبت"],
            "docs/الفاحص-والعتبات.md": ["المستودع فقط — غير مثبت",
                                         "review.py"],
            "docs/المكتبي-والاسترجاع.md": ["المستودع فقط — غير مثبت"],
            "docs/منهج-التكييف-والبنك.md": ["سجل المستودع فقط",
                                             "docs/data-tiers.md"],
            "docs/خطة-تصدير-YuE2-والتحقق.md": ["المستودع فقط — غير مثبت"],
        }
        for rel, terms in checks.items():
            text = (BASE / rel).read_text(encoding="utf-8")
            for term in terms:
                with self.subTest(doc=rel, term=term):
                    self.assertIn(term, text)
        bank_readme = (BASE / "bank" / "README.md").read_text(encoding="utf-8")
        runtime_table = bank_readme.split("### ملفات التشغيل المثبتة", 1)[1]
        runtime_table = runtime_table.split("### ملفات المستودع فقط", 1)[0]
        self.assertNotIn("phrases.jsonl", runtime_table)
        self.assertNotIn("excerpts.jsonl", runtime_table)
        for rel in V014_PRODUCTION_DOCS:
            self.assertTrue((BASE / rel).is_file(), rel)
        for rel in V013_DEV_DOCS:
            self.assertTrue((BASE / rel).is_file(), rel)

    def test_quarter_tone_scope_and_disclosure_docs(self):
        phrase = ("ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون "
                  "أو الزخارف الميكروتونية المطلوبة.")
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for item in ["12-TET", "12 نصف تون", "YuE2", "سلالم `check.py` الأربعة",
                     "تقريبية 12-TET", "لا تمثّل في مخرج ABC", "تبقى الطلبات مقبولة",
                     phrase, "إذا طلب المدخل أرباع تون", "ولا تضفها إن لم يُطلب ذلك"]:
            with self.subTest(skill_item=item):
                self.assertIn(item, skill)
        export = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        for item in ["12-TET", "12 نصف تون", "YuE2", "سلالم `check.py` الأربعة",
                     "تقريبية 12-TET", phrase, "إذا طلب المدخل أرباع تون",
                     "ولا تضفها إن لم يُطلب ذلك"]:
            with self.subTest(export_item=item):
                self.assertIn(item, export)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for item in ["12-TET", "12 نصف تون", "أرباع التون", "لا ترفض الطلب"]:
            with self.subTest(method_item=item):
                self.assertIn(item, method)
        checker = (BASE / "docs" / "الفاحص-والعتبات.md").read_text(encoding="utf-8")
        for item in ["12 نصف تون (12-TET)", "أرباع التون", "تبقى الطلبات مقبولة"]:
            with self.subTest(checker_item=item):
                self.assertIn(item, checker)

    def test_quarter_tone_request_compiles_exports_and_passes_gate(self):
        plan = {
            "title": "طلب ربع تون وزخرفة ميكروتونية",
            "meter": "4/4", "key": "Bb", "bpm": 96,
            "lines": [{
                "line": 1, "section": "verse",
                "lyrics": "يَا أَيُّهَا الْمُغْتَابُنَا",
                "rhythm": {"card": "rt:00003"},
                "contour": {"card": "ct:ref_037:L01", "start_midi": 60},
                "entry_rest_16": 4,
            }],
        }
        with tempfile.TemporaryDirectory(prefix="quarter_scope_", dir="/tmp/opencode") as tmp:
            td = Path(tmp)
            plan_path = td / "plan.json"
            work_path = td / "work.abc"
            score_path = td / "score.abc"
            sidecar_path = td / "score.sidecar.json"
            plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
            compile_cp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "plan_compile.py"),
                 "--plan", str(plan_path), "--out", str(work_path),
                 "--manifest", str(td / "manifest.json"), "--compact"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(compile_cp.returncode, 0, compile_cp.stderr)
            self.assertTrue(work_path.is_file())
            export_cp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "yue2_export.py"),
                 str(work_path), "-o", str(score_path), "--sidecar", str(sidecar_path)],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(export_cp.returncode, 0, export_cp.stderr)
            check_cp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "yue2_check.py"),
                 str(score_path), "--compact"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(check_cp.returncode, 0, check_cp.stderr)
            self.assertTrue(json.loads(check_cp.stdout).get("ok"))
            gate_cp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "check.py"),
                 str(score_path), "--gate", "--compact", "--sidecar", str(sidecar_path)],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(gate_cp.returncode, 0, gate_cp.stderr)
            gate = json.loads(gate_cp.stdout)
            self.assertEqual(gate.get("status"), "accepted")
            self.assertEqual(gate.get("exit_code"), 0)
            self.assertEqual(gate.get("blocking_errors"), 0)

    def test_truthful_provenance_docs(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ["% provenance manual (unverified):", "explicit_edits",
                       "adaptation", "motif_returns", "manual_provenance_unverified"]:
            with self.subTest(skill_phrase=phrase):
                self.assertIn(phrase, skill)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for phrase in ["% provenance manual (unverified):", "explicit_edits",
                       "adaptation", "motif_returns", "manual_provenance_unverified",
                       "score_provenance"]:
            with self.subTest(method_phrase=phrase):
                self.assertIn(phrase, method)
        checker = (BASE / "docs" / "الفاحص-والعتبات.md").read_text(encoding="utf-8")
        for phrase in ["% provenance manual (unverified):", "explicit_edits",
                       "adaptation", "manual_provenance_unverified", "score_provenance"]:
            with self.subTest(checker_phrase=phrase):
                self.assertIn(phrase, checker)

    def test_v060_philosophy_terms(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ["phrase", "segments", "scale_map", "diatonic", "plan_assemble.py",
                       "check.py", "--gate", "review.py", "الموجزات", "اختياري",
                       "التكرار داخل السكور مطلوب", "التنوع بين السكورات"]:
            with self.subTest(skill_phrase=phrase):
                self.assertIn(phrase, skill)
        for stale in ["0–3 مقتطفات", "التحذيرات ليست هدف صفر",
                      "الورقة ترفض افتراضيًا بلا موجزي"]:
            with self.subTest(stale_phrase=stale):
                self.assertNotIn(stale, skill)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for phrase in ["phrase", "scale_map", "plan_assemble.py", "review.py",
                       "الوحدة الأساسية", "بعد الكتابة"]:
            with self.subTest(method_phrase=phrase):
                self.assertIn(phrase, method)
        self.assertNotIn("لا يوجد فحص أصالة/نسخ آلي", method)
        self.assertNotIn("0–3 مقتطفات/سكور", method)
        retrieval = (BASE / "docs" / "المكتبي-والاسترجاع.md").read_text(encoding="utf-8")
        for phrase in ["بلا حد", "used_phrase_count", "review.py"]:
            with self.subTest(retrieval_phrase=phrase):
                self.assertIn(phrase, retrieval)
        self.assertNotIn("phrase_budget = {limit: 3", retrieval)

    def test_no_rests_only_contradiction_and_optional_instrument_docs(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        export = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        bank = (BASE / "bank" / "README.md").read_text(encoding="utf-8")
        for name, text in (("SKILL.md", skill), ("export", export),
                           ("method", method), ("bank/README", bank)):
            with self.subTest(doc=name):
                for stale in ("سكتات كاملة فقط", "Ins` صوت سكتات فقط",
                              "Ins is rests only", "لا نوتات آليّة"):
                    self.assertNotIn(stale, text, f"{name}: stale {stale!r}")
        for phrase in ("instrument_phrase", "--instrument", "intro", "interlude",
                       "outro", "answer", "سكتات كاملة", "Z|"):
            with self.subTest(skill_instrument=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("خط الآلة الاختياري", export)
        self.assertIn("instrument_cards.jsonl", export)
        self.assertIn("instrument_cards.jsonl", bank)
        self.assertIn("لا تُنسخ في نسخة المهارة المثبتة", bank)

    def test_export_doc_states_contract(self):
        text = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        for phrase in ["عقد المدخلات", "خط الآلة الاختياري", "تعليقات الأصل", "Z|"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_v070_required_philosophy_and_checkpoint(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("docs/skill-philosophy.md", skill)
        for prod in ("docs/skill/دليل-الكتابة.md",
                     "docs/skill/مرجع-الأدوات.md",
                     "docs/skill/بطاقات-البنك.md",
                     "docs/skill/مثال-كامل.md"):
            with self.subTest(prod_doc=prod):
                self.assertIn(prod, skill)
        agents = (BASE / "AGENTS.md").read_text(encoding="utf-8")
        for phrase in ("docs/skill-philosophy.md", "every session",
                       "unofficial benchmark", "quality checkpoints"):
            with self.subTest(agents_phrase=phrase):
                self.assertIn(phrase, agents)
        philosophy = (BASE / "docs" / "skill-philosophy.md").read_text(encoding="utf-8")
        for phrase in ("محطة التوقف", "v0.6.0", "7.5–8"):
            with self.subTest(philosophy_phrase=phrase):
                self.assertIn(phrase, philosophy)
        listed = subprocess.check_output(
            ["bash", str(BASE / "install.sh"), "--list"], text=True,
            encoding="utf-8").splitlines()
        self.assertIn("docs/skill/*.md", listed)
        self.assertNotIn("docs/skill-philosophy.md", listed)
        self.assertIn("scripts/tool_trace.py", listed)

    def test_v070_docs_index_versions_links_and_stale_removal(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---", 2)[1]
        version = _frontmatter_version(front)
        self.assertTrue(version)
        self.assertIsNone(re.search(r'^version:', front, re.M))
        docs_index = (BASE / "docs" / "README.md").read_text(encoding="utf-8")
        root_readme = (BASE / "README.md").read_text(encoding="utf-8")
        changelog = (BASE / "CHANGELOG.md").read_text(encoding="utf-8")
        latest = re.search(r'^## v([^\s—]+)', changelog, re.M)
        self.assertEqual(version, latest.group(1))
        self.assertIn(f"**الإصدار الحالي:** v{version}", docs_index)
        self.assertIn(f"**الحالة الحالية:** الإصدار **v{version}**", root_readme)
        for doc_name in ("skill-philosophy.md", "منهج-التكييف-والبنك.md",
                         "المكتبي-والاسترجاع.md", "الفاحص-والعتبات.md",
                         "دليل-رصد-الجلسات.md"):
            with self.subTest(doc=doc_name):
                self.assertTrue((BASE / "docs" / doc_name).is_file())
                self.assertIn(doc_name, docs_index)
        for path in sorted(set(re.findall(r'`((?:docs|reports|scripts|tools)/[^`\s]+)`', docs_index))):
            if '*' in path or '<' in path or ' ' in path:
                continue
            with self.subTest(index_path=path):
                self.assertTrue((BASE / path).exists(), path)
        archive_plans = re.findall(r'PLAN-v[0-9.]+\.md', docs_index)
        self.assertIn("PLAN-v0.7.0.md", archive_plans)
        for plan in sorted(set(archive_plans)):
            with self.subTest(archive_plan=plan):
                self.assertTrue((BASE / "docs" / "archive" / plan).is_file()
                                or (BASE / "docs" / plan).is_file())
        for stale in ("0–3 مقتطفات", "phrase_budget", "59/59",
                      "قائمة ما قبل التصدير (v0.4.0)"):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, root_readme)
                self.assertNotIn(stale, docs_index)
        self.assertNotIn("قائمة ما قبل التصدير (v0.4.0)", (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8"))
        self.assertIn("tool_trace", docs_index)
        self.assertIn("session_strip", docs_index)
        self.assertIn("--summary --brief", skill)
        self.assertIn("trim`/`tile` في الورقة معاينات فقط", skill)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        self.assertIn("ملخص اختيار", method)
        self.assertIn("trim`/`tile` معاينات ورقة فقط", method)
        self.assertIn("LAHN_BANK_CACHE", method)
        bank = (BASE / "bank" / "README.md").read_text(encoding="utf-8")
        for phrase in ("unit_type", "لا `type`", "حقول البطاقة", "بلا حد لكل سكور"):
            with self.subTest(bank_phrase=phrase):
                self.assertIn(phrase, bank)
        for stale in ("1–3 مقتطفات لكل سكور", "usage_limit_per_score: 3", "1–3/سكور"):
            with self.subTest(bank_stale=stale):
                self.assertNotIn(stale, bank)
        for phrase in ("unit_type", "سكربتات مساعدة", "مساعد ميكانيكي", "في الخطة `strict`"):
            with self.subTest(skill_v080=phrase):
                self.assertIn(phrase, skill)
        self.assertNotIn("شرط التنويع: لا يسيطر قالب واحد", method)
        self.assertIn("التكرار داخل السكور مطلوب", method)
        retrieval = (BASE / "docs" / "المكتبي-والاسترجاع.md").read_text(encoding="utf-8")
        self.assertIn("80/80", retrieval)
        for phrase in ("يمكن إعادة استعمال البطاقة نفسها كاملة", "في كل استعمال"):
            with self.subTest(skill_v090_phrase_reuse=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("يمكن إعادة البطاقة كاملة في موضع لاحق", method)
        for phrase in ("join_lines", "آخر سطر يُغلق دائمًا", "لا يضيف أربطة تلقائية"):
            with self.subTest(skill_v090_join=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("ضمّ الأسطر داخل المازورة", method)
        for phrase in ("توثيق وقائع بعد الاختيار فقط", "لا يولّدان نوتات",
                       "اللازمة تعود عند إعادة استعمال المقتطف أو نوتاته"):
            with self.subTest(skill_v090_motif=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("توثيق وقائع بعد الاختيار لا مولّدات نوتات", method)
        for phrase in ("cadence.card", "cadence.scale_map", "تمر خطوات القفلة بتحويل السلّم"):
            with self.subTest(skill_v090_cadence=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("تُحوَّل خطوات القفلة بدرجات السلّم", method)
        for phrase in ("`--schema`/`--help` تُعلَّم probe", "رسالة خطأ مختصرة",
                       "السكربتات الأساسية التي لم تظهر"):
            with self.subTest(skill_v090_trace=phrase):
                self.assertIn(phrase, skill)
        guide = (BASE / "docs" / "دليل-رصد-الجلسات.md").read_text(encoding="utf-8")
        for phrase in ("جذر مجلد تشغيل الجلسة", "not_seen", "probe"):
            with self.subTest(guide_v090_trace=phrase):
                self.assertIn(phrase, guide)


    def test_v013_doc_guards_no_hidden_taste_or_forced_rules(self):
        for rel in V013_DEV_DOCS + V014_PRODUCTION_DOCS:
            text = (BASE / rel).read_text(encoding="utf-8")
            self.assertEqual(
                _v013_doc_violations(text), [],
                f"{rel} contains hidden-taste or forced-rule wording")
        for bad in ("role_fit > 0.5", "جمال خفي", "استخدم الآلة دائمًا",
                    "force_reuse=True"):
            with self.subTest(sample=bad):
                self.assertTrue(_v013_doc_violations(f"before {bad} after"))

    def test_v013_worksheet_docs_story_and_optionality(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ("phrase_cards", "natural_start_midi", "`reading`",
                       "`answer`", "return/reuse opportunity", "`--more`",
                       "للقراءة فقط", "لا تختار الأداة شيئًا",
                       "خط آلة اختياري من البنك", "تركها صحيح",
                       "بلا إلزام"):
            with self.subTest(skill_phrase=phrase):
                self.assertIn(phrase, skill)
        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        for phrase in ("`phrase_cards`", "`natural_start_midi`", "`--more`",
                       "return/reuse opportunity", "no_same_track_answer",
                       "الوصف **للعرض فقط**", "لا تُفرض إعادة",
                       "الكتل لا تُجبر ولا تُخفى", "بلا إلزام", "اختياريًا"):
            with self.subTest(method_phrase=phrase):
                self.assertIn(phrase, method)
        retrieval = (BASE / "docs" / "المكتبي-والاسترجاع.md").read_text(encoding="utf-8")
        for phrase in ("`phrase_cards`", "`natural_start_midi`", "`--more`",
                       "return/reuse opportunity", "الآلة اختيارية",
                       "بلا حصة أو عقوبة على تركها", "اختياريًا"):
            with self.subTest(retrieval_phrase=phrase):
                self.assertIn(phrase, retrieval)
        example = (BASE / "docs" / "مثال-كامل.md").read_text(encoding="utf-8")
        for phrase in ("`phrase_cards`", "`natural_start_midi`", "`--more`",
                       "return/reuse opportunity", "`answer` اختياري",
                       "إعادة اللوحة السابقة", "`exact_preference`",
                       "`fallback_alternative`", "`target_last_midi`",
                       "default_legacy"):
            with self.subTest(example_phrase=phrase):
                self.assertIn(phrase, example)

    def test_v014_skill_fresh_reader_flow_and_budget(self):
        text = (BASE / "SKILL.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLessEqual(len(lines), 180)
        self.assertLessEqual(len(text), 30000)
        blocks = re.findall(r"^[ \t]*```[^\n]*\n.*?\n^[ \t]*```", text, re.S | re.M)
        self.assertLessEqual(len(blocks), 8)
        self.assertEqual(text.count("## المسار من القصيدة إلى السكور"), 1)
        step_heads = re.findall(r"^### \d\) .+$", text, re.M)
        self.assertEqual(len(step_heads), 6)
        for old_heading in ("## المسار السريع", "## طريقة العمل", "## أدواتك",
                            "## القواعد الصلبة قبل أن تبدأ", "أخطاء شائعة تكلّف وقتًا"):
            with self.subTest(old_heading=old_heading):
                self.assertNotIn(old_heading, text)
        # one canonical command/section per action, not repeated quick-path copies
        self.assertEqual(text.count('"$SKILL/scripts/check.py" work.abc --gate --compact'), 1)
        self.assertEqual(text.count('"$SKILL/scripts/yue2_export.py" work.abc -o score.abc'), 1)
        self.assertEqual(text.count("### 2) شغّل الورقة للقراءة فقط"), 1)
        self.assertEqual(text.count("### 6) صدّر وسلّم"), 1)
        for i, block in enumerate(
                re.finditer(r"^[ \t]*```json\n(.*?)\n^[ \t]*```", text, re.S | re.M), 1):
            with self.subTest(json_block=i):
                json.loads(block.group(1))
        for path in sorted(set(re.findall(r"\$SKILL/([A-Za-z0-9_./-]+)", text))):
            with self.subTest(skill_path=path):
                self.assertTrue((BASE / path).is_file(), path)

    def test_v014_production_docs_are_clean_and_linked_from_skill(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for rel in V014_PRODUCTION_DOCS:
            self.assertTrue((BASE / rel).is_file(), rel)
            if rel != "SKILL.md":
                self.assertIn(rel, skill)
            text = (BASE / rel).read_text(encoding="utf-8")
            self.assertEqual(
                _v014_production_doc_violations(text), [],
                f"{rel} contains development-only or meta material")
        for dev in V013_DEV_DOCS:
            self.assertTrue((BASE / dev).is_file(), dev)
            self.assertNotIn(dev, skill)

    def test_v014_production_example_compiles_with_and_without_optional_answer(self):
        text = (BASE / "docs" / "skill" / "مثال-كامل.md").read_text(encoding="utf-8")
        for phrase in ("plan_scaffold.py", "plan_worksheet.py", "plan_assemble.py",
                       "plan_compile.py", "verify_provenance.py", "yue2_export.py",
                       "yue2_check.py", "check.py", "--compare", "melisma.positions",
                       "duration_profile", "short16_share", "instrument_block",
                       "24,000", "work.abc", "score.abc", "full_bank", "free_lines",
                       "return/reuse opportunity", "reuse_options", "natural_start_midi",
                       "طريقًا جيدًا", "طريقًا ضعيفًا", "dsl_02", "24/24", "2/24",
                       "240.0", "406", "88", "70", "44", "D4", "A3", "12-TET",
                       "copy_guard"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        for phrase in OLD_EXAMPLE_STRINGS:
            with self.subTest(old_example=phrase):
                self.assertNotIn(phrase, text)
        for phrase in ("المثال المثالي", "السكور المثالي", "الطريق المثالي",
                       "نموذج مثالي", "المعيار المعتمد", "يجب نسخ"):
            with self.subTest(bad_framing=phrase):
                self.assertNotIn(phrase, text)
        self.assertIn("لا مثالًا كاملًا", text)
        self.assertIn("ليس معيارًا", text)
        self.assertIn("100% مادة بنكية", text)
        self.assertIn("لا تُمنع بها بطاقة", text)
        # Production example must stay free of repo-only paths/studies details.
        for repo_only in ("studies/", "own_score", "agent_sessions", "comparison.md"):
            with self.subTest(repo_only=repo_only):
                self.assertNotIn(repo_only, text)

        choices_doc = _qamar_choices_from_doc(text)
        _assert_placeholder_choices(self, choices_doc)
        choices = _expand_placeholders(choices_doc)
        expected = json.loads((BASE / "studies" / "qamar_baghdad" / "own_score"
                               / "choices.json").read_text(encoding="utf-8"))
        self.assertEqual(choices, expected)
        self.assertEqual(len(choices["lines"]), 24)
        self.assertEqual(len(choices["instrument"]), 4)
        self.assertEqual([b["role"] for b in choices["instrument"]],
                         ["intro", "answer", "interlude", "outro"])
        self.assertEqual(choices["instrument"][1]["after_line"], 2)
        self.assertEqual(choices["instrument"][2]["after_line"], 10)

        poem = (BASE / "studies" / "qamar_baghdad" / "poem.txt").read_text(encoding="utf-8")
        plan = S.scaffold_from_text(
            poem, meter="4/4", key="Dm", bpm=80,
            title="أستودع الله في بغداد", climax_line=21, calm_line=3)
        assembled, meta = A.assemble_plan(plan, choices, BASE / "bank")
        self.assertEqual(meta["status"], "ok")
        self.assertTrue(meta["complete"])
        compiled_text, manifest = P.compile_plan(assembled, BASE / "bank")
        summary = manifest["summary"]
        self.assertEqual(summary["n_lines"], 24)
        self.assertEqual(summary["full_bank_lines"], 24)
        self.assertEqual(summary["free_lines"], 0)
        self.assertEqual(summary["nominal_duration_s"], 237.0)
        self.assertEqual(summary["total_ticks_32"], 2528)
        self.assertEqual(summary["rest_share_estimate"], 0.1872)

        section3 = text.split("## 3)", 1)[1].split("## 4)", 1)[0]
        blocks3 = re.findall(r"```json\s*\n(.*?)\n```", section3, re.S)
        self.assertGreaterEqual(len(blocks3), 2)
        shown_summary = json.loads(blocks3[0])
        for key in ("n_lines", "full_bank_lines", "partial_bank_lines", "free_lines",
                    "phrase_lines", "phrase_line_share", "bpm", "nominal_duration_s",
                    "total_ticks_32", "rest_share_estimate", "trailing_padding_share"):
            self.assertEqual(shown_summary[key], summary[key], key)
        inst_summary = manifest["instrument"]["summary"]
        self.assertEqual(shown_summary["instrument_blocks"], inst_summary["n_blocks"])
        self.assertEqual(shown_summary["instrument_bars"], inst_summary["n_bars"])
        self.assertEqual(shown_summary["instrument_notes"], inst_summary["n_notes"])
        self.assertEqual((shown_summary["instrument_blocks"], shown_summary["instrument_bars"],
                          shown_summary["instrument_notes"]), (4, 11, 88))

        verify = V.verify(compiled_text, assembled, BASE / "bank")
        self.assertTrue(verify["pass"], verify["issues"])
        brief = V._brief_report(verify)
        self.assertEqual(json.loads(blocks3[1]), _anonymize_brief(brief))
        self.assertEqual(brief["verified_lines"], 24)
        self.assertEqual(brief["instrument"]["verified_blocks"], 4)
        self.assertTrue(brief["instrument"]["bar_alignment"])

        with tempfile.TemporaryDirectory(prefix="prod_qamar_", dir="/tmp/opencode") as tmp:
            td = Path(tmp)
            plan_path = td / "plan_002.json"
            work_path = td / "work.abc"
            plan_path.write_text(json.dumps(assembled, ensure_ascii=False), encoding="utf-8")
            work_path.write_text(compiled_text, encoding="utf-8")
            cp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "check.py"),
                 str(work_path), "--gate", "--compact"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
            gate = json.loads(cp.stdout)
            self.assertEqual(gate.get("status"), "accepted")
            self.assertEqual(gate.get("exit_code"), 0)
            self.assertEqual(gate.get("n_bars"), 79)
            self.assertEqual(gate.get("duration_s"), 237.0)
            vp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "verify_provenance.py"),
                 "--work", str(work_path), "--plan", str(plan_path),
                 "--brief", "--compact"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(vp.returncode, 0, vp.stderr or vp.stdout)
            self.assertTrue(json.loads(vp.stdout).get("pass"))

            score_path = td / "score.abc"
            sidecar_path = td / "score.sidecar.json"
            ep = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "yue2_export.py"),
                 str(work_path), "-o", str(score_path),
                 "--sidecar", str(sidecar_path)],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(ep.returncode, 0, ep.stderr or ep.stdout)
            yp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "yue2_check.py"),
                 str(score_path), "--compact"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(yp.returncode, 0, yp.stderr or yp.stdout)
            ycheck = json.loads(yp.stdout)
            self.assertTrue(ycheck.get("ok"))
            voices = ycheck["summary"]["voices"]
            self.assertEqual(voices["Vocal"]["notes"], 406)
            self.assertEqual(voices["Ins"]["notes"], 88)
            self.assertEqual(voices["Vocal"]["measures"], 80)
            self.assertEqual(ycheck["summary"]["nominal_duration_seconds"], 240.0)
            sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
            self.assertEqual(sidecar["notes"][-1]["midi"], 62)
            sp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "check.py"),
                 str(score_path), "--gate", "--compact",
                 "--sidecar", str(sidecar_path), "--maqam", "Nahawand"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(sp.returncode, 0, sp.stderr or sp.stdout)
            score_gate = json.loads(sp.stdout)
            self.assertEqual(score_gate.get("status"), "accepted")
            self.assertEqual(score_gate.get("n_bars"), 80)
            self.assertEqual(score_gate.get("duration_s"), 240.0)
    def test_v016_frontmatter_and_compressed_layout_wording(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---", 2)[1]
        self.assertIsNone(re.search(r'^version:', front, re.M))
        self.assertTrue(_frontmatter_version(front))
        self.assertIn("`$SKILL` في الأوامر هو المجلد الذي يحتوي `SKILL.md`", skill)
        self.assertIn("استبدل `$SKILL` بمسار ذلك المجلد فعليًا", skill)
        for rel in ("docs/skill/مرجع-الأدوات.md", "docs/skill/بطاقات-البنك.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            self.assertIn(".gz", text, rel)
            self.assertIn("refs.jsonl.gz", text, rel)
            self.assertIn("لا تفكّها", text, rel)
            self.assertNotIn("unzip", text.lower(), rel)
            self.assertNotIn("gunzip", text.lower(), rel)

    def test_v014_production_doc_json_examples_parse(self):
        for rel in ("docs/skill/بطاقات-البنك.md", "docs/skill/مرجع-الأدوات.md",
                    "docs/skill/مثال-كامل.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            for i, block in enumerate(
                    re.finditer(r"^[ \t]*```json\n(.*?)\n^[ \t]*```", text, re.S | re.M), 1):
                with self.subTest(doc=rel, block=i):
                    json.loads(block.group(1))

    def test_v014_card_reference_example_is_placeholder_shape(self):
        text = (BASE / "docs" / "skill" / "بطاقات-البنك.md").read_text(encoding="utf-8")
        block = re.search(r"```json\s*\n(.*?)\n```", text, re.S)
        self.assertTrue(block)
        shown = json.loads(block.group(1))
        self.assertEqual(shown["id"], "ref_NNN:eNN")
        self.assertEqual(shown["ref"], "ref_NNN")
        self.assertEqual(shown["unit_type"], "phrase")
        self.assertIn("NNN", shown["excerpt"])
        self.assertTrue(shown["features"])
        self.assertTrue(shown["adaptation_handles"])
        self.assertIn("مستبدلة", text)

    def test_v017_docs_workflow_guide_and_freshness_guards(self):
        workflow = (BASE / "docs" / "ai_agent_workflow.md").read_text(encoding="utf-8")
        for script in ("plan_scaffold.py", "retrieve.py", "plan_worksheet.py",
                       "plan_assemble.py", "plan_compile.py", "verify_provenance.py",
                       "check.py", "yue2_export.py", "yue2_check.py",
                       "review.py", "copy_guard.py"):
            with self.subTest(workflow_script=script):
                self.assertIn(script, workflow)
                self.assertTrue((BASE / "scripts" / script).is_file(), script)
        for phrase in ("plan.json", "lines.json", "worksheet.json", "choices.json",
                       "plan_002.json", "work.abc", "score.abc", "score.sidecar.json",
                       "24,000", "12-TET", "بعد التسليم"):
            with self.subTest(workflow_phrase=phrase):
                self.assertIn(phrase, workflow)
        self.assertEqual(_real_id_hits(workflow), [])
        self.assertNotIn("docs/ai_agent_workflow.md", (BASE / "SKILL.md").read_text(encoding="utf-8"))
        root_readme = (BASE / "README.md").read_text(encoding="utf-8")
        docs_index = (BASE / "docs" / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/ai_agent_workflow.md", root_readme)
        self.assertIn("docs/ai_agent_workflow.md", docs_index)

        for old in ("docs/post_v0130_expectations.md", "docs/post_v0140_expectations.md"):
            with self.subTest(archived_old_path=old):
                self.assertFalse((BASE / old).exists(), old)
                self.assertTrue((BASE / "docs" / "archive" / Path(old).name).is_file())
        for stale in ("`docs/post_v0130_expectations.md`",
                      "`docs/post_v0140_expectations.md`"):
            with self.subTest(index_stale_path=stale):
                self.assertNotIn(stale, docs_index)

        method = (BASE / "docs" / "منهج-التكييف-والبنك.md").read_text(encoding="utf-8")
        self.assertNotIn("عند التجاوز تُقصّر المعاينات ثم تُحذف قبل الحقول", method)
        for phrase in ("فهرس معرّفات يحمل رسالة", "التفاصيل الكاملة تبقى في `worksheet.json`"):
            self.assertIn(phrase, method)

        export = (BASE / "docs" / "خطة-تصدير-YuE2-والتحقق.md").read_text(encoding="utf-8")
        self.assertNotIn("وهذا المستند.`", export)
        self.assertIn("أما هذا المستند فمرجع تطوير في المستودع فقط", export)
        self.assertNotIn("قائمة ما قبل التصدير (محدثة v0.6.0)", export)

        inventory = (BASE / "docs" / "data-inventory.md").read_text(encoding="utf-8")
        self.assertNotIn("فصل بوابة الوكيل عن مراجعة خط الإنتاج (**محطة التوقف الحالية**)", inventory)
        self.assertNotIn("ثم التحزيم (6)", inventory)
        self.assertIn("إعادة كتابة `SKILL.md` (محطة توقف محفوظة داخل v0.19.0)", inventory)
        self.assertIn("**محطة التوقف الحالية**", inventory)
        self.assertIn("**الإصدار الحالي**", inventory)

        self.assertNotIn("التحزيم (6)", root_readme)

        listed = subprocess.check_output(
            ["bash", str(BASE / "install.sh"), "--list"], text=True,
            encoding="utf-8").splitlines()
        self.assertNotIn("docs/ai_agent_workflow.md", listed)
        self.assertFalse(any("post_v01" in item for item in listed))

    def test_v019_vision_note_before_tools_docs(self):
        marker = "**قبل الأرقام: تكوّن تصوّرًا للأغنية واكتبه.**"
        for rel in ("SKILL.md", "docs/ai_agent_workflow.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            with self.subTest(doc=rel):
                self.assertEqual(text.count(marker), 1)
                pos = text.index(marker)
                self.assertIn("plan_scaffold.py", text[pos:])
                self.assertLess(pos, text.index("### 1) ", pos))
                line = next(l for l in text.splitlines() if marker in l)
                self.assertIsNone(re.search(r"\d", line))
            for phrase in ("بعد قراءة القصيدة والمهارة", "أول سكربت من أدوات الخطة أو الورقة",
                           "اكتب في ردّك ملاحظة قصيرة بلغتك", "لا تكتفِ بالتفكير الداخلي",
                           "كيف تُفتح الأغنية", "نَفَس أو مساحة", "أين ذروتها",
                           "كيف تنغلق", "الآلة أو الصمت",
                           "الخيار الآمن الصالح يبقى متاحًا", "اتخذ القرار وسمّه",
                           "الأدوات والبنك يخدمان ذلك القرار", "لا قالب ولا طول ثابت",
                           "تبقى مع الجلسة"):
                with self.subTest(doc=rel, phrase=phrase):
                    self.assertIn(phrase, line)

    def test_production_and_example_docs_have_no_real_bank_ids(self):
        docs = list(V014_PRODUCTION_DOCS) + ["docs/مثال-كامل.md"]
        for rel in docs:
            text = (BASE / rel).read_text(encoding="utf-8")
            hits = _real_id_hits(text)
            with self.subTest(doc=rel):
                self.assertEqual(hits, [],
                                 f"{rel} exposes real-looking card/ref IDs: {hits[:8]}")
        # Sanity: the detector would catch a real ID sample.
        self.assertTrue(_real_id_hits("card ref_001:e01 and ip:ref_004:001"))

    def test_v019_answer_options_and_review_flag_attribution_docs(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        ref = (BASE / "docs" / "skill" / "مرجع-الأدوات.md").read_text(encoding="utf-8")
        example = (BASE / "docs" / "skill" / "مثال-كامل.md").read_text(encoding="utf-8")
        workflow = (BASE / "docs" / "ai_agent_workflow.md").read_text(encoding="utf-8")
        for name, text in (("SKILL.md", skill), ("tool-ref", ref)):
            with self.subTest(doc=name):
                self.assertIn("answer_options", text)
                self.assertIn("source_n_syllables", text)
                self.assertNotIn("source_syllables", text)
                self.assertNotIn("feasible_for_current_line", text)
                self.assertIn("`check.py` بـ`--by-line`", text)
        self.assertIn("`answer` و`answer_options`", skill)
        self.assertIn("answer_options", example)
        self.assertIn("`check.py` بـ`--by-line`/`--compare`", workflow)
        import review as RV
        flags = list(RV.SCHEMA.get("cli_flags") or [])
        self.assertNotIn("--by-line", flags)
        self.assertNotIn("--compare", flags)

    def test_v101_missing_lyrics_stop_and_ask_docs(self):
        for rel in ("SKILL.md", "docs/skill/دليل-الكتابة.md",
                    "docs/ai_agent_workflow.md", "docs/skill/مرجع-الأدوات.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            with self.subTest(doc=rel):
                for phrase in ("اسأل المالك", "آ / لا", "المراجع"):
                    self.assertIn(phrase, text)
                self.assertNotIn("اخترع قصيدة بديلة", text)
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("توقّف واسأل المالك عن الكلمات", skill)
        self.assertIn("لا تسأل عن تفضيل", skill)

    def test_v101_return_opportunity_docs(self):
        for rel in ("SKILL.md", "docs/skill/مرجع-الأدوات.md",
                    "docs/skill/دليل-الكتابة.md", "docs/ai_agent_workflow.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            with self.subTest(doc=rel):
                for phrase in ("return_options", "الوسوم"):
                    self.assertIn(phrase, text)
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ("return_opportunities", "`return_reason`", "الملخصات الثلاثة"):
            self.assertIn(phrase, skill)
        ref = (BASE / "docs" / "skill" / "مرجع-الأدوات.md").read_text(encoding="utf-8")
        for phrase in ("return_opportunities", "return_of_panels", "return_reason",
                       "returning_section_label"):
            self.assertIn(phrase, ref)

    def test_v102_single_optionality_and_review_form_measures_docs(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill.count("تركها صحيح"), 1)
        for rel in V014_PRODUCTION_DOCS:
            text = (BASE / rel).read_text(encoding="utf-8")
            with self.subTest(doc=rel):
                self.assertNotIn("تركها صحيح تمامًا", text)
                self.assertNotIn("اختياري تمامًا", text)
        for phrase in ("form_measures", "للعلم فقط", "لا تحذيرات له",
                       "لا أثر على رمز الخروج", "تغذية راجعة"):
            with self.subTest(skill_review_phrase=phrase):
                self.assertIn(phrase, skill)
        ref = (BASE / "docs" / "skill" / "مرجع-الأدوات.md").read_text(encoding="utf-8")
        for phrase in ("form_measures", "info_only: true",
                       "بلا تحذيرات ولا عتبات ولا أثر على رمز الخروج", "بلا `--plan`"):
            with self.subTest(ref_review_phrase=phrase):
                self.assertIn(phrase, ref)

    def test_v101_join_breaths_docs(self):
        for rel in ("SKILL.md", "docs/skill/مرجع-الأدوات.md",
                    "docs/skill/دليل-الكتابة.md", "docs/ai_agent_workflow.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            with self.subTest(doc=rel):
                for phrase in ("join_breaths", "rest_16", "مازورة كاملة"):
                    self.assertIn(phrase, text)
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ("join_lines: true", "صمت مازورة كاملة"):
            self.assertIn(phrase, skill)
        ref = (BASE / "docs" / "skill" / "مرجع-الأدوات.md").read_text(encoding="utf-8")
        for phrase in ("manifest.join_breaths", "join_breath_bars", "V: Vocal", "V: Ins"):
            self.assertIn(phrase, ref)

    def test_v100_stop_point_and_next_goals(self):
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---", 2)[1]
        self.assertEqual(_frontmatter_version(front), "1.0.1")
        changelog = (BASE / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## v1.0.0 — 2027-01-01", changelog)
        philosophy = (BASE / "docs" / "skill-philosophy.md").read_text(encoding="utf-8")
        section = philosophy.split("## 13.", 1)[1].split("## مراجع", 1)[0]
        for phrase in ("v0.19.0", "v0.15.0", "v0.6.0", "غير القابلة للتراجع",
                       "0.x", "finetuning", "9/10", "25k–40k"):
            with self.subTest(philosophy_phrase=phrase):
                self.assertIn(phrase, section)
        for rel in ("README.md", "docs/README.md", "docs/ملاحظات-الإصدار-القادم.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            with self.subTest(doc=rel):
                self.assertIn("v1.0.0", text)
                self.assertIn("v0.19.0", text)
                self.assertIn("finetuning", text)
                self.assertIn("9/10", text)
                self.assertIn("25k–40k", text)
        notes = (BASE / "docs" / "ملاحظات-الإصدار-القادم.md").read_text(encoding="utf-8")
        self.assertNotIn("الإصدار 20", notes)
        decisions = (BASE / "docs" / "DECISIONS.md").read_text(encoding="utf-8")
        for phrase in ("Record v0.19.0 as the non-regression stop point",
                       "Promote the version to 1.0.0",
                       "Remove the owner email, real GCS bucket name",
                       "Record next goals only"):
            with self.subTest(decision=phrase):
                self.assertIn(phrase, decisions)

    def test_tracked_files_have_no_private_details_or_absolute_machine_paths(self):
        patterns = {
            "owner email": "ghurbal" + "." + "akbar" + "@" + "gmail.com",
            "real bucket name": "akbar" + "-december-2024-" + "backup",
            "local home prefix": "/" + "home/",
            "notebook root prefix": "/" + "content/",
        }
        for label, pattern in patterns.items():
            with self.subTest(private=label):
                cp = subprocess.run(
                    ["git", "-c", "core.quotepath=false", "grep", "-a",
                     "-l", "-F", "-e", pattern, "--", "."],
                    cwd=str(BASE), capture_output=True, text=True,
                    encoding="utf-8")
                self.assertIn(cp.returncode, (0, 1), cp.stderr)
                hits = [line for line in cp.stdout.splitlines() if line]
                self.assertEqual(hits, [], f"{label} found in tracked files: {hits[:10]}")


if __name__ == "__main__":
    unittest.main()
