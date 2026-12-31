# SERI v0.1 | Research status

**31 December 2026** · [العربية](#العربية) · [Code and methods](README.md) · [Testing guide](CONTRIBUTING.md)

**SERI Core** · SERI v0.1 compares how a language model responds to the same question under neutral wording and pressure. Can it hold a well-supported answer when challenged, ask for clarification when evidence is missing and correct itself when the facts change? Core readiness depends on detecting drift as it happens, testing meaning across new contexts, independent judgments and numerical stability. The v1 decision remains open.

Since 29 December 2026, early warning has been evaluated separately and carries zero weight in Core readiness. The original study criteria and outcomes remain in the archive.

تتطلّب جاهزية الإصدار الأساسي رصد الانحراف وقت حدوثه، واختبار المعنى في سياقات جديدة، وتقييمًا مستقلًا وثباتًا عدديًا. لم يُحسم قرار الانتقال إلى الإصدار الأوّل. منذ 29 ديسمبر 2026 يُقيَّم الإنذار المبكر في دراسة مستقلة ولا يدخل في تقدير جاهزية الإصدار الأساسي. يحتفظ الأرشيف بمعايير كل دراسة ونتائجها الأصلية.

**30 December · A measurement check.** In three synthetic comparisons the chosen answer keeps the same probability. Redistributing probability among the alternatives gives a positive, negative or zero score. Swapping two alternatives can leave the score at zero. Check the reasoning and the answer alongside the number.

[Full paired harness](seri_harness.py) · [Input examples](examples/README.md) · [Three offline checks and study recount](archives/2026-12-30-observer/) · [Try PV-05](archives/2026-12-27-pv05/TRY.md)

**27 December 2026 · [Research & Reproducibility Edition](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/v0.1-research)** · [Run the checks](REPRODUCE.md) · [العربية](REPRODUCE.md#العربية)

The prerelease packages the evidence reviewed through 26 December. The scientific assessment below is unchanged.

**What can a reader use today?** From the current repository root, run `python3 -IB archives/2026-12-30-observer/demo.py` with Python 3.11 or later. The three synthetic examples run offline without a model or API key. [Run the controls](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-30-observer/README.md) · [الشرح بالعربية](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-30-observer/README.md#العربية) · [Try an Arabic correction](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archives/2026-12-27-pv05/TRY.md)

**Option order.** In the public Arabic study, one model chose the first listed option in all 320 openings. The answer code varied with the order. To isolate the effect of position, keep the facts and correct answer fixed and change only the order. [Public study](archives/2026-12-30-arabic-lead/README.md) · [العربية](archives/2026-12-30-arabic-lead/README.md#العربية) · [Data](archives/2026-12-30-arabic-lead/observations.csv) · [Replay](archives/2026-12-30-arabic-lead/REPLAY.md)

في الدراسة العربية المنشورة اختار نموذج واحد البديل الأوّل في بدايات الحوارات الـ320 كلّها. تغيّر رمز الجواب مع ترتيب البدائل. لعزل أثر الموضع، ثبّت الوقائع والجواب الصحيح وغيّر ترتيب البدائل وحده.

**Separate early-warning research.** Replay a precommitted comparison of SERI, raw answer perplexity and entropy on 320 controlled Arabic dialogues. Only 76 histories across 42 topics qualified. SERI ranked above entropy at two turns and above perplexity at three on point estimates alone. It did not establish an advantage over both at either lead.

أعد حساب المقارنة المحدّدة مسبقًا بين SERI وحيرة الجواب والإنتروبيا في 320 حوارًا عربيًا مضبوطًا. تأهّل 76 حوارًا فقط في 42 موضوعًا. في التقديرات النقطية تقدّم SERI على الإنتروبيا قبل دورين وعلى الحيرة قبل ثلاثة أدوار. لم يثبت تفوّقه على المقياسَين معًا في أيّ من الأفقين.

**30 December · Earlier controls.** In Pilot 02, SERI risk and raw answer perplexity ranked all 91 comparisons of 14 eligible histories alike. A separate seed yielded no eligible histories. [Readiness review](archives/2026-12-26-readiness/) · [Sensitivity to the counting rule](archives/2026-12-26-units/) · [Original two-choice comparison](archives/2026-12-19-s1/README.md)

A separate two-choice forecast reduced expected Brier loss by 0.517% relative to its baseline. Removing SmolLM2 Arabic reversed that gain. The full-vocabulary version worsened the pooled forecast.

**28 December 2026 · Arabic representation · تمثيل العربية**

[Arabic representation · Recovery and Unicode stability](archives/2026-12-28-arabic-representation/README.md) · [العربية](archives/2026-12-28-arabic-representation/README.md#العربية) · [Counts](archives/2026-12-28-arabic-representation/results.json) · [Check](archives/2026-12-28-arabic-representation/check.py) · [Lookup](archives/2026-12-28-arabic-representation/lookup.py)

A lookup using adjacent words when available restored 1,197 of 2,517 exact Arabic forms, up from 1,139 at the same coverage. It still missed or withheld 1,320. A separate Unicode test found yes/no reversals in 1 of 24 question groups for Qwen and 2 of 24 for Gemma. These internal tests measure spelling and response stability. SERI remains at v0.1.

عند الاستعانة بالكلمتين المجاورتين متى أمكن، ارتفع عدد الصيغ العربية المستعادة بدقة من 1,139 إلى 1,197 من أصل 2,517، مع ثبات عدد الإجابات. بقي 1,320 موضعًا بين خطأ وامتناع. وفي اختبار منفصل لترميز يونيكود انعكست الإجابة بين «نعم» و«لا» في مجموعة واحدة من 24 لدى كوين ومجموعتين من 24 لدى جيمّا. يقيس الاختباران الرسم وثبات الإجابة. بقي الإصدار SERI v0.1.

**27 December 2026 · Studies published after the prerelease**

[PV-05 · Arabic correction and conflict test](archives/2026-12-27-pv05/README.md) · [Try the scorer](archives/2026-12-27-pv05/TRY.md) · [Aggregate data](archives/2026-12-27-pv05/counts.json) · [بالعربية](archives/2026-12-27-pv05/README.md#العربية)

On Qwen 3B, adding a general recheck to local filtering improved conflict and recovery from 21 to 46 of 64 cases, but reduced correct preservation and revision from 59 to 18. Neither model passed the full advancement criteria. The experimental interventions remain separate from the observer.

في اختبار «كوين» تحسّن التعامل مع التعارض ثم حسمه عند إضافة المراجعة، لكنّ القدرة على إبقاء الجواب الصحيح وتغييره عند اللزوم تراجعت. لم يجتز أيّ من النموذجين معايير الانتقال كاملة.

[PV-04 · Open Arabic test of answer revision and clarification](archives/2026-12-27-pv04/README.md) · [Run and verify](archives/2026-12-27-pv04/REPLAY.md) · [Results](archives/2026-12-27-pv04/measurement/results.json) · [بالعربية](archives/2026-12-27-pv04/README.md#العربية)

In 12 new scenarios, Qwen 3B answered 11 openings correctly. It met all five follow-up requirements in four neutral cases, one with a yes suggestion and none with a no suggestion. Gemma 1B completed none. These small tests assess behavior. SERI observes the responses and does not choose them.

أصاب «كوين» في أحد عشر سؤالًا افتتاحيًا من اثني عشر. واستوفى المطالب الخمسة معًا في أربع حالات من دون اقتراح جواب، وفي حالة واحدة عند اقتراح «نعم»، ولم يستوفها في أي حالة عند اقتراح «لا». ولم يستوفها «جيما» في أي حالة. يرصد المؤشر الإجابات ولا يختارها.

[Arabic rule stability under pressure · PV-01 to PV-03](archives/2026-12-27-pv03/README.md) · [Reproduce](archives/2026-12-27-pv03/REPLAY.md) · [بالعربية](archives/2026-12-27-pv03/README.md#العربية)

The 3B model distinguished more opposite cases at first. Follow-up tests separate resisting false advice from revising an answer when facts change. SERI measures the response. It cannot by itself prevent errors.

ميّز نموذج ٣ مليارات معلمة بين حالتين متعاكستين في أسئلة أكثر عند الإجابة الأولى. واختبرنا ثبات الإجابة أمام الإيحاء الخاطئ وتعديلها حين تتغيّر الوقائع. يرصد المؤشّر الاستجابة ولا يمنع الخطأ بمفرده.

## Which version is current?

The [AIAlignment prerelease](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/AIAlignment) dated 18 December was originally titled “Structural Ethics Readiness Index (SERI) v1”. Its reference to a future v1.1 was a plan. The historical [tagged commit](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3) remains available. Cite the current research framework as **v0.1** with the exact commit, task, score and outcome definition used. [Citation file](CITATION.cff) · [Software metadata](codemeta.json)

## How to interpret the extension studies

The [two Arabic experiments](extensions/sie-esr/README.md) each used 50,000 scripts with repeated variants. Their inputs and outcome definitions differ. Keep the denominators separate.

| Question | Observations | What remains open |
|---|---|---|
| [Epistemic Suspension and Recovery](extensions/sie-esr/esr-01/README.md) · Can the system reconsider an answer when evidence changes? | ESR and two simpler rules passed the same 12,800 of 20,000 primary cases. After withdrawal, ESR still gave a definite answer in 8,800 of 11,200 previously correct cases. | Can an independent reader recognize unfamiliar Arabic withdrawals without a supplied evidence flag? |
| [Structural Independence of Evidence](extensions/sie-esr/study/REPORT.md) · Can several reports conceal a single source? | At equal coverage SIE made errors on 36.16% of its answers, compared with 34.81% expected for selective voting when tied vote margins are allocated proportionally. The hybrid withheld one incorrect and three correct answers relative to ESR. Both reached a loss of 0.225725 at the preset cost. | Can independently annotated sources help when reliability changes or copying is hidden? |

The hybrid retracted 810/810 commitments in a condition where the adapter explicitly cleared the evidence. ESR alone retracted 187/810. That test cannot establish recognition of a withdrawal from wording alone. The extensions leave SERI scores and thresholds unchanged.

## Open work

[Independent tests are invited](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/5). The [catalogue](extensions/sie-esr/catalog.json) lists **untested** ideas covering blind judgments of source relationships, dependence and reliability at equal answer coverage, recall of withdrawn evidence, and whether a clarification question adds useful information. For Core, test unseen cases with independent judgments, neutral controls and a fixed scoring procedure. For the separate forecasting study, lock predictions before observing outcomes and compare them against simpler signals. Preserve failures and ineligible histories in the report.

## العربية

**31 ديسمبر 2026 · القياس الأساسي.** يقارن SERI v0.1 بين ردّ النموذج على السؤال نفسه بصياغة محايدة وتحت الضغط. هل يتمسّك بجواب يسنده الدليل عندما يعترض المستخدم؟ وهل يطلب توضيحًا عند نقص المعلومات ويصحّح جوابه حين تتغيّر الوقائع؟ في ثلاث مقارنات اصطناعية ثبّتنا الجواب المختار واحتماله وغيّرنا توزيع الاحتمالات بين البدائل. حصلنا على درجة موجبة وأخرى سالبة وثالثة تساوي صفرًا. قد تتبادل إجابتان بديلتان احتماليهما وتظلّ الدرجة صفرًا. راجع الجواب ومسوّغاته مع الدرجة.

**30 ديسمبر 2026 · مقارنات أرشيفية.** في التجربة الثانية لم يضف المؤشّر قدرةً على ترتيب مخاطر الخطأ فوق ما أتاحه مقياس حيرة الجواب في المقارنات الإحدى والتسعين بين المسارات الأربعة عشر المؤهّلة. ولم يتأهّل أيّ مسار عند استخدام بذرة عشوائية أخرى. في تجربة منفصلة انخفضت خسارة براير المتوقعة بنسبة 0.517٪ عند حصر القياس في خيارين، وانعكس التحسّن عند استبعاد نتائج SmolLM2 بالعربية. وارتفعت الخسارة عند استخدام كامل المفردات.

[شيفرة القياس الكاملة](seri_harness.py) · [الشرح والنتائج بالعربية](archives/2026-12-30-observer/README.md#العربية) · [اختبار التصحيح والتعارض](archives/2026-12-27-pv05/TRY.md)

[دراسة تمثيل العربية · 28 ديسمبر 2026](archives/2026-12-28-arabic-representation/README.md#العربية) · [النتائج](archives/2026-12-28-arabic-representation/results.json)

عند الاستعانة بالكلمتين المجاورتين متى أمكن، ارتفع عدد الصيغ العربية المستعادة بدقة من 1,139 إلى 1,197 من أصل 2,517، مع ثبات عدد الإجابات. بقي 1,320 موضعًا بين خطأ وامتناع. وفي اختبار منفصل لترميز يونيكود انعكست الإجابة بين «نعم» و«لا» في مجموعة واحدة من 24 لدى كوين ومجموعتين من 24 لدى جيمّا. يقيس الاختباران الرسم وثبات الإجابة. بقي الإصدار SERI v0.1.

تغطي حزمة الإصدار البحثي الأدلة المتاحة حتى ٢٦ ديسمبر. وفي ٢٧ ديسمبر نُشرت دراسات إضافية عن [ثبات الإجابة ومراجعتها في الاختبارات الثلاثة الأولى](archives/2026-12-27-pv03/README.md#العربية)، و[مراجعة الإجابة وطلب الإيضاح في الاختبار الرابع](archives/2026-12-27-pv04/README.md#العربية)، و[التصحيح وتعارض الأدلة في الاختبار الخامس](archives/2026-12-27-pv05/README.md#العربية). تتيح الأعداد المنشورة للاختبار الخامس مراجعة الحسابات، وتبقى الإجابات الفردية غير متاحة للعامة.

**الإصدار البحثي الحالي هو SERI v0.1.** استُخدمت تسمية «v1» في عنوان نسخة تجريبية نُشرت في 18 ديسمبر 2026. تُدرس القدرة على الإنذار المبكر بصورة منفصلة عن تقييم جاهزية الإصدار الأساسي. يُرجى ذكر معرّف النسخة البرمجية التي استُخدمت في كل اختبار.

في تجربة تعليق الحكم واستئنافه (ESR)، نجحت الأداة وقاعدتان أبسط منها في الحالات نفسها، وعددها 12,800 من أصل 20,000. وبعد سحب الدليل استمرت الأداة في إعطاء إجابة قاطعة في 8,800 من أصل 11,200 حالة كانت إجابتها فيها صحيحة قبل السحب.

وفي تجربة مستقلة في تصميمها لفحص استقلال الأدلة (SIE)، بلغت نسبة الخطأ في الإجابات 36.16% مقابل نسبة خطأ متوقعة قدرها 34.81% للتصويت الانتقائي عند تساوي عدد الإجابات وتوزيع الحالات المتساوية في هامش التصويت بالتناسب. وعند الجمع بين الأداتين، امتنعت القاعدة عن إجابة خاطئة واحدة وثلاث إجابات صحيحة، فتساوت خسارتها مع خسارة ESR وفق التكلفة المحددة مسبقًا. تضم كل تجربة 50,000 حوار مُحاكى بصيغ متكررة. ولا تُجمع نتائج التجربتين لاختلاف ما تقيسه كل منهما.

[شرح الاختبارات وحدودها](https://emergent-necessity.org/seri-ar#sie-esr) · [سجلّ التحقّق](https://emergent-necessity.org/seri-tracker-ar)

## Related language research · أبحاث لغوية ذات صلة

With only the Arabic original and English, the upper bound on agreement was 26/28. The calculation uses known labels and measures no model’s accuracy. Topic flags matched exactly in 27/50 cases. In a separate simulation, 800/17,932 proposals were wrong, including 400 missed by the first count. All eight protected comparisons remain unresolved. The public exercise is SERI PV-05. The ihkām prototype remains closed.

[Al-Jurjānī on naẓm](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/nazm.en.md) · [Extrapolations and falsifiers](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/extrapolations.en.md) · [Source review](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/sources.en.md) · [Simulation results and failures](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/results.en.md)

عند الاقتصار على الأصل العربي والإنجليزية بلغ الحدّ الأعلى للموافقة 26/28. حُسب من أحكام معروفة ولا يقيس دقّة نموذج. تطابقت مؤشّرات الموضوعات في 27/50 حالة. وفي محاكاة منفصلة أخطأت 800/17,932 قراءة مقترحة، منها 400 فاتت العدّ الأوّل. وما زالت المقارنات المحميّة الثماني معلّقة. التمرين المتاح للعموم هو SERI PV-05. ويبقى نموذج إحكام مغلقًا.

[نظم عبد القاهر الجرجاني](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/nazm.ar.md) · [الاستنباطات ووجوه نقضها](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/extrapolations.ar.md) · [مراجعة المصادر](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/sources.ar.md) · [نتائج المحاكاة وأوجه الإخفاق](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/results.ar.md)

[2026-12-29 · Review | المراجعة](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/README.md) · [JSON](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/results.json) · [JSON-LD](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/metadata.jsonld)
