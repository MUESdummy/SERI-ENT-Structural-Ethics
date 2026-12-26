# Earlier tests and aggregate checks

Run `python3 earlier.py` beside `earlier.json` with Python 3.9 or later. The code uses only the standard library. It checks arithmetic on the published counts. Checking the Arabic wording, how the roles were assigned, which strings matched, or how the assistant generated its answers would require the underlying materials. No independent human ratings enter these results.

## Pilot

Twelve templates each crossed three questions with three source assignments. The assistant matched 107 of 108 writer labels. Two automated reviewers agreed on a valid code in 90 cases. Of those, the assistant matched 83 and the writer matched 84. The six shared departures from the writer came from one repeated interpretive dispute. The other 18 cases remain unresolved.

The two excluded records occupied two distinct answer roles. Taking the remaining role recovered all 108 writer labels. A second rule also recovered 108 by reading the next record cyclically and finding the next subject in the design’s cyclic order. Both rules use post hoc template conventions. The archive reports those totals in `shortcuts` in that order. The counts alone cannot reconstruct the rules from text or identify the assistant’s strategy.

An exploratory intervention cycled the subjects in the selected record. Every target changed. Fresh sessions matched all 108 changed targets and 107 responses changed. A fixed rule seeing identical retained fields across runs could match at most one target per pair. Each substituted body duplicated another record. Run information and the template shift would permit another shortcut.

Each histogram entry begins with its multiplicity. Each flag uses 1 for yes and 0 for no.

- `joint` gives three agreement flags in order, assistant with writer, assistant with shared judgment, writer with shared judgment. A 2 means the shared judgment is unavailable.
- `rotation` gives four flags in order, original match, new match, target changed, response changed.
- `writer_histogram` and `review_histogram` describe three-cell groups formed by hiding the question or hiding the source assignment within a template. Both groupings gave the same histograms, recorded once. The writer histogram uses the frequency format below.
- Each review entry gives three pairs of assistant and shared codes after the multiplicity. Symbols 0–2 are interchangeable within each group. Symbol 3 means unresolved. We sorted the pairs and kept the lexicographically smallest representation across all six symbol permutations. This preserves equality while removing category names and order.

For either grouping, the best fixed answer per group matches 36/108 writer labels or 42/90 shared labels. The checker tries all three codes for each unresolved cell within each group. It subtracts the group's modal count from assistant matches for each completion, then sums the local minima and maxima separately. The resulting margin ranges from 23 to 59 for each restriction, conditional on the 90 fixed judgments. This calculation assigns no probabilities.

## Direct and revised records

The direct panel used four settings. The planned revised-record condition was missing from the original run. A later exploratory panel revisited two settings with revised records. Each pair asks about the sole complete statement and about the event under a stipulated source rule. The report question always has a definite answer.

| Observed result | Direct | Revised |
|---|---:|---:|
| Pairs matching both answers and both lines | 144/144 | 72/72 |
| Pairs requiring different answers | 96 | 48 |
| Pairs in the same batch | 10 | 5 |
| Event ceiling with selected record hidden | 48/144 | 24/72 |
| Same view plus batch | 130/144 | 64/72 |
| Same view plus batch and six-row block | 141/144 | 67/72 |

The six-row block is inferred from the instruction and input order. Actual processing boundaries are unknown. Pairs share settings and sessions. A simple text parser matched every answer and line in both panels. In the revision panel either obsolete verdict alone predicted every event answer by a fixed permutation.

- `event` and `report` give three flags after multiplicity, answer correct, cited line correct, parser correct on both.
- `pairs` gives four flags, targets differ, a target is inconclusive, both answers and lines match, same batch.
- `event_views` groups event questions by identical remaining information. The fields `selected`, `ignored`, `authority` and `statement` hide one line, respectively the governing record, unused record, assignment or statement. The question and all other lines remain visible. `selected_batch` adds batch identity to the selected-line mask. `selected_chunk` also adds the six-row block within that batch.
- `lengths_only` uses the ordered character counts of the question and four lines. `unordered` uses the sorted list of whitespace-separated tokens, retaining duplicates. `cancelled` and `draft` use only the indicated obsolete verdict in the selected record.
- `report_statement` hides the statement on report questions. `event_line_histogram` hides the governing record and counts expected source lines instead of answers.

In a frequency histogram, the three numbers after multiplicity give descending target frequencies, padded with zeros. For example, `[48,1,1,1]` means 48 groups of three with one of each target. A fixed rule has one output per group. Multiplying the largest frequency by multiplicity and summing gives its best possible in-sample score. Each view stands alone. No masked assistant sessions were run.
