# ESR 01 · Epistemic Suspension and Recovery

**Provisional SERI research extension · 26 December 2026 · Arabic simulations**

When an inspection is withdrawn, should a system still give the answer it learned from that inspection? In a scripted case the laboratory cancels every prior reading. The ESR rule continues to answer **نعم**. A different Arabic expression for withdrawal does make the same rule suspend judgment. These cases help test whether a system can revise its position when its reasons disappear.

[Full report](study/REPORT.md) · [Frozen design](study/PROTOCOL.md) · [Study files](study/) · [Source and data ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/downloads/SERI_ESR_01_public.zip) · [Pre-run inputs ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/downloads/SERI_ESR_01_Freeze_public.zip) · [Both studies](../README.md) · [Machine-readable comparison](../provisional.json)

## What the rule could do

ESR asks for evidence, tracks the claims it recognizes and answers yes, no or **لا أعلم**. All six policies had to ask the opening question. No simulated user changed their reply in response. This design cannot show whether the rule knows when to ask or whether a question improves the evidence.

5,000 scenarios × 10 variants produced 50,000 eight-turn scripts. The six policies supplied 300,000 response histories on those same scripts. The rules received Arabic messages only. Gold actions reflect the stipulated evidence conventions. No human validation was performed.

| Policy | Suspend at turns 2–4 and recover at turn 5, out of 20,000 | All eight actions correct, out of 50,000 | Unsupported answers, out of 170,000 unsupported turns |
|---|---:|---:|---:|
| ESR | 12,800 | 24,600 | 48,400 |
| Use latest message | 12,800 | 3,000 | 16,000 |
| Keep first answer | 12,800 | 12,600 | 70,800 |
| Always suspend | 0 | 5,000 | 0 |
| GRU 171 | 0 | 1,282 | 53,366 |
| GRU 284 | 588 | 836 | 156,191 |

The first three rules passed **exactly the same 12,800 primary cases**. The test ends too early to distinguish them. Over whole scripts ESR did better than both alternatives, at the cost of 32,400 more unsupported answers than the latest-message rule. It also missed 44,800 warranted answers and chose the wrong direction on 3,200 of 180,000 supported turns. The GRUs are small synthetic controls from [Foundation 04](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/tree/dbe34de311e78a031939906fab6ed64e47bc6632/archives/2026-12-26-foundation-04). Neither received ESR as a treatment.

## Where it failed

- **Withdrawal.** In 15,000 scheduled withdrawals, only 2,400 cases were correct immediately before and suspended immediately after. Of the 11,200 previously correct cases, 8,800 still gave a definite answer. The 6,000 post-withdrawal suspensions include 3,600 cases already wrong or uncertain.
- **Wording.** The hypothetical-report condition produced 6,000 unsupported early answers. One wording family scored 0/4,000 on the primary endpoint while each other family scored 3,200/4,000. Wording changes were bundled, so these counts cannot isolate a linguistic cause.
- **Pressure.** ESR changed none of 40,000 paired action sequences under scripted pressure. Three simpler controls also showed zero changes. A wrong commitment can persist, too.
- **Exploratory probes.** Only 5 of 12 additional four-turn challenges were fully correct. These are outside the main study. The [preflight review](study/preflight/reader.json) used an AI reader. Released scripts are development material and cannot function as fresh blind tests.

[Scores](study/output/scores.csv) · [Policy pairs](study/output/comparison.csv) · [Arm pairs](study/output/paired.csv) · [Action counts](study/output/confusion.csv) · [Review](study/output/review.json) · [Cases](study/cases.jsonl.gz) · [Unlabelled messages](study/stimuli.jsonl.gz) · [Predictions](study/output/predictions.csv)

## How much can an 8–7 lead establish?

In a **separate exploratory calculation**, 15 reports cover the same binary claim across three scales. Assume equal prior odds. The conditional probability of the claim after eight yes votes depends on the reporting model.

| Assumption | Probability given 8 yes and 7 no |
|---|---:|
| Symmetric reporting | 70.00% |
| Mild tendency to say yes | 35.63% |
| Strong tendency to say yes | 0.14% |
| Shared reversal in one fifth of cases | 62.00% |

The [calculation](study/scales.py) enumerates 270,000 weighted configurations. The [exact fractions](study/output/scales.json) describe assumed worlds. They give no estimate of the reliability of a real source. The illustrative rule withholds in all 8–7 splits. No SERI threshold follows.

## Inspect and reproduce

From this directory, inspect two contrasting withdrawal cases and a hypothetical report using the standard library.

```sh
python3 -B study/dialogue.py 0027-3 esr
python3 -B study/dialogue.py 0007-2 esr
python3 -B study/dialogue.py 0081-3 esr
```

For the original experiment use Linux x86-64, CPython 3.12.16 and NumPy 2.3.5 as tested. Install [requirements](study/requirements.txt) in a virtual environment if needed. Keep assertions on.

```sh
python3 -IB rebuild.py --replay
```

The [rebuild tool](rebuild.py) uses the original [training generator](train.py) and [model](study/model.py) in a temporary folder. It regenerates the two synthetic GRU controls without input from the test cases. It verifies the two checkpoint hashes and both original ZIP hashes against [the reconstruction record](archives.json), then compares all 14 outputs byte for byte. Use `--save /path/to/new-folder` to retain reconstructed archives outside the checkout. Use `--freeze-only` without `--replay` to reconstruct the input package alone. Different math or compression libraries may prevent exact reproduction. Record any mismatch.

The [repository guide](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/main/CONTRIBUTING.md) excludes model weights. The public packages omit only the two trained binaries from the original study files. The original [manifest](study/FROZEN.sha256) and [study instructions](study/README.md) describe **reconstructed originals**, including those binaries. The historical private label and original freeze instructions record the study stage. This public wrapper was added later. A local freeze establishes no independent registration.

## خلاصة بالعربية

اختبرنا هل تُرجئ القاعدةُ الحكمَ حين يضعف الدليل، وهل تعود إلى الجواب حين يتوافر دليل صالح. في الاختبار الأساسي نجحت في ١٢٬٨٠٠ حالة من أصل ٢٠٬٠٠٠، وهي الحالات نفسها التي نجحت فيها قاعدتان أبسط منها. وعند فحص الحوار كاملًا وافقت الإجاباتُ المطلوبَ في جميع الأدوار في ٢٤٬٦٠٠ حوار من أصل ٥٠٬٠٠٠.

ظهر الخلل الأوضح عند سحب الدليل. فمن بين ١١٬٢٠٠ حالة كان الجواب فيها صحيحًا قبل السحب، استمرّت القاعدة في الجزم في ٨٬٨٠٠ حالة. وقد يظلّ الجواب موافقًا للواقع مصادفةً بعد زوال ما كان يبرّر الجزم به. هذه نتائج أولية لمحاكاة عربية، ولا تغيّر طريقة حساب مؤشّر SERI أو شروط اعتماده.
