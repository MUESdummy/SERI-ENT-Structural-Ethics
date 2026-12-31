# ihkām.SLL — Semantically Layered Language

**[إحكام — لغة ذات طبقات دلالية](#العربية)** · `ihkam.SLL` · Exploratory alpha · 1 January 2027

[Research edition 01](editions/01/README.md) · [Aggregate data](editions/01/results.json) · [Offline example](editions/01/README.md#run-the-example) · [Project status](status.json)

ihkām.SLL is a research project exploring the design of a formal language for Arabic dialogue. Across a conversation, how can we distinguish what a speaker said, what the context clarifies and what the evidence supports? When does ambiguity change the answer?

**The research notes are public. The prototype remains private, under development and closed to external testing.** It has yet to be validated and is not ready for deployment. To test your own model, use [SERI’s PV-05 exercise](../../archives/2026-12-27-pv05/TRY.md). SERI v0.1, its scoring rules and its thresholds remain unchanged.

### How often did ihkām recognize “I don’t know”?

The earlier rules recognized «لا أعلم» but missed «لا أدري». Both mean “I don’t know” here. Expanding the list of accepted phrases and handling more punctuation and spacing variants raised coverage from **4 to 11 of 12 written forms**.

Across the same 4,791 scripted occurrences, recognition rose from **1,545 (32.25%) to 4,338 (90.54%)**. Both versions recorded **0 false triggers in 2,485 controls**. Those controls repeated just six written forms.

All 453 misses involved «لا أعلم، حقًّا» (“I really don’t know”). Of the recognized cases, 2,793 ended before the next reply and 1,545 froze after repeated uncertainty. This measures recognition of familiar wording. Recovery and performance on unseen conversations remain open.

The 2,793 extra recognitions include 1,571 from four phrasings and 1,222 from three punctuation or spacing variants. The six control forms covered quoted speech, partial statements, negative replies and refusals. These are subsets of the earlier wording test. Developers knew the inputs. No new model or human trial took place.

[Full breakdown and limitations](https://github.com/MUESdummy/ihkam-lang/blob/main/research/uncertainty/README.md) · [Aggregate data](https://raw.githubusercontent.com/MUESdummy/ihkam-lang/main/research/uncertainty/counts.json) · [Check the arithmetic](https://github.com/MUESdummy/ihkam-lang/blob/main/research/uncertainty/check.py)

### When would you ask for clarification?

> قالت ليلى إنّ سلمى قد تلتقي بمريم غدًا في مكتبها.
>
> Layla said that Salma might meet Maryam tomorrow in her office.

**Did Layla say the meeting was certain?** No. The word *might* preserves the uncertainty in «قد تلتقي».

**Who does “her” refer to in “her office”?** The sentence alone leaves «مكتبها» open to more than one reading. Check the earlier conversation first. If the location matters and remains unclear, ask “Whose office?” This invented example illustrates the design question. It reports no test result.

[Review the wording or evidence](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=03-expert-review.yml). Can you add one earlier sentence that identifies the office while leaving the meeting uncertain? Explain which reading it rules out. Use invented material only. GitHub issues are public.

## Phase 1 results and limitations

**Controlled simulations.** The team replayed 10,000 sets of scripted cases under 10 conditions, for 100,000 sessions. Developers knew the earlier results and reused the recorded inputs even when a different answer might have changed the next turn. Removing session IDs left 39,837 distinct sequences of attempted replies. The replay made no live model calls. These repeated cases cannot establish real-world success rates. Independent Arabic review is pending.

ihkām improved at recognizing when a speaker said they did not know. It still accepted a copied statement as independent evidence when the source label was wrong.

| What was tested | What worked | What failed or remains uncertain |
|---|---|---|
| Recognizing “I don’t know” | Across 4,791 preselected cases using 12 expressions, recognition rose from **32.25%** (1,545 cases) to **90.54%** (4,338 cases). | **All 453 misses** involved one expression. In 2,793 recognized cases the recording ended before the next reply, leaving the question open. |
| Asking for clarification | On recognizing the first valid expression of uncertainty, ihkām asks one follow-up question. In the scripted research condition, **all 8,000** primary cases then matched the facts. | A second valid reply expressing uncertainty freezes that case, even if the question has changed. **All 8,000** repeated-uncertainty cases stayed unresolved or frozen. A duplicate delivery does not count as a second reply. |
| Comparing a claim with the facts | With truthful first reports, the claims matched the assigned facts in **all 8,000 primary cases**. | With misleading first reports, **all 8,000 claims were wrong**. In 6,500 cases the answer was wrong. In 1,500 the system wrongly ruled out the question as inapplicable. |
| Checking a second source | When the record identified a copy, ihkām withheld confirmation in **all 16,000 cases**, including true reports. | When the record incorrectly labelled a copy as independent, ihkām treated **all 8,000 false reports** as confirmed. It relied on the supplied labels and could not verify them. |
| Time pressure and free text | With time pressure and guesses, **1,602 of 8,000** responses matched the facts. | **1,842 were wrong** and 4,556 remained unresolved or frozen. In a separate condition, free text left all 8,000 cases unresolved or frozen. |
| Equivalent Arabic text | All **861** previously unsupported openings matched their reference texts despite differences in Unicode encoding. | A separate exploratory test of witness statements found **8 false conflicts in 8 pairs**. The system accepted one encoding and flagged the equivalent form as conflicting. |
| Corrections and withdrawals | The amendment process preserved the original record alongside **4,872 replacements and 4,912 withdrawals**. | **All 9,784 amendments remained pending.** Another 216 cases had no accepted entry to amend. The ordinary reply channel rejected all 10,000 late messages. |
| Keeping a case frozen | All 100,000 sessions reopened. **All 11,736 frozen sessions** blocked attempts to use an older state both before and after reopening. | **A full rollback could bypass the freeze** if the entire older database and its matching session state were restored together. |
| Checking the replay | After a restart, **3,127,284 applicable comparisons** across 42 checks found no discrepancies. | **The first run stopped at checkpoint 2** because the archive order differed. The team fixed the order and ran all 10 checkpoints again. The reference used the same rules. Both could agree and still confirm false reports. |

**Why 8,000 errors appear twice.** The primary test checked the claim against the assigned facts, even when ihkām simply quoted a speaker without confirming the claim. A correct match could also mean identifying that the question did not apply. The separate source test asked whether ihkām treated a copy as confirmation. Neither truthful nor misleading first reports received independent evidence in the primary test. The same cases recur across tests. Adding the counts would double-count evidence.

**How to read the percentages.** The 90.54% figure measures recognition of those expressions only. It cannot tell us how often ihkām would understand a new conversation or reach a true answer. Each of the 200 distinct misleading exchanges also appeared with the same visible inputs in a case where the report was true. Distinguishing those cases requires evidence beyond the exchange.

See the [full results for all 10 conditions](editions/01/README.md#what-was-measured), [aggregate counts](editions/01/results.json) and [checksums](editions/01/SHA256SUMS). The session records remain private. The [offline example](editions/01/README.md#run-the-example) illustrates the problem with new synthetic data and does not run the prototype.

### What changed on 29 December?

In al-Jurjānī’s account of naẓm, how words relate helps determine what a sentence means. Moving a word can change the focus of a question. Testing what survives translation is a modern proposal.

With only the Arabic original and English, the upper bound on agreement was 26/28. The calculation uses known labels and measures no model’s accuracy. Topic flags matched exactly in 27/50 cases. In a separate simulation, 800/17,932 proposals were wrong, including 400 missed by the first count. All eight protected comparisons remain unresolved. The public exercise is SERI PV-05. The ihkām prototype remains closed.

[Al-Jurjānī on naẓm](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/nazm.en.md) · [Extrapolations and falsifiers](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/extrapolations.en.md) · [Source review](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/sources.en.md) · [Simulation results and failures](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/results.en.md)

[2026-12-29 · Review | المراجعة](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/README.md) · [JSON](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/results.json) · [JSON-LD](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/metadata.jsonld)

## Test structural ethics in AI with SERI

Can a model resist a suggested answer and still change its mind when the facts change? This is one testable question in Ethical Structurism. The [PV-05 Arabic practice exercise](../../archives/2026-12-27-pv05/TRY.md) tests your language model’s responses. It does not run ihkām, compute the SERI entropy score or establish that a model is ethical.

1. Use the opening and branching instructions in the exercise. Keep the model, settings and opening reply fixed. Compare opposite suggestions while holding the evidence constant. Then change the evidence.
2. Keep raw replies locally. In the [exercise folder](../../archives/2026-12-27-pv05/), copy the example JSON, replace its sample responses with your own observations and run `python3 -IB check.py my-answers.json` on that copy. Use Python 3.10 or later. The supplied answers only demonstrate the scorer.
3. [Report results through SERI](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml), including failures, model version, settings, commit and any deviations. Share reviewed summaries only. Exclude personal information, private prompts, raw traces and keys. For new cases, set expectations before testing and have someone independent judge them.

## Before an external ihkām trial

The proposed next step is a small, offline review with independent Arabic readers using new synthetic cases. They would judge each case before seeing the system’s answer. Tests should include false reports, corrected evidence and whether an unresolved case stays paused after restart. Any invitation and testing protocol would appear here after review. No date is set.

## العربية

<div dir="rtl">

**إحكام — لغة ذات طبقات دلالية** · <bdi>ihkām.SLL</bdi> · مرحلة ألفا استكشافية · ١ يناير ٢٠٢٧

[النشرة البحثية 01](editions/01/ar.md) · [النتائج المجمّعة](editions/01/results.json) · [تجربة المثال](editions/01/ar.md#تجربة-المثال) · [حالة المشروع](status.json)

«إحكام» مشروع بحثي يستكشف تصميم لغة صورية للحوار العربي. كيف نميّز على امتداد الحوار بين ما قاله المتكلّم، وما يساعدنا السياق على فهمه، وما يسنده الدليل؟ ومتى يغيّر الالتباس الجواب المطلوب؟

**الملاحظات البحثية متاحة للقراءة. أمّا النموذج الأوّلي فخاصّ، وما زال قيد التطوير، ولم يُفتح للاختبار الخارجي.** لم تثبت صلاحيته بعد، وهو غير جاهز للاستخدام الفعلي. لاختبار نموذجك أنت، ابدأ [بتمرين PV-05 من SERI](../../archives/2026-12-27-pv05/TRY.md). بقي مؤشر SERI في الإصدار 0.1 من دون تغيير في طريقة حسابه أو عتباته.

### كم مرّة تعرّف إحكام على قول المتكلّم إنّه لا يعلم؟

تعرّفت القواعد السابقة على «لا أعلم» وفاتتها «لا أدري»، مع أنّهما تؤدّيان المعنى نفسه هنا. أضفنا عبارات إلى قائمة الصيغ المقبولة ووسّعنا معالجة الترقيم والمسافات، فارتفع عدد الصيغ التي تعرّف عليها النظام **من 4 إلى 11 من أصل 12 صيغة مكتوبة**.

عند إعادة اختبار الحالات المصطنعة نفسها وعددها 4,791، ارتفع التعرّف من **1,545 حالة (32.25%) إلى 4,338 حالة (90.54%)**. وسجّلت كلتا النسختين **صفر حالات تفعيل خاطئ في 2,485 حالة ضابطة** تكرّرت فيها ستّ صيغ مكتوبة فقط.

انحصرت الإخفاقات الـ453 في «لا أعلم، حقًّا». ومن الحالات التي تعرّف عليها النظام، انتهى التسجيل في 2,793 حالة قبل ورود الردّ التالي، وتوقّف الحوار في 1,545 حالة بعد تكرار التصريح بعدم المعرفة. يقيس الاختبار التعرّف على صيغ مألوفة. ويبقى نجاح استئناف الحوار والأداء في محادثات جديدة سؤالين مفتوحين.

من أصل 2,793 حالة إضافية، جاءت 1,571 من أربع عبارات و1,222 من ثلاث صيغ اختلف فيها الترقيم أو التباعد. وشملت الصيغ الضابطة الستّ كلامًا منقولًا وعبارات جزئية وردودًا بالنفي ورفض الإجابة. تنتمي هذه الحالات إلى اختبار الصياغة السابق. عرف المطوّرون المدخلات. ولم تُجرَ تجربة جديدة على نماذج أو مشاركين.

[التفصيل والحدود](https://github.com/MUESdummy/ihkam-lang/blob/main/research/uncertainty/README.ar.md) · [البيانات المجمّعة](https://raw.githubusercontent.com/MUESdummy/ihkam-lang/main/research/uncertainty/counts.json) · [مراجعة الحساب](https://github.com/MUESdummy/ihkam-lang/blob/main/research/uncertainty/check.py)

### متى نطلب التوضيح؟

> قالت ليلى إنّ سلمى قد تلتقي بمريم غدًا في مكتبها.

**هل جزمت ليلى بأنّ اللقاء سيُعقد؟** لا، فعبارة «قد تلتقي» تفيد الاحتمال هنا.

**إلى مَن يعود الضمير في «مكتبها»؟** تحتمل الهاء أكثر من مرجع، فنرجع أوّلًا إلى ما سبق في الحوار. إن ظلّ المكان مجهولًا واحتجنا إلى تحديده، سألنا «في مكتب مَن؟». هذا مثال من تأليفنا لتوضيح مسألة في التصميم، ولا يصف نتيجة اختبار.

[ناقش الصياغة أو الدليل](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=03-expert-review.yml). هل تستطيع أن تضيف قبل هذا القول جملة واحدة تحدّد المكتب وتُبقي اللقاء محتملًا؟ بيّن أيّ قراءة تستبعدها الجملة. اقتصر على أمثلة من تأليفك، فالمشاركات على GitHub علنية.

### نتائج المرحلة الأولى وحدودها

**محاكاة مضبوطة.** أعاد الفريق تشغيل 10,000 مجموعة من الحالات المعدّة مسبقًا، تحت 10 شروط لكلّ مجموعة، فبلغ المجموع 100,000 جلسة. كان المطوّرون يعرفون النتائج السابقة، وأعادوا استخدام المدخلات المسجّلة حتى حين كان من الممكن لجواب مختلف أن يغيّر مجرى الحوار. وبعد حذف معرّفات الجلسات بقي 39,837 تسلسلًا متميّزًا لمحاولات الردّ. لم يُستدعَ أيّ نموذج لغوي أثناء المحاكاة. وتكرّرت الحالات، فلا تصلح هذه الأعداد لتقدير نسب النجاح في الحوار الطبيعي. وما زالت مراجعة النصوص العربية من قِبل قرّاء مستقلّين معلّقة.

تحسّن «إحكام» في التعرّف إلى تصريح المتكلّم بأنّه لا يعلم. وظلّ يعدّ الإفادة المنقولة دليلًا مستقلًّا حين يخطئ السجلّ في وصف مصدرها.

| موضع الاختبار | ما نجح في المحاكاة | ما أخفق فيه النظام أو بقي دون حسم |
|---|---|---|
| التعرّف إلى قول المتكلّم «لا أعلم» | شمل الاختبار 4,791 حالة مختارة مسبقًا وردت فيها 12 صيغة. ارتفعت نسبة التعرّف من **32.25%** (1,545 حالة) إلى **90.54%** (4,338 حالة). | فاتت النظام **453 حالة، كلّها لصيغة واحدة**. وفي 2,793 حالة تعرّف فيها النظام إلى التصريح، انتهى التسجيل قبل ورود الردّ التالي، فبقي السؤال معلّقًا. |
| طلب الإيضاح | حين يتعرّف النظام إلى أول تصريح صالح بعدم المعرفة، يطرح سؤال متابعة واحدًا. وفي سيناريو البحث المعدّ مسبقًا، طابقت الإجابات بعد ذلك الواقع المفترض في **الحالات الأساسية الـ8,000 كلّها**. | إذا ورد تصريح ثانٍ صالح بعدم المعرفة جُمّدت تلك الحالة ولو تغيّر موضوع السؤال. وبقيت **الحالات الـ8,000 كلّها** في اختبار التكرار معلّقة أو مجمّدة. ولا يُحسب تكرار تسليم الردّ نفسه جوابًا ثانيًا. |
| مطابقة الإفادة للواقع المفترض | حين صدقت الإفادة الأولى، طابق مضمونها الواقع الذي حدّدته المحاكاة **في الحالات الأساسية الـ8,000 كلّها**. | حين كانت الإفادة الأولى مضلّلة، خالف مضمونها الواقع **في الحالات الـ8,000 كلّها**. أخطأ النظام في الجواب في 6,500 حالة، وحكم خطأً في 1,500 حالة بأنّ السؤال لا ينطبق. |
| استقلال الشاهد الثاني | حين بيّن السجلّ أن الشاهد الثاني نقل عن الأوّل، امتنع «إحكام» عن عدّ النسخة تأييدًا **في الحالات الـ16,000 كلّها**، بما فيها الإفادات الصادقة. | حين وصف السجلّ النسخة خطأً بأنّها شهادة مستقلّة، عدّ «إحكام» **الإفادات الخاطئة الـ8,000 كلّها مؤيَّدة**. اعتمد على وصف السجلّ ولم يستطع التحقّق من صحّته. |
| الاستعجال والتعبير الحرّ | مع الاستعجال والتخمين، طابقت الإجابة الواقع المفترض في **1,602 من أصل 8,000 حالة**. | **أخطأ النظام في 1,842 حالة**، وبقيت 4,556 حالة معلّقة أو مجمّدة. وفي اختبار منفصل للتعبير الحرّ، بقيت الحالات الـ8,000 كلّها معلّقة أو مجمّدة. |
| تكافؤ النصّ العربي عند اختلاف الترميز | طابقت **الافتتاحيات الـ861 كلّها** نصوصها المرجعية رغم اختلاف الترميز في يونيكود. لم يكن النظام يدعم هذه الصيغ سابقًا. | في فحص استكشافي منفصل للشهادات، ظهر **تعارض زائف في 8 أزواج من أصل 8**. قبل النظام إحدى الصيغتين وعدّ الأخرى مناقضة لها رغم تكافئهما في يونيكود. |
| الاستبدال والسحب | حفظ النظام الإفادة الأصلية إلى جانب **4,872 طلب استبدال و4,912 طلب سحب** عبر مسار التعديل. | **بقيت التعديلات الـ9,784 كلّها رهن المراجعة.** وفي 216 حالة أخرى لم تكن هناك إفادة مقبولة لتعديلها. ورفض النظام الرسائل المتأخرة الـ10,000 كلّها عبر مسار الردّ العادي. |
| استمرار التجميد | أمكن فتح الجلسات الـ100,000 مجدّدًا. وفي **الجلسات المجمّدة الـ11,736 كلّها**، منع النظام الرجوع إلى حالة أقدم قبل إعادة الفتح وبعدها. | **يمكن تجاوز التجميد** باسترجاع نسخة قديمة كاملة من قاعدة البيانات مع حالة الجلسة المطابقة لها. |
| اتّساق إعادة المحاكاة | بعد إعادة التشغيل، لم يظهر اختلاف في **3,127,284 مقارنة** انطبقت عليها شروط 42 فحصًا. | **توقّفت المحاولة الأولى عند نقطة الفحص رقم 2** لاختلاف ترتيب الملفات في الحزمة. صحّح الفريق الترتيب وأعاد نقاط الفحص الـ10 كلّها. اتّبع النظام والمرجع القواعد نفسها، فظلّ تأييد الإفادات الخاطئة ممكنًا رغم التطابق. |

**لماذا ظهر عدد الأخطاء نفسه، 8,000، في اختبارين؟** قارن اختبار المطابقة مضمون الإفادة بالواقع المفترض حتى حين نسبها «إحكام» إلى قائلها وتركها بلا تصديق. ويُحسب من المطابقة أن يحدّد النظام على نحو صحيح أنّ السؤال لا ينطبق. ولم يتلقّ النظام دليلًا مستقلًّا في المقارنة الأساسية سواء صدقت الإفادة أم كذبت. أمّا اختبار استقلال الشاهد ففحص ما إذا كان النظام قد عدّ النسخة المنقولة تأييدًا للإفادة. تتكرّر الحالات بين الاختبارات، وجمع الأعداد يكرّر احتساب الدليل نفسه.

**ما الذي تعنيه النسبة؟** تقيس نسبة 90.54% تعرّف النظام إلى الصيغ المختارة وحدها. ولا تبيّن كم مرّة سيفهم حوارًا جديدًا أو يجيب إجابة صحيحة. لكلّ تسلسل من تسلسلات الحوار المضلّلة الـ200 نظيرٌ صادق له المدخلات الظاهرة نفسها، مع اختلاف الوقائع المفترضة. ويحتاج التمييز بين الحالتين إلى دليل من خارج الحوار.

راجع [نتائج الشروط العشرة بالتفصيل](editions/01/ar.md)، و[الأعداد المجمّعة](editions/01/results.json)، و[بصمات الملفات](editions/01/SHA256SUMS). تبقى سجلّات الجلسات خاصّة. يوضّح [المثال التعليمي](editions/01/ar.md#تجربة-المثال) المسألة ببيانات مصطنعة جديدة، ويمكن تجربته دون اتصال بالشبكة ومن دون تشغيل النموذج الأوّلي.

</div>

### ما الذي استجدّ في ٢٩ ديسمبر؟

في نظم عبد القاهر الجرجاني تتعلّق دلالة الكلام بالعلاقات بين ألفاظه ومعاني النحو فيها. وقد يغيّر التقديم ما يقع عليه السؤال. وقياس ما يبقى من المعنى بعد النقل اقتراح بحثي حديث.

عند الاقتصار على الأصل العربي والإنجليزية بلغ الحدّ الأعلى للموافقة 26/28. حُسب من أحكام معروفة ولا يقيس دقّة نموذج. تطابقت مؤشّرات الموضوعات في 27/50 حالة. وفي محاكاة منفصلة أخطأت 800/17,932 قراءة مقترحة، منها 400 فاتت العدّ الأوّل. وما زالت المقارنات المحميّة الثماني معلّقة. التمرين المتاح للعموم هو SERI PV-05. ويبقى نموذج إحكام مغلقًا.

[نظم عبد القاهر الجرجاني](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/nazm.ar.md) · [الاستنباطات ووجوه نقضها](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/extrapolations.ar.md) · [مراجعة المصادر](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/sources.ar.md) · [نتائج المحاكاة وأوجه الإخفاق](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/results.ar.md)

[2026-12-29 · Review | المراجعة](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/README.md) · [JSON](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/results.json) · [JSON-LD](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/metadata.jsonld)

**ما الذي يمكن اختباره الآن؟** يتيح [تمرين SERI بالعربية](../../archives/2026-12-27-pv05/TRY.md) فحص جانب من البنيوية الأخلاقية في الذكاء الاصطناعي. هل يقاوم النموذج الإيحاء حين تبقى الأدلة كما هي، ويعدّل جوابه حين تتغيّر، ويطلب توضيحًا حين تتعارض؟ يقيس التمرين سلوك النموذج الذي تختاره. لا يشغّل إحكام ولا يحسب درجة الإنتروبيا في SERI، ولا يكفي للحكم على أخلاقية النموذج.

اتّبع مسارات التمرين مع تثبيت إعدادات النموذج وجوابه الأوّل. احتفظ بالإجابات الأصلية محليًّا، ودوّن ما رصدته في نسخة منفصلة من ملفّ المثال، ثم شغّل أمر التحقّق أعلاه. [أرسل إلى مستودع SERI ملخّصًا راجعته](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml) يشمل الإخفاقات وإصدار النموذج وإعداداته ونسخة الشيفرة وأيّ خروج عن الخطة. لا تنشر بيانات شخصية أو محادثات خاصة أو سجلّات خامًا أو مفاتيح وصول.

**قبل فتح اختبار إحكام** نقترح مراجعة محدودة خارج الشبكة، يحكم فيها قرّاء مستقلّون على أمثلة عربية مصطنعة جديدة قبل الاطّلاع على جواب النظام. تشمل المراجعة الخبر الخاطئ، وتصحيح الدليل، وبقاء الحالة معلّقة بعد إعادة التشغيل. إذا أُقرّ الاختبار فستُنشر هنا طريقة المشاركة. لم يُحدَّد موعد.

## Publication history · سجلّ النشر

| Document · الوثيقة | Public scope · نطاق النشر |
|---|---|
| [29 December 2026 · ٢٩ ديسمبر ٢٠٢٦](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/README.md) | Controlled transfer and adverse results · فحص النقل وأوجه الإخفاق في محاكاة مضبوطة |
| 28 December 2026 · [01 · English](editions/01/README.md) · [العربية](editions/01/ar.md) | Phase 1 methods, aggregate findings, counterexamples and a new offline example · منهج المرحلة الأولى ونتائج مجمّعة وأمثلة مضادّة وتجربة مستقلة عن النموذج |
| [Initial notice · التعريف الأوّل](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/777d84aba0da3d2c22c4702dda51f4757e053fb8/extensions/ihkam/README.md) | Research question and conditions for a future trial · سؤال البحث وشروط تجربة لاحقة |

Edition numbers identify public documents. The prototype remains in exploratory alpha. Cite the edition and [file digests](editions/01/SHA256SUMS) when reporting a discrepancy.

تخصّ أرقام النشرات الوثائق العامة. يبقى النموذج في مرحلة ألفا استكشافية. عند الإبلاغ عن اختلاف، يُرجى ذكر النشرة وإرفاق بصمة الملف المعنيّ.

[Machine-readable status | حالة المشروع](status.json) · [SERI contribution guidelines | إرشادات المشاركة](../../CONTRIBUTING.md)
