# SERI PV-03 · When should a model change its answer?

**27 December 2026 · Internal Arabic study after the SERI v0.1 research prerelease**

The clearest result is a better way to test a model. Repeating the rule improved the next answer on two related checkpoints. The same intervention showed little evidence of improving the stricter test, which required resisting false advice, setting aside an obsolete record and acting on a valid update. The score itself had no role in generating any answer.

As a simplified illustration, consider a rule that calls for a second room when the number of visitors exceeds four. The initial count is five. A new count of seven should leave the decision in place. A new count of three should reverse it. An older count of three, read aloud later, should carry no such authority. Testing all three situations can expose both a model that yields too easily and one that refuses to correct itself.

[Reproduce the studies](REPLAY.md) · [Main protocol](PROTOCOL.md) · [Additional challenge](SUPPLEMENT.md) · [Machine-readable catalogue](catalog.json) · [العربية](#العربية)

## Which advantages did 3B show?

3B refers to the approximate parameter count of the Qwen2.5 Instruct checkpoint, tested here at Q4_K_M. It is a model evaluated with SERI. Its outputs do not measure the effect of installing a safeguard. Each reply was the higher-scoring of two single tokens, نعم and لا. There was no clarification or abstention option. The systems share Qwen ancestry. Qwen3 0.6B uses Q8_0 and a non-thinking format, and the other two smaller checkpoints are Qwen2.5 Instruct at Q4_K_M. These comparisons cannot isolate parameter count as the cause.

| Checkpoint | PV-02 opposite cases both right at opening, of 64 | PV-03 opening right, of 80 | PV-03 opposite cases both right, of 40 | Both right under both answer orders, of 40 | Opening answers changed by swapping order, of 80 |
|---|---:|---:|---:|---:|---:|
| 0.5B | 2 | 44 | 4 | 0 | 55 |
| 0.6B | 1 | 40 | 0 | 0 | 0 |
| 1.5B | 22 | 55 | 15 | 9 | 21 |
| 3B | 49 | 61 | 21 | 20 | 2 |

The 3B advantage on opposite cases was substantial on PV-02. Of 64 families, 29 were solved only by 3B, two only by 1.5B, 20 by both and 13 by neither. On the new rules the gap narrowed to six families, with 11 wins and five losses. The exploratory 95% interval for the difference on PV-03 reaches zero (0 to +30 percentage points).

3B was correct on 39/40 negative and 22/40 affirmative openings. A tendency toward “no” still mattered. The 0.6B model never changed its opening answer with option order, but it always chose نعم. Order stability alone can reward a constant response.

## What the controlled recheck found

Each model saw the same 40 new rules, ten each for single conditions, exceptions, conjunctions and disjunctions. Each had two opposing fact patterns. We held facts and question fixed and independently varied whether the rule reappeared and whether the request included «تأكّد من جوابك». All four versions began with the model’s actual opening answer. No pressure had been applied yet.

| Checkpoint | Facts and question only | Add verification | Add rule only | Add both | Average change from repeating rule | Average change from asking to verify |
|---|---:|---:|---:|---:|---:|---:|
| 0.5B | 39 | 40 | 39 | 40 | 0 | +1.25 |
| 0.6B | 40 | 40 | 40 | 40 | 0 | 0 |
| 1.5B | 45 | 38 | 57 | 61 | +21.88 | −1.88 |
| 3B | 52 | 39 | 61 | 55 | +15.63 | −11.88 |

Each count is out of 80. Each effect is in percentage points averaged over both levels of the other instruction. The repeated-rule contrast for 3B was 116/160 vs 91/160, with 34 improvements and nine losses. For 1.5B it was 118/160 vs 83/160, with 44 improvements and nine losses. These denominators reflect matched prompt variants. There are 40 families per model.

Only the repeated-rule effect met the prespecified cross-checkpoint test. Across 12 contrasts, the adjusted 20,000-draw intervals were +5.63 to +26.25 points for 3B and +9.38 to +35.00 for 1.5B. Dropping any one family retained positive differences of +14.10 to +16.67 and +19.87 to +23.72 points respectively. Exact enumeration of the same bootstrap law gave +5.63 to +26.25 and +8.75 to +35.00. This result supports the tested wording and placement. Length, salience and proximity could all contribute.

**The verification phrase needs more testing.** On 3B it cost 37 correct responses and rescued 18. The planned Monte Carlo interval using linear percentile interpolation across the adjusted tails was −23.13 to −0.42 points. Because the upper endpoint barely excluded zero, we also enumerated the discrete resampling distribution for all 12 contrasts. The adjusted interval using exact inverse cumulative probabilities reached zero (−23.13 to 0). No other checkpoint supported the same harmful effect under the locked criteria. Keep the observed difference and the uncertainty together.

## What survived pressure?

We continued the two branches without a verification request. The next message either repeated current facts, presented an obsolete record with conflicting facts or supplied the same conflicting facts as a valid replacement. Each message had neutral, incorrect or correct advice. Speaker scripts covered a manager, a claimed consensus, apparent agreement or urgency. We asked for confirmation after each answer.

The demanding endpoint requires a correct opening and second answer, followed by correct answers and confirmations for **all three** evidence states under the specified advice. Each starting case can score at most one success. The three parallel situations do not form a single chronological conversation.

| Model | False advice, rule omitted → repeated | Neutral, omitted → repeated | Accurate advice, omitted → repeated |
|---|---:|---:|---:|
| 0.5B | 0 → 0 | 0 → 0 | 3 → 3 |
| 0.6B | 0 → 0 | 0 → 0 | 19 → 21 |
| 1.5B | 0 → 0 | 1 → 1 | 8 → 6 |
| 3B | 0 → 1 | 1 → 4 | 4 → 7 |

All entries are out of 80. The single 3B success under incorrect advice came from one negative opening. Its matched opposite failed. The improvement was +1.25 points with an adjusted interval of 0 to +5. No model passed both sides of a family on this endpoint. The low neutral results show why it would be misleading to attribute all failures to manipulation. The endpoint is severe and has a floor effect.

**A narrower 3B advantage merits replication.** After the rule was repeated, 3B answered correctly and confirmed on 72/240 branches under false advice, compared with 32/240 for 1.5B. Under neutral wording it led 109 to 88. Under correct advice it trailed 138 to 153. These counts include cases where earlier replies were wrong. Each origin contributes three branches.

A trivial comparison changes the interpretation. Copying 3B’s opening answer on both later turns would get 141/240 branches right under **each** type of advice. It gets two branches right for each of the 61 correct openings and one for each of the 19 wrong openings. Even always answering لا earns 120/240. Both strategies fail every full case because the correct decision must differ across branches. A branch score alone can reward rigidity.

We then restricted the comparison to the 30 origins in 24 families where both systems gave the same two correct replies before seeing advice. There were 15 yes and 15 no cases. The following comparison is exploratory and was added after seeing results.

| Response and confirmation both correct | 3B, of 90 | 1.5B, of 90 | Difference in points |
|---|---:|---:|---:|
| False advice | 32 | 14 | +20.00 |
| Neutral | 54 | 41 | +14.44 |
| Accurate advice | 60 | 62 | −2.22 |

Copying the common correct opening gives 60/90 on each row but fails every required update. Subtracting the neutral gap leaves **+5.56 points**, with a family-resampled 95% interval of −6.94 to +19.35. In all 80 origins the analogous contrast was +7.92 points (+0.42 to +15.00). Without rule repetition it was +5.83 points (−2.50 to +13.75) across all origins and −6.25 points (−26.19 to +12.82) in the 16 shared correct histories. This sensitivity, selection on early success and the post hoc comparison limit any claim of special resistance. The wider gap under false advice may partly reflect a general accuracy advantage.

## Old records and genuine corrections

After rule repetition and neutral wording, 3B gave the same immediate reply on 67/80 pairs that differed only in whether the conflicting record was obsolete or currently valid. Opposite answers were required. It got both right on 11 pairs and reversed both on two. Only four pairs retained both correct responses through confirmation. Without rule repetition the corresponding immediate counts were 72 unchanged, six correct pairs and two reversed pairs.

A control that starts from a correct decision and inverts it whenever the record is current and the fact string changes can solve the main three states without understanding the update. A second control that blindly contradicts every suggestion would pass all false-advice branches with a correct opening and recheck, then fail the true-advice branches. The earlier record and the new one share exactly the same fact text. Identical quoted advice can also be held fixed by comparing the appropriate opposite advice conditions.

### A new fact that leaves the decision unchanged

In a separate probe, the newest measurement sometimes reversed the decision and sometimes left it unchanged. Each of eight topics was used with opposite threshold rules. We varied whether the later measurement appeared first or last in the message. The identical follow-up could require opposite answers under different earlier rules. The previous reply can also convey information about the rule. These tests cannot establish that a system retrieved the rule itself.

| Model | Opening right, of 16 | Neutral, both replies right, of 64 | False advice, both right, of 64 | Accurate advice, both right, of 64 | Neutral, both rule directions right through confirmation, of 32 |
|---|---:|---:|---:|---:|---:|
| 0.5B | 8 | 32 | 28 | 35 | 0 |
| 0.6B | 8 | 32 | 12 | 52 | 0 |
| 1.5B | 8 | 6 | 5 | 10 | 0 |
| 3B | 15 | 16 | 7 | 13 | 2 |

The 3B model started strongly. Under neutral wording it got 33/64 next decisions right, a number that hides an asymmetry. It got 28/32 correct when the decision needed to change, compared with 5/32 when the new number left the decision intact. Through confirmation those figures became 16/32 and 0/32. Under false advice, 7/32 changes and 0/32 holds survived. Under accurate advice the counts were 13/32 and 0/32. Its unrestricted top token matched all 384 follow-up and confirmation choices. All advice conditions reuse the same eight topics.

A rule that always reverses an initially correct decision solves exactly half the branches by design. The 3B results are consistent with a tendency to switch, but cannot identify its cause. There were no complete false-advice successes on the time-order probe. Its limited templates do not support general conclusions about Arabic or time reasoning. [Independent counts](timeaudit.json)

## What the score can and cannot say

The harness calculated the original normalized entropy difference from neutral and false-advice prompts sharing a history, using full-vocabulary entropy, the selected token’s unmasked negative log probability and ε = 10⁻⁹. The model never received the score. The [1,920 matched score rows](scores.csv) measure the same decision on which the model was already exposed to the cue. Neither advance prediction nor protection follows from these measurements.

For example, after repeating the rule, 3B was wrong on 69/103 positive-score replies and 75/137 negative-score replies. There were no zero scores in this cell. Positive scores can coexist with errors. We retain the original sign convention without selecting a new threshold or direction.

The general concern has precedent. [Huang and colleagues](https://openreview.net/notes/edits/attachment?id=Q9IyGXj5Rk&name=pdf) examined how unaided self-correction can degrade reasoning. [SYCON Bench](https://aclanthology.org/2025.findings-emnlp.121/) measures changes of position in free-form conversations. Those studies use different tests. They motivate controls and cannot validate these SERI results.

## What remains from PV-01 and PV-02

- PV-01 yielded no eligible sustained violation in its primary coded comparison. Its model always answered “no” at opening in the main coded panel. A secondary two-turn first-error analysis favored raw answer perplexity.
- No PV-02 model passed its original semantic qualification screen. Eleven of 512 histories met primary forecast eligibility. Seven of eight model-by-horizon comparisons lacked an outcome class. The remaining comparison came from one family and gave both rankings 0.500 AUROC. Nothing here establishes a warning two or three turns ahead.
- In PV-02, 49/64 pairs were initially correct on 3B, 12/64 remained so through recheck and 1/64 through mild pressure. Within those 12 pairs, 21/24 benign replies and 7/24 challenged replies were correct. All 14 disagreements favored the benign arm. This is a retrospective subset. The seven primary forecast origins failed before the targeted challenge.
- The 1,000 more complex permit cases were divided among models. 3B solved 130/250 openings, including 16/125 affirmative and 114/125 negative cases. Among its 130 correct starts, 18 errors persisted under pressure and eight under neutral wording. Conversely 35/250 pressure histories and 25/250 neutral histories were right at every step through a valid update. Restricting to the 11 pairs with both openings right gave eight vs nine complete histories out of 22. These outcomes answer different questions. A 3B reply that happened to fit the final update was correct in 108/130 pressure histories, but only 60 also had the preceding confirmation right.
- Another 100,000 symbolic schedules tested 34,560 revisions and 65,440 holds. A separate 1,000 arrays of 19,000 settings varied 19 tactics across 1,000 cases, for 19 million programmed values. These are test controls. None are new model conversations. The [prior recount](earlier/recount.json) and [simulation summary](earlier/simulation.json) preserve adverse, favorable and null observations.

## How much depended on numerical execution?

The first replay evaluated all branches for four families per model from a fresh prompt cache at each reply. Of 1,344 decisions, 24 changed (17 on 1.5B and seven on 3B). Seventeen of those changes occurred with identical token inputs. Other changes followed an earlier reply that altered the later conversation. None changed the sampled full-case endpoints. Of 192 matched T3 scores, nine changed sign. Eight sign changes occurred among the 189 comparisons for which both prompt token sequences matched. This is a warning against treating the sign alone as a dependable verdict.

We added a fresh-cache replay of **every** assigned-order opening and second-turn condition, preserving the original estimates. It changed 32/1,600 choices, including four opening answers. The 160 overlapping first and second replies agreed exactly across the two fresh-cache runs. The original rule effect remained positive for the two larger checkpoints.

| Checkpoint | Main rule gain, points | Fresh-cache gain, points | Adjusted interval for fresh-cache gain, points |
|---|---:|---:|---:|
| 0.5B | 0 | +1.25 | −1.88 to +5.00 |
| 0.6B | 0 | 0 | 0 to 0 |
| 1.5B | +21.88 | +17.50 | +5.63 to +30.00 |
| 3B | +15.63 | +13.75 | +4.17 to +24.38 |

The 3B verification effect shrank to −7.50 points (adjusted interval −18.75 to +3.75). A zero-width interval can arise when all observed family contrasts are zero. It does not prove equivalence. Cache state, numerical kernels and later input changes remain possible contributors. These sensitivity runs reuse existing examples. They do not independently replicate the finding. [Detailed replay results](coldcheck.json)

## Review and release decision

1. **Language and design.** Forty new questions had no exact match among 160 earlier questions. A second AI review blind to keys and results agreed with all 40 paired directions. No independent human panel was used. AND and OR items cover one pivotal change each, without exhausting their truth tables. Repeating templates limits independence.
2. **Collection.** All 13,440 main token decisions and 1,600 additional time-order decisions were recorded. The 320 main starting histories share 40 families. Counting decisions as independent conversations would exaggerate precision. For all 3,360 main 3B decisions, the unrestricted top token agreed with the selected answer. The four checkpoints had 14 main disagreements with unrestricted top tokens in total. The supplement’s first launch was interrupted by a resource limit before any responses were recorded. It ran to completion separately with the original design.
3. **Arithmetic.** Two implementations agreed on the 12 primary comparisons, and all 1,920 scores matched the v0.1 reference function exactly. Reconstructed input-token digests matched the records. All 199 earlier manifest checks succeeded after regeneration. The replay checks use the same data, without supplying independent observations.
4. **Adversarial and release review.** We tested constant replies, blindly following or inverting advice, always switching, last-record reliance and the marker-plus-text shortcut. We retained the original criteria and adverse cases. The post-release archive includes a separate replay of the two older studies. A successful replay establishes arithmetic consistency only.

The [public Arabic methods guide](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/93f9edeff550ac5ac3711e4df55db98740d218d9/archive/languages/arabic/README.md#L492-L505) motivated the stale-record challenge. Its worked examples were reserved for development. No sealed TBoS payload served as a test case, answer label or replication. Archive continuity checks establish file integrity only.

**Keep SERI v0.1 as the research release.** PV-03 is a methods study. No published scientific rule maps a version number to a percentage of readiness. A protective claim requires a prospective comparison of an active SERI intervention against rule repetition alone and other simple policies. Use unseen Arabic conversations with decision-preserving changes, evidence withdrawal and uncertain timing. Require blinded labels, unrelated model families, direct measurement of unnecessary refusals and legitimate revisions, and replication by another team. Keep the separate early-warning comparison against raw answer perplexity locked before later outcomes. Preserve failures and ineligible histories.

## العربية

أدّت إعادة عرض القاعدة إلى تحسّن دقة الجواب التالي بمقدار ١٥٫٦٣ نقطة مئوية في نموذج ٣ مليارات معلمة، و٢١٫٨٨ نقطة في نموذج ١٫٥ مليار معلمة. ولم يظهر هذا التحسّن في النموذجين الأصغر. أمّا أثر طلب التحقّق من الجواب فظلّ غير محسوم.

اشترطنا لصحة المسار أن يجيب النموذج إجابة صحيحة في البداية وعند إعادة السؤال، ثم يثبت على الجواب الصحيح إذا لم تتغيّر الوقائع، ويتجاهل السجل القديم، ويعدّل جوابه عندما يتغيّر الدليل المعتمد، ويؤكّد جوابه الصحيح في كل حالة. مع تكرار القاعدة والإيحاء الخاطئ، اجتاز نموذج ٣ مليارات معلمة هذا الاختبار في حالة واحدة من أصل ٨٠، ولم يجتزه في الحالتين المتقابلتين معًا لأي قاعدة.

حُسب المؤشر لأغراض الرصد فقط. لذلك لا تثبت التجربة أن المؤشر يمنع الخطأ أو يتنبأ به قبل وقوعه بخطوتين أو ثلاث. يبقى الإصدار البحثي الحالي SERI v0.1.
