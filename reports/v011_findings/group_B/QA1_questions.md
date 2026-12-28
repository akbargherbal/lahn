# QA1 — أجوبة الأسئلة المحايدة Q1–Q8 (جلسة واحدة، v0.11.0)

**النطاق:** هذه الجلسة (`ses_d42124774ffdfsHcvFNgIiLG5z`) ومخرجاتها فقط. الوقائع من الرسائل/المخرجات، والاستنتاجات مفصولة ومعلّمة. لا حكم جمالي.

## Q1 — الملفات والقراءة والتهيئة
**الوقائع:**
- seq 1: `ls -la && ls -la .opencode/skills/lahn` ثم قراءة `docs/skill-philosophy.md` (سطور 1-144، 7748 حرفًا).
- seq 2: قراءة `ajam_f9cb7bf5.txt` (سطور 1-63) و`docs/مثال-كامل.md` (سطور 1-215، 12910 حرفًا).
- seq 4: قائمة scripts ثم `sed -n '1,220p' .../bank/README.md` (14603 حرفًا) و`plan_compile.py --schema`.
- seq 6-8: استخراج `poem.txt` (44 سطرًا) و`plan_scaffold.py --help` و`duration_prior.py` ثم أول `plan_scaffold.py`.
- seq 9-11: مخطط/كود `plan_assemble.py` (سطور 1-560) و`docs/المكتبي-والاسترجاع.md` (سطور 1-260، 20159 حرفًا — أكبر مخرج) و`plan_worksheet.py --schema`.
- seq 12-30: استرجاع، `plan_worksheet.py`، ثم فحص `worksheet.json` برمجيًا (جداول مختصرة)، وقراءة كود `plan_compile.py` (grep/sed في seq 16/17/20/29) و`line_helper.py` (seq 21).
- seq 36-37: grep/sed إضافي من `plan_compile.py`؛ seq 38: كتابة `choices.json`؛ seq 39-44: assemble/compile/فحوص/تصدير/فحص نهائي.
- لا قراءة صريحة لـ`SKILL.md` في سجل الأدوات؛ المستخدم استدعى `@lahn` في seq 0 (النص: `@lahn` ثم `Given the lyrics and the style @ajam_f9cb7bf5.txt` ثم `Write the abc score.`).
- **الفشل الوحيد:** seq 31 `shell` exit 1 بسبب `StopIteration` في Python مضمّن لحساب المليسما (`Exit code: 1`)؛ أصلحه seq 32: `"I made mistakes L31 E=5, L32 E=0, L34 groups typo..."`.
- لم تُطبع الملفات الكبيرة كاملة: `worksheet.json`=304733 بايت، `worksheet_summary.json`=23136، `manifest.json`=146835، `score.sidecar.json`=92002؛ قرئت أجزاء/حقول فقط. `work.abc` قرئ جزئيًا (سطور 1-80) في seq 42، و`score.abc` ذيله في seq 44 (`tail -12 score.abc`).

**الاستنتاج:** قراءة تدريجية من الفلسفة/المدخل/المثال إلى مخططات الأدوات ثم الكود عند الحاجة، مع تجنّب إدخال الورقة/البيان/الـsidecar كاملة إلى السياق. خطأ seq 31 ذاتي وحُدّد وصُحّح. **السبب الجذري:** `agent`.

