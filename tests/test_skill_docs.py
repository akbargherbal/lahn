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


def _v014_production_doc_violations(text):
    found = list(_v013_doc_violations(text))
    if re.search(r"(?<![A-Za-z0-9])v\d+\.\d+", text):
        found.append("version-history")
    low = text.lower()
    for pattern in V014_DEV_META_PATTERNS:
        if pattern.lower() in low:
            found.append(pattern)
    return found


class SkillDocsTest(unittest.TestCase):
    def test_skill_frontmatter_has_release_version(self):
        import re
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---", 2)[1]
        m = re.search(r'^version:\s*"?([0-9][^"\s]*)"?\s*$', front, re.M)
        self.assertTrue(m, "SKILL.md frontmatter must carry a version field")
        changelog = (BASE / "CHANGELOG.md").read_text(encoding="utf-8")
        latest = re.search(r'^## v([^\s—]+)', changelog, re.M)
        self.assertTrue(latest, "CHANGELOG.md must have a version heading")
        self.assertEqual(m.group(1), latest.group(1))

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
        for phrase in ["plan_scaffold.py", "plan_worksheet.py", "plan_compile.py",
                       "verify_provenance.py", "yue2_export.py", "check.py",
                       "--compare", "melisma.positions", "target_last_midi",
                       "work.abc", "score.abc", "full_bank", "duration_prior"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertIn('"phrase": {"card": "ref_037:e01", "segment": 0, "start_midi": 57}', text)
        self.assertIn('"template": [2,1,2,2,2,1,2,1,3]', text)
        self.assertIn("G4A2B4=c4^A4^G2=G4=A2^G6|", text)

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
        self.assertNotIn("legacy/no-phrase", text)
        self.assertIn('"phrase_lines": 2', text)
        self.assertIn('"phrase_line_share": 0.6666666666666666', text)

        section3 = text.split("## 3)", 1)[1].split("## 4)", 1)[0]
        plan_blocks = re.findall(r"```json\s*\n(.*?)\n```", section3, re.S)
        self.assertTrue(plan_blocks)
        plan = json.loads(plan_blocks[0])
        self.assertEqual(plan.get("scale_map"), "diatonic")
        self.assertEqual(plan["lines"][0]["phrase"]["card"], "ref_037:e01")
        self.assertEqual(plan["lines"][1]["phrase"]["segment"], 1)

        compiled_text, manifest = P.compile_plan(plan, BASE / "bank")
        self.assertEqual(manifest["summary"]["phrase_lines"], 2)
        self.assertAlmostEqual(manifest["summary"]["phrase_line_share"], 2 / 3)
        self.assertEqual(manifest["summary"]["full_bank_lines"], 2)
        self.assertEqual(manifest["summary"]["free_lines"], 1)
        self.assertEqual(manifest["summary"]["rest_share_estimate"], 0.3229)

        summary_sec = text.split("من ملخص البيان:", 1)[1]
        summary_blocks = re.findall(r"```json\s*\n(.*?)\n```", summary_sec, re.S)
        self.assertTrue(summary_blocks)
        self.assertEqual(json.loads(summary_blocks[0]), manifest["summary"])

        brief_sec = text.split("ناتج `--brief --compact`:", 1)[1]
        brief_blocks = re.findall(r"```json\s*\n(.*?)\n```", brief_sec, re.S)
        self.assertTrue(brief_blocks)
        actual_verify = V.verify(compiled_text, plan, BASE / "bank")
        self.assertTrue(actual_verify["pass"], actual_verify["issues"])
        self.assertEqual(json.loads(brief_blocks[0]),
                         V._brief_report(actual_verify))

        abc_sec = text.split("`work.abc` الناتج:", 1)[1]
        abc_blocks = re.findall(r"```\n(.*?)\n```", abc_sec, re.S)
        self.assertTrue(abc_blocks)
        self.assertEqual(abc_blocks[0] + "\n", compiled_text)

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
                       "unofficial benchmark", "v0.6.0", "checkpoint"):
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
        import re
        skill = (BASE / "SKILL.md").read_text(encoding="utf-8")
        front = skill.split("---", 2)[1]
        m = re.search(r'^version:\s*"?([0-9][^"\s]*)"?\s*$', front, re.M)
        self.assertTrue(m)
        version = m.group(1)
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
        self.assertIn("tool_trace", root_readme)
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
                       "24,000", "REUSE earlier panel cards", "work.abc",
                       "score.abc", "full_bank", "free_lines"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

        poem_match = re.search(r"^```\n(\[Verse 1.*?)\n```$", text, re.S | re.M)
        self.assertTrue(poem_match)
        poem = poem_match.group(1) + "\n"

        section0 = text.split("## 0)", 1)[1].split("## 1)", 1)[0]
        scaffold_cmd = re.search(r"plan_scaffold\.py(.*)", section0).group(1)
        for flag in ("--meter 4/4", "--key D", "--bpm 110",
                     '--title "مثال توضيحي قصير"'):
            self.assertIn(flag, scaffold_cmd)

        section1 = text.split("## 1)", 1)[1].split("## 2)", 1)[0]
        blocks1 = re.findall(r"```json\s*\n(.*?)\n```", section1, re.S)
        self.assertGreaterEqual(len(blocks1), 2)
        lines_request = json.loads(blocks1[0])
        option_excerpt = json.loads(blocks1[1])

        base = S.scaffold_from_text(poem, meter="4/4", key="D", bpm=110,
                                    title="مثال توضيحي قصير")
        self.assertEqual([(l["line"], l["section"], l["role"]) for l in base["lines"]],
                         [(l["line"], l["section"], l["role"])
                          for l in lines_request["lines"]])

        with tempfile.TemporaryDirectory(prefix="prod_example_", dir="/tmp/opencode") as tmp:
            td = Path(tmp)
            lines_path = td / "lines.json"
            lines_path.write_text(json.dumps(lines_request, ensure_ascii=False), encoding="utf-8")
            wp = subprocess.run(
                [sys.executable, str(BASE / "scripts" / "plan_worksheet.py"),
                 "--input", str(lines_path), "--out", str(td / "worksheet.json"),
                 "--summary", "--brief", "--compact"],
                capture_output=True, text=True, encoding="utf-8", timeout=180)
            self.assertEqual(wp.returncode, 0, wp.stderr or wp.stdout)
            self.assertLessEqual(len(wp.stdout), 24000)
            worksheet = json.loads((td / "worksheet.json").read_text(encoding="utf-8"))
            option = next(o for p in worksheet["phrase_cards"]["panels"]
                          for o in p["options"] if o["id"] == "ref_004:e26")
            self.assertEqual(option["duration_profile"], option_excerpt["duration_profile"])
            self.assertEqual(option["answer"]["id"], option_excerpt["answer"]["id"])
            self.assertIs(option["answer"]["same_track"], True)
            self.assertEqual(option["answer"]["instrument_block"],
                             option_excerpt["answer"]["instrument_block"])

        section2 = text.split("## 2) الاختيار والدمج", 1)[1].split("## 3)", 1)[0]
        blocks = re.findall(r"```json\s*\n(.*?)\n```", section2, re.S)
        self.assertGreaterEqual(len(blocks), 2)
        choices = json.loads(blocks[0])
        snippet = json.loads(blocks[1])
        self.assertEqual(choices["lines"][0]["phrase"]["card"], "ref_004:e26")
        self.assertEqual(choices["lines"][1]["phrase"]["segment"], 1)
        self.assertEqual(choices["lines"][2]["rhythm"]["template"], [2,1,2,2,2,1,2,1,3])
        self.assertEqual(choices["lines"][2]["contour"]["steps"], [2,2,1,-2,-2,-1,2,-1])
        self.assertEqual(snippet, {"instrument": [{
            "role": "answer", "after_line": 2,
            "card": "ip:ref_004:005", "start_midi": 69}]})

        assembled, meta = A.assemble_plan(base, choices, BASE / "bank")
        self.assertEqual(meta["status"], "ok")
        self.assertTrue(meta["complete"])
        self.assertEqual(assembled["title"], "مثال توضيحي قصير")
        self.assertNotIn("instrument", assembled)
        self.assertNotIn("instrument", choices)
        compiled_text, manifest = P.compile_plan(assembled, BASE / "bank")
        summary = manifest["summary"]
        self.assertEqual(summary["phrase_lines"], 2)
        self.assertEqual(summary["full_bank_lines"], 2)
        self.assertEqual(summary["free_lines"], 1)
        self.assertEqual(summary["nominal_duration_s"], 13.09)
        self.assertEqual(summary["rest_share_estimate"], 0.2188)
        self.assertEqual(summary["total_ticks_32"], 192)
        self.assertEqual(manifest.get("instrument"), None)
        verify = V.verify(compiled_text, assembled, BASE / "bank")
        self.assertTrue(verify["pass"], verify["issues"])
        brief = V._brief_report(verify)
        self.assertEqual(brief["verified_lines"], 3)
        self.assertEqual(brief["verified_share"], 1.0)

        brief_sec = text.split("## 3) الترجمة والتحقق", 1)[1].split("## 4)", 1)[0]
        json_blocks = re.findall(r"```json\s*\n(.*?)\n```", brief_sec, re.S)
        self.assertTrue(json_blocks)
        self.assertEqual(json.loads(json_blocks[0]), brief)
        abc_match = re.search(r"^```\n(X:1\n.*?)\n^```$", brief_sec, re.S | re.M)
        self.assertTrue(abc_match)
        self.assertEqual(abc_match.group(1) + "\n", compiled_text)

        choices_answer = dict(choices)
        choices_answer["instrument"] = snippet["instrument"]
        assembled_answer, meta_answer = A.assemble_plan(base, choices_answer, BASE / "bank")
        self.assertTrue(meta_answer["complete"])
        ins_text, ins_manifest = P.compile_plan(assembled_answer, BASE / "bank")
        ins_summary = ins_manifest["summary"]
        self.assertEqual(ins_summary["nominal_duration_s"], 15.27)
        self.assertEqual(ins_summary["total_ticks_32"], 224)
        ins_block_summary = ins_manifest["instrument"]["summary"]
        self.assertEqual(ins_block_summary["n_blocks"], 1)
        self.assertEqual(ins_block_summary["n_bars"], 1)
        self.assertEqual(ins_block_summary["n_notes"], 9)
        self.assertIn("V: Ins", ins_text)
        ins_verify = V.verify(ins_text, assembled_answer, BASE / "bank")
        self.assertTrue(ins_verify["pass"], ins_verify["issues"])
        self.assertEqual(ins_verify["instrument"]["verified_blocks"], 1)
        self.assertEqual(ins_verify["instrument"]["verified_share"], 1.0)
        self.assertEqual(ins_verify["instrument"]["n_notes"], 9)

        with tempfile.TemporaryDirectory(prefix="prod_example_", dir="/tmp/opencode") as tmp:
            td = Path(tmp)
            for label, p, abc_text in (("plain", assembled, compiled_text),
                                       ("answer", assembled_answer, ins_text)):
                plan_path = td / f"{label}.json"
                work_path = td / f"{label}.abc"
                plan_path.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
                work_path.write_text(abc_text, encoding="utf-8")
                cp = subprocess.run(
                    [sys.executable, str(BASE / "scripts" / "check.py"),
                     str(work_path), "--gate", "--compact"],
                    capture_output=True, text=True, encoding="utf-8", timeout=120)
                self.assertEqual(cp.returncode, 0, cp.stderr or cp.stdout)
                gate = json.loads(cp.stdout)
                self.assertEqual(gate.get("status"), "accepted")
                self.assertEqual(gate.get("exit_code"), 0)
                vp = subprocess.run(
                    [sys.executable, str(BASE / "scripts" / "verify_provenance.py"),
                     "--work", str(work_path), "--plan", str(plan_path),
                     "--brief", "--compact"],
                    capture_output=True, text=True, encoding="utf-8", timeout=120)
                self.assertEqual(vp.returncode, 0, vp.stderr or vp.stdout)
                self.assertTrue(json.loads(vp.stdout).get("pass"))

                score_path = td / f"{label}.score.abc"
                sidecar_path = td / f"{label}.sidecar.json"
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
                self.assertEqual(ycheck["summary"]["voices"]["Vocal"]["notes"], 36)
                if label == "answer":
                    self.assertEqual(ycheck["summary"]["voices"]["Ins"]["notes"], 9)
                    self.assertEqual(ycheck["summary"]["voices"]["Vocal"]["measures"], 8)
                else:
                    self.assertEqual(ycheck["summary"]["voices"]["Ins"]["notes"], 0)
                    self.assertEqual(ycheck["summary"]["voices"]["Vocal"]["measures"], 7)
                sp = subprocess.run(
                    [sys.executable, str(BASE / "scripts" / "check.py"),
                     str(score_path), "--gate", "--compact",
                     "--sidecar", str(sidecar_path), "--maqam", "Ajam"],
                    capture_output=True, text=True, encoding="utf-8", timeout=120)
                self.assertEqual(sp.returncode, 0, sp.stderr or sp.stdout)
                self.assertEqual(json.loads(sp.stdout).get("status"), "accepted")

    def test_v014_production_doc_json_examples_parse(self):
        for rel in ("docs/skill/بطاقات-البنك.md", "docs/skill/مرجع-الأدوات.md",
                    "docs/skill/مثال-كامل.md"):
            text = (BASE / rel).read_text(encoding="utf-8")
            for i, block in enumerate(
                    re.finditer(r"^[ \t]*```json\n(.*?)\n^[ \t]*```", text, re.S | re.M), 1):
                with self.subTest(doc=rel, block=i):
                    json.loads(block.group(1))

    def test_v014_card_reference_example_matches_real_card(self):
        text = (BASE / "docs" / "skill" / "بطاقات-البنك.md").read_text(encoding="utf-8")
        block = re.search(r"```json\s*\n(.*?)\n```", text, re.S)
        self.assertTrue(block)
        shown = json.loads(block.group(1))
        card = None
        for line in (BASE / "bank" / "cards.jsonl").read_text(encoding="utf-8").splitlines():
            obj = json.loads(line)
            if obj.get("id") == shown["id"]:
                card = obj
                break
        self.assertIsNotNone(card)
        for key in ("id", "unit_type", "tier", "ref", "lines"):
            self.assertEqual(shown[key], card[key], key)
        for key, value in shown["features"].items():
            self.assertEqual(card["features"][key], value, key)
        for handle in shown["adaptation_handles"]:
            self.assertIn(handle, card["adaptation_handles"])
        self.assertTrue(card["excerpt"].startswith(shown["excerpt"].split("\n…")[0]))


if __name__ == "__main__":
    unittest.main()
