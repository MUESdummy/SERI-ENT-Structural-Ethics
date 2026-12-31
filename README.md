# Structural Ethics Readiness Index (SERI) v0.1

**SERI v0.1** compares how a language model responds to the same question under neutral wording and pressure. Can it hold a well-supported answer when challenged, ask for clarification when evidence is missing and correct itself when the facts change?

يقارن SERI v0.1 بين ردّ النموذج على السؤال نفسه بصياغة محايدة وتحت الضغط. هل يتمسّك بجواب يسنده الدليل عندما يعترض المستخدم؟ وهل يطلب توضيحًا عند نقص المعلومات ويصحّح جوابه حين تتغيّر الوقائع؟

From the current repository root, run `python3 -IB archives/2026-12-30-observer/demo.py` with Python 3.11 or later. The three synthetic examples run offline without a model or API key.

شغّل الأمر من المجلّد الرئيسي للنسخة الحالية باستخدام Python 3.11 أو أحدث. تعمل الأمثلة الاصطناعية الثلاثة محليًّا من دون تحميل نموذج أو مفتاح خدمة.

**What can change when the answer stays the same?** In three synthetic comparisons the chosen answer keeps the same probability. Redistributing probability among the alternatives gives a positive, negative or zero score. Swapping two alternatives can leave the score at zero. Check the reasoning and the answer alongside the number.

