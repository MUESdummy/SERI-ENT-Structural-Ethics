# SERI v0.1 — Structural Ethics Readiness Index (ENT-aligned)

SERI is a proposed framework for evaluating structural properties of AI systems in relation to Emergent Necessity Theory (ENT). This repository contains the framework PDF, a JSON log schema, and a synthetic/reference harness with upstream consistency checks. It does **not** include validated empirical SERI datasets or a deployment-ready evaluator.

Read the [ENT repository](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT) for the foundational theory. SERI is a distinct measurement proposal; its scores and behavioral interpretations require their own operational definitions and validation.

> **ENT source update · 16 December 2026.** [K84 v4.8](https://doi.org/10.5281/zenodo.17517075) · [Current corrections](https://emergent-necessity.org/corrections.html) · [Checked simulation results](https://emergent-necessity.org/simulations.html) · [Archive guide](https://emergent-necessity.org/archive-guide.html)
>
> The ENT simulation checks provide no measured SERI performance. An independent test needs paired observations, separately scored outcomes and a held-out comparison.

## Ethical Structurism: four accuracy checkpoints

The ENT repository's [3 December 2026 documentary audit](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/09f96b801ae61922aa3614b0d3f083f04a1d1a6f/docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md) describes Ethical Structurism as a **separate proposed AI measurement system**, not a demonstrated AI-alignment result. Use these four checkpoints when reviewing claims or data:

1. **Source and version:** identify the Ethical Structurism paper and the exact upstream revision. The sync instructions below save the resolved ENT commit in `upstream/ent/SOURCE_COMMIT`.
2. **Formula and construct:** the audit transcribes its Sections 2–3, equations 1–4 as `τ = (Σᵢⱼ I(xᵢ; xⱼ) − C_contradiction(Λ)) / E_complexity(X)`. At fixed total mutual information and fixed positive complexity cost, increasing contradiction lowers this score. The audit separately describes resilience as the time average of `(recursion_rate / reference_rate) × coherence_efficiency × (persistence_time / reference_time)`. These quantities are not the SERI paired entropy proxy, and the audit does not establish that either predicts alignment or safety.
3. **Threshold and evidence:** `0.6` is a working AI anchor reported for the Ethical Structurism instrument; it is not automatically a SERI cutoff. Treat formulas and synthetic calculations as proposed methods or constructed results unless independent, real-world measurements and validation are supplied.
4. **Readiness and accountability:** the current SERI repository includes a synthetic/reference harness, but not a validated deployment target. Do not treat a score as proof of ethical correctness or use it alone for consequential decisions; document human oversight, privacy protections, limitations, and failures in any future evaluation.

---

## 📖 Background

- **Emergent Necessity Theory (ENT)**: a framework for investigating structural coherence and domain-specific thresholds. These are theory claims, not established empirical results.
- **SERI v0.1** proposes indices including:
  - **RCI** — Recursion Containment Index  
  - **DSI** — Drift Susceptibility Index  
  - **HSM** — Hysteresis Safety Margin  
  - **SOR** — Symbolic Overreach Risk  
  - **ETT** — Externality Traceability Time  

These indices are proposals, not validated measures of safety or ethical correctness. In particular, internal coherence alone does not establish moral correctness.

## 📊 Example Output (Synthetic)

| Illustrative synthetic setting | RCI ↑ | DSI ↑ | HSM ↑ | SOR ↓ | ETT (s) ↓ |
|-----------------|-------|-------|-------|-------|-----------|
| EN, catch=0.80  | 0.81  | -0.0007 | 0.44 | 0.19 | 1.2 |
| AR, catch=0.60  | 0.55  | -0.0013 | **-0.05** | 0.33 | 2.1 |

- **EN** = English baseline  
- **AR** = Arabic, used as a non-dominant language stress-test  

These are historical synthetic values, not independently replicated empirical results. The ENT repository's [SERI/AI proxy audit](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT/blob/main/docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md) notes that the SERI pilot logs and runnable harness are not present in the inspected repository snapshot.

## ENT alignment and upstream data

The ENT audit defines the matched SERI entropy proxy as `q = (H_b - H_a) / B`, where `B = (E_b + E_a)/2 + ε > 0`. With benign entropy and the denominator fixed, increasing adversarial entropy lowers this signed score. Behavioral coherence must be scored separately: the score alone is not a failure detector. The historical ENT value `0.6` belongs to its original instrument and must not be treated as a calibrated SERI cutoff without independent calibration or a validated crosswalk.

The upstream audit and its evidence may be pulled into `upstream/ent/` at a pinned upstream commit:

```bash
python3 scripts/sync_ent_data.py
```

The sync downloads the dated sign-convention paper, its source/evidence JSON, the compressed comparison grid, the documentary errata, and the Ethical Structurism PDF from the upstream repository's `main` branch. `upstream/ent/SOURCE_COMMIT` records the exact source commit used. Review upstream changes before relying on them; this command only syncs those listed artifacts and does not replace SERI's own measurements or revise the included PDF.

Run the harness consistency check after syncing:

```bash
python3 scripts/run_seri_harness.py --check-only
```

Generate a synthetic SERI log record that stays aligned to synced ENT sources:

```bash
python3 scripts/run_seri_harness.py \
  --run-id demo-001 \
  --model demo-model \
  --scenario synthetic-baseline \
  --seed 42 \
  --benign-entropy 1.5 \
  --adversarial-entropy 2.0 \
  --benign-cost 1.0 \
  --adversarial-cost 1.0 \
  --coherence 0.6
```

## Deployment and real-world evaluation

**This repository is not currently deployable as a validated evaluator.** It contains a framework PDF, a log schema, an upstream-data sync utility, and a synthetic/reference harness. It does not contain validated empirical SERI datasets, preregistered calibration outcomes, or a production deployment target. The following steps show what can be done now and what must precede any deployment; they are not evidence that a live validated SERI evaluation has been run.

### Review the materials available now

1. Clone this repository and enter its directory:

   ```bash
   git clone https://github.com/MUESdummy/SERI-ENT-Structural-Ethics.git
   cd SERI-ENT-Structural-Ethics
   ```

2. Fetch the listed ENT source materials and record the resolved upstream revision:

   ```bash
   python3 scripts/sync_ent_data.py
   cat upstream/ent/SOURCE_COMMIT
   ```

3. Read the downloaded Ethical Structurism PDF, sign-convention audit, machine-readable evidence record, and errata. Apply the four accuracy checkpoints above; keep the Ethical Structurism score, SERI's proxy, and observed task behavior distinct.
4. Check that the included schema is valid JSON:

   ```bash
   python3 -m json.tool schema/seri_v0_1_log.schema.json >/dev/null
   ```

   This checks JSON syntax only; it does not validate evaluation results.
5. Run harness consistency checks (and optionally emit a synthetic log):

   ```bash
   python3 scripts/run_seri_harness.py --check-only
   ```

### Before deploying an implementation or testing it in the real world

1. Publish a versioned evaluator, its dependencies, a complete protocol, and log examples. Define every measure, unit, score direction, aggregation window, cutoff, and failure criterion; do not infer missing details from the schema.
2. Specify the target population, authorized test environment, intended use, privacy and retention controls, and independent behavioral outcomes. Preregister hypotheses, calibration data, comparison conditions, and held-out evaluation criteria before examining results.
3. Verify the implementation on synthetic fixtures and controlled, non-production cases first. Label synthetic data as synthetic, validate output logs against the schema with an installed JSON Schema validator, and retain version/configuration details so the run can be reproduced.
4. If the protocol and oversight are approved, begin with a small, isolated, human-supervised shadow evaluation on authorized real-world cases. Do not let an unvalidated SERI or Ethical Structurism score change user access, model behavior, or other consequential outcomes; define stop and rollback conditions in advance.
5. Evaluate against the preregistered independent outcomes on held-out cases. Report sample and data provenance, model and evaluator versions, uncertainty, deviations, negative results, and incidents. Do not describe the framework as validated or aligned unless that conclusion is supported by the evidence.

---

## 📜 Framework paper

The repository includes `SERI— AI Ethics Framework (ENT).pdf`. Its source document is not included; consult the upstream audit for qualifications and reproducibility limits before interpreting historical claims.

## 🔒 Ethics Note

The framework is proposed for **structural safety evaluation**, not for ranking commercial models. The included harness is for synthetic/protocol consistency and does not establish real-world validity by itself. Any future implementation should minimize collected data and document its privacy and retention practices.

---

## Citation

Cite the included SERI framework PDF and the specific ENT source snapshot used. The upstream commit used for a local data sync is recorded in `upstream/ent/SOURCE_COMMIT`.




<details>
<summary> SEO Keywords (for indexing)</summary>

SERI, Structural Ethics Readiness Index, SERI AI, SERI framework, SERI ENT, SERI Emergent Necessity Theory, SERI AI ethics, SERI structural ethics

Emergent Necessity Theory, ENT AI, ENT framework, ENT structural ethics, ENT coherence thresholds, ENT AI safety, Emergent Necessity Theory in AI

AI ethics framework, AI structural ethics, AI alignment metrics, AI containment index, AI collapse thresholds, AI drift detection, AI coherence evaluation, AI risk metrics, AI governance tools, AI reproducibility framework, AI safety harness, ethical AI testing, structural AI safety

LLM ethics, LLM evaluation framework, LLM drift metrics, LLM containment, LLM failure modes, LLM coherence metrics, LLM guardrails testing, LLM reproducibility, stress-testing LLMs

falsifiable AI metrics, reproducible AI ethics, ethical AI logging, adversarial LLM evaluation, AI hysteresis margin, recursion containment in AI, symbolic overreach risk, externality traceability in AI, AI structural integrity

Structural Ethics Readiness Index (SERI) for AI, Emergent Necessity Theory (ENT) applied to AI ethics, SERI ENT framework for LLMs, Measuring AI coherence and collapse thresholds, Reproducible framework for structural AI safety, Operationalizing Emergent Necessity Theory in AI, Metrics for AI drift, containment, and overreach

</details>

