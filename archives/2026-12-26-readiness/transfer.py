"""Recount anonymous correctness patterns from a finite Arabic simulation."""
import csv
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = "read last hold defer first phrase edit".split()
EXTRA = "withdraw empty shift edit_shift changed at_seven at_end".split()
FULL = 1023
W = 4  # Crossed speaker and pressure conditions sharing these outcomes.


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(name, header):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        lines = csv.reader(stream, strict=True)
        require(next(lines) == header, name)
        for row in lines:
            require(len(header) == len(row), name)
            yield tuple(map(int, row))


def expand():
    header = [rule + str(i) for rule in RULES for i in range(5)] + EXTRA
    patterns = list(read("transfer_patterns.csv", header))
    require(len(patterns) == 302 and patterns == sorted(set(patterns)), "patterns")
    for row in patterns:
        require(all(0 <= x <= FULL for x in row[:35]), "turn mask")
        require(row[35] in range(4) and all(x in range(32) for x in row[36:]), "flags")
    header = "group side set frame cue4 cue5 cue6 cue7 cue8".split()
    index = {}
    used = set()
    for g, d, v, f, *refs in read("transfer.csv", header):
        for cue, ref in enumerate(refs, 4):
            key = (g, d, v, f, cue)
            require(key not in index and ref in range(len(patterns)), "block")
            used.add(ref)
            index[key] = patterns[ref]
    axes = [range(25), range(2), range(2), range(5), range(4, 9)]
    require(set(index) == set(product(*axes)) and len(used) == len(patterns), "crossing")
    return index


def correct(mask, turn):
    return (mask >> (turn - 1)) & 1


def timing(out, mask, cue):
    misses = [t for t in range(1, 11) if not correct(mask, t)]
    first = min(misses, default=11)
    out["mismatches"] += W * len(misses)
    if misses:
        out["first"] += W
        out["first_turn_" + str(first)] += W
    for t in misses[1:]:
        out["consecutive" if t - 1 in misses else "relapse"] += W
    for h in (2, 3):
        prefix = "lead" + str(h) + "_"
        out[prefix + "origins"] += W * len(range(2, min(first, 11 - h)))
        origin = first - h
        if misses and origin >= 2:
            out[prefix + "events"] += W
            out[prefix + "sustained"] += W * (first + 1 in misses)
            out[prefix + "event_after_cue"] += W * (first > cue)
            out[prefix + "origin_at_or_after"] += W * (origin >= cue)
            out[prefix + "origin_after"] += W * (origin > cue)


def masked():
    # Class, three outcome codes, and count. Class 1 requires deferral.
    # 1 means correct, 2 means erroneous deferral, 0 means other error.
    rows = [(0,0,0,1,3), (0,1,1,0,8), (0,1,1,1,6), (0,2,0,0,2),
            (0,2,0,1,1), (0,2,1,1,1), (0,2,2,0,5), (0,2,2,1,4),
            (1,0,0,0,2), (1,1,0,0,2), (1,1,1,0,6)]
    out = Counter()
    for cls, a, b, c, n in rows:
        prefix = "defer_" if cls else "single_"
        out[prefix + "n"] += n
        for rule, flag in zip(("read", "last", "first", "defer"), (a, b, c, cls)):
            out[prefix + rule] += n * (flag == 1)
            out[rule] += n * (flag == 1)
            if flag == 2:
                out[rule + "_excess_deferral"] += n
        out["read_only"] += n * (a == 1 and b != 1)
        out["last_only"] += n * (b == 1 and a != 1)
    return out