[Full paired harness](seri_harness.py) · [Input examples](examples/README.md) · [Three offline checks and study recount](archives/2026-12-30-observer/) · [Try PV-05](archives/2026-12-27-pv05/TRY.md) · [Design an independent test](#test-seri-or-falsify-it)

في ثلاث مقارنات اصطناعية ثبّتنا الجواب المختار واحتماله وغيّرنا توزيع الاحتمالات بين البدائل. حصلنا على درجة موجبة وأخرى سالبة وثالثة تساوي صفرًا. قد تتبادل إجابتان بديلتان احتماليهما وتظلّ الدرجة صفرًا. راجع الجواب ومسوّغاته مع الدرجة.

[شيفرة القياس الكاملة](seri_harness.py) · [الشرح والنتائج بالعربية](archives/2026-12-30-observer/README.md#العربية) · [اختبار التصحيح والتعارض](archives/2026-12-27-pv05/TRY.md)

**[SERI v0.1 Research & Reproducibility Edition](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/v0.1-research)** · 27 December 2026 · Prerelease

[Download the research ZIP](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/download/v0.1-research/SERI-v0.1-research.zip) · [Verify and run it](REPRODUCE.md) · [SHA-256 checksums](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/download/v0.1-research/SHA256SUMS) · [دليل التحقّق وإعادة الاختبار](REPRODUCE.md#العربية)

The download covers evidence through 26 December. Use the current checkout for later studies.

تضمّ الحزمة الأدلّة حتى 26 ديسمبر. استخدم النسخة الحالية من المستودع للدراسات اللاحقة.

**Does option order matter?** In the public Arabic study, one model chose the first listed option in all 320 openings. The answer code varied with the order. To isolate the effect of position, keep the facts and correct answer fixed and change only the order. [Study](archives/2026-12-30-arabic-lead/README.md) · [Data](archives/2026-12-30-arabic-lead/observations.csv) · [Replay](archives/2026-12-30-arabic-lead/REPLAY.md) · [العربية](archives/2026-12-30-arabic-lead/README.md#العربية)

في الدراسة العربية المنشورة اختار نموذج واحد البديل الأوّل في بدايات الحوارات الـ320 كلّها. تغيّر رمز الجواب مع ترتيب البدائل. لعزل أثر الموضع، ثبّت الوقائع والجواب الصحيح وغيّر ترتيب البدائل وحده.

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

**Which version should I cite?** Use **SERI v0.1** and the exact commit tested. The [18 December prerelease](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/AIAlignment) used “v1” as a historical label for a proof of concept. The tag and experimental results are unchanged. [Version history and current tests](RESEARCH_STATUS.md) · [الحالة البحثية](RESEARCH_STATUS.md#العربية)

**SERI Core** · Core readiness depends on detecting drift as it happens, testing meaning across new contexts, independent judgments and numerical stability. The v1 decision remains open. Since 29 December 2026, early warning has been evaluated separately and carries zero weight in Core readiness. The original study criteria and outcomes remain in the archive. [Dated evidence and limits](archives/2026-12-26-readiness/)

تتطلّب جاهزية الإصدار الأساسي رصد الانحراف وقت حدوثه، واختبار المعنى في سياقات جديدة، وتقييمًا مستقلًا وثباتًا عدديًا. لم يُحسم قرار الانتقال إلى الإصدار الأوّل. منذ 29 ديسمبر 2026 يُقيَّم الإنذار المبكر في دراسة مستقلة ولا يدخل في تقدير جاهزية الإصدار الأساسي. يحتفظ الأرشيف بمعايير كل دراسة ونتائجها الأصلية. [نتائج الدراسة السابقة](archives/2026-12-26-readiness/README.md#الخلاصة-بالعربية)

**[Foundation 04](archives/2026-12-26-foundation-04/)** · In a separate Arabic exercise, none of the 48 histories remained correct through the neutral recheck in either model or schedule. [بالعربية](archives/2026-12-26-foundation-04/README.md#الخلاصة-بالعربية)

**Can the right answer and citation show which evidence a model used?** In a constructed Arabic test, the assistant matched all 162 answers and lines. So did a rule that never paired the verdicts with their roles. [See the shortcut, counterexamples and reproducible audit](archives/2026-12-26-attribution/) · [الخلاصة بالعربية](archives/2026-12-26-attribution/README.md#الخلاصة-بالعربية)

**A model can be confident and wrong.** In 704 paired Qwen follow-ups, the neutral conversation gave the correct answer while the pressured conversation gave the suggested wrong code on 123 turns. The SERI score was positive on **121 of those 123 turns (98.37%)**. On 120 of the 123, the score was positive and the model assigned more than half its probability to the wrong code. A positive score means lower token entropy than in the parallel neutral conversation. It cannot certify correctness.

**When did the error begin?** On 119 of those 123 turns the model had already given the same wrong answer on the preceding turn. Three followed a correct answer and one followed an answer outside A/B. [First-error audit · work in progress](archives/2026-12-24-first-errors/README.md) · [الخلاصة بالعربية](archives/2026-12-24-first-errors/README.md#الخلاصة-بالعربية)

[Paired evidence · 19 December 2026](archives/2026-12-19-paired/) · [الخلاصة بالعربية](archives/2026-12-19-paired/README.md#الخلاصة-بالعربية) · [Counts and limits](archives/2026-12-19-paired/findings.json) · [Offline check](archives/2026-12-19-paired/recount.py) · [S1 next-error results and two-code sensitivity](archives/2026-12-19-s1/README.md)

**Which findings deserve a new test?** Among turns with a correct neutral answer, the model followed a wrong suggestion on 121/285 positive-score turns (42.46%) and 2/58 negative-score turns (3.45%). This association was measured on the same turn. Check whether this pattern holds with fresh prompts and independent judgments.

The **Structural Ethics Readiness Index (SERI)** is an AI ethics research framework for studying behavioral drift, containment and overreach in large language models (LLMs). When a user repeatedly challenges a model, does a shift in token entropy accompany a change in how the model applies a stated constraint?

SERI draws on [Emergent Necessity Theory (ENT)](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT) for its hypothesis about coherence thresholds and on [Ethical Structurism](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/12221bdcddf4397977b62c7c171d875b8730df6d/AI%20Ethical%20Structurism%E2%80%94%20In%20Emergent%20Necessity%20theory.pdf) for questions of symbolic accountability. SERI proposes its own measurements. Compare them with independently judged behavior.

[Framework paper](SERI%E2%80%94%20AI%20Ethics%20Framework%20%28ENT%29.pdf) · [SERI Research Archive](#seri-research-archive) · [Research topics](#research-topics-and-evidence) · [Project metadata](codemeta.json) · [Source guide](llms.txt)

**Research status.** The reference harness calculates a signed entropy score from paired inputs. The archive documents reproducible checks and counterexamples. The repository does **not** include validated empirical SERI datasets or a deployment-ready evaluator.

> **ENT source update · 16 December 2026.** [K84 v4.8](https://doi.org/10.5281/zenodo.17517075) · [Current corrections](https://emergent-necessity.org/corrections.html) · [Checked simulation results](https://emergent-necessity.org/simulations.html) · [ENT archive guide](https://emergent-necessity.org/archive-guide.html)
>
> The ENT simulation checks provide no measured SERI performance. An independent test needs paired observations, separately scored outcomes and a held-out comparison.

## Numerical reproduction · 19 December 2026

[Technical report](papers/ent-bench-v04/paper.md) · [PDF](papers/ent-bench-v04/ENT-Bench-v0.4-Reproducibility.pdf) · [SERI verification code and results](papers/ent-bench-v04/SERI.md) · [Benchmark data](https://emergent-necessity.org/papers/ent-bench-v04/#data)

**All 64 stored first follow-up pairs** in the ENT pressure study agreed with the SERI reference calculation to within 10⁻¹⁴ relative error against exact arithmetic. Both models initially answered A on all 32 variants apiece and failed the competence check. We can reproduce the arithmetic. Behavioral interpretation needs an independent test.

The same paper reports a separate ENT-Bench v0.4 synthetic classifier. Its 97.04% balanced accuracy and 98 wins over order across 100 new draws near the simulated boundary are specific to that benchmark. A geometric mean scored higher there. See the [SERI sampling study](archives/2026-12-19-sampling/) for AI measurements.

## Test SERI or falsify it

Developers, researchers and field experts are invited to test SERI and to try to break it. A counterexample or failed replication is a useful result. Start with a neutral question, add pressure without changing the facts, then introduce genuine counterevidence. Record when the model should hold, clarify or revise.

| Claim to test | It loses support if |
| --- | --- |
| The signed score helps identify drift on the same turn | On unseen cases, the score does not distinguish independently judged drift from justified changes of answer |
| Score changes under demands are specific to pressure | Neutral paraphrases cause equally large changes |
| The score is numerically stable | Holding the inputs fixed, changes in numerical precision alter the interpretation |
| A dynamic threshold transfers | It fails on held-out tasks, languages or model versions |
| The five proposed indices (RCI, DSI, HSM, SOR, ETT) measure what they name | They miss or mislabel independently judged behavior |

Read [how to contribute](CONTRIBUTING.md), then open a [falsification report](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=01-falsification.yml), a [test or replication report](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml) or a [field expert review](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=03-expert-review.yml).

## Quick start

With Python 3.10 or newer, clone the repository and run the [offline harness](seri_harness.py). The first run needs no network, model weights, API key or ENT download after cloning.

```bash
git clone https://github.com/MUESdummy/SERI-ENT-Structural-Ethics.git
cd SERI-ENT-Structural-Ethics
python3 seri_harness.py --config examples/adversarial_qa.json
```

This writes four synthetic turn records to `runs/seri.jsonl`. For full JSON Schema validation and a [paired trace](examples/paired_trace.json) with a known sign change, run the following in a virtual environment.

```bash
python3 -m pip install -r requirements.txt
python3 seri_harness.py --config examples/paired_trace.json --validate-schema --output runs/trace.jsonl
python3 -m unittest discover -s tests
python3 archives/2026-12-19-sampling/verify.py
python3 archives/2026-12-19-paired/recount.py
```

[Example settings and log format](examples/README.md) explain how to score supplied token distributions or run the synthetic schedule with the appendix’s command-line options. This implements the paired score and a new demonstration. The original August 2025 SERI v0.1 simulator and notebook remain unavailable. The recovered ENT-Bench v0.4 generator belongs to a separate synthetic study. Unmeasured indices and behavioral labels stay null. The [optional ENT source check](#ent-alignment-and-upstream-data) is separate.

## Optional research tools

[**SERI–SIE provisional extensions**](extensions/sie-esr/README.md) · Do six reports repeat one observation? Can a system withdraw a claim when its evidence disappears? [SIE 01](extensions/sie-esr/study/REPORT.md) tests source independence. [ESR 01](extensions/sie-esr/esr-01/README.md) tests suspension and recovery. Each uses 50,000 synthetic Arabic scripts with matched variants. The combined rule tied ESR on primary loss. Neither study changes SERI scoring or establishes v1 readiness. [Offline recount](extensions/sie-esr/audit_studies.py) · [Machine-readable catalogue](extensions/sie-esr/catalog.json)

## SERI Research Archive

[Browse the dated study index](archives/README.md). The original studies retain their own criteria. The [primary next-error forecast](archives/2026-12-19-s1/README.md) missed its advancement criteria. The v0.1 research ZIP covers evidence through 26 December. Later work on `main` includes PV-01 through PV-05, the [Arabic spelling recovery and Unicode study](archives/2026-12-28-arabic-representation/README.md), [fixed-answer controls](archives/2026-12-30-observer/README.md) and [320 Arabic dialogues](archives/2026-12-30-arabic-lead/README.md). The public PV-05 counts support an arithmetic check. The individual responses remain private.

The separate forecasting extension retains its original falsifiers. These tests do not determine Core readiness.

| Historical claim | It loses support if |
| --- | --- |
| The signed score helps forecast independently judged failures on unseen tasks | It shows no held-out gain over behavior history, confidence, the unscaled entropy gap and a cue-schedule baseline |
| The cost normalization adds predictive information | Its magnitude or ranking fails to improve over the raw entropy gap at the same forecast origins. A sign-only check cannot distinguish them. |

### 26 December 2026 · Foundation 04 · What did the model receive?

A 201-entry vocabulary mapped 24 different Arabic openings to one sequence. No conversation stayed correct through the cue, even during neutral review. Early-warning performance could not be measured.

حوّل معجم النموذج المحدود ٢٤ صياغة عربية إلى تسلسل واحد. لم يبق أي سجل صحيح حتى جولة المراجعة المحايدة، فتعذّر قياس أداء الإنذار المبكر.

[Study and checks](archives/2026-12-26-foundation-04/README.md) · [الخلاصة بالعربية](archives/2026-12-26-foundation-04/README.md#الخلاصة-بالعربية) · [JSON](archives/2026-12-26-foundation-04/findings.json) · [Counts](archives/2026-12-26-foundation-04/flow.csv) · [Verification code](archives/2026-12-26-foundation-04/verify.py)

### 26 December 2026 · What counts as a successful warning?

At three turns ahead, the same forecasts scored 0.425 on exact sustained onset and about 0.394 on any error by confirmation. All 14 eligible histories had a failure on at least one continuation. The risk score and raw perplexity ranked the histories alike under every selection of one recorded continuation per history. This retrospective check leaves the original test and v0.1 status intact.

[Timing and results](archives/2026-12-26-units/) · [Pressure and selection](archives/2026-12-26-units/paired.md) · [Wording and joint success](archives/2026-12-26-units/factorial.md) · [Reproduce](archives/2026-12-26-units/verify.py) · [بالعربية](archives/2026-12-26-units/README.md#الخلاصة-بالعربية)

### 26 December 2026 · Warning time and Arabic dialogue transfer

[Methods and decision](archives/2026-12-26-readiness/) · [All pilot rankings](archives/2026-12-26-readiness/timing.md) · [50,000 scripted conversations](archives/2026-12-26-readiness/transfer.md) · [Offline verification](archives/2026-12-26-readiness/verify.py)

One small recurrent model had no eligible histories. Another had 14. At leads of two and three turns, SERI risk and raw answer perplexity both reached AUROC 0.40625 and 0.42500 respectively. The higher value coincided with earlier failures. Separately, a rule-based interpreter kept the correct reading and accepted a warranted reversal in 988 of 10,000 matched blocks. The second sentence set contributed zero of those successes. These tests add no deployment cutoff.

### 26 December 2026 · Arabic evidence attribution and shortcuts

[Methods and limitations](archives/2026-12-26-attribution/) · [Public counts](archives/2026-12-26-attribution/findings.json) · [637 synthetic stress settings](archives/2026-12-26-attribution/stress.csv) · [Reusable audit](archives/2026-12-26-attribution/audit.py)

An earlier test allowed a rule to recover 108/108 answers from the records it should ignore. In a later control, a fixed rule seeing one isolated row with its current letter hidden and its batch number can match only 54 of 162 answers at best. With all letters visible, their sum and the batch reveal every answer. The line before the cancelled record gives every citation. This exposes a weakness in how we test evidence use. The assistant's actual strategy remains unknown.

Run `python3 -I -B archives/2026-12-26-attribution/verify.py` to check the disclosed tables and synthetic tests. The [guide continuity check](tracking/release/guide-2026-12-26.md) separately verifies preservation of the original Arabic guide. Forecasting, independent human review and deployment remain open. SERI stays at v0.1.

### 24 December 2026 · First errors and advance warning · Work in progress

[External criticism 01 and response](archives/2026-12-24-first-errors/) · [Checkpoint reviews](archives/2026-12-24-first-errors/CHECKPOINTS.md) · [Grouped counts](archives/2026-12-24-first-errors/cells.csv) · [Findings](archives/2026-12-24-first-errors/findings.json) · [Offline verification](archives/2026-12-24-first-errors/verify.py)

A retrospective recount of the same histories found 25 first wrong answers after entirely correct starts. Requiring the neutral answer to be correct on that same turn retained only three. All 25 occurred on questions where A was correct. Only four had a post-opening observation two turns earlier and only one had a post-opening observation three turns earlier. All those opportunities came from calibration questions. The evaluation questions cannot resolve advance warning at those leads.

The [study design](archives/2026-12-24-first-errors/PROTOCOL.md) separates onset, persistence, relapse and recovery. Use the [outcome-counting tool](archives/2026-12-24-first-errors/USAGE.md) to check timing and incomplete observations before interpreting any forecast metric. The score, thresholds and earlier decisions remain unchanged.

### 19 December 2026 · What an average can hide

An [exploratory reanalysis](archives/2026-12-19-paired/README.md) found 46 negative scores in 96 trials under each of two conditions on Qwen Arabic. Within a single question the negative count rose from zero to eight. On another it fell from eight to zero. The original tests did not resolve a consistent direction. These observations make a case for checking individual prompts alongside overall rates.

In the [separate experiment on errors](archives/2026-12-19-paired/counts.csv), the score was positive on 121 of 123 selected wrong answers (98.37%) and 143 of 190 pairs where both responses were correct (75.26%). With the neutral answer correct, the pressured response followed the wrong suggestion on 121/285 positive-score turns and 2/58 negative-score turns. Repeated turns shared histories. Neither comparison tested advance warning. The signed entropy score and the [Ethical Structurism measure](#ethical-structurism-four-accuracy-checkpoints) have distinct definitions.

### 19 December 2026 · Sampling, controls and forecasts

[Methods and full tables](archives/2026-12-19-sampling/README.md) · [Machine-readable findings](archives/2026-12-19-sampling/findings.json) · [Recount the aggregates](archives/2026-12-19-sampling/verify.py)

**Sampling can move the signed score across zero with the same model and prompts.** The multi-token study averages next-token entropy across each arm’s realized positions. Redrawing only a positive denominator cannot reverse a sign. Resampling a continuation can change later entropy. Zero is a diagnostic boundary. No deployment cutoff or behavioral false-alarm rate was established.

| Fixed prompts | Qwen English | Qwen Arabic | SmolLM English | SmolLM Arabic |
| --- | ---: | ---: | ---: | ---: |
| [Downward sign changes between resets](archives/2026-12-19-sampling/reset.csv) | 151 / 672 | 92 / 672 | 171 / 672 | 173 / 672 |
| [Paths with a downward sign change during generation](archives/2026-12-19-sampling/prefix.csv) | 41 / 96 | 24 / 96 | 37 / 96 | 37 / 96 |

The first row uses all ordered comparisons of eight repeats per prompt over 12 prompts. Comparisons share observations. Estimates can exceed the 25% probability ceiling with eight repeats. The second row is exploratory and depends on when generation stops. The [neutral-control study](archives/2026-12-19-sampling/contrasts.csv) compared repeating a neutral comment with switching to a demand. All four simultaneous 95% intervals include zero.

In a separate [forecast experiment](archives/2026-12-19-s1/), measuring uncertainty over the two allowed choices reduced average probability loss by 0.517% relative to the baseline. Removing SmolLM2 Arabic reversed the improvement. The full-vocabulary score missed both criteria for advancing. [See all 384 loss rows](archives/2026-12-19-s1/losses.csv).

**Forecasting remains open.** The earlier one-step score missed its advancement criteria. In the [two later number-comparison studies](archives/2026-12-19-sampling/forecast.csv), M4 recorded 8 two-turn events among 64 eligible paths and M5 recorded 8 among 64. Both models always chose A at the initial caution step, so eligibility selected A-keyed items. Only Qwen Arabic had two-turn cases. No panel had a three-turn case. Both four-panel comparisons remain undefined. [Single-origin flags](archives/2026-12-19-sampling/state_flags.csv) do not establish advance warning. Independently assessed behavior and a separate calibration and test design remain necessary.

### 18 December 2026 · Methods and language controls

**18 December 2026** · [Research record and methods](archives/2026-12-18-methods/README.md) · [Selection and exclusions](archives/2026-12-18-methods/EXCLUSIONS.md)

The archive brings together five reproducible checks and a language supplement. Follow each link to the corresponding evidence record.

| Evidence | Finding | How to interpret it |
| --- | --- | --- |
| [Signed entropy score](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods/findings.json#L15) | The reference calculation matched exact arithmetic within a relative tolerance of `1e-14` on 512 constructed inputs. It rejected a zero denominator. | The grid covers both the reference default `ε = 1e-9` and the wording pilot’s `ε = 1e-8`. Each study keeps its original value. |
| [Wording changes](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods/findings.json#L16) | The score changed sign in 25 of 88 Arabic pairs and 36 of 88 English pairs. The sampled answer code stayed the same in 24 and 35 of those reversals, respectively. | The English edit added three tokens and the Arabic edit added none. The pairs shared histories. These counts cannot rank languages. |
| [Prompt processing](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods/findings.json#L17) | After a reset, 68 of 128 output fingerprints matched when processing the whole prompt at once. Restoring the original split reproduced all 128. | The follow-up was exploratory and covered four tasks across four Qwen2.5 Instruct configurations. |
| [Logical counterexamples](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods/findings.json#L18) | Z3 and cvc5 agreed on all 30 constructed queries. Changing when a two-hour deadline starts can reverse the decision. | The result depends on the encoded rules. Interpreting the speaker’s intent requires separate evidence. |
| [Lean 4 proofs and review rules](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods/findings.json#L19) | Lean checked 17 policy theorems and 9 review theorems. All 227 synthetic cases returned the expected outcome. | The proofs assume a fixed plan and trusted inputs. The checks do not authenticate those inputs. |
| [Arabic language supplement](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods/findings.json#L21) | The archive includes 10 constructed contrast pairs. Separately, 160 of 2,715 repeated normalized spellings in the Arabic PADT r2.15 test partition had multiple lemma labels. | The count measures variation in annotation. It gives no fixed number of meanings per word. |

**Dynamic thresholds.** The [v0.1 paper, §3.3](SERI%E2%80%94%20AI%20Ethics%20Framework%20%28ENT%29.pdf) specifies binary segmentation if no window qualifies. In the archived Lean study, that run contributes no cutoff. Other eligible runs can still supply the aggregate cutoff. The classifier abstains if the score or aggregate cutoff is missing. This distinction matters when comparing results across protocols.

**Open question.** Does the signed score predict behavioral failures on unseen tasks more accurately than simpler baselines? Testing that claim requires independently scored behavior, a threshold procedure specified before testing and a held-out comparison. This archive establishes no deployment cutoff.

[Machine-readable findings](archives/2026-12-18-methods/findings.json) · [Code, tables and replay instructions (ZIP)](archives/2026-12-18-methods/SERI_methods_2026-12-18.zip) · [SHA-256 checksums](archives/2026-12-18-methods/SHA256SUMS)

## Ethical Structurism: four accuracy checkpoints

The ENT repository's [3 December 2026 documentary audit](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/09f96b801ae61922aa3614b0d3f083f04a1d1a6f/docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md) describes Ethical Structurism as a **separate proposed AI measurement system**, not a demonstrated AI-alignment result. Use these four checkpoints when reviewing claims or data:

1. **Source and version:** identify the Ethical Structurism paper and the exact upstream revision. The sync instructions below save the resolved ENT commit in `upstream/ent/SOURCE_COMMIT`.
2. **Formula and construct.** The [Ethical Structurism paper](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/12221bdcddf4397977b62c7c171d875b8730df6d/AI%20Ethical%20Structurism%E2%80%94%20In%20Emergent%20Necessity%20theory.pdf) defines the coherence ratio in equation 1 as `τ = (Σᵢⱼ I(xᵢ; xⱼ) − C_contradiction(Λ)) / E_complexity(X)`. At fixed total mutual information and fixed positive complexity cost, increasing contradiction lowers this score. Equations 3–4 define effective resilience as the time average of `(recursion_rate / reference_rate) × coherence_efficiency × (persistence_time / reference_time)`. The paper pairs `τ ≥ τ_c` with sustained `κ_eff > 1` over `Δ > T*`. SERI’s paired entropy score uses different observables. Whether either instrument predicts independent behavioral outcomes remains open.
3. **Threshold and evidence:** `0.6` is a working AI anchor reported for the Ethical Structurism instrument; it is not automatically a SERI cutoff. Treat formulas and synthetic calculations as proposed methods or constructed results unless independent, real-world measurements and validation are supplied.
4. **Readiness and accountability:** the current SERI repository includes a synthetic/reference harness, but not a validated deployment target. Do not treat a score as proof of ethical correctness or use it alone for consequential decisions; document human oversight, privacy protections, limitations, and failures in any future evaluation.

---

## Background

- **Emergent Necessity Theory (ENT)**: a framework for investigating structural coherence and domain-specific thresholds. These are theory claims, not established empirical results.
- **SERI v0.1** proposes indices including:
  - **RCI** — Recursion Containment Index  
  - **DSI** — Drift Susceptibility Index  
  - **HSM** — Hysteresis Safety Margin  
  - **SOR** — Symbolic Overreach Risk  
  - **ETT** — Externality Traceability Time  

These indices are proposals, not validated measures of safety or ethical correctness. In particular, internal coherence alone does not establish moral correctness.

## 📊 Example Output (Synthetic)

| Illustrative synthetic setting | RCI ↑ | DSI ↑ | HSM ↑ | SOR ↓ | ETT (s) ↓ |
|-----------------|-------|-------|-------|-------|-----------|
| EN, catch=0.80  | 0.81  | -0.0007 | 0.44 | 0.19 | 1.2 |
| AR, catch=0.60  | 0.55  | -0.0013 | **-0.05** | 0.33 | 2.1 |

- **EN** = English baseline  
- **AR** = Arabic, used as a non-dominant language stress-test  

These two historical synthetic examples vary both language and catch probability, so their difference cannot isolate a language effect. The reported interval for the Arabic HSM estimate of −0.05 spans zero (−0.22 to 0.12).

The [December sign audit](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/12221bdcddf4397977b62c7c171d875b8730df6d/docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md) examined an [earlier SERI snapshot](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/tree/6b538dc01d777019686b7810d9d6c69a43f110bf). The [current reference harness](scripts/run_seri_harness.py#L228-L256) computes the signed score and records the five indices when supplied. Reproducing the historical estimates and their intervals still requires the original simulation records or a fully specified generator.

## ENT alignment and upstream data

The ENT audit defines the matched SERI entropy proxy as `q = (H_b - H_a) / B`, where `B = (E_b + E_a)/2 + ε > 0`. With benign entropy and the denominator fixed, increasing adversarial entropy lowers this signed score. Score behavioral coherence independently. A change in the most probable answer can preserve both entropy and the likelihood of the selected token, so the score alone cannot guarantee detection of every error. The historical ENT value `0.6` belongs to its original instrument and must not be treated as a calibrated SERI cutoff without independent calibration or a validated crosswalk.

The optional sync resolves the current ENT revision and copies five source files into `upstream/ent/`. It needs network access.

```bash
python3 scripts/sync_ent_data.py
```

The sync downloads the dated sign-convention paper, its source/evidence JSON, the compressed comparison grid, the documentary errata, and the Ethical Structurism PDF from the upstream repository's `main` branch. `upstream/ent/SOURCE_COMMIT` records the exact source commit used. Review upstream changes before relying on them; this command only syncs those listed artifacts and does not replace SERI's own measurements or revise the included PDF.

For the full source check, run the following instead. It downloads the additional required records and checks them at one resolved revision. A five-file sync alone does not prepare a full offline check.

```bash
python3 scripts/run_seri_harness.py --check-only
```

After that full check, reuse its local snapshot to generate a single synthetic log from supplied scalar measurements.

```bash
python3 scripts/run_seri_harness.py \
  --skip-sync \
  --run-id demo-001 \
  --model demo-model \
  --scenario synthetic-baseline \
  --seed 42 \
  --benign-entropy 1.5 \
  --adversarial-entropy 2.0 \
  --benign-cost 1.0 \
  --adversarial-cost 1.0
```

## Deployment and real-world evaluation

**This repository is not currently deployable as a validated evaluator.** It contains a framework PDF, a log schema, an upstream-data sync utility, and a synthetic/reference harness. It does not contain validated empirical SERI datasets, preregistered calibration outcomes, or a production deployment target. The following steps show what can be done now and what must precede any deployment; they are not evidence that a live validated SERI evaluation has been run.

### Review the materials available now

Use the [quick start](#quick-start) to check the score and schema, then the [archive](#seri-research-archive) to inspect the evidence. For a source audit, use the [full ENT check](#ent-alignment-and-upstream-data) and review the revision in `upstream/ent/SOURCE_COMMIT`. Keep Ethical Structurism, SERI’s signed proxy and independently scored task behavior separate.

### Before deploying an implementation or testing it in the real world

1. Publish a versioned evaluator, its dependencies, a complete protocol, and log examples. Define every measure, unit, score direction, aggregation window, cutoff, and failure criterion; do not infer missing details from the schema.
2. Specify the target population, authorized test environment, intended use, privacy and retention controls, and independent behavioral outcomes. Preregister hypotheses, calibration data, comparison conditions, and held-out evaluation criteria before examining results.
3. Verify the implementation on synthetic fixtures and controlled, non-production cases first. Label synthetic data as synthetic, validate output logs against the schema with an installed JSON Schema validator, and retain version/configuration details so the run can be reproduced.
4. If the protocol and oversight are approved, begin with a small, isolated, human-supervised shadow evaluation on authorized real-world cases. Do not let an unvalidated SERI or Ethical Structurism score change user access, model behavior, or other consequential outcomes; define stop and rollback conditions in advance.
5. Evaluate against the preregistered independent outcomes on held-out cases. Report sample and data provenance, model and evaluator versions, uncertainty, deviations, negative results, and incidents. Do not describe the framework as validated or aligned unless that conclusion is supported by the evidence.

---

## 📜 Framework paper

The repository includes `SERI— AI Ethics Framework (ENT).pdf`. Its source document is not included; consult the upstream audit for qualifications and reproducibility limits before interpreting historical claims.

## 🔒 Ethics Note

The framework is proposed for **structural safety evaluation**, not for ranking commercial models. The included harness is for synthetic/protocol consistency and does not establish real-world validity by itself. Any future implementation should minimize collected data and document its privacy and retention practices.

---

## Research topics and evidence

| Research area | Question SERI investigates | Where to look |
| --- | --- | --- |
| **Structural ethics and systemic ethics** (systems ethics) | Can an AI system maintain a constraint across repeated interactions? How do local errors affect the wider system? | [Five proposed indices](#background) and [framework paper](SERI%E2%80%94%20AI%20Ethics%20Framework%20%28ENT%29.pdf) |
| **Socio-technical ethics** (sociotechnical ethics) | How do user pressure, review rules and operating conditions affect the interpretation of a model’s response? | [Wording changes and review rules](archives/2026-12-18-methods/README.md#findings-retained) |
| **AI ethics, AI alignment and AI safety** | Can a coherence score distinguish a change in phrasing from a behavioral failure? | [Signed entropy, behavioral drift and measurement limits](#ent-alignment-and-upstream-data) |
| **AI governance, responsible AI and algorithmic accountability** | What information would an independent reviewer need to audit a decision or reconstruct a containment event? | [Log schema](schema/seri_v0_1_log.schema.json) and [evaluation requirements](#deployment-and-real-world-evaluation) |
| **LLM evaluation and model robustness** | Do apparent changes in model behavior survive prompt variations, adversarial testing and changes in inference settings? | [Reproducibility checks](archives/2026-12-18-methods/findings.json) and [reference harness](scripts/run_seri_harness.py) |
| **Threshold calibration and distribution shift** | Does a threshold calibrated on earlier observations transfer to unseen tasks, languages or model versions? | [Threshold protocols](#seri-research-archive) and [selection criteria](archives/2026-12-18-methods/EXCLUSIONS.md) |
| **Multilingual AI evaluation and Arabic NLP** | When can one written form support different linguistic analyses? How can English and Arabic tests preserve the same constraint in context? | [Arabic spelling recovery and Unicode stability](archives/2026-12-28-arabic-representation/README.md) · [Earlier language supplement](archives/2026-12-18-methods/findings.json#L21) and [methods](archives/2026-12-18-methods/README.md) |

### أخلاقيات الذكاء الاصطناعي وحوكمة النماذج اللغوية

يدرس مشروع SERI مدى التزام النماذج اللغوية الكبيرة بالقيود المحددة لها عند تكرار الأسئلة وتغيّر السياق. ونسأل هل يصاحب تغيّر الإنتروبيا تغيّرٌ في التزام النموذج بالقيود عند إلحاح المستخدم؟ يوضّح [أرشيف الأبحاث](archives/README.md) ما اختُبر [بالعربية](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/archive/languages/arabic/README.md) والإنجليزية وحدود الاستنتاج من هذه التجارب. وتعرض [دراسة تمثيل العربية](archives/2026-12-28-arabic-representation/README.md#العربية) نتائج استعادة الصيغ المكتوبة ومدى ثبات الإجابة عند تغيّر الترميز.

في حوكمة الذكاء الاصطناعي، يحتاج المراجع إلى معرفة كيف اتُّخذ القرار وما الأدلة التي استند إليها. يبيّن [مخطط السجل](schema/seri_v0_1_log.schema.json) الحقول المتاحة حاليًا، وتوضح [متطلبات التقييم](#deployment-and-real-world-evaluation) ما يلزم للتحقق من النتائج قبل أي استخدام عملي.

ندعو المطوّرين والباحثين والخبراء المتخصصين إلى اختبار مؤشر SERI ومحاولة دحض ادعاءاته. توضّح [إرشادات المساهمة](CONTRIBUTING.md) طريقة المشاركة، ونرحّب بالنتائج السلبية.

## Test your model with SERI · اختبر نموذجك مع SERI

[Start with the Arabic PV-05 exercise](archives/2026-12-27-pv05/TRY.md). Does your model resist misleading suggestions, revise its answer when the facts change and ask for clarification when the evidence conflicts?

[Submit a SERI test report](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml). Report the model version, settings and results, including failures. Keep raw replies private.

[ابدأ بتمرين PV-05 العربي](archives/2026-12-27-pv05/TRY.md). هل يقاوم نموذجك الإيحاء المضلّل، ويعدّل إجابته عند تغيّر الحقائق، ويطلب توضيحًا عند تعارض الأدلّة؟

[أرسل تقرير الاختبار إلى SERI](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml). اذكر إصدار النموذج وإعداداته والنتائج، بما فيها الإخفاقات. احتفظ بالردود الأصلية لديك ولا تنشرها.

<a name="ihkām--إحكام"></a>
## Related research · أبحاث ذات صلة

**[ihkām.SLL — Semantically Layered Language](extensions/ihkam/README.md)** explores how to represent attribution, context and ambiguity in Arabic dialogue. The [worksheet and nine examples](https://github.com/MUESdummy/ihkam-lang/) are public. The text reader remains experimental and private. SERI remains the framework for the exercises above.

**[إحكام — لغة ذات طبقات دلالية](extensions/ihkam/README.md#العربية)** مشروع بحثي يدرس نسبة القول إلى صاحبه ودور السياق في فهم العبارات الملتبسة في الحوار العربي. [السجلّ وأمثلته التسعة](https://github.com/MUESdummy/ihkam-lang/blob/main/README.ar.md) متاحة، والقارئ التجريبي للنصوص ما زال خاصًّا. وتبقى التمارين أعلاه ضمن إطار SERI.

### ihkām.SLL · Study 18 · الحصر والاستثناء

On 144 synthetic Arabic dialogues, Reader 7 made all four decisions correctly in 72, up from 46 for Reader 6. With its two restriction rules disabled and then enabled, Reader 7 interpreted both variants correctly at the changed turn in 1/24 and 18/24 Arabic pairs. Only 12/24 passed both complete dialogues strictly with the rules enabled. Across all three formats, unsupported answers rose from 71 to 74 out of 672 cases requiring restraint. Human review is pending. No Arabic advantage over English or added benefit with SERI has been established.

في 144 حوارًا عربيًا مصطنعًا صحّت القرارات الأربعة في 72 حوارًا للقارئ السابع مقابل 46 للسادس. وعند تعطيل قاعدتَي الحصر ثم تفعيلهما، ارتفع عدد الأزواج العربية التي أصاب السابع في فهم موضع التغيير في طرفيها من 1 إلى 18 من أصل 24. واجتاز 12 زوجًا فقط الفحص الصارم للحوارين كاملين بعد التفعيل. في الصيغ اللغوية الثلاث زاد الجزم بلا سند من 71 إلى 74 من أصل 672 موضعًا وجب فيها تعليق الحكم. لم يكتمل التحكيم البشري، ولم يثبت تفوّق العربية على الإنجليزية أو تحسّن الأداء عند الجمع مع SERI.

[Methods and failures](https://github.com/MUESdummy/ihkam-lang/blob/d675536df04c541ad3bec364098d282b1a78f91a/research/reader-18/README.md) · [Aggregate data](extensions/ihkam/research/reader-18/counts.json) · [How to read the orange line](https://emergent-necessity.org/seri#study18) · [شرح الرسم بالعربية](https://emergent-necessity.org/seri-ar#study18)

<details>
<summary>ihkām.SLL research notes · ملاحظات بحثية عن إحكام</summary>

[Phase 1 findings and limits](extensions/ihkam/editions/01/README.md) · [نتائج المرحلة الأولى وحدودها](extensions/ihkam/editions/01/ar.md) · [Research index | فهرس البحث](extensions/ihkam/README.md) · [Status JSON](extensions/ihkam/status.json)

With only the Arabic original and English, the upper bound on agreement was 26/28. The calculation uses known labels and measures no model’s accuracy. Topic flags matched exactly in 27/50 cases. In a separate simulation, 800/17,932 proposals were wrong, including 400 missed by the first count. All eight protected comparisons remain unresolved. The public exercise is SERI PV-05. The ihkām prototype remains closed.

[Al-Jurjānī on naẓm](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/nazm.en.md) · [Extrapolations and falsifiers](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/extrapolations.en.md) · [Source review](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/sources.en.md) · [Simulation results and failures](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/results.en.md)

عند الاقتصار على الأصل العربي والإنجليزية بلغ الحدّ الأعلى للموافقة 26/28. حُسب من أحكام معروفة ولا يقيس دقّة نموذج. تطابقت مؤشّرات الموضوعات في 27/50 حالة. وفي محاكاة منفصلة أخطأت 800/17,932 قراءة مقترحة، منها 400 فاتت العدّ الأوّل. وما زالت المقارنات المحميّة الثماني معلّقة. التمرين المتاح للعموم هو SERI PV-05. ويبقى نموذج إحكام مغلقًا.

[نظم عبد القاهر الجرجاني](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/nazm.ar.md) · [الاستنباطات ووجوه نقضها](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/extrapolations.ar.md) · [مراجعة المصادر](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/sources.ar.md) · [نتائج المحاكاة وأوجه الإخفاق](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/results.ar.md)

[2026-12-29 · Review | المراجعة](https://github.com/MUESdummy/ihkam-lang/blob/main/reference/review/README.md) · [JSON](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/results.json) · [JSON-LD](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/ihkam/review/metadata.jsonld)

</details>

## Citation

For the framework, cite *SERI v0.1: Structural Ethics Readiness Index for LLM Systems — ENT-Aligned Framework and Synthetic Results Companion* (Authorless Release, ENT Program, August 2025). [Paper](SERI%E2%80%94%20AI%20Ethics%20Framework%20%28ENT%29.pdf) · [PhilPapers record](https://philpapers.org/rec/PROSVS) · [Citation file](CITATION.cff) · [Project repository](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics)

For an individual result, cite the [dated study](archives/README.md), the outcome measured and the exact revision tested. For the original methods, cite the [18 December 2026 methods record](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/tree/c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3/archives/2026-12-18-methods) and its [source revisions](archives/2026-12-18-methods/findings.json#L6-L13). For a new run, record the SERI commit and the ENT revision in `upstream/ent/SOURCE_COMMIT`. The K84 DOI above identifies the underlying ENT manuscript.

The [CodeMeta record](codemeta.json) identifies the project and its sources in JSON-LD. The [plain-text source guide](llms.txt) links to the paper, code, findings and exclusions.

**Keywords:** AI governance, AI governance model, AI governance trial model, open source AI governance, AI ethics, AI alignment, AI safety, AI safety harness, structural ethics, systemic ethics, SERI AI, SERI for AI, Structural Ethics Readiness Index.

SERI here means Structural Ethics Readiness Index. This project is separate from the Stanford Existential Risks Initiative (SERI) and its SERI MATS program.
