"""Recount published aggregates. Run with Python 3.9+ using the standard library."""

from collections import Counter
from itertools import product, permutations
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ceiling(histogram, size):
    total = best = 0
    for n, a, b, c in histogram:
        require(n > 0 and a > 0 and a >= b >= c >= 0, 'Invalid frequency group')
        total += n * (a + b + c)
        best += n * a
    require(total == size, 'Wrong view size')
    return best


def pilot(data):
    valid = matched = limit = low = high = 0
    require(sum(r[0] for r in data['review_histogram']) == 36, 'Pilot group count')
    for n, a, u, b, v, c, w in data['review_histogram']:
        answers, reviews = (a, b, c), (u, v, w)
        require(n > 0 and max(answers) <= 2 and max(reviews) <= 3, 'Anonymous symbols')
        pairs = tuple(zip(answers, reviews))
        canonical = min(tuple(sorted((p[x], p[y] if y < 3 else 3) for x, y in pairs))
                        for p in permutations(range(3)))
        require(pairs == canonical, 'Canonical group')
        fixed = [x for x in reviews if x != 3]
        valid += n * len(fixed)
        matched += n * sum(x == y for x, y in zip(answers, reviews))
        limit += n * max(Counter(fixed).values(), default=0)
        choices = [range(3) if x == 3 else (x,) for x in reviews]
        gaps = []
        for values in product(*choices):
            hits = sum(x == y for x, y in zip(answers, values))
            gaps.append(hits - max(Counter(values).values()))
        low += n * min(gaps)
        high += n * max(gaps)

    joint = data['joint']
    rotation = data['rotation']
    for n, a, b, c in joint:
        require(n > 0 and a <= 1 and ((b == c == 2) or max(b, c) <= 1), 'Joint flags')
    require(sum(r[0] for r in joint) == sum(r[0] for r in rotation) == 108, 'Pilot size')
    require(sum(n for n, _, a, _ in joint if a != 2) == valid, 'Review coverage')
    require(sum(n for n, _, a, _ in joint if a == 1) == matched, 'Review count')
    writer = sum(n * a for n, a, _, _ in joint)
    reference = sum(n for n, _, _, b in joint if b == 1)
    rotated = [sum(r[0] * r[k] for r in rotation) for k in range(1, 5)]
    require(rotated == [writer, 108, 108, 107], 'Rotation')
    require(data['shortcuts'] == [108, 108], 'Shortcut totals')
    require(ceiling(data['writer_histogram'], 108) == 36, 'Pilot restriction')
    require((writer, valid, matched, reference, limit, low, high) ==
            (107, 90, 83, 84, 42, 23, 59), 'Pilot results')
    return dict(writer_matches=writer, valid=valid, assistant_vs_shared=matched,
                writer_vs_shared=reference, shared_ceiling=limit,
                margin=[low, high], rotated_matches=rotated[1], changed=rotated[3])


def panel(data, size, expected, discordant, same_batch):
    for kind in ('event', 'report'):
        require(data[kind] == [[size, 1, 1, 1]], kind)
    pairs = data['pairs']
    require(sum(r[0] for r in pairs) == size, 'Pairs')
    totals = [sum(r[0] * r[k] for r in pairs) for k in range(1, 5)]
    require(totals == [discordant, discordant // 2, size, same_batch], 'Pair counts')
    require(ceiling(data['event_line_histogram'], size) == size, 'Line ceiling')
    require(ceiling(data['report_statement'], size) == size // 2, 'Report ceiling')
    caps = {k: ceiling(hist, size) for k, hist in data['event_views'].items()}
    require(caps == expected, 'Event ceilings')
    return dict(pairs_correct=totals[2], discordant=totals[0],
                shared_batch=totals[3], event_ceilings=caps)


def verify():
    """Read earlier.json next to this module. Raise ValueError for failed checks."""
    data = json.loads(Path(__file__).with_name('earlier.json').read_text('utf-8'))
    def numeric(value):
        if isinstance(value, dict):
            return bool(value) and all(map(numeric, value.values()))
        if isinstance(value, list):
            return bool(value) and all(map(numeric, value))
        return type(value) is int and value >= 0

    require(numeric(data), 'Expected nonnegative integer counts and codes')
    direct = dict(selected=48, ignored=144, authority=96, statement=144,
                  lengths_only=144, unordered=96, selected_batch=130, selected_chunk=141)
    revision = dict(selected=24, ignored=72, authority=48, statement=72,
                    lengths_only=24, unordered=24, selected_batch=64, selected_chunk=67,
                    cancelled=72, draft=72)
    return dict(pilot=pilot(data['pilot']),
                direct=panel(data['direct'], 144, direct, 96, 10),
                revision=panel(data['revision'], 72, revision, 48, 5))


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))
