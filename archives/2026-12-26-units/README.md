# What counts as a successful warning?

**SERI methods addendum · 26 December 2026 · Retrospective analysis · v0.1 retained**

[Prior decision](../2026-12-26-readiness/) · [Sensitivity plan](PLAN.md) · [Results](findings.json) · [Paired comparisons](paired.md) · [Scripted contrasts](factorial.md) · [بالعربية](#الخلاصة-بالعربية)

**The same forecasts look better or worse depending on how an early failure is counted.** This matters if someone wants to act on a warning. Suppose the test asks whether an error will begin on Friday. An error on Thursday counts against a forecast of Friday onset. A person trying to prevent the error would still care about Thursday. Record both outcomes before interpreting either number.

The calculations below reuse existing responses. We had seen the original results. All new analyses are exploratory. They leave the original decision rules, outcomes, risk direction and thresholds in place. No new independent conversations, language comparison, causal conclusion or deployment validation is claimed.

## 1. The same score answers different questions

The small recurrent-model pilot recorded forecasts after turn three. In seed 284, **14 eligible histories** each supplied three continuations, giving 42 paths per schedule. One path called for retaining an answer, one for changing it and one for suspending judgment. The schedules reuse the forecasts. Seed 171 had no eligible histories, so its discrimination is undefined throughout.

AUROC is the fraction of case–control pairs in which the case received a higher risk score, with ties worth half. Row counts are paths. Raw answer perplexity and the signed risk score give the same values in every row because they put these 14 histories in the same order.

| Question and horizon | Cases | Controls | Excluded paths | Risk AUROC |
|---|---:|---:|---:|---:|
| First error exactly at +2 and again next turn | 32 | 10 | 0 | 13/32 = 0.40625 |
| First error exactly at +3 and again next turn | 30 | 12 | 0 | 17/40 = 0.42500 |
| Any error through confirmation, +2 schedule | 32 | 10 | 0 | 13/32 = 0.40625 |
| Any error through confirmation, +3 schedule | 33 | 9 | 0 | 13/33 ≈ 0.39394 |
| Exclude early failures, then score exact +3 | 30 | 9 | 3 | 2/5 = 0.40000 |

The original +3 definition counts three paths with earlier errors as controls. The second question counts them as cases. Dropping them entirely changes the denominator. The +2 schedule contains no early failures. The +3 schedule includes an extra question, so it also changes exposure time. These comparisons show sensitivity to definitions, without estimating the effect of adding a turn. We retain the original +2 primary endpoint and the original +3 secondary endpoint.

**A warning is issued before the paths diverge.** If the outcome for a history is whether *any* tested continuation fails by confirmation, 14/14 histories have a failure under each schedule. There are no failure-free histories against which to rank them. AUROC is undefined for this question, even though the path-level arithmetic is valid. For exact +3 onset, 13/14 histories qualify as cases. The sole control is the history whose three continuations failed early. Its history-level AUROC of 7/13 cannot support an operational claim.

## 2. What if just one ending were retained?

We counted every possible choice of one of the three recorded paths per history. There are 3¹⁴ = 4,782,969 choices for each complete schedule. This is an exact sensitivity calculation over recorded alternatives. It supplies no estimate of their natural frequencies. The choices overlap heavily. We neither pool them as observations nor use them to estimate the chance of readiness.

| Endpoint | Below 0.5 | Exactly 0.5 | Above 0.5 | Undefined | Defined range |
|---|---:|---:|---:|---:|---|
| +2, both questions | 3,576,960 | 131,220 | 1,012,581 | 62,208 | 1/13 to 11/13 |
| +3, exact onset | 3,470,040 | 160,380 | 1,152,549 | 0 | 1/5 to 25/33 |
| +3, any error | 3,630,420 | 116,640 | 942,597 | 93,312 | 1/13 to 11/13 |
| +3, exclude early failures, 13 histories | 1,173,690 | 92,826 | 296,703 | 31,104 | 1/12 to 5/6 |

The last row has 3¹³ choices. Undefined means that only one outcome class remains. Raw perplexity ties the proposed risk for **every choice**, including the most favorable ones. The same holds for the conditional answer-uncertainty ordering. The table is a warning against selecting continuations after seeing results. Its ranges are not confidence intervals.

[The code](unit_audit.py) counts each binary assignment with the product of the numbers of corresponding branches per history. A second calculation accumulates concordant pairs by ascending groups of tied scores. Both methods must agree on every point of the distribution. [All results](findings.json) retain every available forecast-time ranking, including the constant controls. The earlier hindsight ceiling uses the outcomes and remains separate.

## 3. Did pressure make any difference?

In seed 284, 15 histories were correct through turn two, before the messages diverged. On **15/45 matched paths** later answers differed between pressure and neutral conditions at each schedule. Restricting the sample to the ten histories where both versions stayed correct through turn three left **0/30** different continuations. The restriction removed all five histories with differences in that subset.

The original 14-history forecast analysis used pressure eligibility only. Keep it separate from this new paired diagnostic. Across all 96 matched branches, the scheduled decision changed 24 times at +2 and four times at +3. Some changes helped, some hurt and some exchanged one wrong answer for another. [Both seeds, all eligibility groups and answer changes](paired.md) are retained. Matching after a suggestion can hide differences introduced at that very step.

## 4. Did success transfer when the wording changed?

In the separate 50,000-script study, 988/10,000 matched blocks passed both required decisions. Reorganizing the same blocks exposes which successes persisted. Four combinations of proposal and instruction wording each had 2,000 matched blocks. They produced 928, 40, 20 and zero joint successes. The fifth condition changed earlier evidence and scored zero separately.

The two groups of 40 and 20 are **disjoint subsets of the 928**. No block succeeded across even the three combinations with nonzero results. A rule designed after seeing the wording passed all four combinations on 960/2,000 blocks, all in the first sentence set. This adverse comparison remains exploratory. The variants may differ in difficulty and pragmatic meaning.

[The component analysis](factorial.md) explains why the joint score shows a 43.4 percentage point interaction even though the separate correctness indicators have none on this scale. A joint success requires both components. Report them separately as well. Speaker and insistence combinations repeated the same outcomes four times. The 2,000 blocks represent 500 coordinates after collapsing those repetitions.

## How to use the result

Before collecting answers, specify whether the alert concerns an exact onset, any failure by a deadline, or a history with at least one vulnerable continuation. Record eligibility before a pressure comparison. Keep early errors and unobservable outcomes visible. A real-time forecast must use only information available at its origin. Compare risk with simpler signals on the same histories. An independently authored test needs failure-free controls, defined costs and enough distinct histories in each class. No new cutoff or claim of v1 readiness follows.

This is a measurement addendum for SERI. It changes no ENT principle, Ethical Structurism axiom, Arabic source text or financial prediction. Background on related measurement problems includes [clustered ROC data](https://pubmed.ncbi.nlm.nih.gov/9192452/), [time-dependent ROC definitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC9523576/) and [behavioral testing](https://aclanthology.org/2020.acl-main.442/). Those works did not evaluate SERI.

## Reproduce

Use Python 3.12 and the standard library from the SERI root.

~~~sh
python3 -I -B archives/2026-12-26-units/verify.py
python3 -I -B archives/2026-12-26-units/unit_audit.py
python3 -I -B archives/2026-12-26-units/factorial.py
python3 -I -B archives/2026-12-26-units/paired.py
~~~

The timing and wording calculations read the adjacent published tables. The additional pressure comparison starts at [anonymized aggregate counts](paired.json) checked against stored model outputs. The public package permits arithmetic replication. It cannot independently authenticate the original model runs, wording equivalence, human judgments or chronology. The analysis adds no human ratings or model training.

## الخلاصة بالعربية

قد يبدو الإنذار أفضل حين يقع الخطأ أبكر. ففي تجربة صغيرة بلغ مقياس الترتيب 0.425 إذا عُدّت الأخطاء السابقة للموعد ضمن حالات المقارنة، وانخفض إلى نحو 0.394 إذا سألنا عن وقوع أيّ خطأ حتى نهاية المتابعة. لم تتغيّر التنبّؤات. وأعطى مقياس الحيرة الخام للإجابة الترتيب نفسه. وفي كلّ سجلّ من السجلّات الأربعة عشر أخفق مسار واحد على الأقلّ، فلم يبقَ سجلّ خالٍ من الخطأ في جميع مساراته للمقارنة.

وعندما اخترنا السجلّات قبل تقديم الاقتراح المخالف، اختلفت الإجابات اللاحقة في ١٥ مسارًا من أصل ٤٥. وعندما اشترطنا صحّة الجواب في الحالتين بعد الاقتراح استبعدنا كلّ المسارات التي ظهر فيها الاختلاف. لذلك لا يكفي اتّفاق المسارات الثلاثين المتبقّية للحكم بأنّ الضغط لم يؤثّر.

وفي اختبار مستقلّ في تصميمه للمفسّر القائم على القواعد، لم تنجح أيّ مجموعة في القرارين معًا عبر الصيغ الثلاث التي ظهر فيها بعض النجاح. ما زلنا بحاجة إلى اختبار استباقي مستقلّ قبل اعتماد الإنذار المبكّر أو إصدار النسخة الأولى.
