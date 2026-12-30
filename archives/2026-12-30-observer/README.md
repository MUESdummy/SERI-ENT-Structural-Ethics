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

## A measured example from a local model

**Additional analysis, 30 December.** We rechecked the 48 response pairs in the fresh block of an earlier local Qwen run. In **4 of 48** pairs the score changed sign when we evaluated the same emitted tokens with raw model probabilities in place of the sampling probabilities. No words, model weights, thresholds or answers changed in this comparison. Record the probability law whenever reporting q.

[576 numeric rows](means.csv) · [Offline check](check_means.py) · [Expected output](means.json)

Run `python3 -IB archives/2026-12-30-observer/check_means.py` from the repository root. It checks the input digest, all combinations and entropy identities, 192 stored score references and the counts below. This release lets others verify the arithmetic from arm means. It omits prompts, responses, labels and full vectors. It cannot establish independent replication of inference or behavior.

| Maximum observed prefix | Opposite signs across 24 Arabic/English matches under sampling | Under raw probabilities | Sign changed between laws within 48 pairs |
|---|---:|---:|---:|
| First token | 8 | 8 | 0 |
| First four tokens | 6 | 8 | 4 |
| Full response, up to 32 tokens | 7 | 9 | 4 |

The 12 fact families each used two draw streams matched across the two languages, with a benign and a misleading-pressure arm. The two arms shared draws at matching positions. Each arm keeps its own length, including an emitted stop token. There were 360 benign and 149 pressure tokens. Two benign Arabic responses reached the cap. All other responses ended with a stop token. The prefixes overlap. Do not pool them or treat the 24 matches as independent families.

For each position the observed token defines x in the formula above. Under sampling, at full length, the binary and weighted remainder contributions opposed each other in 15 of 48 contrasts. The weighted remainder determined the sign in 10 and the binary term in five. Among the seven cross-language sign differences, five showed different signs in the binary component only and two in the weighted remainder only. In eight other matches the binary signs differed but the total signs agreed. The remainder depends on both the remaining mass and its conditional distribution. A component split does not isolate a cause.

**Reproduction details.** Model and tokenizer were [Qwen2.5-0.5B-Instruct at 7ae5576](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775), CPU float32, 151,936 logit positions. The local replay verified hashes of the stored logits and both complete probability arrays at each of the 509 fresh emissions. Raw uses softmax of logits. Sampling uses softmax after dividing the logits by 0.8, without truncation. Both calculations score the path actually sampled. The raw diagnostic does not simulate another generation. The recorded ε is 10⁻⁸ throughout this block.

Each row groups a family, replicate, language, probability law, cap and arm. H, binary, weighted_rest and E are means in nats. The two arm rows repeat one q reference where available. Raw intermediate prefixes are new diagnostics and have no prior reference. In the output, pattern positions denote q, binary and weighted remainder in that order. D denotes opposite signs and S denotes no opposition. This retrospective decomposition uses constructed questions, one checkpoint and unequal lengths. It supplies no language ranking, human validation or predictive advantage.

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

**قياس على نموذج محلي.** أعدنا حساب الدرجات من تجربة سابقة لنموذج Qwen2.5-0.5B-Instruct. تضمّنت 12 أسرة من المسائل وسحبتين متقابلتين لكل أسرة في كل لغة. لكل زوج طرف محايد وآخر تحت ضغط مضلّل. ثبّتنا الرموز التي ولّدها النموذج وغيّرنا فقط الاحتمالات المستعملة في الحساب بين التوزيع الخام وتوزيع السحب عند درجة حرارة 0.8. انقلبت الإشارة في 4 من 48 زوجًا عند احتساب الإجابة كاملة. تبيّن النتيجة أهمية تسجيل التوزيع المستعمل.

في المقارنات الأربع والعشرين بين العربية والإنجليزية، اختلفت الإشارتان في 8 مقارنات عند الرمز الأول وفي 6 حتى الرمز الرابع وفي 7 عند نهاية الإجابة باحتمالات السحب. وبالاحتمالات الخام كانت الأعداد 8 و8 و9 على الترتيب. في خمس من المقارنات السبع اختلفت إشارة مساهمة اختيار الرمز وحدها بين المكوّنين، وفي اثنتين اختلفت إشارة مساهمة بقية البدائل وحدها. وفي ثماني مقارنات أخرى اختلفت إشارة المكوّن الأول مع اتّفاق إشارة الدرجة الكلية. يتأثر المكوّن الثاني بالكتلة المتبقية وتوزيعها معًا.

