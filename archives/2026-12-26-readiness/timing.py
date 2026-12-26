"""Recompute pilot timing rankings from anonymous family counts, Python 3.9+."""

import csv
import hashlib
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path

RANKS = 'risk surprisal entropy uncertainty gap outside constant change'.split()
STATES = 'case early transient late clean'.split()
METRICS = RANKS + ['hindsight']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(name):
    digests = {
        'inventory.csv': '50c1358d3792a1e736084060bcc8f708cef7bba2332f433c4be682208acfba8e',
        'timing.csv': '597f618b14aede33eafd1e23490f82a5e96fb47d6d39ae5b446cdc32d2d219f7',
    }
    path = Path(__file__).with_name(name)
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    require(hashlib.sha256(raw).hexdigest() == digests[name], 'Changed file ' + name)
    with path.open(encoding='ascii', newline='') as f:
        return [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]


def pairs(rows, lead, metric):
    """Each eligible family contributes k cases and 3-k controls at one rank."""
    field = 'case' + str(lead)
    rank = field if metric == 'hindsight' else metric
    wins = ties = total = 0
    for a in rows:
        for b in rows:
            weight = a[field] * (3 - b[field])
            total += weight
            wins += weight * (a[rank] > b[rank])
            ties += weight * (a[rank] == b[rank])
    area = Fraction(2 * wins + ties, 2 * total) if total else None
    return wins, ties, total, area


def summarize(rows, lead, metric):
    wins, ties, total, area = pairs(rows, lead, metric)
    deletions = [pairs(rows[:i] + rows[i + 1:], lead, metric)[3] for i in range(len(rows))]
    valid = [x for x in deletions if x is not None]
    span = [float(min(valid)), float(max(valid))] if valid else None
    return dict(wins=wins, ties=ties, pairs=total,
                auroc=float(area) if area is not None else None,
                deletion_range=span, undefined_deletions=len(rows) - len(valid))


def verify():
    inventory = load('inventory.csv')
    rows = load('timing.csv')
    require([r['seed'] for r in inventory] == [171, 284], 'Both checkpoints required')
    for r in inventory:
        require(sum(r['opening_' + x] for x in ('yes', 'no', 'unknown')) == r['total'] == 32,
                'Incorrect opening inventory')
        require(0 <= r['eligible'] <= r['clean2'] <= r['correct1'] <= 32, 'Eligibility')
        require(r['eligible_flags'] == 0 and 0 <= r['flags'] <= 32 - r['eligible'], 'Sign flags')
    require([r['eligible'] for r in inventory] == [0, 14] and len(rows) == 14, 'Eligible rows')
    for name in RANKS:
        expected = [1] * 14 if name in ('constant', 'change') else list(range(1, 15))
        require(sorted(r[name] for r in rows) == expected, 'Invalid ranks in ' + name)
    concordance = {
        name: sum((a[name] - b[name]) * (a['risk'] - b['risk']) > 0
                  for a, b in combinations(rows, 2))
        for name in RANKS[:6]
    }
    require(list(concordance.values()) == [91, 91, 90, 91, 80, 58], 'Rank agreement')
    unchanged = [r for r in rows if r['case2'] == r['case3']]
    require(len(unchanged) == 13, 'Changed family count')
    panels = {}
    diagnostic = {}
    for lead, event_counts, risk_counts in [(2, [32, 0, 0, 0, 10], (121, 18, 320)),
                                            (3, [30, 3, 0, 0, 9], (145, 16, 360))]:
        fields = [s + str(lead) for s in STATES]
        for r in rows:
            require(min(r[k] for k in fields) >= 0 and sum(r[k] for k in fields) == 3,
                    'Three outcomes per family required')
        totals = [sum(r[k] for r in rows) for k in fields]
        require(totals == event_counts, 'Endpoint inventory')
        require(pairs(rows, lead, 'risk')[:3] == risk_counts, 'Risk pair counts')
        area = pairs(unchanged, lead, 'risk')[3]
        require(area == Fraction(2, 5), 'Schedule diagnostic')
        diagnostic['+' + str(lead)] = float(area)
        metrics = {name: summarize(rows, lead, name) for name in METRICS}
        require(metrics['risk'] == metrics['surprisal'] == metrics['uncertainty'], 'Equivalent ranks')
        require(all(m['auroc'] <= metrics['hindsight']['auroc'] for m in metrics.values()),
                'Hindsight bound')
        panels['+' + str(lead)] = dict(paths=dict(zip(STATES, totals)), metrics=metrics)
    empty = {pairs([], h, k)[3] for k in METRICS for h in (2, 3)}
    require(empty == {None}, 'Empty cohort AUROC must be undefined')
    return dict(inventory=inventory, seed_171_all_aurocs=empty.pop(),
                seed_284_concordant=concordance, seed_284=panels,
                unchanged_families_risk_auc=diagnostic)


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
