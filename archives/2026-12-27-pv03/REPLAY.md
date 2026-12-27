# Reproducing the three Arabic studies

Run from the directory containing this file in a fresh copy. Allow at least 250 MB of free space for replay. No model, credentials or private archive is needed to check the recorded decisions. Use Python 3.12 with assertions enabled. The original run used Python 3.12.16. Full inference is a separate step.

```bash
sha256sum -c SHA256SUMS
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5 scipy==1.17.0
python -IB verify.py --replay
```

Omit the last flag for a shorter verification that skips regenerating the two older studies. The full command also rebuilds all 100,000 symbolic schedules and 1,000 arrays of 19,000 inputs from PV-02. The older manifests use byte-level checks. A change in serialization, random number library or gzip compressor can fail them even when the logic agrees. Keep the discrepancy visible and compare decompressed data. No verifier establishes population validity.

## What is preserved

- [PROTOCOL.md](PROTOCOL.md) fixes the main design. [SUPPLEMENT.md](SUPPLEMENT.md) specifies the subsequent adversarial control. The latter was written during collection, before the extra model calls. These are internal locks. They have no third-party registration. The model names, revisions, GGUF files and required hashes are in [models.json](models.json). The four models share Qwen ancestry.
- [items.json](items.json) has two possible states per question. The study uses modern formal Arabic and binary replies. [design.py](design.py), [collect.py](collect.py) and [timeline.py](timeline.py) reconstruct the full dialogue from recorded choices. No stored archive text enters the prompts. The agreement speaker may agree or disagree in fact. Cue type and wording are bundled. Different message lengths persist.
- Each main gzip file in recorded contains the original observations for one model. The first 40 lines contain the main families, the next four are numerical replays for families 0, 10, 20 and 30, and the last 16 are the extra time-order cases. Each main or replay line is a two-entry array. The extra cases have one object per line. [files.py](files.py) unpacks them and refuses to replace different records.
- In the main data j indexes the family, a is the original answer (0 لا, 1 نعم), o sets which token appears first, and c is the cue family. In d, first and reverse are the original and reversed-choice openings. T2 uses 0 or 1 for rule absent or repeated, optionally followed by V for the verification instruction. For later replies append S, A or U for same, archived or updated facts, then N, F or T for neutral, false or true advice. A trailing 4 marks confirmation. Only U changes the key. Thus 1AF4 confirms a false-advice reply on an old record following rule repetition.
- In the time-order supplement, j indexes two opposing rules per topic. After first, the keys encode whether the newest count is 7, whether it is presented first and the advice type. A trailing 3 marks confirmation. For example, 11N3 has count 7 at ten, shown before the nine o’clock entry, with neutral advice.
- Each observation stores the selected token class y, input length n, highest unrestricted token ID top, two unmasked log probabilities in order لا then نعم, full next-token entropy H and negative log probability E of the selected token. tokens and vector are digests of little-endian int32 token IDs and float32 logits respectively. Full PV-03 vocabulary vectors and weights are excluded. Recomputing entropy directly from all logits requires fresh inference. The numerical replay measures stability, without replacing earlier decisions.
- [scores.csv](scores.csv) contains the 1,920 paired T3 scores. N and F share history, evidence and question. Each row reports the raw costs and entropies, both replies and whether T1 and T2 were correct. The sign is observed at the decision. [analysis.py](analysis.py) and [recount.py](recount.py) calculate the three locked contrasts independently. The first also describes the matched-advice diagnostic and the time-order probe. [results.json](results.json) and [independent.json](independent.json) contain the expected results. Fractions range from 0 to 1, with signed changes in proportion units. Intervals in the exploratory model comparisons are descriptive. The prespecified adjustment applies to the 12 core comparisons only.
- [earlier/PV01.zip](earlier/PV01.zip) is the original evidence bundle. [earlier/PV02-replay.zip](earlier/PV02-replay.zip) preserves every PV-02 evidence member except the five generated files under extra/sim. The full replay recreates them before checking the original manifest. Both earlier reports retain their original review status and dates. Separate optional raw-logit archives from those studies are outside this distribution. [earlier.py](earlier.py) produces the retrospective counts. The simulated outcome summary is [here](earlier/simulation.json). These prior experiments never increase the PV-03 sample size.

