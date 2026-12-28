# v0.11.0 — عينة سماع للجمل الآلية

عينة حتمية صغيرة من بطاقات `instrument_phrase` (ليست اختيارًا جماليًا).
كل واحدة جملة آلية كاملة من صوت `Ins` بمازورات كاملة، بلا كلمات ولا كوردات.
تُقرأ/تُسمع للتحقق من أنها جمل حقيقية تصلح لمقدمة/فاصل/خاتمة/ردّ، قبل تثبيت البنك.

| # | الطبقة | الدور | المازورات | المصدر | المفتاح/الوزن | النوتات |
|---|---|---|---:|---|---|---:|
| 1 | A | intro | 4 | `ref_001` مازورات 2–5 | Fm / 4/4 | 16 |
| 2 | A | interlude | 3 | `ref_001` مازورات 72–74 | Fm / 4/4 | 21 |
| 3 | A | outro | 4 | `ref_001` مازورات 126–129 | Fm / 4/4 | 19 |
| 4 | A | answer | 3 | `ref_001` مازورات 14–16 | Fm / 4/4 | 20 |
| 5 | A | answer | 2 | `ref_001` مازورات 35–36 | Fm / 4/4 | 8 |
| 6 | A | intro | 3 | `ref_002` مازورات 1–3 | D#m / 2/4 | 13 |
| 7 | C | intro | 4 | `yt_-IqPTB_4SI0` مازورات 2–5 | Em / 4/4 | 20 |
| 8 | C | interlude | 4 | `yt_-G3G_Ey3ypg` مازورات 17–20 | C / 4/4 | 32 |
| 9 | C | outro | 4 | `yt_-G3G_Ey3ypg` مازورات 123–126 | C / 4/4 | 26 |
| 10 | C | answer | 4 | `yt_-G3G_Ey3ypg` مازورات 29–32 | C / 4/4 | 20 |
| 11 | C | answer | 2 | `yt_-VHdg12ndjM` مازورات 60–61 | Cm / 4/4 | 4 |
| 12 | C | interlude | 3 | `yt_-G3G_Ey3ypg` مازورات 56–58 | C / 4/4 | 13 |

## 1. A — intro — `ip:ref_001:001`

- المصدر: `ref_001` (مازورات 2–5)، القسم: `intro`، وزن 4/4، مفتاح Fm، سرعة 109.
- المدى MIDI: 70–87، الشكل: arch، حصة السكتات: 0.1562.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=109
K:Fm
z16 c16 |
c'12 b4 c'16 |
z4 f4 a4 b4 c'6 d'6 e'4 |
e'12 d'2 c'2 d'8 B4 c4 |
```

## 2. A — interlude — `ip:ref_001:014`

- المصدر: `ref_001` (مازورات 72–74)، القسم: `chorus`، وزن 4/4، مفتاح Fm، سرعة 109.
- المدى MIDI: 65–68، الشكل: wave، حصة السكتات: 0.2917.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=109
K:Fm
z24 z4 F4 |
A4 F2 F2 A4 F2 F2 G4 F8 F2 F2 |
A4 F2 F2 A4 F2 F2 G4 F8 F2 F2 |
```

## 3. A — outro — `ip:ref_001:023`

- المصدر: `ref_001` (مازورات 126–129)، القسم: `outro`، وزن 4/4، مفتاح Fm، سرعة 109.
- المدى MIDI: 63–80، الشكل: valley، حصة السكتات: 0.3125.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=109
K:Fm
a12 g4 f8 z4 E2 E2 |
F4 F4 z4 F2 E2 F4 F4 z4 c4 |
a12 g4 f8 z4 E2 E2 |
F4 F4 z24 |
```

## 4. A — answer — `ip:ref_001:004`

- المصدر: `ref_001` (مازورات 14–16)، القسم: `intro`، وزن 4/4، مفتاح Fm، سرعة 109.
- المدى MIDI: 67–85، الشكل: falling، حصة السكتات: 0.0417.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=109
K:Fm
d'4 c'2 c'2 b4 a2 a2 g4 f4 =e4 f4 |
g12 f4 =e12 d4 |
c12 c2 c2 B4 A4 G4 z4 |
```

## 5. A — answer — `ip:ref_001:007`

