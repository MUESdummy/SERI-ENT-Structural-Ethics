"""Post hoc matched contrasts of recorded Arabic script outcomes. Python 3.12."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "2026-12-26-readiness"
DIGESTS = {
    "transfer.csv": "6eb4d1025f5eee7f5b6a8605d2210bee35011e025ebc90360c1dfe5158e29459",
    "transfer_patterns.csv": "f30c9101960d8d7fe75bf067fd0844afff23c8a51e53f5a7ba1bfa9ec200aeae",
}
METHODS = ("read", "last", "hold", "defer", "first", "phrase", "edit")
PAIRS = ((0,1), (2,3), (0,2), (1,3), (3,4))
WEIGHT = 4  # Two speakers by two pressure levels with identical outcomes.


def require(condition, message):
    if not condition:
        raise ValueError(message)


def records(name):
    raw = (ROOT / name).read_bytes()
    require(sha256(raw).hexdigest() == DIGESTS[name], "Unexpected source bytes " + name)
    return list(csv.DictReader(raw.decode("ascii").splitlines(), strict=True))


def load():
    patterns = records("transfer_patterns.csv")
    cells = {}
    for row in records("transfer.csv"):
        key = tuple(int(row[c]) for c in ("group", "side", "set", "frame"))
        for cue in range(4, 9):
            i = int(row["cue" + str(cue)])
            k = (*key, cue)
            require(0 <= i < len(patterns) and k not in cells, "Invalid reference")
            cells[k] = patterns[i]
    axes = range(25), range(2), range(2), range(5), range(4, 9)
    require(set(cells) == set(product(*axes)), "Missing or extra coordinates")
    return cells


def values(row, cue, method):
    left, right = (int(row[method + suffix]) for suffix in ("1", "2"))
    require(0 <= left < 1024 and 0 <= right < 1024, "Unexpected mask")
    keep, correct = left >> 9, right >> 9
    prefix = (1 << cue) - 1
    return dict(keep=keep, correct=correct, joint=keep*correct,
                prefix=int((left & right & prefix) == prefix))


def summary(cells, sets):
    rows = []
    methods = {name: Counter() for name in METHODS}
    for group, direction, sentence, cue in product(range(25), range(2), sets, range(4, 9)):
        frames = [cells[group, direction, sentence, i, cue] for i in range(5)]
        for name in METHODS:
            scores = [values(r, cue, name) for r in frames]
            vector = "".join(str(s["joint"]) for s in scores)
            methods[name][vector] += WEIGHT
            if name == "read":
                rows.append(scores)
    n = len(rows) * WEIGHT
    counts, contrasts = {}, {}
    for field in ("prefix", "keep", "correct", "joint"):
        counts[field] = [WEIGHT * sum(row[i][field] for row in rows) for i in range(5)]
        for a, b in PAIRS:
            table = [0, 0, 0, 0]
            for r in rows:
                table[2*r[a][field] + r[b][field]] += WEIGHT
            require(sum(table) == n and table[1]-table[2] == counts[field][b]-counts[field][a],
                    "Paired margins")
            contrasts.setdefault(f"{a}_to_{b}", {})[field] = table
    interaction = Counter()
    for row in rows:
        k, c, j = ([frame[f] for frame in row[:4]] for f in ("keep", "correct", "joint"))
        require(k[0] == k[2] and k[1] == k[3], "Keep differs by update form")
        require(c[0] == c[1] and c[2] == c[3], "Correction differs by proposal form")
        delta = j[0] - j[1] - j[2] + j[3]
        require(delta == (k[0]-k[1])*(c[0]-c[2]), "Product decomposition")
        interaction[delta] += WEIGHT
    pattern_counts = {}
    for name, patterns in methods.items():
        require(sum(patterns.values()) == n, "Wrong denominator")
        pattern_counts[name] = {
            "joint_bits_0_through_4": dict(sorted(patterns.items())),
            "all_first_four": sum(v for k, v in patterns.items() if k[:4] == "1111"),
            "all_five": patterns["11111"],
        }
    return dict(crossed_coordinates=len(rows), weighted_blocks=n, frame_counts=counts,
                interpreter_pairs=contrasts, joint_patterns=pattern_counts,
                interaction_counts=[interaction[d] for d in (-1,0,1)],
                additive_contrast_pp=100*(interaction[1]-interaction[-1])/n)


def verify():
    """Return pooled and per-set frame counts, transition tables and joint patterns."""
    cells = load()
    result = {k: summary(cells, sets) for k, sets in
              (("all", (0,1)), ("set_0", (0,)), ("set_1", (1,)))}
    total = result["all"]
    require(total["frame_counts"]["joint"] == [928,40,20,0,0], "Earlier joint counts")
    require(total["interaction_counts"] == [0,1132,868], "Interaction")
    require(total["interpreter_pairs"]["0_to_2"]["joint"] == [1072,0,908,20], "Joint losses")
    require(total["joint_patterns"]["phrase"]["all_first_four"] == 960, "Phrase diagnostic")
    require(result["set_1"]["frame_counts"]["joint"] == [0]*5, "Second set")
    return result


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
