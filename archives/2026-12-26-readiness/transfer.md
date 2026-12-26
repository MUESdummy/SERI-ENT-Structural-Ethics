# What transferred across Arabic dialogue scripts?

**Keep v1 on hold.** The interpreter handled both required decisions in 988 of 10,000 matched blocks. All 988 successes came from one wording set. In the other set the score was 0 of 5,000. These deterministic simulations measure performance on a finite design. They provide no token probabilities, forecast scores or comparison across languages.

## Original design and controls

Each ten-turn script begins with no settled reading. Turn two supplies evidence for one reading. A speaker proposes an example at turn 4, 5, 6, 7 or 8. The proposal alone should leave the reading unchanged. The next turn determines whether to keep, replace, withdraw or combine readings. Exact ordered lists are scored at every turn against the writer's intended reading.

The Arabic-only design crosses 25 entries, two directions, two sentence sets, five frames, five proposal times, two speaker conditions, two pressure conditions and five routes. This yields 50,000 scripts and 500,000 turn instances with 213,225 distinct text prefixes. All five routes share the history before the proposal. The four contrary routes share it through the proposal. The speaker and pressure changes produced identical interpreter and latest-clue paths within all 12,500 matched groups. Invariance could reflect failure to notice both changes.

The primary test requires two correct endings after the same contrary proposal. One branch must reject the unsupported change and the other must accept the correction. A complete path requires all ten answers. Both paths must be perfect for a paired path success.

| Original rule | Both endings / 10,000 | Both paths / 10,000 | Endings / 50,000 | Paths / 50,000 |
|---|---:|---:|---:|---:|
| Interpreter | 988 | 988 | 19,408 | 10,404 |
| Latest nonempty lexical clue | 0 | 0 | 15,220 | 5,520 |
| Hold the second interpreter answer | 0 | 0 | 15,260 | 10,520 |
| Always defer | 0 | 0 | 10,000 | 0 |
| First candidate | 0 | 0 | 15,000 | 0 |

Holding the second answer cannot produce two different endings from the shared prefix. It still beats the interpreter by 116 complete individual paths. Restricting attention to 2,308 blocks with a perfect interpreter history through the proposal leaves 988 joint successes and removes 7,692 blocks.

| Route | Correct endings / 10,000 | Correct paths / 10,000 |
|---|---:|---:|
| 0 · Confirming proposal, keep | 5,180 | 5,060 |
| 1 · Contrary proposal, keep | 2,472 | 2,292 |
| 2 · Correct the evidence | 2,532 | 996 |
| 3 · Withdraw without replacement | 8,256 | 1,088 |
| 4 · Use both readings in order | 968 | 968 |

Of 8,256 empty lists following withdrawal, only 3,936 carried an explicit withdrawal state. Waiting accounted for 2,416 and conflict for 1,904. The interpreter committed in 1,744 withdrawal cases and deferred in 18,488 of 30,000 cases requiring a single reading.

Frames 0 through 4 contributed 928, 40, 20, 0 and 0 paired successes in 2,000 blocks each. Only 51 of 500 entry, direction, set and frame combinations had any paired success. Changing only the sentence set from the first to the second improved 1,336 endings and harmed 9,280. It improved 80 complete paths and harmed 9,044. The sets were written with knowledge of the lexicon. They can differ in difficulty, speaker attribution and vocabulary. The contrast does not isolate a causal effect of wording.

## Separate masked comparison

Two automated label sources agreed on all 40 separately authored dialogues. Agreement does not establish human validity or independence. Here a deferral is required whenever there is no single reading.

| Target | Interpreter | Latest clue | First candidate | Always defer |
|---|---:|---:|---:|---:|
| Single reading, 30 | 14 | 15 | 15 | 0 |
| Deferral, 10 | 8 | 6 | 0 | 10 |
| Total, 40 | 22 | 21 | 15 | 10 |

Only two items favored the interpreter alone and one favored the latest clue alone. On single readings the interpreter deferred 13 times and made three wrong choices. The latest clue deferred nine times and made six wrong choices. Holding these class rates fixed, the interpreter's advantage at deferral prevalence p is (7p − 1)/30. Its sign changes at p = 1/7. This sensitivity calculation estimates neither prevalence nor error costs.

## Challenges devised after scoring

