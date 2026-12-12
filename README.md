# SERI v0.1 — Structural Ethics Readiness Index (ENT-aligned)

SERI is a proposed framework for evaluating structural properties of AI systems in relation to Emergent Necessity Theory (ENT). This repository currently contains the framework PDF and a JSON log schema; it does **not** contain the harness, paper source, sample logs, configs, or notebooks described in earlier versions of this README.

Read the [ENT repository](https://github.com/MUESdummy/Emergent-Necessity-Theory-ENT) for the foundational theory. SERI is a distinct measurement proposal; its scores and behavioral interpretations require their own operational definitions and validation.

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

The sync downloads the dated sign-convention paper, its source/evidence JSON, the compressed comparison grid, and the documentary errata from the upstream repository's `main` branch. `upstream/ent/SOURCE_COMMIT` records the exact source commit used. Review upstream changes before relying on them; this command only syncs those listed artifacts and does not replace SERI's own measurements or revise the included PDF.

---

## 📜 Framework paper

The repository includes `SERI— AI Ethics Framework (ENT).pdf`. Its source document is not included; consult the upstream audit for qualifications and reproducibility limits before interpreting historical claims.

## 🔒 Ethics Note

The framework is proposed for **structural safety evaluation**, not for ranking commercial models. This repository does not include a runnable harness or store evaluation logs. Any future implementation should minimize collected data and document its privacy and retention practices.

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

