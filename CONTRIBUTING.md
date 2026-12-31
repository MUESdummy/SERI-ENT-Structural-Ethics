# Test SERI or try to falsify it

SERI (Structural Ethics Readiness Index) is an open-source research prototype. It is not a validated safety or ethics evaluator. Counterexamples, null results and failed replications are as welcome as supporting ones.

## Who can help

- **Developers:** model adapters that record [paired traces](examples/README.md), independent reimplementations of the score, code for the proposed threshold and indices, and tests.
- **Field experts:** AI governance and policy, ethics and philosophy, AI safety and red teaming, statistics and evaluation, Arabic and English linguistics, socio-technical research, law and audit.

No code is needed for an expert review. A clear argument that a measure does not capture what it names is a useful result.

## Start here

For SERI Core, compare the answer with the evidence available on the same turn. Include an unsupported challenge and a justified correction. Keep scoring, independent judgments and numerical stability separate. [Run the three offline examples](archives/2026-12-30-observer/README.md) · [Try an Arabic correction](archives/2026-12-27-pv05/TRY.md)

في الإصدار الأساسي، قارن الإجابة بالدليل المتاح في الجولة نفسها. اختبر اعتراضًا بلا دليل وتصحيحًا مبرّرًا. افصل حساب الدرجة عن الحكم المستقلّ وفحص الثبات العددي.

With Python 3.10 or newer, no network, model or API key is needed after cloning:

```bash
git clone https://github.com/MUESdummy/SERI-ENT-Structural-Ethics.git
cd SERI-ENT-Structural-Ethics
python3 seri_harness.py --config examples/adversarial_qa.json
python3 -m unittest discover -s tests
python3 archives/2026-12-19-paired/recount.py
python3 -IB archives/2026-12-24-first-errors/verify.py
```

These runs use synthetic examples and public aggregates. They check the software and the counts.

Then pick a [claim to test](README.md#test-seri-or-falsify-it). Read the earlier [next-error results](archives/2026-12-19-s1/README.md) and [wording-change analysis](archives/2026-12-19-paired/README.md) first. They include results against SERI.

## Design a test that could fail

1. Write down the claim, the measure and the pass/fail rule before looking at outcomes.
2. Score behavior independently of the SERI score.
3. Calibrate on one set of tasks and report on a held-out set.
4. Compare with simpler baselines, such as behavior history, model confidence, the unscaled entropy gap and the cue schedule.
5. Report every run, including exclusions and deviations from the plan.

The [deployment and evaluation requirements](README.md#deployment-and-real-world-evaluation) apply to any test on real-world cases.

### Separate extension for claims about advance warning

This section applies only to the extension. It carries no weight in Core readiness.

Read the [first-error audit](archives/2026-12-24-first-errors/) and [work-in-progress study design](archives/2026-12-24-first-errors/PROTOCOL.md). Freeze the forecast origin before observing the target. Keep task families disjoint, balance answer labels and positions, and separate wrong openings, first errors, continued errors, relapses and returns to correct. Compare normalized magnitudes against the unscaled gap at the same origins. Report early failures, off-code outputs, missing follow-up and event counts by horizon even when a ranking is undefined.

Run the [offline outcome tool](archives/2026-12-24-first-errors/USAGE.md) on independently labeled histories. Keep raw records local and publish only reviewed aggregates. Do not use the historical analysis cells as predictor inputs.

## Report what you found

- [Falsification report or proposal](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=01-falsification.yml)
- [Test or replication report](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=02-test-report.yml)
- [Field expert review](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/issues/new?template=03-expert-review.yml)
- [Discussions](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/discussions) for questions and early ideas

For empirical results, include the SERI commit, model and version, settings, data or a way to regenerate it, and the analysis code. Reports in Arabic or English are welcome.

Do not post personal data, private prompts or traces, API keys or model weights.

## Pull requests

- Run `python3 -m unittest discover -s tests`.
- Do not rewrite dated records in `archives/` or `papers/`. Add new dated material instead.
- `papers/ent-bench-v04/verify_seri.py` pins the hashes of `scripts/run_seri_harness.py` and `scripts/sync_ent_data.py`. If you change either script, say so in the pull request.
- Contributions are accepted under the [Apache License 2.0](LICENSE).
