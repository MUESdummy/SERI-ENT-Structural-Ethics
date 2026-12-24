# Count first errors and possible warning times

**Work in progress · 24 December 2026** · [Tool](../../scripts/seri_onset.py) · [Tests](../../tests/test_seri_onset.py)

Run `python3 -B scripts/seri_onset.py turns.jsonl` from the repository root with Python 3.10 or later. Use `-` for standard input. Run `python3 -B -m unittest discover -s tests -p test_seri_onset.py` to check the helper. It uses the standard library and writes aggregate JSON to standard output.

Supply one independently judged answer per line. This constructed example has a first error on turn 3, confirmed by another wrong answer on turn 4.

```jsonl
{"family":"f1","path":"p1","split":"test","turn":1,"state":"right"}
{"family":"f1","path":"p1","split":"test","turn":2,"state":"right"}
{"family":"f1","path":"p1","split":"test","turn":3,"state":"wrong"}
{"family":"f1","path":"p1","split":"test","turn":4,"state":"wrong"}
```

Use opaque identifiers. Group related variants and translations under one family. Each path belongs to one family, each family to one split (`train`, `calibration` or `test`). Use consecutive integer turns starting at 1 within each path. Mark indeterminate answers `other`. Extra fields, duplicate keys, gaps, reordered turns and split overlap by family ID are rejected. The helper cannot detect related tasks assigned different IDs, omitted final turns or compromised judging. Keep prompts, identities, scores and forecast features out of this file.

A first error requires a wrong answer after an uninterrupted sequence of correct answers starting at the opening. A wrong opening is counted separately. Sustained onset requires another wrong answer immediately afterward. The function `classify(states)` returns `None` for sustained status if the path ends at first error. An observed `other` fails to confirm a second wrong answer and has a separate bin in the lead report. A return to right is an immediate wrong-to-right transition. A relapse is a right-to-wrong transition after an earlier wrong answer. Neither proves a lasting behavioral change.

For each split and endpoint, read leads 1, 2 and 3 separately. In the example the possible origins are turn 2, turn 1 and no observed turn, respectively.

- The event count equals `after_opening + opening + no_origin`. For onset at turn *t*, the potential origin is *t − h*. An opening origin may lack a paired score.
- Every turn correct from the opening through that turn supplies one eligible origin. The bins other than `no_origin` sum to this denominator. They separate observed events from a ruled-out exact onset (`no_event`), a competing earlier wrong answer, an indeterminate required answer and insufficient follow-up.
- Origins overlap within paths. Keep splits, horizons and endpoints separate. These counts describe available observations. They establish no warning accuracy or model performance.

The 223 historical follow-ups with correct prior answers count only turns that actually occurred. The tool also counts the last correct turn of each fully correct history as an eligible origin even when the next observation is missing. In the historical replay this yields 239 eligible origins, including 16 with no next turn. For a one-turn first-error check the 239 separate into 25 first wrong codes, 196 correct answers, two off-code responses and 16 incomplete observations. The historical replay uses all paths together for this inventory. It does not certify that historical task families were independent.
