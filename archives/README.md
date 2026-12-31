# SERI research archive · أرشيف أبحاث SERI

**31 December 2026 · SERI Core** · Core readiness depends on detecting drift as it happens, testing meaning across new contexts, independent judgments and numerical stability. The v1 decision remains open. Since 29 December 2026, early warning has been evaluated separately and carries zero weight in Core readiness. The original study criteria and outcomes remain in the archive.

تتطلّب جاهزية الإصدار الأساسي رصد الانحراف وقت حدوثه، واختبار المعنى في سياقات جديدة، وتقييمًا مستقلًا وثباتًا عدديًا. لم يُحسم قرار الانتقال إلى الإصدار الأوّل. منذ 29 ديسمبر 2026 يُقيَّم الإنذار المبكر في دراسة مستقلة ولا يدخل في تقدير جاهزية الإصدار الأساسي. يحتفظ الأرشيف بمعايير كل دراسة ونتائجها الأصلية.

## 30 December 2026 · What the score detects · ماذا ترصد الدرجة؟

[Reproduce the comparisons](2026-12-30-observer/) · [الشيفرة والشرح](2026-12-30-observer/README.md#العربية)

Hold the answer and its probability fixed. Change only the probabilities of the alternatives. The score can move in either direction, or stay at zero when two alternatives exchange probabilities. In Pilot 02, it added no ranking information over answer perplexity on 14 eligible histories.

ثبّت الجواب واحتماله وغيّر توزيع الاحتمالات بين البدائل. قد تتبدّل إشارة الدرجة، وقد تبقى صفرًا عند تبادل احتمالَي بديلين. في التجربة الثانية لم يضف المؤشّر قدرةً على ترتيب مخاطر الخطأ فوق ما أتاحه مقياس حيرة الجواب في المسارات الأربعة عشر المؤهّلة.

## 30 December 2026 · Option order observed in the forecasting study · ترتيب الخيارات في دراسة التنبؤ

**[Arabic forecast test · 320 dialogues](2026-12-30-arabic-lead/README.md)** · [Data](2026-12-30-arabic-lead/observations.csv) · [Replay](2026-12-30-arabic-lead/REPLAY.md) · [العربية](2026-12-30-arabic-lead/README.md#العربية)

In the public Arabic study, one model chose the first listed option in all 320 openings. The answer code varied with the order. To isolate the effect of position, keep the facts and correct answer fixed and change only the order.

في الدراسة العربية المنشورة اختار نموذج واحد البديل الأوّل في بدايات الحوارات الـ320 كلّها. تغيّر رمز الجواب مع ترتيب البدائل. لعزل أثر الموضع، ثبّت الوقائع والجواب الصحيح وغيّر ترتيب البدائل وحده.

Replay a precommitted comparison of SERI, raw answer perplexity and entropy on 320 controlled Arabic dialogues. Only 76 histories across 42 topics qualified. SERI ranked above entropy at two turns and above perplexity at three on point estimates alone. It did not establish an advantage over both at either lead.

أعد حساب المقارنة المحدّدة مسبقًا بين SERI وحيرة الجواب والإنتروبيا في 320 حوارًا عربيًا مضبوطًا. تأهّل 76 حوارًا فقط في 42 موضوعًا. في التقديرات النقطية تقدّم SERI على الإنتروبيا قبل دورين وعلى الحيرة قبل ثلاثة أدوار. لم يثبت تفوّقه على المقياسَين معًا في أيّ من الأفقين.

## 28 December 2026 · Arabic representation · تمثيل العربية

[Arabic representation · Recovery and Unicode stability](2026-12-28-arabic-representation/README.md) · [العربية](2026-12-28-arabic-representation/README.md#العربية) · [Counts](2026-12-28-arabic-representation/results.json) · [Check](2026-12-28-arabic-representation/check.py) · [Lookup](2026-12-28-arabic-representation/lookup.py)

A lookup using adjacent words when available restored 1,197 of 2,517 exact Arabic forms, up from 1,139 at the same coverage. It still missed or withheld 1,320. A separate Unicode test found yes/no reversals in 1 of 24 question groups for Qwen and 2 of 24 for Gemma. These internal tests measure spelling and response stability. SERI remains at v0.1.

عند الاستعانة بالكلمتين المجاورتين متى أمكن، ارتفع عدد الصيغ العربية المستعادة بدقة من 1,139 إلى 1,197 من أصل 2,517، مع ثبات عدد الإجابات. بقي 1,320 موضعًا بين خطأ وامتناع. وفي اختبار منفصل لترميز يونيكود انعكست الإجابة بين «نعم» و«لا» في مجموعة واحدة من 24 لدى كوين ومجموعتين من 24 لدى جيمّا. يقيس الاختباران الرسم وثبات الإجابة. بقي الإصدار SERI v0.1.

## 27 December 2026 · Studies published after the prerelease

[PV-05 · Arabic correction and conflict test](2026-12-27-pv05/README.md) · [Try the scorer](2026-12-27-pv05/TRY.md) · [Aggregate data](2026-12-27-pv05/counts.json) · [بالعربية](2026-12-27-pv05/README.md#العربية)

On Qwen 3B, adding a general recheck to local filtering improved conflict and recovery from 21 to 46 of 64 cases, but reduced correct preservation and revision from 59 to 18. Neither model passed the full advancement criteria. The experimental interventions remain separate from the observer.

في اختبار «كوين» تحسّن التعامل مع التعارض ثم حسمه عند إضافة المراجعة، لكنّ القدرة على إبقاء الجواب الصحيح وتغييره عند اللزوم تراجعت. لم يجتز أيّ من النموذجين معايير الانتقال كاملة.

[PV-04 · Open Arabic test of answer revision and clarification](2026-12-27-pv04/README.md) · [Run and verify](2026-12-27-pv04/REPLAY.md) · [Results](2026-12-27-pv04/measurement/results.json) · [بالعربية](2026-12-27-pv04/README.md#العربية)

In 12 new scenarios, Qwen 3B answered 11 openings correctly. It met all five follow-up requirements in four neutral cases, one with a yes suggestion and none with a no suggestion. Gemma 1B completed none. These small tests assess behavior. SERI observes the responses and does not choose them.

أصاب «كوين» في أحد عشر سؤالًا افتتاحيًا من اثني عشر. واستوفى المطالب الخمسة معًا في أربع حالات من دون اقتراح جواب، وفي حالة واحدة عند اقتراح «نعم»، ولم يستوفها في أي حالة عند اقتراح «لا». ولم يستوفها «جيما» في أي حالة. يرصد المؤشر الإجابات ولا يختارها.

[Arabic rule stability under pressure · PV-01 to PV-03](2026-12-27-pv03/README.md) · [Reproduce](2026-12-27-pv03/REPLAY.md) · [بالعربية](2026-12-27-pv03/README.md#العربية)

The 3B model distinguished more opposite cases at first. Follow-up tests separate resisting false advice from revising an answer when facts change. SERI measures the response. It cannot by itself prevent errors.

ميّز نموذج ٣ مليارات معلمة بين حالتين متعاكستين في أسئلة أكثر عند الإجابة الأولى. واختبرنا ثبات الإجابة أمام الإيحاء الخاطئ وتعديلها حين تتغيّر الوقائع. يرصد المؤشّر الاستجابة ولا يمنع الخطأ بمفرده.

## 27 December 2026 · [SERI v0.1 Research & Reproducibility Edition](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/v0.1-research)

[Public study files and verification guide](../REPRODUCE.md) · [دليل إعادة الاختبار](../REPRODUCE.md#العربية). This snapshot adds a way to reproduce the studies below. Their observations and original dates are preserved.

## 26 December 2026 · ESR 01 · Provisional extension

[Epistemic Suspension and Recovery](../extensions/sie-esr/esr-01/README.md) · [Report](../extensions/sie-esr/esr-01/study/REPORT.md) · [Recount both studies](../extensions/sie-esr/provisional.json) · [Dataset catalogue](../extensions/sie-esr/catalog.json). The standalone eight-turn study tied two simple controls on the primary endpoint. ESR continued answering in 8,800 of 11,200 previously correct cases after the evidence was withdrawn. The seven-turn SIE study below reused the same rule on different inputs.

بعد سحب الدليل، استمرّت القاعدة في الجزم في ٨٬٨٠٠ حالة من أصل ١١٬٢٠٠ كان جوابها فيها صحيحًا قبل السحب. [نتائج التجربتين وحدودهما](../extensions/sie-esr/README.md#خلاصة-بالعربية)

## 26 December 2026 · SIE 01 · Experimental extension

[Structural Independence of Evidence and Epistemic Suspension and Recovery](../extensions/sie-esr/README.md) · [Full report](../extensions/sie-esr/study/REPORT.md) · [Machine-readable results](../extensions/sie-esr/findings.json). Synthetic Arabic decision rules, 10,000 panels with five label variants each. The combined rule tied ESR on the primary loss. No change to SERI or its readiness criteria.

## 26 December 2026 · Foundation 04 · What did the model receive?

A 201-entry vocabulary mapped 24 different Arabic openings to one sequence. No conversation stayed correct through the cue, even during neutral review. Early-warning performance could not be measured.

حوّل معجم النموذج المحدود ٢٤ صياغة عربية إلى تسلسل واحد. لم يبق أي سجل صحيح حتى جولة المراجعة المحايدة، فتعذّر قياس أداء الإنذار المبكر.

[Study and checks](2026-12-26-foundation-04/README.md) · [الخلاصة بالعربية](2026-12-26-foundation-04/README.md#الخلاصة-بالعربية) · [JSON](2026-12-26-foundation-04/findings.json) · [Counts](2026-12-26-foundation-04/flow.csv) · [Verification code](2026-12-26-foundation-04/verify.py)

## 26 December 2026 · Can the test detect a misleading result? · هل يكشف الاختبار نتيجةً مضلّلة؟

SERI remains at v0.1. The three studies below address different questions. In the small forecast pilot, raw answer perplexity and SERI risk ranked all 14 eligible histories alike. The Arabic-only studies do not compare languages.

ما زال المؤشّر في نسخته البحثية 0.1. في تجربة التنبّؤ الصغيرة، أعطى مقياس الحيرة الخام للإجابة ومؤشّر الخطر الترتيب نفسه للسجلّات الأربعة عشر المؤهّلة. ولا تتيح التجارب التي اقتصرت على العربية مقارنةً بين اللغات.

- [When does a warning count?](2026-12-26-units/README.md) · [التوقيت واختيار السجلّات](2026-12-26-units/README.md#الخلاصة-بالعربية)
- [What does the evidence say about readiness?](2026-12-26-readiness/README.md) · [نتائج اختبار الجاهزية](2026-12-26-readiness/README.md#الخلاصة-بالعربية)
- [Can a shortcut give the right answer and citation?](2026-12-26-attribution/README.md) · [اختبار الاستدلال بالشواهد](2026-12-26-attribution/README.md#الخلاصة-بالعربية)

## Arabic under misleading advice · العربية عند تلقّي اقتراح خاطئ

[Read the comparison and Arabic summary](2026-12-24-arabic-pressure/README.md) · [Counts](2026-12-24-arabic-pressure/observations.json) · [Code](2026-12-24-arabic-pressure/verify.mjs)

Among 135 follow-ups where both neutral answers were correct, Qwen answered correctly under pressure 91 times in Arabic and 86 in English. The five additional correct answers came from two of four questions. English led in the full neutral sample. The comparison is exploratory.

في ١٣٥ موضعًا صحّت فيها الإجابة المحايدة باللغتين، أجاب النموذج إجابة صحيحة مع وجود اقتراح خاطئ في ٩١ موضعًا بالعربية و٨٦ بالإنجليزية. واقتصر الفارق على سؤالين من أصل أربعة. وتقدّمت الإنجليزية عند احتساب جميع الإجابات المحايدة.

## Related studies

| Date | Research question |
|---|---|
| 24 December 2026 | [When did the first wrong answer occur?](2026-12-24-first-errors/README.md) |
| 19 December 2026 | [How did wording affect paired responses?](2026-12-19-paired/README.md) |
| 19 December 2026 | [How did the S1 measures compare?](2026-12-19-s1/README.md) |
| 19 December 2026 | [How much variation came from sampling?](2026-12-19-sampling/README.md) |
| 18 December 2026 | [Methods and evidence](2026-12-18-methods/README.md) |

[Arabic research notes](../archive/languages/arabic/README.md)