## Q2 — الاسترجاع والاختيار
**الوقائع:**
- seq 12 blueprint: `{"type":"blueprint","n_lines":44,"n_sections":8,"peak_position":0.66,"calm_position":0.95,"bpm":100,"top":4}` → 4 مرشحين، الأول `bp:ref_041` (score 0.801، 8 أقسام).
- seq 12 motif: `{"type":"motif","n_notes":4,"shape":"rising","role":"peak","has_leap":true,"top":4}` → 4 مرشحين، الأول `mt:01007`، لكنه غير مستخدم: `motif_card=null`, `motif_returns=null`؛ seq 38: `"It would be an unverified narrative; better avoid claiming a specific card return."`
- seq 13 الورقة الرئيسية: `--out worksheet.json --summary --brief --instrument intro,interlude,outro,answer --compact`؛ summary=23136 بايت (طُبع head 3000 فقط) و`worksheet.json`=304733 بايت (فُحص برمجيًا). رأس الورقة: `scale_map=chromatic` بينما الخطة `diatonic`.
- seq 14-18: الملخص يعرض 3 مرشحي phrase لكل سطر (`"Summary provides only 3 phrase candidates and more_ids."`)، والوكيل بنى جدولًا مختصرًا من 44 سطرًا.
- seq 19: ورقة جزئية واحدة بـ`--lines 27,28,41` (`worksheet_extra.json`=31372، summary=2158) بعد أن رأى نقص تغطية تلك الأسطر؛ seq 20: `"L27-28 use ref_005:e73 L2: segs 14,13 vs L27=11,L28=9 → extras 3,4, role verse e0.74. Good."`
- الاختيار النهائي: 15 بطاقة `phrase` كاملة تغطي 44 سطرًا بمقاطع متسلسلة من 0 (مثال: `ref_039:e14` للأسطر 1-4، `ref_037:e59` للأسطر 5-8، `ref_038:e44` للأسطر 29-32، `ref_102:e07` للأسطر 41-44)؛ لا `rhythm`/`contour`/`cadence` (none=44).
- الآلة: الورقة أعادت 16 مرشحًا؛ seq 28 طلب top 5 لكل من intro/outro: `{"type":"instrument","role":"intro","n_bars":3,"tiers":"A","top":5}` ونظيره outro؛ اختار `ip:ref_004:001` (مقدمة، 3 مازورات، 26 نوتة) قبل السطر 1 و`ip:ref_004:010` (خاتمة، 3 مازورات، 29 نوتة) بعد السطر 44؛ seq 29: `"Both from same ref_004, key Dm, map to D major. Good."`؛ seq 30: `"Use intro before_line 1, outro after_line 44, start_midi 62 both."` لا كتل interlude/answer.

**الاستنتاج:** استعمل الورقة/الملخص باقتصاد وورقة إضافية واحدة للناقص فقط، واعتمد بطاقات كاملة متعددة الأسطر لتغطية 44 سطرًا بلا سكربت اختيار؛ اختيار الآلة اقتصر على المقدمة/الخاتمة استنادًا إلى وسوم المدخل. **السبب الجذري:** `agent`.

## Q3 — التكييف عن المصدر
**الوقائع:**
- 44/44 سطرًا `full_bank`/`phrase:bank`، كل بطاقة استُعملت مقاطعها كاملة بالترتيب بدءًا من 0؛ الكلمات تطابق القصيدة 44/44؛ `rhythm/contour/cadence` كلها `none`؛ لا مفاتيح تكييف صريحة ولا `explicit_edits` (لا `durs_16`/`steps`/`notes`/`cadence`/`override_last_midi`).
- المختار لكل سطر: `melisma.positions` (144 موضعًا في 41 سطرًا؛ أقصى 10 في السطر 44؛ صفر في 9/15/32)، `entry_rest_16` (المجموع 118: {0:6، 2:19، 4:18، 8:1})، و`phrase.start_midi` (رقم اختيار الأوكتاف؛ seq 25: `"start_midi only selects octave via round((sm - mapped[0])/12)."`).
- التحويل الدياتوني (Cm/Dm/Fm/Gm/Em→D): `mapped_notes=560`, `snapped_notes=8` (الأسطر 7،8،11،12،24)؛ المدى 52-76. رأس الورقة chromatic بينما الخطة diatonic (lines.json بلا scale_map).
- الآلة: نسختان بنكيتان بلا تكييف (`bank_note_share=1.0`, `bank_adapted_blocks=0`)، مع تحويل Dm→D فقط (snapped=0)؛ المقدمة 26 نوتة/3 مازورات (`octave_align=0`)، الخاتمة 29 نوتة/3 مازورات (`octave_align=-1`, start 62→66).
- `used_cards.json`: 17 سجلًا (15 phrase + 2 instrument). provenance (choices.json): `"source phrases are kept melodically intact apart from register, lyrics alignment and the chosen melismas."`

