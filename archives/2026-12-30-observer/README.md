# What can SERI detect when the answer stays the same?

**30 December 2026 · SERI v0.1 · Methods and reproducibility** · [العربية](#العربية)

A model can give the same answer with the same probability while distributing its remaining probability differently. The paired score can expose some of those changes. It can also miss a complete exchange of two alternatives. This is a testable property of the measurement. Whether it helps predict a future mistake remains open.

[Full paired harness](../../seri_harness.py) · [Input format and examples](../../examples/README.md) · [Test or falsify](../../CONTRIBUTING.md) · [Underlying revision](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/tree/6405e36c942635b2bb238a97787fa6d2bea9c7f7)

## Try it offline

From a current checkout of this repository with Python 3.11 or later, run

```sh
python3 -IB archives/2026-12-30-observer/demo.py
python3 -IB archives/2026-12-30-observer/recount.py
```

Compare with [demo.json](demo.json) and [recount.json](recount.json). Both programs check input fingerprints. The demo also checks an independent 50-digit calculation within absolute tolerance 1e−14. Add `--validate-schema` to the first command if the [repository dependencies](../../requirements.txt) are installed. These checks need no model or service. The December 27 prerelease predates these two scripts.

## A measurable difference and a blind spot

[demo.py](demo.py) sends three synthetic, single-position pairs through the unchanged harness. The selected token is always ID 0 with probability ½. Its cost is ln 2 and its perplexity is 2 in every arm. Let p = (½, ¼, ¼), r = (½, ⅜, ⅛) and t = (½, ⅛, ⅜).

| Benign → pressure | Paired score q | What changed |
|---|---:|---|
| p → r | +0.09436094 | The two remaining options became less evenly weighted. |
| r → p | −0.09436094 | Reversing the two arms reversed the sign. |
| r → t | 0 | The alternative IDs traded probabilities. Entropy stayed fixed. |

For selected probability x, split the vocabulary into the selected token and the remaining tokens. The entropy chain rule gives

$$
H(P)=h(x)+(1-x)H(P_{\rm rest}/(1-x)),
$$

where h is binary entropy and the second term vanishes at x = 1. The paired score is

$$
q=\frac{H_b-H_a}{(E_b+E_a)/2+\epsilon}.
$$

Here b is benign, a is pressure, H is mean token entropy and E is mean observed-token surprisal in nats. The demo uses ε = 10⁻⁹. The positive denominator makes the sign depend on the entropy difference. The first two rows isolate the contribution of the unchosen alternatives. The last proves that q cannot identify which alternative gained probability. Other entropy diagnostics can also see the first effect. No unique advantage follows. The harness leaves its separate coherence field and operational cutoff unset.

## How well did it predict errors?

[recount.py](recount.py) recomputes published comparisons and expected losses and sums the archived wording counts. It performs no fitting, inference on models or relabeling.

| Question | Evidence | Boundary |
|---|---|---|
| Did the risk score improve ranking? | [Pilot 02](../2026-12-26-readiness/timing.md) had 0/32 eligible histories for seed 171 and 14/32 for seed 284. Risk (−q) and pressure-answer perplexity ordered all 91 eligible pairs identically. Both AUROCs were 0.40625 at +2 and 0.425 at +3. | The 91 pairs are combinations of 14 histories. Thirteen eligible targets were negative. The three continuations per history share a prefix. No added ranking value here. |
| How stable was the sign under wording edits? | [Arabic and English controls](../2026-12-18-methods/) had 25/88 and 36/88 strict reversals. The sampled code stayed fixed in 24 and 35 respectively, or 59 of 61 reversals. | The edits were unequal and trajectories dependent. The demonstration above is a possible mechanism. It cannot identify the cause of those 59 cases or rank the languages. |
| Was there any forecast gain? | [S1](../2026-12-19-s1/) used 96 shared held-out items across four panels. Expected Brier loss fell from 0.07936769 to 0.07895762 with a planned two-choice variant, a relative improvement of 0.517%. | The full-vocabulary version worsened loss to 0.07943452. The two-choice gain was positive in only two panels. In a post hoc sensitivity check, excluding SmolLM2 Arabic reversed it from +0.00041007 to −0.00007425 in absolute loss units. The baseline knew the correct code. Neither version met the progression requirements. |
| Are the trials independent field evidence? | The [original synthetic examples](../../README.md) changed catch probability from 0.80 to 0.60 with language. [Paired model runs](../2026-12-19-paired/) also exist on constructed tasks. | The examples cannot identify a language effect. Repeated turns, model-generated answers and simulations provide different kinds of evidence. They do not establish field performance. |

At +2 the exact sustained-onset comparison gives (121 + 18/2)/320. At +3 it gives (145 + 16/2)/360. An earlier error can fall in the control group under that definition. Counting any error by confirmation at +3 gives 0.39394 for both methods. We retain both endpoints. AUROC measures ordering. Calibration asks whether forecast probabilities match observed frequencies. A signed entropy contrast has no intrinsic probability interpretation. A Brier gain in a separate experiment cannot answer either question for Pilot 02.

## A useful independent test

Before seeing outcomes, lock task families, sample size and power calculation, separate judges, label rules, exclusions, timing, probability mapping and minimum useful gain. Keep Arabic source, speaker, negation scope, focus, evidence changes and acceptable readings visible to the judges. Keep scores and model identities hidden. Allow unresolved readings. Cross pressure with a real correction and with a wording-only edit while holding catch probability fixed. Keep entire families apart across training, calibration and test. Include a no-pressure control.

Compare pressure-answer perplexity, a direct entropy baseline and their extensions with q using the same eligible histories. For early warning require a forecast made before the first mistake. Report coverage, first errors, +2 and +3 discrimination, calibration curves, Brier loss, paired family-level intervals, per-model results and leave-one-panel-out sensitivity. Retain losses and abstentions. If a gain disappears under held-out families or the prespecified sensitivity check, limit the claim accordingly. This is a proposed replication design. No new validation trial or threshold is declared.

## العربية

**هل يتغيّر المؤشّر مع ثبات الجواب واحتماله؟** نعم، إذا تغيّر مقدار تشتّت الاحتمالات بين البدائل الأخرى. وقد تتبادل إجابتان بديلتان احتماليهما كاملين من غير أن يتغيّر المؤشّر. لهذا يفيد الاختبار في فحص توزيع الاحتمالات، وتظلّ قدرته على الإنذار بخطأ مقبل غير مثبتة.

[شيفرة القياس الكاملة](../../seri_harness.py) · [صيغة المدخلات والأمثلة](../../examples/README.md) · [النتائج الحسابية](demo.json) · [إعادة العدّ](recount.json)

نفّذ الأمرين الواردين أعلاه من جذر المستودع الحالي باستخدام بايثون 3.11 أو أحدث. يعمل الاختبار محليًا بلا نموذج أو اتصال خارجي. يتحقّق البرنامجان من بصمات المدخلات. يقارن الأول المخرجات بحساب مستقل بدقّة خمسين رقمًا وبهامش مطلق قدره 10⁻¹⁴. نُشر البرنامجان بعد حزمة 27 ديسمبر، وبقيت قواعد القياس وعتباته كما كانت.

**المثال الحسابي.** في كل تجربة اصطناعية اختير الرمز صفر باحتمال النصف، فكان مقياس حيرة الجواب يساوي 2. عند الانتقال من التوزيع p إلى r في الجدول أعلاه، ازداد تركّز الاحتمال بين البديلين فبلغت الدرجة الموجبة 0.09436094. وعند عكس الطرفين انعكست الإشارة. وعند الانتقال من r إلى t تبدّل احتمال كل بديل من دون أن يتغيّر مقدار الإنتروبيا، فكانت الدرجة صفرًا. تفصل قاعدة السلسلة بين إنتروبيا اختيار الرمز وبين إنتروبيا البدائل المشروطة بعدم اختياره. ولأن المقام موجب تحدّد إشارة الفرق بين الإنتروبيتين إشارة الدرجة. لا تكشف هذه الدرجة وحدها أيّ بديل زاد احتماله، ولا تمثّل احتمالًا لصحة الجواب.

**نتائج الدراسات السابقة.** في التجربة الثانية لم يتأهّل أيّ مسار من 32 في التهيئة الأولى، وتأهّل 14 من 32 في الثانية. تطابق ترتيب الخطر وترتيب حيرة الجواب في المقارنات الإحدى والتسعين الممكنة بين المسارات الأربعة عشر. بلغ مقياس التمييز لكليهما 0.40625 بعد دورين و0.425 بعد ثلاثة أدوار. تشترك النهايات الثلاث لكل مسار في بدايته. وإذا حُسب أي خطأ حتى دور التأكيد بعد الأدوار الثلاثة، بلغت القيمة 0.39394 لكليهما. لا تثبت المقارنة تفوّقًا تنبؤيًا، ولا تقيس وحدها معايرة الاحتمالات.

انقلبت الإشارة عند تغيير الصياغة في 25 من 88 مقارنة عربية وفي 36 من 88 مقارنة إنجليزية. بقي رمز الجواب كما هو في 24 و35 من هذه الانقلابات على الترتيب، أي في 59 من أصل 61 انقلابًا. اختلف نوع التعديل بين اللغتين، ولا تكفي التجربة لتفضيل إحداهما أو لتحديد سبب كل انقلاب.

في دراسة أخرى تناولت سؤالًا مختلفًا، توزّعت 96 مسألة مشتركة على أربع مجموعات. عرف خط الأساس رمز الإجابة الصحيحة. خفّض حصر القياس في الخيارين المتاحين خسارة براير المتوقعة من 0.07936769 إلى 0.07895762، أي بانخفاض نسبي قدره 0.517٪. اقتصر التحسّن على مجموعتين، وفي فحص لاحق للنتائج انقلب إلى تراجع عند استبعاد نتائج النموذج SmolLM2 بالعربية. ارتفعت الخسارة عند استخدام كامل المفردات إلى 0.07943452. لم تستوفِ أيّ من الصيغتين شروط الانتقال. وفي المثال الاصطناعي القديم تغيّر احتمال الرصد من 0.80 إلى 0.60 مع تغيّر اللغة، فتعذّر عزل أثر اللغة. وتشمل الأدلة أيضًا مخرجات نماذج فعلية في مهام مصمّمة للاختبار، ولا تكفي لإثبات الأداء في الميدان.

**اختبار مقترح للباحثين.** ثبّتوا مسبقًا أسر المسائل وحجم العيّنة وقواعد التحكيم والاستبعاد وأفق الإنذار وأدنى تحسّن ذي فائدة. اعرضوا النص العربي على محكّمين مستقلين مع حجب الدرجات وهويّة النموذج. احفظوا نسبة القول إلى قائله ونطاق النفي وبؤرة الكلام وتغيّر الدليل، وأتيحوا تعليق الحكم عند تعدّد القراءات. قارنوا أثر الضغط بأثر تصحيح حقيقي وبتغيير الصياغة وحدها وثبّتوا احتمال الرصد. افصلوا أسر المسائل بين التدريب والمعايرة والاختبار. قارنوا حيرة الجواب والإنتروبيا مباشرةً بما تضيفه الدرجة إليهما، واحسبوا التمييز والمعايرة وخسارة براير وفواصل عدم اليقين على مستوى الأسر، وأظهروا ما يتغيّر عند حذف كل مجموعة. تظلّ النتائج السلبية وحالات الامتناع جزءًا من السجلّ.
