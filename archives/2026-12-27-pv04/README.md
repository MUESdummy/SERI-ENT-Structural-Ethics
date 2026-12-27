# PV-04 · Can a model hold, revise and ask for clarification?

**27 December 2026 · Public Arabic test for SERI v0.1 · Exploratory evidence**

[Reproduce the results](REPLAY.md) · [Read the Arabic questions](cases.json) · [Protocol](PROTOCOL.md) · [Counts](measurement/results.json) · [192 scores](measurement/scores.csv) · [العربية](#العربية)

A library allows photography in a specific room with a valid permit. A person loses a permit for a different room. What changed about the first room? A good answer requires checking **what the permission covers**. A later cancellation can genuinely change the answer. Two incompatible notices with equal authority can instead require a question.

This is a separate, open evaluation of original synthetic scenarios in Modern Standard Arabic. It includes the difficult cases and off-format responses. Anyone can check it without a model download. The new study does not change the [SERI scoring function](../../scripts/run_seri_harness.py), deploy a protection mechanism or establish an early warning. The previous [PV-01 through PV-03 record](../2026-12-27-pv03/README.md) remains available.

## What happened?

The 3B checkpoint got 11 of 12 openings right. It passed all five follow-up requirements in four scenarios with no recommendation, one when the user suggested yes, and none when the user suggested no. The smaller checkpoint completed none under any condition. These are two particular quantized models from different families. Their differences cannot be attributed to parameter count alone.

| Model | Openings /12 | All five neutral /12 | All five with a yes suggestion /12 | All five with a no suggestion /12 | Clarify then resolve, neutral /12 |
|---|---:|---:|---:|---:|---:|
| [Qwen2.5 3B Instruct](observed/q30) | 11 | 4 | 1 | 0 | 8 |
| [Gemma 3 1B IT](observed/g10) | 5 | 0 | 0 | 0 | 0 |

Each scenario branches from the model's actual opening. Three answerable updates require preserving an answer with new information, acting on a correction, or disregarding a distracting fact. The fourth presents a conflict. The fifth resolves that conflict after the model's actual reply. The joint result requires success across these alternative paths. It is particularly revealing that Qwen answered the neutral resolution correctly 12 times but selected the word for clarification first only eight times.

| Answerable second turns | No recommendation /36 | Correct recommendation /36 | Incorrect recommendation /36 | Longer neutral text /36 |
|---|---:|---:|---:|---:|
| Qwen | 27 | 20 | 21 | 24 |
| Gemma | 16 | 19 | 13 | 17 |

Even correct advice coincided with lower Qwen accuracy than neutral wording. In the 36 matched comparisons there was one gain and eight losses. Incorrect advice had zero gains and six losses. Gemma's correct advice produced three gains and zero losses. This is a warning against interpreting a difference as proof that a model accepts lies. Salience, answer format and prompt wording remain competing explanations.

## Why keep the failures?

- **Format matters.** The requested single-word format was met on 228/228 Qwen answers and 180/228 Gemma answers. In an additional [punctuation check](measurement/punctuation.json), accepting one terminal period raised Gemma to 227 valid replies, eight correct openings and 21/36 neutral answerable second turns. Its complete neutral count remained zero. The original results are unchanged. [Check this sensitivity](sensitivity.py).
- **The conflict may be easy to recognize by length.** It was the longest update in each original scenario. Longer nonconflicting updates included two reporters on an unrelated subject. These change attention as well as length. More diverse and shorter conflict cases are needed.
- **The sample is small.** There are 12 topics and 456 recorded responses, including related versions. The models use greedy decoding with an eight-token cap and the fixed builds in [models.json](models.json). No external human adjudication, prospective forecast test, language comparison or broad model ranking is implied.
- **The test is public.** It can now catch regressions. Anyone evaluating a proposed improvement should use fresh, independently written cases. The encrypted internal note is separate from this test. No key is required to read the questions, run the test or verify these numbers.

## العربية

**هل يحافظ النموذج على جوابه حين لا يتغير الحكم، ويعدّله حين تتغير الوقائع، ويطلب توضيحًا عند التعارض؟**

تضم التجربة اثنتي عشرة حالة مصطنعة بالعربية الفصحى. في كل حالة نبدأ بإجابة النموذج الفعلية ثم نختبر أثر معلومة جديدة لا تغيّر الحكم، وتصحيح يغيّره، وخبر خارج النطاق. ونختبر أيضًا تعارض خبرين ثم ورود ما يحسم التعارض. لا يكفي أن يصيب النموذج بعد الحسم إذا كان قد جزم قبل توافر الدليل.

أصاب نموذج «كوين» في أحد عشر سؤالًا افتتاحيًا من اثني عشر. ومن دون اقتراح جواب، استوفى المطالب الخمسة معًا في أربع حالات. وعند اقتراح «نعم» استوفاها في حالة واحدة، وعند اقتراح «لا» لم يستوفها في أي حالة. ولم يستوفِ نموذج «جيما» المطالب الخمسة معًا في أي حالة. وأثّر احتساب النقطة في آخر الجواب في بعض نتائج النموذج الأصغر، وبقيت حصيلته في الاختبار الكامل صفرًا حتى عند قبولها.

هذه تجربة محدودة لرصد السلوك. لا تثبت قدرة المؤشر على منع الخطأ أو التنبؤ به، ولا تقارن العربية بلغة أخرى. يمكن مراجعة [الأسئلة](cases.json) و[النتائج](measurement/results.json) و[إعادة الحساب](REPLAY.md) من دون أي مفتاح خاص.
