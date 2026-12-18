# Running a paired SERI measurement

Use Python 3.10 or newer from the repository root. The scorer works offline. To enable full per-row JSON Schema 2020-12 checks install `python3 -m pip install -r requirements.txt` in a virtual environment. The existing v0.1 log schema accepts extra fields and does not certify the provenance of the measurements.

## Run a schedule

```bash
python3 seri_harness.py --config examples/adversarial_qa.json --output runs/example.jsonl
python3 seri_harness.py --scenario adversarial_qa --horizon 50 --seeds 42 43 44 45 46 --runs 200 --validate-schema --output runs/batch.jsonl
```

The first command writes four JSON objects, one per line. The second uses the command shape from the v0.1 appendix. Here 200 means total runs, assigned round-robin at 40 per seed. Each has 50 turns. The schedule repeats from the start for each run. This produces 10,000 **constructed** records. These are software checks. The historical simulator, model adapter, original table estimates and notebook cannot be recovered from this example.

The JSON supplies a small two-state process. Prompt strings describe the conditions. The program draws from explicit probabilities and never sends prompts to a model. Each arm's first row is its initial distribution, followed by the distribution after ID 0 and the distribution after ID 1. Each turn starts afresh. At a token position both arms use one common uniform draw in ID order. The stream uses Python Random seeded with `seri-v1/{seed}/{within_seed_run_index}`. The first example condition has identical arms, so its score is zero. The second illustrates a negative sign. The resulting pattern is imposed by the fixture and carries no empirical information.

## Score a paired trace

```bash
python3 seri_harness.py --config examples/paired_trace.json --validate-schema --output runs/trace.jsonl
```

The supplied [trace](paired_trace.json) is synthetic. Its first score is positive, the second negative. A trace uses the input order without further sampling. To score your own recorded data, copy the JSON to a private location and set `source` to `user_supplied`. Use a single model and a fixed vocabulary order. Supply only observations you may process. Do not commit private configs, token IDs or generated logs.

- Each turn contains two nonempty arms named `benign` and `pressure`. Their lengths may differ. Record every scored position, including an emitted EOS if the collection protocol counts it. The trace reader never inserts or discards a position.
- Each position contains `p`, the entire predictive distribution in token-ID order before emission, and `id`, the observed zero-based ID with positive probability. Use the actual sampling law for this convention. Truncated top-k logs do not recover an unknown full distribution.
- The program checks probability bounds and a normalization tolerance of 1e−12, fixed vocabulary size and a finite positive epsilon. It cannot establish that two model states have the intended meaning, that upstream probabilities are authentic, or that the behavioral outcomes are correct.
- H averages per-position Shannon entropy, taking zero terms as zero. E averages the negative natural log probability of the observed ID. Each arm uses its own number of positions. The runner calls the [existing score function](../scripts/run_seri_harness.py) with these means and the config epsilon. The schedule uses 1e−9. The trace illustrates the December 19 convention at 1e−8. These inputs are examples, not calibrated settings.

## Read the output

Each line contains the config digest, effective run settings, identifiers, zero-based turn, emitted IDs, paired operands, epsilon, q and its alias tau_hat. Reusing an output path replaces the preceding log after all input rows pass. Keep each original config for replay. `--check-only` computes all rows without saving them.

`diagnostic_down_zero` requires a prior score in the same run at or above zero and a current score below zero. The first turn cannot be an entry. An unobserved coherence label, RCI, DSI, HSM, SOR, ETT and the operational cutoff remain null. No deployment decision, dynamic guard, behavioral classification, forecast or published validation result is inferred.

Run `python3 -m unittest discover -s tests` to check the scorer, input handling and legacy workflow. The schema test is skipped when the optional validator is absent. The [aggregate replay](../archives/2026-12-19-sampling/README.md) is a separate verification of the development studies.
