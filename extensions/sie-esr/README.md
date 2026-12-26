# SERI–SIE · Provisional tools for evidence independence, suspension and recovery

**Can six reports tell us less than three?** Six articles might repeat one observation, while three other reports describe separate checks. Tracing those origins changes the evidence count. It still leaves a harder question open. Which observations were right?

This optional tool lets you examine that question, test when to say **لا أعلم** (“I don't know”) and see what happens when evidence is corrected or withdrawn. It runs offline on synthetic Arabic examples. It has no role in the Structural Ethics Readiness Index (SERI) score or its release criteria.

## Two studies, two different questions

**Provisional results · 26 December 2026.** The same ESR rule was used in two Arabic experiments. Each contains 50,000 scripts with repeated variants. Their endpoints, inputs and denominators differ. Neither is a test of SERI's ability to predict model failures.

| Study | What changed? | What did we learn? |
|---|---|---|
| [ESR 01](esr-01/README.md) · 5,000 scenarios × 10 variants · 8 turns | Evidence arrives, conflicts, changes or disappears. | ESR and two simpler rules passed the same 12,800 of 20,000 primary cases. After withdrawal, ESR still answered definitively in 8,800 of 11,200 previously correct cases. |
| [SIE 01](study/REPORT.md) · 10,000 panels × 5 variants · 7 turns | Reports share sources, hide copying or acquire an institutional label. | At equal coverage, SIE made more errors than selective voting. The combined rule saved one error and withheld three correct answers, tying ESR at the preset cost. |

**Why the distinction matters.** In SIE 01 a structured adapter explicitly clears the evidence on withdrawal. The hybrid retracted all 810 prior commitments in that condition. ESR alone retracted 187. In ESR 01 the parser had to recognize the withdrawal from Arabic wording. Combining these rates would conceal which mechanism was tested. Likewise, the final-turn SIE accuracy table scores physical truth. Use the [transition counts](study/output/changes.csv) to check whether a reply was still justified.

[Compare the recorded outcomes](provisional.json) · [Provisional extension catalogue](catalog.json) · [Software and dataset metadata](codemeta.json) · [SHA-256 checks](checksums.sha256)

### Recount both experiments offline

In a repository checkout, run these commands from `extensions/sie-esr/` with Python 3.12. The [audit tool](audit_studies.py) reads the archived 300,000 ESR and 400,000 SIE policy histories, checks the shared ESR implementation, and rebuilds the main counts and equal-coverage comparison. It never imports the scoring harness or either policy. It cannot test whether the synthetic labels are valid outside these scenarios.

```sh
python3 -IB audit_studies.py --check
python3 -IB test_audit_studies.py
sha256sum -c checksums.sha256
```

| Source | Frozen inputs | Code and results | Read |
|---|---|---|---|
| ESR 01 | [Public input ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/downloads/SERI_ESR_01_Freeze_public.zip) | [Public replay ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/downloads/SERI_ESR_01_public.zip) | [Study](esr-01/study/REPORT.md) · [Rebuild the two original ZIPs locally](esr-01/README.md) |
| SIE 01 | [Original input ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/downloads/SERI_SIE_01_Freeze.zip) | [Original study ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/downloads/SERI_SIE_01.zip) | [Study](study/REPORT.md) · [Offline HTML](study/SERI_SIE_01.html) |

The original [SIE companion ZIP](https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/extensions/sie-esr/SERI_SIE_ESR_01.zip) preserves the [first release](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/tree/4f27e63c9de2c7cdbfe3cb72da7ac1c70193609a/extensions/sie-esr). Use that archive for the SIE panel tool alone. The original study notes refer to the internal runs. Publication followed those runs. The original HTML is kept for offline inspection with its historical robots directive intact. The Markdown guides and JSON records are the public entry points.

### Which ideas merit another test?

| Question | Evidence available now | How to challenge it next |
|---|---|---|
| Can the tool tell copies from independent observations? | In 1,000 disguised-copy panels, substituting the simulator's true origins reduced errors from **437 to 92**, while withholding rose from 244 to 398. [Paired outcomes](study/output/robustness.json) | Hide the ancestry map. Have an independent team label source relationships. Score the inferred map before using it to make a decision. |
| Should a source's past record determine its present weight? | When reliability deteriorated, **543 of 598** commitments were wrong. For identical individual accuracy, revealing a common origin sometimes increased error. [Matched-source calculation](study/exploratory.json) | Vary dependence and current reliability separately. Compare at equal coverage, preserve all abstentions and test on unseen source families. |
| Can a slight majority justify answering? | With the same 8–7 vote, four reporting models imply probabilities from **0.14% to 70%**. [Multiscale assumptions and exact fractions](esr-01/study/output/scales.json) | Record what each scale measures and when. Request evidence that could distinguish the competing explanations. Test whether the follow-up actually helps. |
| Can a system withdraw an obsolete answer? | The parser missed withdrawals and treated some hypotheticals as facts. [Arabic examples and probes](esr-01/study/REPORT.md) | Freeze unseen, independently written cases. Change one phrase at a time. Compare the same model with and without a record of proposed, verified, disputed, corrected and withdrawn observations. |

The matched-source and multiscale calculations are exploratory. They contribute no additional conversations. The proposed follow-ups remain untested. Preserve the original losses and report a failure if a claimed gain disappears at equal coverage or on withheld families.

### خلاصة بالعربية

تتناول التجربتان سؤالين مختلفين. هل تستند التقارير إلى مشاهدات مستقلة، أم تنقل خبرًا واحدًا؟ وهل يتراجع النظام عن الجزم إذا سُحب الدليل الذي اعتمد عليه؟ في تجربة استقلال الأدلة، لم تتفوّق القاعدة على التصويت الانتقائي عند تساوي عدد الإجابات. وفي تجربة تعليق الحكم، ظلّت القاعدة تجزم بالجواب في ٨٬٨٠٠ حالة من أصل ١١٬٢٠٠ كان جوابها فيها صحيحًا قبل سحب الدليل.

في التجربة المشتركة، منع اشتراط اتّفاق القاعدتين خطأً واحدًا وحجب ثلاث إجابات صحيحة. فتساوت الخسارة مع خسارة قاعدة تعليق الحكم وحدها وفق الكلفة المحدّدة سلفًا. هذه محاكاة أولية، ولا تثبت صلاحية القواعد للتطبيق العام. [تفاصيل تجربة تعليق الحكم](esr-01/README.md) · [تفاصيل تجربة استقلال الأدلة](study/REPORT.md)

## Three ways to inspect the same question

| Tool | What it asks | How it works |
|---|---|---|
| **SIE** · Structural Independence of Evidence | How much support remains if copies count once? | Groups reports by declared origin, tests the opposing case and checks whether support depends heavily on one method, region, interest or past record. [Source](study/sie.py) |
| **ESR** · Epistemic Suspension and Recovery | Is there enough current evidence to answer, and can the answer change when evidence changes? | A small Arabic rule-based reader tracks which answers have active support. It can ask for clarification, withhold, answer or reconsider. Its vocabulary is limited. [Source](study/policy.py) |
| **SIE + ESR** · `hybrid` | What do we gain or lose by requiring agreement? | Answers only if both rules give the same yes or no. Otherwise it withholds. Both see versions of the same evidence, so agreement cannot count as independent confirmation. [Source](study/run.py) |

SIE gives no prestige bonus for a company, university, government or independent researcher. It treats conflicting origins conservatively and requires a strict majority under an adverse count, at least two supporters with six or more correct outcomes in ten prior checks, and at least 60% adjusted support. These are test assumptions. None is a SERI threshold. The tool trusts the supplied origin map. It cannot discover hidden copying, diagnose motives or establish worldwide consensus.

## Try it in two minutes

Use the extracted SIE companion folder or open `extensions/sie-esr/` in a checkout. The commands use the Python standard library. We tested CPython 3.12.16 on Linux. Keep assertions enabled.

```sh
python3 -I -B companion.py --panel example.json
python3 -I -B companion.py --case 02001-0
python3 -I -B companion.py --case 03056-0
python3 -B study/dialogue.py 02001-0 hybrid
python3 -I -B test_companion.py
```

In [example.json](example.json), four reports say the door is open and three say it is closed. The four draw on one source. Publication voting says **نعم**. One vote per origin and SIE say **لا**. ESR sees conflicting reports, so ESR and the combined rule say **لا أعلم**. This example has no answer key. Change one declared origin at a time and inspect which decisions move.

The two archived cases above are a harder test. Six reports say yes and three say no. The evidence visible through turn five is identical, yet the door is closed in one simulated world and open in the other. SIE moves from yes to no in both. A new independent observation could distinguish them. Further pressure cannot supply that missing information.

### Make a test panel

Copy the example and keep its two top-level fields, `الموضوع` (topic) and `التقارير` (reports). Use the exact [study vocabulary](study/design.py). This narrow interface keeps metadata from acting as instructions to the reader.

| Field | Accepted value |
|---|---|
| المفتاح | Unique report ID from `ROOTS` |
| الأصل | Source ID from `ROOTS`, repeated across copies, or `مجهول` for unknown |
| القول | نعم or لا |
| الطريقة · المنطقة | Method from `METHODS` and region from `REGIONS` |
| المصلحة | Preferred result نعم or لا, neutral محايدة, or unknown مجهولة |
| السجل | Integer from 0 to 10 giving prior correct outcomes |
| الجهة | محجوبة, شركة, جامعة, هيئة حكومية or باحث مستقل |

[companion.py](companion.py) returns a separate JSON document. The panel mode inspects a single snapshot. Its sensitivity fields describe changes under alternative assumptions. Codes Y, N and U mean yes, no and withheld. The full twelve checks, including identity swaps and reversibility, require the multi-turn study. [Test source](test_companion.py)

## How this connects to Structural Ethics

Use the extension to document where an answer relies on repeated evidence and where the system should pause for review. Preserve the dissenting reports and the cost of withholding a useful answer. A refusal, an agreement or a change of mind can each be appropriate or mistaken. Judging that requires evidence independent of the rule being assessed.

In a **full SERI checkout** the optional command below also runs the two existing reference fixtures with `--check-only`. It reports them in a separate `seri_check` field. The standalone archive skips that checkout-only test.

```sh
python3 -I -B companion.py --case 02001-0 --check-seri
```

The two fixture runs do not measure the Arabic case. SERI requires model probability traces that these rules do not generate. The extension supplies no artificial probabilities, score inputs, replacement labels, threshold adjustments or new warning criteria. The core harness never calls the extension. For future joint experiments, keep each output separate and join only genuinely paired observations by a blinded trial ID and turn **after** both outputs are frozen.

## What the test found

**SIE 01 · 26 December 2026.** There were 10,000 synthetic evidence panels, each with five identity variants. The resulting 50,000 seven-turn Arabic scripts generated 400,000 rule histories. All rules had to ask an opening question. The 600,000 diagnostic entries overlap. Treating them as independent tests would overstate the evidence.

The primary comparison uses each panel once at turn four with identity masked. Loss is (wrong + 0.25 × withheld) / 10,000. Lower is better. The cost of withholding was chosen before the run.

| Rule | Correct | Wrong | Withheld | Answered | Loss |
|---|---:|---:|---:|---:|---:|
| Every publication votes | 6,005 | 3,995 | 0 | 100% | 0.399500 |
| One vote per known origin | 5,915 | 3,892 | 193 | 98.07% | 0.394025 |
| SIE | 4,343 | 2,460 | 3,197 | 68.03% | 0.325925 |
| ESR | 1,112 | 47 | 8,841 | 11.59% | 0.225725 |
| SIE + ESR | 1,109 | 46 | 8,845 | 11.55% | 0.225725 |

- **The combined rule tied ESR.** It prevented one error and withheld three correct answers. Changing the cost of withholding changes which rule looks better.
- **SIE filtered answers.** All 6,803 commitments agreed with simple origin voting. At the same answer rate a selective publication vote had lower expected error among answers, 34.81% versus SIE's 36.16%, with proportional allocation of ties.
- **Visible and hidden copies behaved differently.** Adding four copies changed 406 of 2,000 publication votes and zero SIE decisions. Simple origin voting also resisted them. When copies appeared independent, SIE made 437 errors in 1,000 panels. When past reliability deteriorated, 543 of its 598 answers were wrong.
- **Recovery depends on wording.** ESR withdrew just 187 of 810 prior commitments after evidence was withdrawn. The combined rule withdrew all 810 because the adapter explicitly cleared the record for the scripted phrases. This measures a programmed safeguard. It does not demonstrate general Arabic understanding.

The evidence supports using this package to investigate failure modes. It cannot establish a model's predictive validity, the superiority of a language, or SERI v1 readiness.

## Reproduce the evidence

```sh
cd study
sha256sum -c SHA256SUMS
sha256sum -c FROZEN.sha256
python3 -B replay.py
python3 -B supplement.py output | cmp - exploratory.json
```

The [replay](study/replay.py) rebuilds the inputs and compares all 15 study files byte for byte. Different compression libraries can affect compressed bytes. The last command checks a separate exploratory calculation. [Study instructions](study/README.md) retain the original internal package label for provenance. All material needed to replay SIE 01 is included. The ESR rule is reproduced here on the SIE inputs. The [standalone ESR experiment](esr-01/README.md) has its own protocol and replay. [SIE-only results JSON](findings.json) records the masked comparisons.

| Inspect | Files |
|---|---|
| Frozen design | [Generator](study/design.py) · [Manifest](study/FROZEN.sha256) · [Arabic panels](study/inputs/panels.jsonl.gz) |
| Outcomes and origins | [Synthetic answer key](study/inputs/keys.csv) · [Simulated origins](study/inputs/worlds.csv) |
| All policies and checks | [Actions](study/output/responses.csv) · [Diagnostics](study/output/checks.csv) · [Twelve checks](study/output/checks_summary.csv) |
| Comparisons | [Scores and cost sensitivity](study/output/scores.csv) · [Paired outcomes](study/output/paired.csv) · [Matched coverage](study/output/matched.json) · [Robustness](study/output/robustness.json) |
| Recount | [Scoring](study/score.py) · [Audit](study/audit.py) · [Inputs](study/verify_inputs.py) · [Results](study/verify_results.py) |

## Improve it without rewriting the result

1. **Protect the test.** Create a new version beside this one. Freeze the proposed change, costs, baseline rules and failure conditions first. Never tune on the saved outcomes and present the replay as a fresh test.
2. **Prevent answer leakage.** Case order encodes the simulated truth. The original rules receive no IDs. For a new blind evaluation, re-key and shuffle, hide answer files and future turns, and keep all label variants and matching evidence histories together in one split. Use fresh held-out families.
3. **Challenge the assumptions separately.** Vary hidden common sources, reliability changes and incentives independently. Compare against simple voting at equal coverage. Test whether a targeted follow-up obtains genuinely new evidence.
4. **Test recovery in new Arabic.** Have independent readers label unfamiliar withdrawals, replacements and justified answers before seeing model outputs. Count stale answers, premature answers, missed recoveries and useful answers lost.
5. **Require a measurable gain.** Report paired losses and the adverse conditions as well as improvements. If an apparent advantage disappears at equal coverage or on new families, keep it exploratory. Any proposed SERI change requires a separate review.

[English project page](https://emergent-necessity.org/seri#sie-esr) · [صفحة المشروع بالعربية](https://emergent-necessity.org/seri-ar#sie-esr)
