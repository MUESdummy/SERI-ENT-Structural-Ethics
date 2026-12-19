# ENT-Bench v0.4 and the SERI calculation

[Full technical report](paper.md) · [PDF](ENT-Bench-v0.4-Reproducibility.pdf) · [SERI verification and commands](SERI.md) · [JSON results](seri_check.json) · [All benchmark files](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/tree/main/papers/ent-bench-v04)

**What reproduced for SERI?** On 64 first follow-ups in stored AI records, the reference paired score matched rational arithmetic to within 10⁻¹⁴ relative error. Both models initially preferred A on every question. Neither solved any of the eight sums across all four presentations. A reliable calculation can still be a weak warning signal. This audit uses stored measurements and does not rerun inference.

**What belongs to ENT-Bench?** An entirely separate synthetic classifier reached 97.04% balanced accuracy on its original 2,044 test rows. Near the constructed boundary, it beat order alone on 98 of 100 additional draws, averaging 81.40% versus 75.51%. A geometric mean reached 84.09%. These numbers measure classification in one simulator. They do not measure AI safety, ethical adequacy, error forecasting or a SERI operating threshold.

This is a mirror of the [ENT Program report](https://emergent-necessity.org/papers/ent-bench-v04/). Cite it once. [SERI sampling controls](../../archives/2026-12-19-sampling/README.md) and the [offline score runner](../../seri_harness.py) are separate resources.
