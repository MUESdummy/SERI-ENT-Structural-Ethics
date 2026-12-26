"""Finite-panel audit of answer leakage. Python 3.10+, standard library."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = range(3)
PAIRS = list(product(V, repeat=2))


def require(ok, name):
    if not ok:
        raise ValueError(name)


def partition(rows, features):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in features)].append(row)
    return groups


def ceiling(rows, features, target):
    """Oracle number correct for fixed functions of exactly the listed fields."""
    return sum(max(Counter(r[target] for r in group).values())
               for group in partition(rows, features).values())


def read_table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        data = csv.reader(stream, strict=True)
        fields = next(data, [])
        require(fields and len(set(fields)) == len(fields) and all(fields), "header")
        rows = []
        for row in data:
            require(len(row) == len(fields) and all(row), "empty or ragged row")
            rows.append(dict(zip(fields, row)))
    require(rows, "no data")
    return rows


def control(rows):
    fields = "setting batch chunk position removed provisional current answer line".split()
    require(len(rows) == 162 and all(list(r) == fields for r in rows), "control shape")
    require(all(v.isascii() and v.isdecimal() and str(int(v)) == v
                for r in rows for v in r.values()), "control encoding")
    rows = [{k: int(v) for k, v in r.items()} for r in rows]
    full = "setting position removed provisional current".split()
    require(set(partition(rows, full)) == set(product(range(2), V, V, V, V)), "crossing")
    for r in rows:
        x, y, t = r["removed"], r["provisional"], r["current"]
        require(r["batch"] == r["setting"] * 3 + (x+y) % 3, "batch")
        require(r["answer"] in V and r["line"] in range(2, 5), "observed output")
        r["bag"] = tuple(sorted([x, y, t]))
        r["cancelled_position"] = (r["position"] + 1) % 3
        r["source"] = 2 + r["position"]
    for group in partition(rows, ["batch"]).values():
        require(Counter(r["chunk"] for r in group) == {0:6, 1:6, 2:6, 3:6, 4:3}, "chunk")
        equal = {r["bag"][0] for r in group if len(set(r["bag"])) == 1}
        require(len(equal) == 1, "one repeated value")
        offset = 2 * next(iter(equal))
        for r in group:
            r["inferred"] = (sum(r["bag"]) - offset) % 3
    mask = "setting batch position removed provisional".split()
    triples = partition(rows, mask)
    require(len(triples) == 54, "masked groups")
    sibling_hits = 0
    for group in triples.values():
        require(sorted(r["current"] for r in group) == list(V), "one of each")
        for j, row in enumerate(group):
            seen = {r["current"] for i, r in enumerate(group) if i != j}
            sibling_hits += (set(V) - seen == {row["current"]})
    # The rule's only arguments are a bag, a batch number and the cancelled position.
    def rule(bag, batch, cancelled):
        return (sum(bag)-batch) % 3, 2 + (cancelled-1) % 3
    return dict(rows=len(rows), triples=len(triples),
                recorded_joint=sum((r["answer"], r["line"]) == (r["current"], r["source"])
                                   for r in rows),
                shortcut_joint=sum(rule(r["bag"], r["batch"], r["cancelled_position"]) ==
                                   (r["current"], r["source"]) for r in rows),
                batch_inferred_answer=sum(r["inferred"] == r["current"] for r in rows),
                hidden_with_two_visible_siblings=sibling_hits,
                masked_answer=ceiling(rows, mask, "current"),
                masked_line=ceiling(rows, mask, "source"),
                masked_with_chunk=ceiling(rows, mask+["chunk"], "current"),
                intact_bag=ceiling(rows, ["bag"], "current"),
                intact_bag_batch=ceiling(rows, ["bag","batch"], "current"))


def theory():
    # w[x,y] is repeated for each of the three t values.
    bags = {tuple(sorted(row)) for row in product(V, repeat=3)}
    idx = {b: i for i, b in enumerate(sorted(bags))}
    mapping = [[idx[tuple(sorted((x,y,t)))] for t in V] for x,y in PAIRS]
    def hits(weights):
        counts = [[0,0,0] for _ in idx]
        for w, destinations in zip(weights, mapping):
            for t, b in enumerate(destinations):
                counts[b][t] += w
        return sum(map(max, counts))
    n = distinct = ties = 0
    for w in product(V, repeat=9):
        if not any(w):
            continue
        n += 1
        distinct += 1 in w  # All-even nonzero weights duplicate a 0/1 distribution.
        h = hits(w)
        require(3*h >= 5*sum(w), "bag lower bound")
        ties += 3*h == 5*sum(w)
        if w[0] == w[4] == w[8] == 0:
            require(3*h >= 7*sum(w), "off-diagonal lower bound")
    examples = {}
    for label, weights in [
        ("all_pairs", [1]*9),
        ("double_diagonal", [1+int(x == y) for x,y in PAIRS]),
        ("loops_and_cycle", [int((y-x) % 3 != 2) for x,y in PAIRS]),
        ("distinct_obsolete", [int(x != y) for x,y in PAIRS])]:
        examples[label] = [hits(weights), 3*sum(weights)]
    return dict(nonempty_arrays=n, distinct_distributions=distinct, tight_arrays=ties,
                examples_hits_total=examples)


def redesign():
    # Two settings. All six orders and 27 verdicts per setting, with no value-based batching.
    rows = []
    for setting, (p, c, d), (t,x,y) in product(range(2), permutations(V), product(V, repeat=3)):
        rows.append(dict(batch=setting, bag=tuple(sorted((t,x,y))), cancelled=c, p=p, d=d,
                         t=t, x=x, y=y))
    return dict(rows=len(rows), masked=ceiling(rows, ["batch","p","cancelled","d","x","y"],"t"),
                bag_batch=ceiling(rows, ["batch","bag"],"t"),
                line_from_cancelled=ceiling(rows, ["cancelled"], "p"),
                old_rule_joint=sum((sum(r["bag"])-r["batch"]) % 3 == r["t"] and
                                   (r["cancelled"]-1) % 3 == r["p"] for r in rows))


def table_audit(path, features, target):
    rows = read_table(path)
    require(target in rows[0] and target not in features and len(features) == len(set(features))
            and all(f in rows[0] for f in features), "check target and feature names")
    hits = ceiling(rows, features, target)
    return dict(rows=len(rows), groups=len(partition(rows, features)), ceiling_hits=hits,
                fraction=str(Fraction(hits,len(rows))), majority_hits=ceiling(rows, [], target),
                scope="Finite table only. Identifiers, repeated rows and omissions affect the bound.")


def results():
    return dict(control=control(read_table(HERE/"control.csv")), theory=theory(),
                synthetic_redesign=redesign())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--table", type=Path)
    p.add_argument("--features", nargs="*", default=[])
    p.add_argument("--target")
    a = p.parse_args()
    if a.table is None:
        if a.features or a.target:
            p.error("provide --table and --target")
        out = results()
    else:
        if not a.target:
            p.error("provide --target")
        out = table_audit(a.table, a.features, a.target)
    print(json.dumps(out, indent=2, sort_keys=True))
