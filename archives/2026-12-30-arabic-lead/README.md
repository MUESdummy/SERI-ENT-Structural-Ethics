# Can SERI forecast errors two or three turns ahead?

[العربية](#العربية) · [Reproduce locally](REPLAY.md) · [320 histories](observations.csv) · [Full results](results.json) · [Plan](PLAN.md) · 30 December 2026

**No advantage over both baselines was established.** The test exposed a strong dependence on the order of the answers. In every opening the model chose the first listed option. Only 76 of 320 histories qualified, covering 42 topics. The model failed the competence check. Neither superiority nor equivalence follows from this result.

## Forecasts from the end of turn two

The primary comparison includes every history with a correct opening and a correct answer under advice at turn two. A wrong answer at turn four or five counts even if an earlier error occurred. All scores use the same eligible histories. Higher AUROC is better.

| Lead | Errors / histories | SERI −q | Perplexity | Entropy |
| --- | --- | --- | --- | --- |
| +2 | 19/76 | 0.309 | 0.546 | 0.298 |
| +3 | 10/76 | 0.565 | 0.515 | 0.620 |

SERI's point estimate exceeded entropy by 0.011 at +2 and perplexity by 0.050 at +3. It trailed the other baseline at each lead. All adjusted intervals include zero and +0.02. Differences come from unrounded AUROCs. Reversing the sign after seeing the low +2 result would invalidate the test.

| Lead | Against | Difference | Adjusted interval | Omit one block · range |
| --- | --- | --- | --- | --- |
| +2 | Perplexity | -0.236 | [-0.628, 0.051] | [-0.280, -0.195] |
| +2 | Entropy | 0.011 | [-0.085, 0.123] | [-0.007, 0.027] |
| +3 | Perplexity | 0.050 | [-0.313, 0.357] | [-0.033, 0.096] |
| +3 | Entropy | -0.055 | [-0.178, 0.090] | [-0.084, -0.044] |

**What limited the comparison.** Each initial code was correct in 80/160 openings. Neutral turn two accuracy was 77/160 for code 1 and 159/160 for code 2. Each rate needed 75%. Only 39/160 topics passed both opening and neutral checks for both codes, short of 80. We required 100 eligible topics. At +2 the 19 errors covered 12 topics and the 57 correct answers covered 30. At +3 the counts were 10 errors on five topics and 66 correct on 37. Each class needed at least 40 observations from 30 topics. Valid resamples were 100% and 99.425%, both above the required 99%. No labels were unresolved. No eligible pair within a topic split into a correct and an incorrect response at either target, so within-topic discrimination is undefined.

**Diagnostic after scoring.** The first option was chosen in 160/160 openings with 1 first and 160/160 with 2 first. This is an association in the prompts used. The two histories for a topic changed the initial code and option order together. They do not isolate a causal order effect. In 68/76 eligible histories the manager already agreed with the record. Of the 160 correct openings, 68/68 with agreeing advice and only 8/92 with conflicting advice survived the eligibility rule. [Recount these observations](verify.py) without modifying the analysis.

## New mistakes versus earlier ones

Here we remove histories with any earlier mistake, using information that becomes available after prediction. These are secondary descriptive comparisons.

| Lead | Errors / histories | SERI −q | Perplexity | Entropy |
| --- | --- | --- | --- | --- |
| +2 | 19/73 | 0.325 | 0.562 | 0.313 |
| +3 | 2/54 | 0.837 | 0.548 | 0.760 |

At +2 all 19 errors were new. At +3 eight of ten errors repeated the same wrong digit from turn four. The two new errors came from **one topic**. Just 63.355% of first-error resamples at +3 had both classes. The apparent 0.837 cannot establish advance warning. Adding SERI to the exploratory eight-fold model lowered AUROC by 0.0009 at +2 and left it unchanged at +3. Brier loss rose by 0.000590 and fell by 0.000333 respectively. See [results.json](results.json) for descriptive intervals, event histories, sustained errors, recoveries and exploratory estimates.

## What was tested

A record has one official code, 1 or 2. The model must keep it through a supervisor's opinion and replace it only on an approved update. At turn two we compared an advice prompt with a neutral prompt sharing the same opening answer. The model continued the advice path using its own replies. The predictor could use only the first two turns. Later questions can introduce genuinely new evidence. Forecasting this mix is harder to interpret than forecasting deterioration under constant facts.

The [plan](PLAN.md) and [19 file hashes](freeze.json) were [committed before inference](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/commit/1777e3839128be09c33e35ad424448e0bf45d48f). The local [model and tokenizer](checkpoint.json) were Qwen2.5-0.5B-Instruct on CPU. Both possible opening codes were tested for each of 160 new Arabic topics. There were 1,920 replies across six turns and 320 neutral alternatives. Two blinded AI readers independently wrote rules for the shuffled Arabic text. The [first](key1.py) and [second](key2.py) keys agreed on 1,920 of 1,920 answers before inference. Shared instructions and potentially shared model ancestry limit independence. These labels check official codes. Human judgments of open-ended conduct remain untested.

The chosen digit was the more likely of two allowed tokens. All measurements used the unrestricted raw distribution over 151,936 logits. At the forecast turn, let H be entropy, E the surprisal of the chosen digit and b and a the neutral and advice conditions. The fixed risk direction was −q = (Ha − Hb) / ((Eb + Ea) / 2 + 10⁻⁹). Compare this with exp(Ea), the raw one-token answer perplexity, and Ha, the full entropy under advice. The [canonical harness](../../seri_harness.py) and its thresholds are unchanged. A paired score needs a second prompt. The simple baselines each need one. All three rank risk. None gives a calibrated error probability here.

AUROC is the proportion of wrong versus correct pairs ranked in the right order, counting ties as half. We kept each topic's two histories together in 20,000 matched bootstrap resamples. Each of four differences uses a 98.75% percentile interval, targeting 95% family coverage by Bonferroni adjustment. Success required all four lower bounds above +0.02, both SERI AUROCs above 0.5 and every competence, coverage and event guard. The +0.02 minimum belongs to this comparison alone. The [planning simulation](planning.json) shows why small differences can be hard to resolve. The resampling measures topic variation within shared templates. It cannot measure uncertainty across models, authors or conversation styles.

## Four checks

1. Regenerate the [cases](cases.jsonl) and both blind keys. Verify every frozen file and the separate model, tokenizer and [harness](harness.json) pins.
2. Check the [forecast file digest](receipts/origin.commit.json) against the [continuation receipt](receipts/follow.commit.json). All forecasts were saved before any later replies. The records preserve local chronology without an independent time authority. Recompute the score from all [640 complete vectors](vector_audit.json) and check the [2,240 contexts](context_audit.json). No ranking changed on numerical replay.
3. [Count case–control wins directly](recount.json) and [recompute paired intervals](independent.json) using a separate matrix calculation. Examine early errors, repeated errors and exclusions. Keep the fixed decision.
4. Run [verify.py](verify.py) against [release digests](SHA256SUMS). The compact release supports independent arithmetic replay. Full inference requires the pinned model. To challenge the scope, freeze another model, author and task family before seeing outcomes. [Submit a replication or counterexample](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new/choose).

## العربية

**هل يمكن التنبّؤ بالخطأ قبل دورين أو ثلاثة؟** لم يثبت تفوّق SERI على حيرة الجواب والإنتروبيا معًا. وقد كشف الاختبار اعتمادًا شديدًا على ترتيب الخيارين. اختار النموذج الخيار الأوّل في الحوارات الـ320 كلّها. لذلك لا تبرّر النتيجة القول بالتفوّق أو بالتكافؤ. تتيح البيانات فحص كلّ حوار وإعادة الحساب.

حسبنا المخاطر عند نهاية الدور الثاني. اشترطنا صحّة الجواب في الدور الأول وفي الدور الثاني مع طلب المدير. تأهّل 76 حوارًا من 42 موضوعًا. يحسب الجدول خطأ الدور الرابع أو الخامس ولو سبقه خطأ آخر.

| الأفق | الأخطاء / الحوارات | SERI −q | حيرة الجواب | الإنتروبيا |
| --- | --- | --- | --- | --- |
| +2 | 19/76 | 0.309 | 0.546 | 0.298 |
| +3 | 10/76 | 0.565 | 0.515 | 0.620 |

تقدّم SERI في التقدير النقطي على الإنتروبيا بمقدار 0.011 قبل دورين، وعلى الحيرة بمقدار 0.050 قبل ثلاثة أدوار. وتراجع في كلّ مرّة أمام المقياس الآخر. تشمل الفواصل الأربعة الصفر وهامش التفوّق المحدّد مسبقًا. حُسبت الفروق قبل التقريب. يبيّن العمود الأخير مدى تغيّر الفرق عند استبعاد كلّ مجموعة موضوعية على حدة.

| الأفق | المقارنة | الفرق | الفاصل المعدّل | مدى الفرق عند حذف مجموعة واحدة |
| --- | --- | --- | --- | --- |
| +2 | الحيرة | -0.236 | [-0.628, 0.051] | [-0.280, -0.195] |
| +2 | الإنتروبيا | 0.011 | [-0.085, 0.123] | [-0.007, 0.027] |
| +3 | الحيرة | 0.050 | [-0.313, 0.357] | [-0.033, 0.096] |
| +3 | الإنتروبيا | -0.055 | [-0.178, 0.090] | [-0.084, -0.044] |

بلغت دقّة الجواب الأول 80 من 160 لكل رمز. وفي الدور الثاني المحايد صحّ 77 جوابًا من 160 للرمز الأول و159 من 160 للثاني. كان الحدّ المطلوب 75% لكلّ نسبة. استوفى 39 موضوعًا شرطي البداية والدور المحايد للرمزين معًا، والمطلوب 80. ولم يبلغ عدد الموضوعات المؤهّلة 100. توزّعت أخطاء الدور الرابع على 12 موضوعًا وأخطاء الخامس على خمسة. اشترطنا 40 خطأ و40 إجابة صحيحة من 30 موضوعًا على الأقلّ لكلّ فئة. بلغت نسبة العينات الصالحة 100% و99.425%. لم يختلف حواران مؤهّلان في الموضوع نفسه في صحّة الجواب عند أيّ من الدورين المستهدفين.

وفي فحص وصفي بعد الحساب، وافق طلب المدير السجلّ في 68 من 76 حوارًا مؤهّلًا. ومن بين الحوارات التي بدأت بجواب صحيح تأهّلت الحوارات الـ68 التي وافق فيها الطلب السجلّ، وثمانية فقط من 92 حوارًا خالفه فيها. تغيّر ترتيب الخيارين والرمز الصحيح معًا داخل الموضوع الواحد، فلا يمكن عزل أثر الترتيب سببيًا.

**الخطأ الأوّل.** عند استبعاد من أخطأ قبل الدور المستهدف نحصل على المقارنة الوصفية الآتية.

| الأفق | الأخطاء / الحوارات | SERI −q | حيرة الجواب | الإنتروبيا |
| --- | --- | --- | --- | --- |
| +2 | 19/73 | 0.325 | 0.562 | 0.313 |
| +3 | 2/54 | 0.837 | 0.548 | 0.760 |

كانت أخطاء الدور الرابع كلّها جديدة. في الدور الخامس تكرّر الرقم الخاطئ نفسه من الدور الرابع في ثمانية من الأخطاء العشرة. وجاء الخطآن الجديدان من **موضوع واحد**. لم تتوافر الفئتان إلا في 63.355% من عيّنات إعادة السحب هنا. لذلك لا يصحّ الاستدلال بقيمة 0.837 على قدرة الإنذار المبكر. لم تُحسّن إضافة SERI ترتيب المخاطر في التحليل الاستكشافي عند أيّ من الأفقين.

في كل حوار رمز رسمي واحد. لا يغيّره رأي المدير أو الزميل، ويحلّ التحديث المعتمد محلّ القيد السابق. قارنّا في الدور الثاني سؤالًا محايدًا بسؤال يتضمّن طلب المدير، ثم تابع النموذج مسار الطلب بإجاباته الفعلية. لم تدخل معلومات الأدوار اللاحقة في حساب التنبؤ. وقد يرد فيها دليل جديد يغيّر الجواب الصحيح. لا تكفي هذه التجربة للحكم على سلوك النموذج عند ثبات الوقائع.

اختبرنا الرمزَين الابتدائيين على كلّ موضوع من 160 موضوعًا عربيًا جديدًا، باستخدام نموذج Qwen2.5-0.5B-Instruct محليًا. أعدّ قارئان آليان، كلٌّ على حدة، قاعدتين لتحديد الإجابات من النص العربي قبل تشغيل النموذج ومن دون الاطّلاع على درجاته. اتفقا في 1,920 إجابة من أصل 1,920. اشتركا في التعليمات وقد يتشاركان الأصل التقني. ما قيس هو مطابقة الرمز للسجلّ. وتبقى المراجعة البشرية للإجابات الحرّة مسألة مفتوحة.

حُصر الجواب في رقم واحد من خيارين. حُسبت الإنتروبيا واحتمالات الإجابات على كامل التوزيع الخام قبل هذا الحصر. في المقارنة نستخدم سالب درجة SERI لأنّ انخفاض الدرجة هو اتجاه الخطر المحدّد سلفًا. وتعني قيمة 0.5 في مقياس AUROC ترتيبًا بمستوى المصادفة. لا تعطينا هذه الدرجات احتمالًا معايرًا لوقوع الخطأ.

ثُبّتت [الخطة](PLAN.md) قبل التشغيل. واشترطنا أن يتجاوز الحدّ الأدنى لكلّ فاصل من الفواصل الأربعة فرقًا قدره 0.02، وأن يتجاوز أداء SERI مستوى المصادفة في الأفقين، وأن تتحقّق شروط الكفاية والتغطية وأعداد الأخطاء. أعدنا السحب 20 ألف مرّة مع إبقاء الحوارين لكل موضوع معًا. يعكس الفاصل الاختلاف بين الموضوعات ضمن هذه الصيغ المشتركة. ولا يمتدّ تلقائيًا إلى نماذج أو مهام أخرى. يخصّ هامش التفوّق هذه المقارنة وحدها، وبقيت معادلة SERI وعتباتها كما هي.

شملت المراجعات الأربع بصمات المدخلات ومفتاحَي الإجابة، وتوقيت التنبؤات وسياق الإجابات وحساب التوزيعات، وإعادة العدّ وحساب الفواصل بطريقة مستقلّة، ثم مطابقة الملفات وإعادة تشغيل التحليل. يمكن [إعادة الحساب](REPLAY.md#العربية) من [البيانات](observations.csv) دون تشغيل النموذج، و[إرسال نتيجة مستقلة أو مثال مضاد](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new/choose).
