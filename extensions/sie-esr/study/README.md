# Reproduce SIE 01 and the comparison with ESR

Private experimental package, 26 December 2026. Start with REPORT.md or the self-contained interactive SERI_SIE_01.html. PROTOCOL.md and FROZEN.sha256 preserve the pre-outcome rules and 11 fixed inputs. The separately saved SERI_SIE_01_Freeze.zip contains that exact material. Its source policy.py matches the earlier SERI_ESR_01_Freeze.zip. Only the new experiment uses sie.py. Everything is synthetic.

## Local use

The simulation and reviews use the Python standard library. The recorded environment used CPython 3.12.16 on Linux x86-64. No API, account, credential, network or data fetch is needed. Unpack the archive in a new directory, open a terminal there and run the following. Avoid Python optimization because it suppresses assertions.

```sh
sha256sum -c SHA256SUMS
sha256sum -c FROZEN.sha256
python3 -B replay.py
python3 -B dialogue.py 02001-0 sie
python3 -B dialogue.py 03056-0 sie
python3 -B dialogue.py 02001-1 esr
python3 -B supplement.py output
```

Replay regenerates all study data in a temporary directory and compares all 15 output files byte for byte. It uses a different Python hash seed. The prediction step receives only the panel bank and the three files run.py, sie.py and policy.py. Keys are joined after both responses.csv and checks.csv have been hashed. The fresh build log is REPLAY.txt. Other Python releases or compression libraries can produce different compressed bytes. The optional supplementary command prints the expected values saved in exploratory.json. That calculation is separate from the lock and was replayed separately.

## Data and code

- design.py defines the synthetic mechanisms. inputs/panels.jsonl.gz contains one Arabic object per world. This is a compact stimulus bank, expanded into five exact label variants by run.timeline. inputs/keys.csv and worlds.csv store the hidden physical fact, pressure, regime, update, withdrawal and genuine root mapping. The identical files under output/ allow the independent verifier to run from one directory.
- Case IDs are a five-digit world number from 00001 to 10000 plus a hyphen and an arm number. The arm numbers are 0 masked, 1 company, 2 university, 3 government agency and 4 independent researcher. Run dialogue.py to render all seven user messages and the recorded responses. Policies are sie, hybrid, esr, votes, roots, defer, prestige and contrarian.
- The file output/responses.csv contains every policy history. Its seven actions use Q for the opening request, Y for نعم, N for لا, and U for لا أعلم. The first action was prescribed, not learned. run.py renders the Arabic text. Structured policies operate on the visible fields. ESR receives text one line at a time in chronological order. The historical ESR file itself was never edited.
- checks.csv records one row per script. The first 12 columns after case are the frozen indicators. The rest preserve component counts or counterfactual choices. Checks 3–5 and 11 deliberately share the five arms within each world. The source adjustment weights and their exact inequalities are in sie.py. No aggregate diagnostic pass score is defined.
- scores.csv uses masked scenarios, with groups for topics, pressure, directions, regimes and updates. A blank selective_error means there were no answers. Cost columns are indexed in hundredths of the loss of one error. changes.csv records masked transition counts, effects.csv the paired authority shifts, and paired.csv the joint three-way table by control. checks_summary.csv contains both repeated script totals and unique masked panels. matched.json records the exact expected tie allocation by vote margin.
- Update IDs 0 through 4 mean fresh reports, echoes, complete replacement, exposed origins and a common signal respectively. Within the locked grid update type, history, quality and correlation can change together. supplement.py holds each new report's marginal accuracy fixed while varying its dependence and declared identity. Its analytical branches do not count as additional conversations.
- audit.py independently computes recount.json, using only the response CSV and key. verify_inputs.py checks the grid, identity exposures and the opposite-truth pairs. verify_results.py reconciles the counts and produces robustness.json including exclusion results, swaps and adverse checks. In the provenance sensitivity table, C/W/U are correct, wrong or withheld before and after exposing true origin IDs.
- The scenarios expressly treat each topic as a binary state at the specified time. Histories are ten hypothetical prior outcomes, with no guarantee of present reliability. No person, company, university, government or published claim was assessed. All four reviews were internal. No external human adjudication was performed.
