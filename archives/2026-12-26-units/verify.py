"""Replay from the published counts with a separate finite check of the AUROC routines."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(ok, why):
    if not ok:
        raise ValueError(why)


def load(name):
    spec = spec_from_file_location(name, HERE / (name + ".py"))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_small(u):
    """Three histories, each with two branches. Exhaust all ties and class counts."""
    def direct(pos, neg):
        if not pos or not neg:
            return None
        wins = sum(x > y for x in pos for y in neg)
        ties = sum(x == y for x in pos for y in neg)
        return Fraction(2*wins + ties, 2*len(pos)*len(neg))

    n = 0
    for scores in product(range(3), repeat=3):
        for cases in product(range(3), repeat=3):
            data = [(a, 2-a) for a in cases]
            dist = Counter()
            for choices in product(range(2), repeat=3):
                pos, neg = [], []
                for x, k, b in zip(scores, cases, choices):
                    (pos if b < k else neg).append(x)
                dist[direct(pos, neg)] += 1
            pos = [x for x, (a,b) in zip(scores,data) for _ in range(a)]
            neg = [x for x, (a,b) in zip(scores,data) for _ in range(b)]
            check(direct(pos,neg) == u.auc(scores,data), "pooled paths")
            check(dist == u.via_pairs(scores,data) == u.via_rank_sum(scores,data), "branch counts")
            n += 1
    check(n == 729, "grid size")
    return n


def replay():
    u = load("unit_audit")
    return dict(synthetic_implementation_cases=test_small(u), timing=u.verify(),
                wording=load("factorial").verify(), pressure=load("paired").verify())


def verify():
    required = set("PLAN.md README.md paired.md factorial.md paired.json findings.json paired.py factorial.py unit_audit.py verify.py".split())
    for line in (HERE / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ")
        check(name in required, "unexpected manifest entry")
        required.remove(name)
        data = (HERE / name).read_bytes().replace(b"\r\n", b"\n")
        check(sha256(data).hexdigest() == digest, name)
    check(not required, "missing manifest entries")
    got = replay()
    recorded = json.loads((HERE/"findings.json").read_text(encoding="utf-8"))
    check(json.loads(json.dumps(got)) == recorded, "recomputed results differ")
    print("Verified timing, selection, paired counts, wording and 729 synthetic implementation cases.")


if __name__ == "__main__":
    verify()
