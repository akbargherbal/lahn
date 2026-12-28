# QA3 — التحقق المتقاطع والأسئلة المفتوحة (الجلسة dsl_01 / ses_d43fc656 وحدها)

**النطاق:** هذه الجلسة وحدها ومخرجاتها. لا جلسة أخرى، ولا شبكة، ولا قراءة لملف الجلسة الخام؛ اقتباسات التفكير عبر `analysis/slice.py` فقط (نافذة ≤800 حرف لكل رسالة؛ كل اقتباس ≤300 حرف).
**المراجع:** `outputs_check.md`، `artifact_metrics.json`، `outputs.zip`، `tool_calls.json`، `summary.json`، `cheap_report.md`.

## 1) ما تطابق (لا mismatches على مستوى الأرقام)

- المكالمات والمخارج: 26 استدعاء أداة (`shell`=25, `write`=1); جميع المخارج 0 باستثناء `write` (`exit=null`); `non_zero_exits` فارغ. يطابق `tool_calls.json`/`summary.json` précisément.
- أعداد السكربتات: `plan_scaffold`=3, `plan_worksheet`=3, `retrieve`=3, `plan_assemble`=2, `plan_compile`=2, `check`=2, `verify_provenance`=1, `yue2_export`=1, `yue2_check`=1. يتطابق.
- الاسترجاع الفعلي: نداءان اثنان فقط عند seq6 (blueprint + motif); `--help`/`--schema` ليست تشغيلاً. المرشحون من `outputs.zip:blueprint_brief.json`/`motif_brief.json` يتطابقون حرفياً مع QA1/QA2:
  - blueprint: `bp:ref_037` 0.805, `bp:ref_041` 0.72, `bp:ref_126` 0.652, `bp:ref_038` 0.697.
  - motif: `mt:01007` 0.992, `mt:00812` 0.989, `mt:00727` 0.886, `mt:01270` 0.979.
- الاختيار: 11 بطاقة phrase فريدة في 12 كتلة/39 سطر phrase; `ref_041:e01` مكررة مرتين; `full_bank_lines=44/44`, `phrase_line_share=0.8863636`, `free_lines=0` (AM `plan.summary`, `sources`).
- التكييف: 39/39 المدد والاتجاه؛ متوسط تطابق الفواصل 0.6492؛ `scale_map` diatonic على 39 سطرًا؛ `mapped_notes=506`؛ `snapped_notes=7` في الأسطر 7, 8, 17, 31, 32, 41 (AM `adaptation`, `sources.per_line`).
- السطر 44: `start_midi=52`, `actual_last_midi=47` (B2), `source_last_midi=70`, 22 نغمة، melisma 12 (AM `sources.per_line` line 44).
- المدى: 47–76 = 29 نصف تون؛ الأدنى السطر 44؛ الأعلى السطر 42 (الذروة المعلنة) (AM `sections_register`).
- التكلفة QA2: 26 استدعاء، 11 بايثون مضمن، الجدار 293.8ث، الأدوات 97.2ث، الذروة 142,252 توكن عند seq27 (يطابق `cheap_report`/`summary`؛ فرق 293 مقابل 293.8 تقريب فقط).
- تسليم seq27: النص الكامل مطابق للمخرجات (الملفات، رموز الخروج 0، 4:31/271.43ث، 95 مازورة، full_bank 44، `manual_provenance_unverified=true`، تنبيه "الفحص ليس حكماً على الجمال") — التحقق من `slice.py seq27` (`text_chars=885`؛ كل رسائل المساعد الأخرى `text_chars=0`).
- استشهادات `SKILL.md` في QA1/QA2 (أسطر 27, 28–30, 37, 40, 48) مطابقة لملف `skill_snapshot/SKILL.md`.

## 2) ملاحظات ومطابقات ناقصة (ليست أخطاء أرقام)

1. **إسناد ملف غير دقيق في QA1:** QA1 تحيل `design.climax_line/calm_line/motif_card/provenance_manual_unverified/motif_returns_entries/join_lines/post_join_review` إلى `outputs.zip:plan.json`. في الحزمة، `plan.json` على المستوى الأعلى لا يحتوي على `design`؛ الكتلة موجودة في `outputs.zip:choices.json` (تحت مفتاح `plan`) ودمجتها `artifact_metrics.json` تحت `plan.design`. القيم صحيحة؛ الإسناد_FILE غير دقيق. **السبب الجذري:** `agent` (مسودة QA1).
2. **اقتباسات وراء نافذة slice (الصياغة الدقيقة غير مؤكدة):** seq5 ("Choose 84 BPM maybe... Vocal range around D3-D5 (MIDI 50-74)"), seq15 ("Need avoid copying entire song. We'll mix refs."), seq20 ("...ct:ref_064:L06 مع start 66 (F#4)... rhythm rt:01376"), seq26 ("That's low but within baritone...") تقع بعد أول 800 حرف من reasoning تلك الرسائل، ولم تُعاد صياغتها حرفياً ضمن سقف السلة. المادة متسقة مع المخرجات المرئية (bpm=84، key=D، السطر 42 يبدأ 52 وينتهي 47؛ seq20 تناقش `rt:01376`/الكنتور للسطر 42) لكن الصياغة الدقيقة غير مؤكدة. **السبب الجذري:** `tool` (تصميم `slice.py` نافذة أول 800 حرف).
3. **QA1 Q1:** حجم `skill-philosophy.md` (144 سطرًا/11,834 بايت) وملف المثال (193 سطرًا/12,680 بايت) غير قابل للتحقق من داخل الحزمة (خارج `outputs.zip`); مخرجات الأداة seq1/seq2 (7,643/11,811 حرف) مطابقة لـ`tool_calls.json`.
4. **قراءة الملخص "كاملاً":** نطاقات `sed` (30–220, 220–430, 430–700) + `head -c 3000` تغطي السطر 1–577 (الملف 577 سطرًا) مع تداخلات؛ مجموع أحرف المخرجات (22,067) ≠ بايتات الملف (23,348) بسبب التداخل والفرق بايت/حرف (نص عربي UTF-8). لا contradicción.
5. **تقريب QA2:** الجدار 293.8ث والأدوات 97.2ث ضد 293/97 في `cheap_report` — تقريب، غير جوهري.

## 3) أفضل 5 أدلة (seq + اقتباس حرفي ≤300 حرف)

1. seq7: "Blueprint bp:ref_037 matches 44 lines, 8 sections with exact same likely section sizes! Great. We'll adapt peak/calm positions to 42/44. Record provenance."
2. seq7: "Motif use mt:01270 maybe rising [5,2,1] durs [2,4,2,4], but actual returns need phrase reuse."
3. seq17: "phrase segment note count must equal syllables + melisma. ... We don't need to match source `_` distribution exactly; card has original syllables but we rewrite poem."
4. seq21: "ref_038:e59: extras 2,1,3,3. ... Now construct melisma positions for each segment. ... We can manually decide."
5. seq27: "الفحص الناجح يعني خلو الملف من العيوب المفحوصة، وليس حكمًا على جمال اللحن."

**الخلاصة:** لا يوجد mismatch رقمي بين QA1/QA2 والمصادر المحددة (`outputs_check.md`、`artifact_metrics.json`、`outputs.zip`). الملاحظات تقتصر على إسناد ملف واحد، واقتباسات تقع خارج نافذة `slice.py` (الصياغة الدقيقة غير مؤكدة)، وتقريبات زمنية تافهة.
