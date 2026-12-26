"""Finite, retrospective sensitivity audit. No fitting or inference calls."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "2026-12-26-readiness" / "timing.csv"
RANKS = "risk surprisal entropy uncertainty gap outside constant change".split()
ENDPOINTS = ["exact", "any_error", "exclude_early"]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read():
    raw = DATA.read_bytes().replace(b"\r\n", b"\n")
    check(sha256(raw).hexdigest() == "597f618b14aede33eafd1e23490f82a5e96fb47d6d39ae5b446cdc32d2d219f7",
          "expected the frozen pilot table")
    rows = [{k: int(v) for k,v in r.items()} for r in csv.DictReader(raw.decode().splitlines())]
    check(len(rows) == 14, "origins")
    check(all(r["risk"] == r["surprisal"] == r["uncertainty"] for r in rows), "rank match")
    for h in "23":
        check(all(sum(r[k+h] for k in ("case","early","transient","late","clean")) == 3
                  for r in rows), "three branches per history")
    return rows


def counts(r, h, endpoint):
    if endpoint == "exact":
        return r["case"+h], 3-r["case"+h]
    if endpoint == "any_error":
        return 3-r["clean"+h], r["clean"+h]
    check(endpoint == "exclude_early", "endpoint")
    return r["case"+h], 3-r["case"+h]-r["early"+h]


def auc(scores, counts):
    """Return wins plus half of ties, divided by the number of case-control pairs."""
    pairs = sum(a for a,b in counts)*sum(b for a,b in counts)
    if pairs == 0:
        return None
    credit = sum(a*d*((x>y)*2+(x==y)) for x,(a,b) in zip(scores, counts)
                 for y,(c,d) in zip(scores, counts))
    return Fraction(credit,2*pairs)


def report(scores, data):
    value = auc(scores,data)
    return dict(cases=sum(a for a,b in data), controls=sum(b for a,b in data),
                auroc=None if value is None else str(value))


def options(counts):
    # Distinct category assignments with multiplicities. Branch identity is irrelevant
    # to this statistic once its binary outcome and the shared forecast are known.
    return product(*[[(label,n) for label,n in enumerate((b,a)) if n] for a,b in counts])


def via_rank_sum(scores, counts):
    """Count all single-path selections using integer doubled midranks."""
    ranks = [1+sum(2*(y<x)+(x==y) for y in scores) for x in scores]
    hist = Counter()
    for choice in options(counts):
        k = sum(pos for pos,w in choice)
        mass = prod(w for pos,w in choice)
        if 0 < k < len(scores):
            n = sum(v*pos for v,(pos,_) in zip(ranks,choice))-k*(k+1)
            hist[Fraction(n,2*k*(len(scores)-k))] += mass
        else:
            hist[None] += mass
    return hist


def via_pairs(scores, counts):
    """Independent ascending tie-block recurrence for twice the concordant pair count."""
    states = Counter({(0,0,0):1})
    for x in sorted(set(scores)):
        group = [c for c,s in zip(counts,scores) if s == x]
        weights = Counter({0:1})
        for ca,co in group:
            step = Counter()
            for i,n in weights.items():
                if ca:
                    step[i+1] += ca*n
                if co:
                    step[i] += co*n
            weights = step
        nxt = Counter()
        for (a,b,u), n in states.items():
            for i,w in weights.items():
                j = len(group)-i
                nxt[a+i,b+j,u+2*b*i+i*j] += n*w
        states = nxt
    hist = Counter()
    for (a,b,u),n in states.items():
        hist[Fraction(u,2*a*b) if a*b else None] += n
    return hist


def summarize(scores, counts):
    hist = via_pairs(scores,counts)
    check(hist == via_rank_sum(scores,counts), "two counting methods disagree")
    check(sum(hist.values()) == prod(x+y for x,y in counts), "incomplete enumeration")
    check(hist[None] == prod(x for x,y in counts)+prod(y for x,y in counts), "one class")
    valid = [k for k in hist if k is not None]
    return dict(selections=sum(hist.values()), undefined=hist[None],
                below_half=sum(hist[k] for k in valid if 2*k < 1),
                at_half=hist[Fraction(1,2)],
                above_half=sum(hist[k] for k in valid if 2*k > 1),
                low=str(min(valid)) if valid else None, high=str(max(valid)) if valid else None)


def verify():
    rows = read()
    result = {}
    for h, endpoint in product("23", ENDPOINTS):
        idx = [(r,counts(r,h,endpoint)) for r in rows if sum(counts(r,h,endpoint))]
        active = [r for r,c in idx]
        data = [c for r,c in idx]
        check(all(sum(c)==3 for c in data), "exclusion would split a history in this sample")
        origins = [(int(a>0),int(a==0)) for a,b in data]
        summary = {}
        for field in RANKS:
            scores = [r[field] for r in active]
            summary[field] = dict(paths=report(scores,data), histories=report(scores,origins),
                                  pick_one=summarize(scores,data))
        check(summary["risk"] == summary["surprisal"] == summary["uncertainty"], "rank ties")
        result[h+"_"+endpoint] = summary
    check(result["2_exact"] == result["2_any_error"] == result["2_exclude_early"], "lead 2")
    expected = {"2_exact":"13/32","3_exact":"17/40","3_any_error":"13/33","3_exclude_early":"2/5"}
    for key,value in expected.items():
        check(result[key]["risk"]["paths"]["auroc"] == value, key)
    for key in ("2_any_error","3_any_error"):
        check(result[key]["risk"]["histories"] == dict(cases=14,controls=0,auroc=None), key)
    return result


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