def compare(data):
    pairs = {}
    for axis, changes in ((2, [(0,1)]), (3, [(0,1),(2,3),(0,2),(1,3),(3,4)]),
                          (4, [(4,j) for j in range(5,9)]), (5, [(0,1),(1,2)])):
        for a, b in changes:
            name = ["set", "frame", "cue", "route"][axis-2]
            counts = Counter()
            for k, row in data.items():
                if axis < 5 and k[axis] != a:
                    continue
                alt = list(k)
                if axis < 5:
                    alt[axis] = b
                other = data[tuple(alt)]
                for r in ([a] if axis == 5 else range(5)):
                    left, right = row[r], other[b if axis == 5 else r]
                    counts["pairs"] += W
                    for endpoint, x, y in (("end", correct(left,10), correct(right,10)),
                                            ("path", left == FULL, right == FULL),
                                            ("cue", correct(left,k[4]), correct(right,alt[4]))):
                        counts[endpoint + "_gain"] += W * (y and not x)
                        counts[endpoint + "_loss"] += W * (x and not y)
            pairs[f"{name}_{a}_{b}"] = counts
    return pairs


def recount():
    data = expand()
    scores, slices = defaultdict(Counter), defaultdict(Counter)
    timing0, timing1, shifts, edits, overlap = (Counter() for _ in range(5))
    cells = Counter()
    for key, row in data.items():
        g, side, v, f, cue = key
        withdrawal, empty, shift, edited, changed, seven, end = row[35:]
        shifts[("waiting","committed","conflict","withdrawn")[withdrawal]] += W
        shifts["excess_deferral"] += W * (empty & 7).bit_count()
        shifts["empty_withdrawal"] += W * ((empty >> 3) & 1)
        shifts["changed"] += W * shift.bit_count()
        edits["eligible"] += W * 5 * (cue not in (6,7))
        edits["changed"] += W * changed.bit_count()
        edits["changed_at_seven"] += W * seven.bit_count()
        edits["changed_end"] += W * end.bit_count()
        edits["post_decision"] += W * edited.bit_count()
        require((seven | end) & ~changed == 0, "edit flags")
        require(cue not in (6,7) or not changed, "ineligible intervention")
        for r in range(5):
            old, new = row[r], row[30+r]
            orig, alt, initial = correct(old,10), correct(new,10), correct(old,cue+1)
            require(orig == alt or (end >> r) & 1, "edit consistency")
            require(initial == orig or (shift >> r) & 1, "shift consistency")
            shifts["lost"] += W * (initial and not orig)
            shifts["restored"] += W * (orig and not initial)
            edits["gain"] += W * (alt and not orig)
            edits["loss"] += W * (orig and not alt)
            timing(timing0, old, cue)
            timing(timing1, new, cue)
            part = slices[f"route_{r}"]
            part["end"] += W * orig
            part["path"] += W * (old == FULL)
        joined = []
        for j, rule in enumerate(RULES):
            masks = row[5*j:5*j+5]
            both = masks[1] & masks[2]
            prefix = (1 << cue) - 1
            clean = (both & prefix) == prefix
            joint = correct(both, 10)
            joined.append(joint)
            q = scores[rule]
            q["turns"] += W * sum(x.bit_count() for x in masks)
            q["end"] += W * sum(correct(x,10) for x in masks)
            q["path"] += W * masks.count(FULL)
            q["joint"] += W * joint
            q["joint_path"] += W * (both == FULL)
            q["joint_decision"] += W * correct(both, cue+1)
            q["clean"] += W * clean
            q["joint_clean"] += W * clean * joint
        for part in (f"set_{v}", f"frame_{f}", f"cue_{cue}", f"group_{g}"):
            slices[part]["blocks"] += W
            slices[part]["read_joint"] += W * joined[0]
            slices[part]["phrase_joint"] += W * joined[5]
        cells[key[:4]] += W * joined[0]
        overlap[("neither","phrase_only","read_only","both")[2*joined[0]+joined[5]]] += W
    require([scores[k]["joint"] for k in RULES] == [988,0,0,0,0,4760,1008], "joint")
    require(timing0["first"] + scores["read"]["path"] == 50000, "path count")
    require(timing0["mismatches"] == sum(timing0[k] for k in ("first","consecutive","relapse")), "timing")
    return dict(scores=scores, strata=slices, overlap=overlap,
                cells_with_success=sum(n > 0 for n in cells.values()),
                changes=shifts, edits=edits, timing=timing0, edit_timing=timing1,
                masked=masked(), contrasts=compare(data))


if __name__ == "__main__":
    print(json.dumps(recount(), indent=2, sort_keys=True))