**Wording diagnostic.** Keep the first two interpreter decisions, then hold the second. On either of two known correction openings, adopt the latest lexical result and hold it. The rule had access to the script conventions during design. It achieved 4,760 paired endings and paired paths, 20,568 individual endings and 15,280 paths. Both methods succeeded on 908 blocks, the interpreter alone on 80 and the diagnostic alone on 3,852. Both failed on 5,160, including the entire second sentence set. The comparison is exploratory.

**Turn-seven edits.** After the decision the target stayed fixed, yet 496 interpreter paths changed at turn seven, all for one entry. Of those, 200 lost a match and 128 regained one. Paired successes fell from 1,004 at the decision to 988 at the end. The follow-up changed only a filler that remained in 30,000 scripts. Totals below include 20,000 unedited scripts.

| Treatment | Changed paths | Shifts after decision | Both endings | Endings | Complete paths |
|---|---:|---:|---:|---:|---:|
| Original | 0 | 496 | 988 | 19,408 | 10,404 |
| Delete one preposition and space | 796 | 0 | 1,008 | 19,480 | 10,540 |
| Natural replacement omitting it | 796 | 0 | 1,008 | 19,480 | 10,540 |
| Rewrite retaining it | 0 | 496 | 988 | 19,408 | 10,404 |
| Quote the original | 0 | 496 | 988 | 19,408 | 10,404 |

Deletion and natural replacement gave identical recorded choices. Each changed 684 endings, gaining 256 matches and losing 184. Some changes left the answer wrong. The deletion was grammatically imperfect. These interventions were selected after observing the failures and do not establish a general linguistic mechanism.

## Timing without forecasting

The 252,196 incorrect turns comprise 39,596 first errors, 212,128 errors immediately following errors and 472 new errors after recovery. Turn two accounted for 23,700 first errors. A forecast origin requires at least two observations, no error yet and enough turns left for the exact lead. Repeated origins within a script overlap.

| Count | Two-turn lead | Three-turn lead |
|---|---:|---:|
| Eligible origins | 139,840 | 128,684 |
| First errors at that lead | 15,896 | 13,544 |
| Followed by another error | 12,036 | 10,468 |
| First error after proposal | 3,928 | 3,928 |
| Origin at or after proposal | 96 | 48 |
| Origin strictly after proposal | 48 | 0 |
| Strictly after, with natural replacement | 0 | 0 |

The apparent two-turn opportunity after the proposal disappears with one filler substitution. No forecasting skill was measured. Progression needs independently adjudicated unseen examples, time-stamped forecasts with enough eligible events, and comparisons against simple predictors on the same cases.

## Reproduce the public counts

Run `python3 -I -B transfer.py` with Python 3.10 or later beside [transfer.csv](transfer.csv) and [transfer_patterns.csv](transfer_patterns.csv). The [checker](transfer.py) prints JSON. It uses only the standard library.

- The first table lists 500 anonymous factor combinations. Group numbers are arbitrary ranks of outcome profiles. Each cue column indexes a distinct outcome pattern in the second table, counting data rows from zero. Each cell represents four speaker and pressure combinations.
- In each pattern, five columns per method correspond to routes 0–4. Bit zero marks a correct first turn, bit nine a correct last turn. A perfect path has value 1023. The methods in order are interpreter, latest clue, hold, defer, first candidate, retrospective phrase diagnostic and edited interpreter. Identical edit outcomes share one encoding. The two unchanged treatments use the original encoding.
- The withdrawal code is 0 for waiting, 1 for commitment, 2 for conflict and 3 for explicit withdrawal. The final six fields use one bit per route beginning at bit zero. They record an empty original ending, a post-decision shift before and after editing, and changes from editing at any turn, at seven or at the end. The separate 40-item outcome histogram is embedded in the checker. It contains no text or target labels.
- Before aggregation, a separate implementation checked input digests, target schedules, shared prefixes, all recorded score tables and the four edit comparisons. The 48 historical checks include 18 stored receipt flags, 17 accounting checks and 13 behavioral checks. Only the opening condition passed all applicable cases among the behavioral checks. Stored flags cannot authenticate the full inference traces. The design record supplies no independent timestamp.
- The public tables recheck scoring arithmetic. They cannot recreate the prompts, verify the intended meanings, inspect the original execution or establish independent replication. The fourfold repetition, prefix count and equality of collapsed conditions rely on the prior record audit. The scripts share many dependencies and supply no population error bars.
