import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))

import plan_compile as P  # noqa: E402
import verify_provenance as V  # noqa: E402


V013_INSTALLED_DOCS = (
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
            "المسار السريع",
            "أخطاء شائعة تكلّف وقتًا",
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
        for shipped in ("scripts/review.py", "docs/الفاحص-والعتبات.md"):
            self.assertIn(shipped, allow)
        for repo_only in ("scripts/bank.py", "scripts/intake.py",
                          "bank/phrases.jsonl", "refs/excerpts.jsonl"):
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
        self.assertIn("docs/skill-philosophy.md", skill)
        agents = (BASE / "AGENTS.md").read_text(encoding="utf-8")
        for phrase in ("docs/skill-philosophy.md", "every session",
                       "unofficial benchmark", "v0.6.0", "checkpoint"):
            with self.subTest(agents_phrase=phrase):
                self.assertIn(phrase, agents)
        philosophy = (BASE / "docs" / "skill-philosophy.md").read_text(encoding="utf-8")
        for phrase in ("محطة التوقف", "v0.6.0", "7.5–8"):
            with self.subTest(philosophy_phrase=phrase):
                self.assertIn(phrase, philosophy)
        allow = (BASE / "install.sh").read_text(encoding="utf-8")
        self.assertIn("docs/skill-philosophy.md", allow)
        self.assertIn("scripts/tool_trace.py", allow)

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
        for phrase in ("unit_type", "سكربتات مساعدة", "مساعد ميكانيكي", "في الخطة:** `strict`"):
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
        for rel in V013_INSTALLED_DOCS:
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

if __name__ == "__main__":
    unittest.main()
