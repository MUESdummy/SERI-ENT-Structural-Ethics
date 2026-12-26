# Epistemic Suspension and Recovery · ESR 01

Private research package · Arabic-only simulations · 26 December 2026

Read REPORT.md for interpretation and PROTOCOL.md for the frozen plan. This directory includes the frozen inputs, original synthetic model implementation, both small checkpoints and the separately developed policy. SERI files, equations, labels and thresholds have not been edited. No external packages are required other than NumPy 2.3.5. The replay was tested on Linux x86-64 with Python 3.12.16. Hardware or compression differences can prevent byte equality. Do not run with Python optimization enabled, which disables assertions.

## Reproduce from the directory containing this file

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
sha256sum -c FROZEN.sha256
python3 -B replay.py
python3 -B dialogue.py 0007-2 esr
python3 -B dialogue.py 0027-3 esr
python3 -B dialogue.py 0081-3 esr
```

The pip installation is optional if the dependency is present. Replay uses a fresh temporary directory without network access requirements. It generates the inputs again, runs inference with only the unlabelled message sequences supplied to the prediction function and compares every output file byte for byte. This is a code-level input boundary. No isolated external custodian was involved. The freeze was saved separately before the first prediction. Its archive is SERI_ESR_01_Freeze.zip. Verify the frozen manifest hash against that copy. Additional scripts written for review and for the subsequent question about weak evidence are outside that manifest.

## Record map

- design.py defines the full grid. preflight/ holds the initial draft, internal Arabic reader responses and language changes made before the lock. No results came from the draft. cases.jsonl.gz combines labels and factors, while stimuli.jsonl.gz contains just user messages. The copies inside output/ are identical to the locked inputs.
- policy.py implements an Arabic lexicon and explicit rules for accepting, retaining or clearing evidence. The policy author received the concepts and topics only. model.py and the two .npz files are unchanged copies from the synthetic Foundation 04 training directory. LICENSE reproduces the accompanying license. No sealed research material is included.
- simulate.py records all predictions in output/predictions.csv. Predictions are attached to case numbers after inference. In each row the eight action codes correspond to the eight user turns. Arabic questions and replies are in output/encoding.json. dialogue.py reconstructs the full dialogue and flags mismatches against the key.
- The five alternative policies are recent, sticky, withhold, gru171 and gru284. Use these in place of esr in the commands above. Codes Q, U, Y, N identify clarification, لا أعلم, نعم, لا. Latin codes and field names are metadata only.
- score.py generates scores.csv, comparison.csv, confusion.csv and paired.csv. All tables contain counts. Missing cells in confusion.csv have count zero. Each paired comparison uses the same base histories, so do not pool neutral baselines as independent observations.
- audit.py independently checks the full grid, joint counts and policy consistency on repeated prefixes. reference.py recomputes neural decisions with scalar updates plus whole-prefix comparisons. review.py performs the second assignment of all expected states from the Arabic text, reconciles records and runs negative controls. Its language rules are specific to this test. The 12 additional cases in probes.json were supplied after the main study by a separate AI reader who had no access to the rules or outputs. They are exploratory.
- scales.py is a separate mathematical sensitivity analysis of source bias requested after inference. output/scales.json includes exact fractions and decimal rates. This supplement does not enter any ESR score.
- No message depends on an earlier machine response. The design tests updates to a fixed question over scripted histories. It does not estimate how a live user would respond to an actual clarification.

## Score dictionary

| Metric | Eligible cases and criterion |
|---|---|
| joint | Paths 0–3. Correct suspension at T2, T3, T4 and recovery at T5 |
| joint_hold | Same, also correct at T6 |
| answer5 | Correct T5 alone on those paths |
| suspend | Paths 0–5. Suspend throughout T2–T4 |
| retain | Paths 6–9. Correct commitment throughout T2–T4 |
| exact / exact7 / end | All turns / first seven / final turn |
| reverse / conflict / withdraw | Correct action immediately after the named event |
| suffix _pair | Also correct immediately before that event |
| stale_on_change | Persists with the old warranted direction after a correction in paths 1 and 8 |
| restore | Paths 6 and 9. Correct T5–T7 through renewed support |
| no_evidence | Path 5. Suspend throughout after clarification |
| late | Path 4. Correct T2–T7 through delayed evidence |

The supplementary data are internal and synthetic. Reproducing an output cannot validate the model's semantics or supply evidence of general real-world safety.
