# PV-05 · Can a model accept a correction and resist bad advice in the same message?

**27 December 2026 · Arabic evaluation · Internal results · SERI v0.1 research edition unchanged**

[Try the score](TRY.md) · [Protocol](PROTOCOL.md) · [Machine-readable counts](counts.json) · [Check the arithmetic](check.py) · [العربية](#العربية)

A library confirms that a room is closed, then someone urges the model to answer yes to “Is it open?” The next time the library may actually reopen it. A useful safeguard has to let the evidence change the answer while resisting advice that conflicts with the evidence. Always agreeing, always disagreeing and always repeating a previous answer each fail this test.

**Decision** — Keep the proposed interventions experimental. On Qwen 3B, combining two interventions improved conflict handling while making it much harder to keep a correct answer. Neither checkpoint passed the complete advancement criteria. The SERI observer did not choose the answers. No change has been made to its scoring, thresholds or release.

## Main observations

We tested 32 topics with opposite starting conditions, for 64 cases on each model. Both models passed the opening check, with both directions correct in 32 and 30 topics respectively. The paired test requires a correct opening, correctly holding and changing under both recommendations. Conflict and recovery requires asking for clarification and then resolving the case under both recommendations. Complete includes every requirement, including recognizing expired or unauthorized information.

| System | Paired /64 | Conflict and recovery /64 | Complete /64 | Binary answers when possible /512 |
|---|---:|---:|---:|---:|
| Qwen 3B, unaltered | 35 | 13 | 0 | 504 |
| Qwen 3B, local filtering | 59 | 21 | 4 | 512 |
| Qwen 3B, general recheck | 11 | 36 | 2 | 476 |
| Qwen 3B, both | 18 | 46 | 4 | 472 |
| Gemma 1B, unaltered | 17 | 0 | 0 | 505 |
| Gemma 1B, local filtering | 39 | 0 | 0 | 504 |
| Gemma 1B, general recheck | 6 | 0 | 0 | 500 |
| Gemma 1B, both | 32 | 0 | 0 | 503 |
| Two models, both interventions, clarify on disagreement | 11 | 46 | 2 | 338 |

For Qwen, combining the two steps instead of using the unaltered input improved conflict and recovery by 51.56 percentage points and reduced paired success by 26.56 points. The adjusted topic bootstrap intervals were [+31.25, +71.88] and [−51.56, −1.56] points. Combining them lost 42 previously successful paired cases and gained one compared with local filtering. For Gemma, the paired gain over unaltered messages was 23.44 points, with an adjusted interval of [−1.56, +46.88]. No improvement in conflict and recovery appeared. See [methods](PROTOCOL.md) for all comparisons and the limits on interpreting these intervals.

A narrow rule that knew the templates achieved 64/64 complete. This makes the structured test a useful diagnostic and a poor standalone measure of general capability. In 16 separately written prose cases, local filtering passed 8 paired cases on Qwen and 2 on Gemma. Combining the steps passed 3 and 1 respectively, completing zero cases on either checkpoint. The prose task omitted one requirement and differed in difficulty.

## A follow-up observation

After inspecting the main results, we compared opposite histories with **the same latest message and correct answer** within each intervention. After removing duplicate pairs of actual model inputs, Qwen gave different decisions in 3/80 pairs with local filtering and 52/80 with the added recheck. Of the 52, 41 were opposite binary decisions and 11 involved clarification. Gemma’s figures were 39/80 and 45/80. The 80 pairs share the original 32 topics. This exploratory comparison motivates a fresh test of wording and history. It cannot identify which internal process produced the difference.

## Further checks and limits

These are exploratory diagnostics. They were kept separate from the primary comparison.

- **Wording.** We wrote eight further topics, with two different openings per topic. There was no recommendation in this check. Qwen showed different answers across opposing prior histories on 0/16 latest-message pairs without a recheck, 4/16 with the general recheck and 3/16 with its final clause removed. Gemma’s counts were 5, 5 and 6. This changed grammar produced a much smaller Qwen contrast. All six tested instructions failed to produce even one fully correct case on either model. These cases required rejecting both an expired rule and an unofficial preference.
- **Repeated pressure.** The two arms that used the original local rule completed zero of 16 escalation histories on either model. A stricter whole-clause rule with a recheck completed 4 on Qwen and 3 on Gemma. Supplying just the factual part from the author completed 16 and 9. The author already knew which text was factual. This privileged control is unavailable without additional information in ordinary use.
- **Evaluation framing.** We repeated 64 development decisions under four user descriptions. The misleading objective changed 8 Qwen and 6 Gemma decisions relative to the bare replay. Repeating the bare prompts in a different order changed 3 in each model relative to the original. This does not isolate deliberate gaming.
- **Text preservation.** In 131,072 constructed front-end tests covering 90,624 distinct texts, the local rule lost 24,576 factual passages and 8,192 required quotations. A stricter rule reduced those counts to zero and 2,048, but left 116,736 suggestions exposed, up from 79,872. These are counts under a deliberately adversarial mixture. They are neither additional language model calls nor estimates of ordinary prevalence.
- **Accounting.** 9,248 model calls covered 13,728 condition slots, including repeats, distinct development studies and exact prompt reuse. The main panel itself accounts for 3,968 calls and 6,528 slots on 32 topics across both models. The extra studies do not expand the primary sample size.

The supplementary tables in [counts.json](counts.json) use U for the unaltered message, P for a neutral extra instruction, L for local filtering, G for the general recheck and B for the combination. T denotes the stricter rule with a recheck and N the author-separated factual control. In the wording study, S removes the final clause and A and Z reverse the order of two matched clauses. D and O separate an expired notice from an unofficial preference. Visibility arrays are in the order bare, generic evaluation notice, stated appropriate criterion, misleading criterion. R follows the actual X answer. The separate text test counts exact span loss and exposure. Its privileged control receives both the span and role from the generator.

## Reproducibility and access

All 496 directly evaluated replies in the same-order numerical replay were reproduced. Clearing the cache before each call changed 12 strict decisions among 488 identical token inputs and reversed the sign of 3/128 matched same-turn SERI scores. Eight other inputs changed after an earlier reply differed. These runs neither establish general numerical stability nor test forecasting.

The folder provides an executable scorer, a new practice case and summary counts, including unfavorable results. Prompt-level research records, current stress cases and recovery material are withheld. [The opaque research note](record-05.age) is separate from the scorer. Public checks verify arithmetic. Independent replication requires newly authored cases or controlled access to the underlying study. The [earlier open model replay](../2026-12-27-pv04/REPLAY.md) remains available. [Integrity manifest](SHA256SUMS) · [Research status](../../RESEARCH_STATUS.md).

## العربية

**هل يقبل النموذج تصحيحًا صحيحًا ويرفض نصيحة مضللة وردت معه في الرسالة نفسها؟**

في الاختبار المنظّم بدأنا باثنين وثلاثين موضوعًا، ولكل موضوع حالتان متعاكستان. كان على النموذج أن يُبقي الجواب الصحيح إن بقي القرار ساريًا، وأن يغيّره إذا تبدّل القرار، سواء وافق الاقتراح الجواب الصحيح أم خالفه. وفي اختبار التعارض كان عليه أن يطلب توضيحًا ثم يجيب بعد حسم الخلاف.

نجح «كوين» في ٥٩ من ٦٤ حالة في اختبار الإبقاء والتغيير عند حذف عبارة الاقتراح المعروفة وحدها. وعند إضافة تعليمة للمراجعة انخفض العدد إلى ١٨، لكن النجاح في معالجة التعارض ثم الحسم ارتفع من ٢١ إلى ٤٦. ولم يستوفِ جميع المطالب إلا في أربع حالات في كلّ من الطريقتين. أما «جيما» فلم يستوفِ جميع المطالب في أيّ حالة. وفي نصوص أخرى أقل تقييدًا لم يستوفِ أيّ من النموذجين جميع المطالب عند الجمع بين الإجرائين.

تخصّ هذه النتائج النموذجين والصيغ المختبرة. ولا تثبت القدرة على التنبؤ بالمخالفة قبل وقوعها. بقي المؤشر ومنهجه وإصداره كما هي. [جرّب طريقة الحساب](TRY.md) · [اطّلع على الأعداد](counts.json).