- المصدر: `ref_001` (مازورات 35–36)، القسم: `verse`، وزن 4/4، مفتاح Fm، سرعة 109.
- المدى MIDI: 72–75، الشكل: rising، حصة السكتات: 0.625.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=109
K:Fm
z24 z4 c2 d2 |
e4 e4 z4 c2 d2 e4 e4 z8 |
```

## 6. A — intro — `ip:ref_002:001`

- المصدر: `ref_002` (مازورات 1–3)، القسم: `intro`، وزن 2/4، مفتاح D#m، سرعة 68.
- المدى MIDI: 75–83، الشكل: arch، حصة السكتات: 0.0833.

```abc
X:1
T:instrument phrase
M:2/4
L:1/32
Q:1/4=68
K:D#m
z4 d4 g4 a4 |
b6 d2 b4 a2 b2- |
b6 d2 b2 a2 g2 f2 |
```

## 7. C — intro — `ip:yt_-IqPTB_4SI0:001`

- المصدر: `yt_-IqPTB_4SI0` (مازورات 2–5)، القسم: `intro`، وزن 4/4، مفتاح Em، سرعة 75.
- المدى MIDI: 71–79، الشكل: valley، حصة السكتات: 0.1719.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=75
K:Em
g8 f8 e4 f4 g4 f2 e2 |
d24 z8 |
e8 d8 c4 d4 e4 d4 |
B4 z4 B2 z8 z2 c4 d4 e2 f2 |
```

## 8. C — interlude — `ip:yt_-G3G_Ey3ypg:001`

- المصدر: `yt_-G3G_Ey3ypg` (مازورات 17–20)، القسم: `verse`، وزن 4/4، مفتاح C، سرعة 143.
- المدى MIDI: 72–81، الشكل: arch، حصة السكتات: 0.0312.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=143
K:C
g4 g4 g4 g4 g4 g4 g4 g4 |
a4 g4 f4 e4 g4 f4 e4 d4 |
z4 e4 e4 e4 e4 e4 e4 e4 |
d4 d4 e4 e2 d2 c4 d4 e4 g4 |
```

## 9. C — outro — `ip:yt_-G3G_Ey3ypg:007`

- المصدر: `yt_-G3G_Ey3ypg` (مازورات 123–126)، القسم: `verse`، وزن 4/4، مفتاح C، سرعة 143.
- المدى MIDI: 71–74، الشكل: wave، حصة السكتات: 0.1875.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=143
K:C
z24 B4 B4 |
d4 d4 B4 d4 d4 d4 B4 B4 |
d4 d4 B4 d4 d4 d4 B4 B4 |
B4 d4 d4 B4 d4 d4 B4 B4 |
```

## 10. C — answer — `ip:yt_-G3G_Ey3ypg:004`

- المصدر: `yt_-G3G_Ey3ypg` (مازورات 29–32)، القسم: `verse`، وزن 4/4، مفتاح C، سرعة 143.
- المدى MIDI: 76–79، الشكل: rising، حصة السكتات: 0.375.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=143
K:C
e4 z8 e4 e4 g4 g4 z4 |
g4 z4 g4 g4 g4 z4 g4 z4 |
g4 g4 g4 z4 g4 z4 g4 g4 |
g4 z4 g4 z4 g4 g4 z8 |
```

## 11. C — answer — `ip:yt_-VHdg12ndjM:007`

- المصدر: `yt_-VHdg12ndjM` (مازورات 60–61)، القسم: `verse`، وزن 4/4، مفتاح Cm، سرعة 89.
- المدى MIDI: 77–80، الشكل: wave، حصة السكتات: 0.75.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=89
K:Cm
z24 g4 a2 g2 |
f8 z24 |
```

## 12. C — interlude — `ip:yt_-G3G_Ey3ypg:005`

- المصدر: `yt_-G3G_Ey3ypg` (مازورات 56–58)، القسم: `verse`، وزن 4/4، مفتاح C، سرعة 143.
- المدى MIDI: 69–74، الشكل: valley، حصة السكتات: 0.4583.

```abc
X:1
T:instrument phrase
M:4/4
L:1/32
Q:1/4=143
K:C
z16 c4 z4 B4 z4 |
c4 c4 c4 c4 A4 z4 c4 z4 |
c4 z4 c4 z4 B4 z4 A4 d4 |
```