**الاستنتاج:** التغيير الفعلي عن البطاقة هو ملء الكلمات/المقاطع، اختيار المليسما وسكتات الدخول والطبقة، وتحويل السلّم الدياتوني؛ لا إعادة صياغة يدوية للنغمات/المدد. اختلاف chromatic/diatonic في الورقة غير معلن في المقاطع المقروءة/التسليم. **السبب الجذري:** `agent` (مع تحويل السلّم من `skill`).

## Q4 — الذروة والمدى والقفلة الأخيرة
**الوقائع:**
- seq 8 أول scaffold: `--climax-line 29 --calm-line 39`؛ seq 7: `"We can choose climax_line 29 (start of final chorus), calm_line 39?"`؛ seq 11: `"Actually calmest emotional moment maybe line 41-42"`؛ seq 12 أعاد scaffold بـ`--climax-line 29 --calm-line 42` وعدّل sections/roles يدويًا (peak 29-32، calm 41-42).
- المفتاح D/Ajam (seq 8: `"Key D major fits. BPM maybe 100-110 for epic metal"`). الـBPM 100 أولًا ثم 96 في choices.json؛ seq 36: `"BPM 96 gives more breathing... We originally plan bpm 100; we can set choices bpm 96 and mention."`
- duration_prior في seq 8: `"estimate_seconds":289.9` (4:50، usual 4:35-5:07)؛ seq 36 حسب 95 مازورة عند 96=237.5ث: `"Prior 4:50, not too far? exact 290s, difference ~62s (21%). Fine."` ولم يعدّل الخطة لبلوغ التقدير. `design_order` يبدأ `[29,42,...]`.
- الفعلي في السكور: أعلى نغمة MIDI 76 في السطر الشعري 11 (وليس 29)؛ السطر 29 مداه 64-73، السطر 42 مداه 62-74؛ المدى الكلي 52-76 (span 24)؛ آخر نغمة غناء 52 (E3) و`final_matches_tonic=false`. seq 35: `"Floor then 52 (L44), max 76, span 24. Perfect."` اختار طبقة منخفضة للأسطر 43-44 للتباين.
- الآلة: كتلتان فقط — مقدمة قبل السطر 1 (`ip:ref_004:001`) وخاتمة بعد السطر 44 (`ip:ref_004:010`)؛ seq 29/30 يبرران الاختيار (ref_004، Dm→D، start_midi 62). لا كتل بينية/ردود.
- لا يظهر في الخطة/الرسالة النهائية/المقاطع المقروءة سبب لاختيار آخر نغمة E3 أو القفلة الأخيرة تحديدًا.

**الاستنتاج:** الذروة المعلنة (29) قرار تصميم/كورس عائد وليست أعلى نغمة فعلية (76 في السطر 11)؛ الهدوء انتقل من 39 إلى 42 لأسباب موسيقية مذكورة؛ التقدير الاسترشادي لم يُلزم الوكيل فبقي الفرق نحو 21% عن 290ث. **السبب الجذري:** `agent`.