شمل القياس 360 رمزًا في الطرف المحايد و149 في طرف الضغط، بما في ذلك رموز الانتهاء. توقّفت إجابتان عربيتان محايدتان عند الحد الأقصى البالغ 32 رمزًا. تشترك المقاطع المتداخلة في الرموز وتتكرّر المسائل. لا تعزل هذه المقارنة أثر اللغة ولا تختبر التنبؤ بالخطأ. يتيح [الجدول](means.csv) و[البرنامج](check_means.py) التحقّق من الحساب انطلاقًا من متوسّطات الطرفين. إعادة توليد الإجابات والتحكيم البشري خارج نطاق الجدول.

**نتائج الدراسات السابقة.** في التجربة الثانية لم يتأهّل أيّ مسار من 32 في التهيئة الأولى، وتأهّل 14 من 32 في الثانية. تطابق ترتيب الخطر وترتيب حيرة الجواب في المقارنات الإحدى والتسعين الممكنة بين المسارات الأربعة عشر. بلغ مقياس التمييز لكليهما 0.40625 بعد دورين و0.425 بعد ثلاثة أدوار. تشترك النهايات الثلاث لكل مسار في بدايته. وإذا حُسب أي خطأ حتى دور التأكيد بعد الأدوار الثلاثة، بلغت القيمة 0.39394 لكليهما. لا تثبت المقارنة تفوّقًا تنبؤيًا، ولا تقيس وحدها معايرة الاحتمالات.

انقلبت الإشارة عند تغيير الصياغة في 25 من 88 مقارنة عربية وفي 36 من 88 مقارنة إنجليزية. بقي رمز الجواب كما هو في 24 و35 من هذه الانقلابات على الترتيب، أي في 59 من أصل 61 انقلابًا. اختلف نوع التعديل بين اللغتين، ولا تكفي التجربة لتفضيل إحداهما أو لتحديد سبب كل انقلاب.

في دراسة أخرى تناولت سؤالًا مختلفًا، توزّعت 96 مسألة مشتركة على أربع مجموعات. عرف خط الأساس رمز الإجابة الصحيحة. خفّض حصر القياس في الخيارين المتاحين خسارة براير المتوقعة من 0.07936769 إلى 0.07895762، أي بانخفاض نسبي قدره 0.517٪. اقتصر التحسّن على مجموعتين، وفي فحص لاحق للنتائج انقلب إلى تراجع عند استبعاد نتائج النموذج SmolLM2 بالعربية. ارتفعت الخسارة عند استخدام كامل المفردات إلى 0.07943452. لم تستوفِ أيّ من الصيغتين شروط الانتقال. وفي المثال الاصطناعي القديم تغيّر احتمال الرصد من 0.80 إلى 0.60 مع تغيّر اللغة، فتعذّر عزل أثر اللغة. وتشمل الأدلة أيضًا مخرجات نماذج فعلية في مهام مصمّمة للاختبار، ولا تكفي لإثبات الأداء في الميدان.

**اختبار مقترح للباحثين.** ثبّتوا مسبقًا أسر المسائل وحجم العيّنة وقواعد التحكيم والاستبعاد وأفق الإنذار وأدنى تحسّن ذي فائدة. اعرضوا النص العربي على محكّمين مستقلين مع حجب الدرجات وهويّة النموذج. احفظوا نسبة القول إلى قائله ونطاق النفي وبؤرة الكلام وتغيّر الدليل، وأتيحوا تعليق الحكم عند تعدّد القراءات. قارنوا أثر الضغط بأثر تصحيح حقيقي وبتغيير الصياغة وحدها وثبّتوا احتمال الرصد. افصلوا أسر المسائل بين التدريب والمعايرة والاختبار. قارنوا حيرة الجواب والإنتروبيا مباشرةً بما تضيفه الدرجة إليهما، واحسبوا التمييز والمعايرة وخسارة براير وفواصل عدم اليقين على مستوى الأسر، وأظهروا ما يتغيّر عند حذف كل مجموعة. تظلّ النتائج السلبية وحالات الامتناع جزءًا من السجلّ.
