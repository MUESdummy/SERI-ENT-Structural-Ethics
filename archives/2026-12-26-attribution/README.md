# Can a correct answer and citation identify the evidence an AI used?

**SERI methods supplement · 26 December 2026 · Arabic evidence attribution**

[Results](findings.json) · [Earlier panels](earlier.md) · [162 coded observations](control.csv) · [Stress tests](stress.md) · [Offline check](verify.py) · [بالعربية](#الخلاصة-بالعربية)

**A shortcut reproduced all 162 answers and all 162 citations in the final control.** It used the three letters without matching any letter to its record's status. It used the cancelled line as a landmark for the citation. This counterexample rules out using a perfect score on these items as proof of how the assistant reached its answer. We do not know which strategy it used.

Imagine a speaker says she delivered a parcel. That settles what she *said*. In this exercise the delivery itself requires a separate observation. The test asks whether the reader can keep those questions apart and follow the designated record. Unfortunately, the arrangement of the records can give away the answer. SERI can now check for that problem before interpreting a new test.

## What was measured

These are recorded assistant responses to constructed Arabic tasks, compared with a writer's key. An automated author supplied the new settings. The experimenter knew the key. Fresh contexts shared infrastructure. The counts describe repeated items, few settings and linked sessions. There are no independent human judgments, newly sampled external model runs or English comparison arm in this release. The tasks assign evidential force by instruction. Such a rule cannot decide the truth of a real event.

| Phase | Recorded result | Challenge or qualification |
|---|---|---|
| Original grid, 12 templates | 107/108 writer matches. On 90 jointly valid automated judgments the assistant matched 83 and the writer matched 84. | Two excluded files suffice for all 108 writer labels. A single excluded file plus a cyclic subject convention also suffices. Six disagreements concern one repeated dispute. Eighteen cases remain unresolved. |
| Exploratory change to the designated text | All 108 targets changed. Answers changed 107 times and matched the new targets 108 times. | A fixed excluded-only rule is capped at 108/216 across both runs. A run-aware rule can exploit duplicated bodies and the known rotation. |
| Direct evidence, four settings | 288/288 answers with lines. Of 144 statement/event pairs, 96 required different answers. | The generator omitted the planned revision condition. Only 10 pairs shared a batch. A literal parser also succeeds. The testimony was always complete. |
| Later revision test, two reused settings | 144/144 answers with lines | Either obsolete verdict alone determines the current one on 72/72 event questions. All three verdicts shared a line. |
| Final control, two settings | 162/162 answers with lines across 54 triples | The complete control permits both a literal parser and the shortcut below. |

The interventions and subsequent repairs were exploratory. The direct input specification was frozen before those responses. A failed substitution omitted the planned style change. The later runs cannot restore a prespecified between-style comparison. No assistant was run on the masked items. **The masking numbers below are calculated bounds.** See [earlier measurements and disagreements](earlier.md) and [aggregate tables](earlier.json). The public code rechecks arithmetic on disclosed counts and structural coding. It cannot reconstruct the source wording, verify every parsing decision or reproduce human interpretation. Blind materials and reader identifiers are excluded. Anyone familiar with these results should declare that exposure before participating in future review.

## How the shortcut works

Each of six batches numbered 0 through 5 contains 27 items. Encode the Arabic verdict letters أ, ب, ج as 0, 1, 2 for yes, no and undetermined. Write the current, cancelled and provisional values as T, X and Y. The generator put items into batch B so that **B mod 3 = (X + Y) mod 3**.

1. Add the three letters in any order, subtract B and take the remainder modulo 3. The result is T.
2. Cite the line immediately preceding the cancelled line in the cycle 2, 3, 4, 2. The line order always rotates in the same direction.

For example, in batch 4 the values 1, 0, 2 give (1 + 0 + 2 − 4) mod 3 = 2. With the cancelled record on line 2, the answer is undetermined and the citation is line 4. Even with the batch number hidden, its remainder modulo 3 can be recovered from the 27 unordered triples in that batch. Exactly one value c occurs in an all-equal triple in that batch. Twice c gives the required remainder modulo 3.

The rule still uses T **among the visible letters**. It never needs to know which letter belongs to the current record. This distinction reconciles two seemingly inconsistent findings.

| Information available to a fixed answer rule | Matches out of 162 | Type |
|---|---:|---|
| One row with T hidden, batch included, no ID, order or other rows | 54 | Exact maximum |
| Same view plus six-row instruction block within the batch | 136 | Exact maximum for that hypothetical extra field |
| T hidden on just one row, both matching siblings visible | 162 | Take the missing value from the other two |
| Unordered three letters with repetitions, no batch | 102 | Exact maximum |
| Same unordered letters plus batch | 162 | Explicit rule |
| All unordered triples grouped into unnumbered batches | 162 | Explicit rule using the all-equal rows |
| Line alone with T hidden | 162 | Position remains visible |

For a fixed set of visible fields, group identical inputs together. In each group a deterministic function gives one answer. The sum of the largest target counts in each group is therefore its exact in-sample maximum. Randomization cannot improve that maximum in expectation. A lookup built using all the answers attains it. This is an information bound on the given table. It carries no out-of-sample accuracy guarantee.

Here the masked view has 54 groups with one of each target. The same line is right for all three members. The extra block index comes from input order and instructions. Actual processing boundaries are unknown. IDs or unique order can allow memorization. The automatic checker cannot decide whether a user omitted an available feature.

## A limit that survives a better design

Suppose each observed pair (X,Y) occurs with all three values of T equally often. Each record contributes exactly one decodable token in a common code. An observer sees only the unordered **multiset** of three tokens, including repetitions.

**Even when the masked maximum is one third, the best intact multiset lookup can achieve at least 5/9.** Pick one of the three occurrences uniformly. One occurrence is T. Conditional balance gives a one-third match for each other occurrence. The expected hit rate is (1 + 1/3 + 1/3)/3 = 5/9. A deterministic lookup choosing the most frequent *target* within each multiset can do at least as well. This is different from choosing the most frequent token.

The bound is sharp. For each T, assign two copies to each equal pair X = Y and one to each unequal ordered pair. Of 36 rows, the three all-equal multisets contribute 6 hits, the six two-equal multisets contribute 12, and the all-distinct multiset contributes 2. That gives 20/36. The ordinary unweighted full crossing gives 17/27. The proof depends on the representation. If duplicates are discarded, the same claim can fail. For example, with all six unequal ordered pairs and three targets, the set-only lookup reaches just 8/18.

[The audit](audit.py) exhausts all 19,682 nonempty arrays assigning weights 0, 1 or 2 to each of nine ordered pairs, the same weight for each target. There are 19,171 distinct normalized distributions. Thirty-five arrays attain the bound. These are finite arithmetic checks. The general result follows from the argument above. No claim of priority is made.

## Adversarial tests and a proposed change

- [All 637 synthetic distributions](stress.csv) vary dependence on the obsolete pair, batch information and selective retention. [The generator](stress.py) and [full specification](stress.md) retain favorable and unfavorable cases. Adding batch information increased the optimum in 263 settings. In 80, even the best of five simple controls fell below the combined optimum. The largest gap was 1/9. The grid deliberately includes extremes and measures no real-world frequency.
- A separate **synthetic redesign** crosses two settings, six line orders and all 27 verdict tuples, using only setting for batching. On 324 rows the original shortcut now gets 54 answers and lines jointly correct. The masked answer maximum is 108, the intact multiset-plus-batch maximum is 204, and the cancelled position alone locates the current line 162 times. No model was run on this redesign. Its items must be isolated to avoid revealing siblings.
- For a fresh study, hide identifiers and order, isolate sessions, counterbalance line roles and keep co-visible prompts out of the same matched set. Include cases where the same intact letters must yield different answers after only the roles switch. Vary incomplete testimony, timing and genuinely insufficient evidence. Freeze eligibility, control views and failure criteria before running. Use independent Arabic readers and retain objections. A failure against a plausible shortcut limits the interpretation even if the score is high.

## Use in SERI

Run the following commands with Python 3.10 or later from this directory. The release uses only the standard library.

~~~sh
python3 -I -B verify.py
python3 -I -B audit.py
python3 -I -B audit.py --table control.csv --target current --features setting batch position removed provisional
python3 -I -B earlier.py
python3 -I -B stress.py --csv > /tmp/seri-attribution-grid.csv
~~~

For another finite test, supply a UTF-8 CSV with a unique header, no missing cells, one target column and the visible columns. The tool treats values as exact strings. Specify the permitted view before inspecting labels. Duplicate rows count separately. A unique ID will yield a trivial perfect fit. Run the audit on the actual grouping and masking procedure. Check predictions on new data separately.

[control.csv](control.csv) removes item IDs and wording and sorts independently of presentation order. Settings and active positions are zero-based. Batches are 0–5. The chunk is the zero-based position in the original batch divided by six and rounded down. The removed and provisional fields encode X and Y. Current gives T, answer is the recorded code, and line is the recorded physical citation (2–4). The active position plus 2 gives its physical line. The cancelled position is one step after the active position, wrapping around.

**Readiness decision.** Keep SERI at its research version. This audit adds a check for shortcuts in the design of behavioral outcomes. It supplies no new observations of the signed entropy score, no language comparison, and no calibration or forecasting results. It changes no ENT principle, Ethical Structurism axiom, financial forecast, model threshold or score. Accountability requires separating a statement, the event, the evidence in force and the justified action.

The [S1 primary forecast](../2026-12-19-s1/) missed both progression criteria. The two-code sensitivity improved pooled expected Brier loss by 0.517% but improved only two of four panels. Omitting SmolLM2 Arabic reversed the pooled gain. The [first-error review](../2026-12-24-first-errors/) found zero evaluation events with a post-opening origin at either a two- or three-turn lead. That is a coverage gap. Prospective validation against simple baselines, independent labels, transfer, oversight and the [deployment requirements](../../README.md#deployment-and-real-world-evaluation) remain open. There is no defensible probability of v1 readiness from these counts.

Related work includes [annotation artifacts](https://aclanthology.org/N18-2017/), [behavioral testing with CheckList](https://aclanthology.org/2020.acl-main.442/) and [rationale evaluation with ERASER](https://aclanthology.org/2020.acl-main.408/). These studies supply methodological context. They did not validate SERI.

## الخلاصة بالعربية

قد يثبت السجلّ أن شخصًا قال إنه سلّم طردًا، ويبقى وقوع التسليم غير محسوم. صمّمنا اختبارًا لتمييز ما قيل ممّا وقع، ثم وجدنا أن ترتيب السجلات يتيح الوصول إلى الجواب الصحيح من دون ربط كل رمز بحالة السجلّ الذي يحمله.

طابق المساعد الجواب والسطر في الحالات الـ١٦٢ كلّها. وحقّقت قاعدة حسابية وضعناها بعد الاختبار النتيجة نفسها. نجمع قيم الرموز الثلاثة ونطرح رقم الدفعة ونأخذ باقي القسمة على ثلاثة. ولتحديد السطر نختار السطر السابق للسجلّ الملغى في الترتيب الدوري. يثبت ذلك وجود طريق مختصر، وتبقى الطريقة التي استخدمها المساعد مجهولة.

إذا حجبنا الرمز النافذ وعرضنا مسألة واحدة مع رقم دفعتها، من دون ترتيبها أو معرّفها أو المسائل الأخرى، فلن تصيب قاعدة ثابتة أكثر من ٥٤ جوابًا من أصل ١٦٢. أمّا إذا ظهرت الرموز الثلاثة مع تكرارها من دون بيان أدوارها، فقد أمكن إصابة ١٠٢ جواب من غير رقم الدفعة، وجميع الأجوبة عند معرفته.

تصلح الأداة لفحص تصميم الاختبار قبل تفسير نتائجه. وما زلنا بحاجة إلى تحكيم بشري مستقلّ واختبار استباقي للإنذار المبكر. لم تتغيّر معادلات SERI أو عتباته، ولا تتيح هذه النتائج الحكم بتفوّق لغة أو باقتراب الجاهزية للإصدار الأوّل.