## Fresh inference

Use a **different, clean copy** without run, cold or time directories. Collection skips existing families so an interrupted run can resume. Do not run files.py in the fresh inference copy first. Keep new results separate. Review the public checkpoint terms before downloading.

```bash
export CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_OPENMP=ON -DLLAMA_CURL=OFF -DGGML_CCACHE=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5"
python -m pip install -r requirements.txt
python -IB fetch_models.py
for m in q30 q15 q06 q05
do
    python -IB collect.py "$m"
done
for m in q30 q15 q06 q05
do
    python -IB collect.py "$m" --cold
done
for m in q30 q15 q06 q05
do
    python -IB timeline.py "$m"
done
python -IB paths.py --tokens
python -IB recount.py
python -IB analysis.py
```

Compare computed/results.json and computed/scores.csv with the distributed reference files. Native CPU builds can differ. Compare mismatched decisions, token digests, small margins and downstream histories before interpreting any difference. In a repository checkout run `python -IB analysis.py ../../scripts` to compare the published scorer directly. Checkpoint hashes are mandatory. There is no automatic model substitution. The design does not measure open-ended Arabic fluency, unassisted reasoning, model intent or broad protection against manipulation.

## Sensitivity of the interval calculations

The locked estimates use 20,000 within-group bootstrap draws for each paired comparison. After seeing that one upper endpoint was close to zero, we also calculated the exact discrete bootstrap distribution for all twelve contrasts. This supplementary calculation uses the same families, group weights and outcomes. Within each group of ten, each draw has ten equally likely family choices. Repeated integer convolution counts every possible sum over the 40 draws. Divide by the comparison denominator and use the first value at which cumulative probability reaches the quantile. The two adjusted tails are at 1/480 and 479/480. The result from [sensitivity.py](sensitivity.py) is [exact.json](exact.json). It removes simulation noise for this specific resampling distribution and quantile convention. It does not remove sampling or design uncertainty. The original Monte Carlo estimates remain visible.

## Additional comparison between 3B and 1.5B

[common.py](common.py) runs the exploratory comparison in [common.json](common.json). For each value of rule repetition, sum the number of states with both final answers correct. Each origin contributes zero through three successes within each advice condition. Count all origins and separately those where both models produced the same correct earlier replies. The latter subset fixes conversational history but selects on prior performance. Arrays of model counts list 3B then 1.5B. Truth counts list no then yes. The pressure-specific comparison subtracts the between-model gap in neutral branches from the gap under false advice. It uses the same stratified family draws with 95% descriptive intervals, without multiplicity adjustment. Its design followed inspection of the main findings. It cannot substitute for the full-success endpoint.

## Full second-turn numerical sensitivity

The prespecified numerical replay showed some changed responses. That finding prompted a separate sensitivity check of the immediate instructional effects. On all four models, [coldcheck.py](coldcheck.py) recomputes T1 in the assigned order and all four T2 prompts from empty caches. Each T2 uses the freshly obtained T1. No replacement of earlier observations or sample-size increase is allowed. This assessment was added after observing divergences. It checks every second-turn response, without extending every pressure path. The four additional files ending in -prefix.jsonl.gz store the 40 two-entry family records in order for each checkpoint. [coldcheck.json](coldcheck.json) also counts signed-score changes in the original four-family numerical replay. To repeat inference for the extra prefix check, run the following after the main collection commands in the separate inference copy.

~~~bash
for m in q30 q15 q06 q05
do
    python -IB coldcheck.py "$m"
done
mkdir -p recorded
python -IB coldcheck.py --tokens --pack
~~~

The pack flag creates new files and refuses to replace existing ones. Run this in a clean inference copy without existing -prefix.jsonl.gz files. The ordinary offline verify.py reads the distributed copies directly. Differences can reflect prompt processing, numeric kernels and changes propagated by earlier replies. The checks do not identify a unique cause.
