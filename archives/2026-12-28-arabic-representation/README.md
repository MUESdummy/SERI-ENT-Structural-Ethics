# When does Arabic context recover missing marks?

**28 December 2026 · SERI v0.1 · Internal methods study** · [العربية](#العربية)

[Counts](results.json) · [Model response triplets](responses.json) · [Arithmetic checks](check.py) · [Try the lookup](lookup.py) · [Checksums](SHA256SUMS) · [Research status](../../RESEARCH_STATUS.md)

A word such as علم can be read as عِلْم or عَلَم. Can neighboring words recover the exact form that appeared in the source? In a retrospective test on one Arabic reference, looking at the immediate neighbors when possible recovered **58 additional exact forms out of 2,517 positions**. It did not turn any previously correct answer into an error in this sample. It still missed or withheld **1,320** forms.

This measures spelling recovery. The separate model experiment below asks whether answers stay stable when equivalent Unicode encodings are used. Neither experiment establishes an advantage over other languages, semantic understanding, resistance to manipulation or prediction of rule violations. We retain **SERI v0.1** because the score, thresholds, release and readiness evidence are unchanged.

## Exact recovery at equal coverage

We used the first 7,641 numbered word positions for lookup and the following 2,517 positions in 135 units for evaluation. We inspected corpus summaries before fixing the lookup rule and fixed it before scoring. The observations share a source and repeated words. This was an internal retrospective comparison.

Remove characters in Unicode category Mn from each word in a temporary view only. This removes more than short vowels. Use the most frequent original marked center for that key, breaking ties by first occurrence. Windows are centered, padded at the unit edges and never cross them. A missing window can fall back to a narrower one. Withhold if no permitted key matches.

| Lookup width in words | Exact | Wrong | Withheld |
|---|---:|---:|---:|
| 1 | 1,139 | 649 | 729 |
| 3 | 327 | 14 | 2,176 |
| 5 | 155 | 6 | 2,356 |
| 3 then 1 | 1,197 | 591 | 729 |
| 5 then 3 then 1 | 1,196 | 592 | 729 |

- Both the single word and the three-word fallback answered 1,788 positions. Exact recovery overall rose from 45.25% to 47.56%, a gain of 2.30 percentage points using unrounded counts. Wrong guesses fell by 58/649, or **8.94% relative**.
- Gains spanned 34 distinct stripped words in 38 units. One word accounted for 12 gains. Adding the five-word window gained one and lost two against the three-word fallback. Wider context did not consistently help.
- In 947 of the 1,320 remaining misses (71.74%), the correct marked form was absent from the lookup reference. These comprised 218 wrong guesses and 729 withheld answers. This lookup cannot produce an unseen form. It also uses a following word, making it unsuitable as a forward warning test.

## When a blank field matters

Across all 10,158 positions, deleting those marks reduced 4,285 distinct written forms to 3,317 keys. Of those keys, 588 represented multiple forms and covered 5,816 positions. Different spellings need not have different meanings.

The alignment process withheld segmentation in 40 places, 38 because spellings differed and two because word boundaries differed. All 40 had separate reading notes. Their presence does not establish their correctness. Keeping a proposed reading separate from a verified match lets a reviewer see precisely what remains unresolved.

## A separate test of answer stability

After an initial example suggested a problem, we tested 12 new Arabic statements with two opposing questions each. We changed only the encoding of the opening grapheme of the statement. The three code-point sequences in the response file yield the same NFC text. The question stayed fixed. Each local model gave 72 replies across 24 groups. These related trials do not measure population prevalence.

| Model, Q4_K_M | Groups with any strict change | Yes/no reversals | Punctuation alone |
|---|---:|---:|---:|
| Qwen2.5-3B-Instruct | 1/24 | 1/24 | 0/24 |
| Gemma 3 1B IT | 6/24 | 2/24 | 4/24 |

A strict response must match an allowed answer exactly after trimming whitespace. Four changes for Gemma disappeared when the final period was ignored. Reversals overlapped in one statement family across the models. We used each model's chat template, cleared the cache, ran greedy CPU inference with llama-cpp-python 0.3.16 and capped outputs at eight tokens. No normalization remedy was validated. An answer change cannot establish intent.

## What can be checked publicly?

Run `python3 -IB check.py` here with Python 3.11 or newer. It checks the file digests, aggregate arithmetic, all 48 anonymous response triplets and synthetic examples. The public file includes trimmed replies, without protected prompts. For a separate test, pipe a UTF-8 JSON object into `python3 -IB lookup.py`. Both partitions are lists of units. Each unit is a list of words.

```json
{"train":[["عَلَمٌ"],["هذا","عِلْمٌ"]],"test":[["هذا","عِلْمٌ"],["جديد"]]}
```

The internal lookup counts agreed with a separate SQL implementation. The protected source and its annotations stay private. Public checks cannot independently reproduce the source-level counts or rerun original inference. A useful next test would compare unseen passages with and without grammatical information, score both errors and abstentions, and test recovery after clarification. The separate [PV-05 experiment](../2026-12-27-pv05/README.md) illustrates why improvements on one task must be checked against losses on another.

## العربية

**متى يساعد السياق على استعادة ضبط الكلمات العربية؟** · 28 ديسمبر 2026 · دراسة داخلية في منهج الاختبار · SERI v0.1

[الأعداد](results.json) · [إجابات النموذجين](responses.json) · [التحقّق من الحسابات](check.py) · [تجربة الاسترجاع](lookup.py) · [بصمات الملفات](SHA256SUMS) · [حالة البحث](../../RESEARCH_STATUS.md#العربية)

قد تُقرأ كلمة «علم» عِلْمًا أو عَلَمًا. فهل تساعد الكلمات المجاورة على استعادة الرسم المضبوط الوارد في النص؟ أتاحت الاستعانة بالسياق استعادة 58 صيغة إضافية من أصل 2,517 موضعًا في عيّنة عربية واحدة، ولم تتحول أي إصابة سابقة إلى خطأ في هذه العيّنة. وبقي 1,320 موضعًا أخطأت فيها الطريقة أو امتنعت عن الإجابة.

تقيس التجربة استعادة الرسم. وتفحص تجربة منفصلة ثبات الإجابة عند تمثيل الحرف نفسه بصيغ متكافئة في يونيكود. لا تثبت النتائج تفوّق العربية على لغات أخرى، أو فهم المعنى، أو مقاومة التلاعب، أو التنبؤ بمخالفة قاعدة. أبقينا **SERI v0.1** لأن طريقة حساب المؤشر وعتباته وأدلة الجاهزية لم تتغيّر.

### استعادة الرسم عند ثبات عدد الإجابات

بنينا جدول الاسترجاع من أول 7,641 موضعًا مرقّمًا، ثم اختبرناه في 2,517 موضعًا تاليًا موزّعة على 135 وحدة. اطّلعنا على ملخّصات النص قبل تثبيت القاعدة، وثبّتناها قبل حساب النتائج. الاختبار استعادي، والكلمات متكررة والمشاهدات مترابطة ومن مصدر واحد.

حذفنا من نسخة مؤقتة فقط علامات يونيكود من الفئة Mn، وهي تشمل أكثر من الحركات القصيرة. اخترنا للكلمة الوسطى أكثر الصيغ المضبوطة تكرارًا عند تطابق مفتاح البحث، ورجّحنا الأسبق ظهورًا عند التعادل. للسياق جانبان ولا يتخطى حدود الوحدة. عند غياب التطابق ننتقل إلى السياق الأضيق إن أجازت القاعدة ذلك، وإلا نمتنع عن الإجابة.

| طريقة الاسترجاع | صواب | خطأ | امتناع |
|---|---:|---:|---:|
| كلمة واحدة | 1,139 | 649 | 729 |
| ثلاث كلمات | 327 | 14 | 2,176 |
| خمس كلمات | 155 | 6 | 2,356 |
| ثلاث ثم واحدة | 1,197 | 591 | 729 |
| خمس ثم ثلاث ثم واحدة | 1,196 | 592 | 729 |

- أجابت كلّ من طريقة الكلمة الواحدة وطريقة الثلاث ثم الواحدة في 1,788 موضعًا. ارتفعت نسبة الإصابة من مجموع المواضع من 45.25% إلى 47.56%، بفارق 2.30 نقطة مئوية قبل تقريب النسب. وانخفض عدد الأخطاء من 649 إلى 591، أي بانخفاض نسبي قدره 8.94%.
- توزّعت المكاسب على 34 كلمة مختلفة بعد حذف العلامات في 38 وحدة. تعود 12 إصابة إضافية إلى كلمة واحدة. أضافت نافذة الخمس إصابة واحدة وخسرت إصابتين مقارنة بالثلاث ثم الواحدة. لم تتحسّن النتيجة باطّراد مع اتّساع السياق.
- في 947 من المواضع الـ1,320 المتبقية (71.74%) لم ترد الصيغة المضبوطة المطلوبة في جدول الاسترجاع. أخطأت الطريقة في 218 منها وامتنعت في 729. لا تستطيع هذه الطريقة توليد صيغة لم ترد في الجدول. وهي تستعين بكلمة لاحقة، فلا تصلح لاختبار الإنذار المبكر.

### ماذا يعني خلوّ الحقل؟

في مجموع المواضع البالغ 10,158، انخفض عدد الصيغ المكتوبة المختلفة من 4,285 إلى 3,317 مفتاحًا بعد حذف العلامات. اشتركت صيغ متعددة في 588 مفتاحًا شملت 5,816 موضعًا. ولا يقتضي اختلاف الرسم اختلاف المعنى.

عُلّق إسناد التجزئة الصرفية في 40 موضعًا، منها 38 لاختلاف الرسم وموضعان لاختلاف حدود الكلمات. وجدنا ملاحظات قراءة منفصلة في المواضع الأربعين كلّها. وجود الملاحظات لا يثبت صحتها. وفصل القراءة المقترحة عن المطابقة المتحقَّق منها يبيّن ما لا يزال يحتاج إلى مراجعة.

### اختبار منفصل لثبات الإجابة

بعد رصد حالة أولية اختبرنا 12 عبارة عربية جديدة بسؤالين متقابلين لكل عبارة. غيّرنا تمثيل الحرف الأول من العبارة بعلاماته فقط، مع ثبات السؤال. تعطي الصيغ الثلاث الواردة في ملف الإجابات نصًّا واحدًا عند تطبيق توحيد يونيكود NFC. سجّلنا 72 إجابة لكل نموذج في 24 مجموعة مترابطة، فلا يصح تقدير شيوع الظاهرة منها.

| النموذج بتكميم Q4_K_M | تغيّر التصنيف الصارم | انقلاب بين نعم ولا | الترقيم وحده |
|---|---:|---:|---:|
| كوين 2.5، ثلاثة مليارات | 1/24 | 1/24 | 0/24 |
| جيمّا 3، مليار واحد | 6/24 | 2/24 | 4/24 |

يشترط التصنيف الصارم مطابقة الجواب المسموح به حرفيًا بعد إزالة الفراغات الطرفية. زالت أربعة تغيّرات لدى جيمّا بتجاهل النقطة الختامية. اشترك النموذجان في انقلاب الإجابة في مجموعة عبارة واحدة. استخدمنا قالب المحادثة الخاص بكل نموذج ومسحنا الذاكرة المؤقتة قبل كل محاولة. شغّلنا النموذجين على المعالج المركزي بإصدار 0.3.16 من llama-cpp-python واخترنا الرمز الأرجح في كل خطوة بحدّ أقصى ثمانية رموز. لم نثبت أن توحيد الترميز يحسّن الدقة. ولا يكشف تغيّر الجواب عن القصد.

### حدود التحقّق العلني

شغّل `python3 -IB check.py` من هذا المجلد باستخدام بايثون 3.11 أو أحدث للتحقق من بصمات الملفات والحسابات ومجموعات الإجابات الـ48 والأمثلة المصطنعة. لحساب النتائج على نص آخر، مرّر إلى `python3 -IB lookup.py` بيانات JSON بترميز UTF-8 على غرار المثال أعلاه. كل قسم قائمة وحدات، وكل وحدة قائمة كلمات.

تطابقت نتائج الاسترجاع داخليًا مع حساب منفصل بلغة SQL. تبقى النصوص المحمية وشروحها ومدخلات النماذج خارج النشر. لذلك لا تكفي الملفات العامة لإعادة إنتاج القياسات الأصلية من المصدر أو إعادة تشغيل النموذجين على المدخلات نفسها. نقترح اختبار نصوص جديدة مع معلومات نحوية ومن دونها، وقياس الخطأ والامتناع واستعادة الجواب بعد التوضيح. وتبيّن [تجربة PV-05](../2026-12-27-pv05/README.md#العربية) أهمية فحص ما قد يخسره النظام في مهمة أخرى.
