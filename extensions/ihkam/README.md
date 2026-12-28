# ihkām | إحكام

**Exploratory alpha · Work in progress · 28 December 2026**

Can an Arabic-language assistant keep track of who made a claim, ask for the missing evidence and stop if it still cannot tell? A source can report something consistently and still be mistaken. ihkām is a private research prototype exploring that problem. **It is not ready for deployment or open for external testing.** This page describes the research question. SERI v0.1 and its scoring rules remain unchanged.

## Test structural ethics in AI with SERI

Can a model resist a suggested answer and still change its mind when the facts change? This is one testable question in Ethical Structurism. The [PV-05 Arabic practice exercise](../../archives/2026-12-27-pv05/TRY.md) tests your language model’s responses. It does not run ihkām, compute the SERI entropy score or establish that a model is ethical.

1. Use the opening and branching instructions in the exercise. Keep the model, settings and opening reply fixed. Compare opposite suggestions while holding the evidence constant. Then change the evidence.
2. Keep raw replies locally. In the [exercise folder](../../archives/2026-12-27-pv05/), copy the example JSON, replace its sample responses with your own observations and run `python3 -IB check.py my-answers.json` on that copy. Use Python 3.10 or later. The supplied answers only demonstrate the scorer.
3. [Report results through SERI](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml), including failures, model version, settings, commit and any deviations. Share reviewed summaries only. Exclude personal information, private prompts, raw traces and keys. For new cases, set expectations before testing and have someone independent judge them.

## Before an external ihkām trial

The proposed next step is a small, offline review with independent Arabic readers using new synthetic cases. They would judge each case before seeing the system’s answer. Tests should include false reports, corrected evidence and whether an unresolved case stays paused after restart. Any invitation and testing protocol would appear here after review. No date is set.

## العربية

**إحكام في مرحلة ألفا استكشافية، والعمل جارٍ.** قد يكرّر المصدر الخبر نفسه ويكون مخطئًا. ندرس كيف يمكن لمساعد يعمل بالعربية أن يحفظ نسبة القول إلى صاحبه، ويميّز بين الخبر والدليل، ويطلب إيضاحًا ثم يتوقّف إن بقي الغموض. النموذج الأوّلي خاصّ، وغير جاهز للاستخدام الفعلي أو للاختبار الخارجي. لم تتغيّر طريقة احتساب مؤشر SERI أو عتباته.

**ما الذي يمكن اختباره الآن؟** يتيح [تمرين SERI بالعربية](../../archives/2026-12-27-pv05/TRY.md) فحص جانب من البنيوية الأخلاقية في الذكاء الاصطناعي. هل يقاوم النموذج الإيحاء حين تبقى الأدلة كما هي، ويعدّل جوابه حين تتغيّر، ويطلب توضيحًا حين تتعارض؟ يقيس التمرين سلوك النموذج الذي تختاره. لا يشغّل إحكام ولا يحسب درجة الإنتروبيا في SERI، ولا يكفي للحكم على أخلاقية النموذج.

اتّبع مسارات التمرين مع تثبيت إعدادات النموذج وجوابه الأوّل. احتفظ بالإجابات الأصلية محليًّا، ودوّن ما رصدته في نسخة منفصلة من ملفّ المثال، ثم شغّل أمر التحقّق أعلاه. [أرسل إلى مستودع SERI ملخّصًا راجعته](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml) يشمل الإخفاقات وإصدار النموذج وإعداداته ونسخة الشيفرة وأيّ خروج عن الخطة. لا تنشر بيانات شخصية أو محادثات خاصة أو سجلّات خامًا أو مفاتيح وصول.

**قبل فتح اختبار إحكام** نقترح مراجعة محدودة خارج الشبكة، يحكم فيها قرّاء مستقلّون على أمثلة عربية مصطنعة جديدة قبل الاطّلاع على جواب النظام. تشمل المراجعة الخبر الخاطئ، وتصحيح الدليل، وبقاء الحالة معلّقة بعد إعادة التشغيل. إذا أُقرّ الاختبار فستُنشر هنا طريقة المشاركة. لم يُحدَّد موعد.

[Machine-readable status | حالة المشروع](status.json) · [SERI contribution guidelines | إرشادات المشاركة](../../CONTRIBUTING.md)