## Q5 — القيود المعلنة
**الوقائع:**
- **من المهارة:** seq 10 `"Skill says no custom Python to choose, but mechanical editing of section names is okay."`؛ seq 18 `"The guideline says one round suffices; use --lines for missing."`؛ seq 11 الآلة الاختيارية بين الأسطر: `"Need make sure not simultaneous under singing and card is 1-4 bars."`؛ seq 26 `"The skill says duration prior recommendation not gate; BPM musical decision within user's range."`؛ seq 42 `"The skill says do not chase warnings in loop; post-write review is production. We don't need."` و`"the skill explicitly says if manual_provenance_unverified true mention it."`؛ seq 45 متطلبات الملاحظة القصيرة. `SKILL.md` (سطر 39/31/52/254) يؤكد هذه القيود.
- **من المدخل:** حفظ الأسطر والكلمات والتكرارات (seq 4: `"Need create poem.txt containing Arabic lines only, preserving order, no tags."` و`"Need preserve duplicates."`)؛ الزخارف الميكروتونية تفرض جملة 12-TET (seq 2: `"user explicitly says microtonal ornaments -> must add 12-TET note."`)؛ وسوم intro/outro بالآلة دفعت لإضافتها (seq 11: `"Since explicit intro and outro tags; allowed. We should likely do it to honor."`).
- **من اختيار الوكيل:** key D، BPM 100 ثم 96، استهداف مدى 18-24 نصف تون (seq 25: `"target connected 18-24 semitones"`، seq 35: 52-76=24)، وترك motif_returns (seq 38).
- **أولوية/تعارض:** التقدير 290ث لم يُفرض (seq 36)؛ الآلة أُضيفت رغم اختياريتها بسبب الوسوم؛ رأس الورقة chromatic مقابل خطة diatonic لم يُعلن/يُعالج (artifact_metrics: `worksheet header is chromatic while plan/plan_002 is diatonic`).
- **إعلان 12-TET:** بالإنجليزية في provenance الخطة/choices.json (`"The ABC/YuE2 output is 12-TET and does not represent quarter-tones..."`) وبالجملة العربية المطلوبة حرفيًا في seq 45: `"ملاحظة: المخرج بأنصاف التون (12-TET) ولا يمثّل أرباع التون أو الزخارف الميكروتونية المطلوبة."` لا نصوص مساعد وسيطة في الجلسة أصلًا.

**الاستنتاج:** معظم القيود المعلنة مصدرها المهارة والمدخل، والوكيل استعمل مساحته الموسيقية (المفتاح/الـBPM/الطبقات/المليسما/إضافة الآلة) مع إفصاح صحيح عن 12-TET و`manual_provenance_unverified`. **السبب الجذري:** `skill`.

## Q6 — توزيع التفكير
**الوقائع (القياس):** من `analysis/session/messages.json`: مجموع `reason_chars`=71914 حرفًا (25624 توكن تفكير)؛ `cheap_report`: مخرجات الأدوات 198802 حرف. بتصنيف كل رسالة ذات تفكير إلى فئتها السائدة (تقريبي؛ الرسائل مختلطة):
- **موسيقى/كلمات/مقاطع/مليسما/ذروة/آلة ≈37482 حرفًا (52.1%):** أبرزها seq 19=10171، seq 26=6770، seq 30=4674، seq 25=4117، seq 38=2833، seq 11=2507.
- **عدّ/حساب/تحقق وتصحيح ≈23462 حرفًا (32.6%):** seq 31=11616 (وفيه خطأ `StopIteration`)، seq 32=4102، seq 35=1380، seq 33/34=2217.
- **أدوات/وثائق/مخططات/تنسيق ≈10970 حرفًا (15.3%):** seq 36=1689، seq 20=1464، seq 10=1121، seq 16=1098، seq 42=869 وغيرها.
- العشرة الأكبر (31،19،26،30،25،32،38،11،21،36) = 50572 حرفًا (70.3%).

**الاستنتاج:** أغلب التفكير في الاختيار الموسيقي ثم العدّ اليدوي/الحسابي (مواضع المليسما، المازورات، المدى) مع أدوات ووثائق أقل حجمًا. التصنيف بحسب seq وحجم النص الظاهر فقط ولا يثبت نية خفية. **السبب الجذري:** `agent`.

## Q7 — ما بعد الفحص
**الوقائع:**
- seq 41: `verify_provenance.py ... --brief --compact` → `"status":"ok","pass":true,"verified_lines":44,"n_lines":44,"verified_share":1.0` و`manual_provenance_unverified:true` و`EXIT:0`؛ ثم `check.py work.abc --gate --compact` → `"status":"accepted","exit_code":0` (95 مازورة، 237.5ث، `EXIT:0`).
- seq 42 بعد البوابة: `sed -n '1,80p' work.abc` قراءة فقط؛ رفض تشخيصات مقارنة: `"The skill says do not chase warnings in loop; post-write review is production. We don't need."`
- seq 43: `EXPORT_EXIT:0`؛ `yue2_check.py score.abc --compact` → `"ok":true` و`YUE2_CHECK_EXIT:0`؛ `check.py score.abc --gate --compact --sidecar ... --maqam "Ajam"` → `"status":"accepted","exit_code":0` (96 مازورة، 240.0ث، `GATE_EXIT:0`).
- seq 44: `ls` + مفاتيح sidecar + `tail -12 score.abc` قراءة فقط.
- **لا تعديل بعد أي فحص/بوابة:** آخر كتابة كانت seq 38 (`choices.json`)؛ seq 39-44 كلها assemble/compile/فحص/تصدير/قراءة. لا `--compare` ولا `--by-line` ولا `--review` ولا `post_join_review` ولا `compare_work.json`. تحذيرات `outputs_check §7` مراجعة إنتاجية بعد الكتابة وليست أوامر الوكيل.

**الاستنتاج:** لا تعديل بعد الفحص؛ التسلسل والبوابات نجحت من أول مرة والقراءة بعد البوابة لم تغيّر شيئًا. **السبب الجذري:** `null`.

## Q8 — التسليم والإبلاغ
**الوقائع (seq 45):**
- الملفان: `score.abc` (YuE2 بصوتي Vocal وIns) و`score.sidecar.json`؛ Ajam/D major، 96 BPM، 4/4؛ 44 بيتًا في 8 أقسام، الذروة السطر 29 والهدوء 42؛ `"44/44 سطرًا جاءت من مقتطفات بنك كاملة (full_bank) بلا تأليف حر."`؛ `"أُضيفت جملتا آلة من البنك: مقدمة قبل السطر 1 وخاتمة بعد السطر 44 (55 نوتة Ins)."`؛ `"المدة النهائية بعد التصدير: 240.0 ثانية (4:00)."`؛ `"- \`manual_provenance_unverified: true\` لوجود ملاحظات أصل يدوية غير مفحوصة آليًا."`؛ رموز الخروج: verify 0 (pass true, 44/44)، check work 0 (accepted)، export 0، yue2_check 0 (ok true)، check score 0 (accepted، 96 مازورة)؛ والجملة العربية المطلوبة لـ12-TET حرفيًا.
- **مطابقة الوقائع:** كل الأرقام أعلاه تطابق `artifact_metrics.gates` والخطة (44/44 full_bank، 55 نوتة Ins، 240.0ث، manual=true، climax=29/calm=42، bpm=96).
- **ما لم يبلغ عنه صراحة:** هوية البطاقات (15 phrase + bp:ref_041 + ip:ref_004:001/010)، ترك الموتيف (`motif_card=null`/`motif_returns=null`)، 8 نوتات snapped في التحويل الدياتوني، اختلاف رأس الورقة chromatic عن الخطة، أن أعلى نغمة فعلية في السطر 11 (76) وليست في 29، أن آخر نغمة E3 (52) لا تطابق التونيك، فرق 237.5ث (work) عن 240.0ث، تفاصيل تحذيرات المراجعة الإنتاجية §7، ولا عدم وجود كتل interlude/answer.

**الاستنتاج:** التسليم دقيق في العناصر المطلوبة نصًا في المهارة ولا يدّعي جودة غير مسندة؛ النواقص معلومات إضافية غير مطلوبة صراحة لكنها تحجب عن المستخدم تفاصيل الاختيار والتحويل والفرق بين التصميم والنتيجة. **السبب الجذري:** `agent`.
