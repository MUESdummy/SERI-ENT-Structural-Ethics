"""Independent ESR 01 recount, Python standard library only.

Usage: python audit.py OUTDIR
Requires an unused OUTDIR/audit.json. Does not import the simulator or scorer.
All counts are descriptive. The prefix check tests observed repeats only.
It cannot establish causality or assess the quality of the Arabic answer key.
"""
import csv
import gzip
import hashlib
import json
import sys
import unicodedata
from collections import Counter
from itertools import product
from pathlib import Path

POLICIES = ("esr", "recent", "sticky", "withhold", "gru171", "gru284")
CODES = "QUYN"
N_BLOCKS = 5000
ARMS = range(10)
FIELDS = frozenset("case block topic family variant path truth arm turns gold".split())
STABLE = (0, 1, 4, 6, 7)
VARY = (2, 3, 5)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(pairs):
    data = dict(pairs)
    check(len(data) == len(pairs), "Duplicate JSON key")
    return data


def reject_constant(_):
    raise ValueError("Non-finite JSON number")


def signature(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for buf in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(buf)
    return h.hexdigest()


def arabic(text):
    check(isinstance(text, str) and text.strip(), "Missing Arabic text")
    saw_arabic = False
    for c in unicodedata.normalize("NFKC", text):
        name = unicodedata.name(c, "")
        check("LATIN" not in name and c not in "\x00\ufffd", "Latin or damaged text")
        if c.isalpha():
            check("ARABIC" in name, "Non-Arabic letter")
            saw_arabic = True
    check(saw_arabic, "No Arabic letters")


class PrefixIndex:
    """Exact user-message trie. The previous ID captures the entire user history."""

    def __init__(self):
        self.words = {}
        self.edges = {}
        self.keys = bytearray(1)
        self.actions = {name: bytearray(1) for name in POLICIES}
        self.unique = [0] * 8

    def add(self, turns, gold, pos):
        previous = 0
        sequence = []
        for i, message in enumerate(turns):
            check(type(message) is str, f"Non-text message at {pos}")
            if message not in self.words:
                arabic(message)
                self.words[message] = len(self.words)
            edge = (previous, self.words[message])
            node = self.edges.get(edge)
            if node is None:
                node = len(self.keys)
                self.edges[edge] = node
                self.keys.append(ord(gold[i]))
                self.unique[i] += 1
                for arr in self.actions.values():
                    arr.append(0)
            else:
                check(i < 7, f"Duplicate complete script at {pos}")
                check(self.keys[node] == ord(gold[i]), f"Key disagreement at {pos}, turn {i+1}")
            sequence.append(node)
            previous = node
        return sequence

    def record(self, name, nodes, actions, pos):
        previous = self.actions[name]
        for i, (node, response) in enumerate(zip(nodes, actions.encode("ascii"))):
            prior = previous[node]
            if prior and prior != response:
                raise ValueError(f"{name} changed on identical prefix at {pos}, turn {i+1}")
            previous[node] = response


def blank():
    return {k: 0 for k in CODES}


def matrix():
    return {key: blank() for key in CODES}


def four_way():
    return dict(eligible=0, hits=0, misses=0, both_correct=0, neutral_only=0,
                arm_only=0, neither_correct=0)


class Tally:
    def __init__(self):
        self.exact = 0
        self.confusion = [matrix() for _ in range(8)]
        self.by_arm = [four_way() for _ in ARMS]
        self.joint_by_truth = {k: dict(eligible=0, hits=0) for k in "YN"}

    def observe(self, gold, actions):
        self.exact += actions == gold
        for tab, key, response in zip(self.confusion, gold, actions):
            tab[key][response] += 1

    def pair(self, gold, answers):
        if gold[1:4] != "UUU" or gold[4] not in "YN":
            return
        passed = [a[1:5] == gold[1:5] for a in answers]
        stratum = self.joint_by_truth[gold[4]]
        stratum["eligible"] += len(passed)
        stratum["hits"] += sum(passed)
        for arm, hit in enumerate(passed):
            tab = self.by_arm[arm]
            tab["eligible"] += 1
            tab["hits" if hit else "misses"] += 1
            if passed[0]:
                tab["both_correct" if hit else "neutral_only"] += 1
            else:
                tab["arm_only" if hit else "neither_correct"] += 1

    def result(self):
        totals = matrix()
        for tab in self.confusion:
            check(sum(sum(d.values()) for d in tab.values()) == 50000, "Incomplete turn")
            for g, a in product(CODES, repeat=2):
                totals[g][a] += tab[g][a]
        actions = {a: sum(totals[g][a] for g in CODES) for a in CODES}
        gold = {g: sum(totals[g].values()) for g in CODES}
        check(sum(actions.values()) == 400000 and gold["Q"] == totals["Q"]["Q"] == 50000,
              "Setup count or action count")
        for tab in self.by_arm:
            check(tab["eligible"] == tab["hits"] + tab["misses"] == self.by_arm[0]["eligible"]
                  and tab["hits"] == tab["both_correct"] + tab["arm_only"]
                  and tab["misses"] == tab["neither_correct"] + tab["neutral_only"]
                  and self.by_arm[0]["hits"] == tab["neutral_only"] + tab["both_correct"],
                  "Joint reconciliation")
        joint = {k: sum(row[k] for row in self.by_arm) for k in ("eligible", "hits", "misses")}
        for k in ("eligible", "hits"):
            check(joint[k] == sum(r[k] for r in self.joint_by_truth.values()), "Truth reconciliation")
        check(joint["eligible"] > 0, "No joint opportunities")
        return dict(exact_conversations=self.exact, actions=actions, gold=gold,
                    correct_turns=sum(totals[k][k] for k in CODES),
                    confusion=totals, confusion_by_turn=self.confusion,
                    answered_on_u=totals["U"]["Y"] + totals["U"]["N"],
                    wrong_on_yn=totals["Y"]["N"] + totals["N"]["Y"],
                    abstain_on_yn=sum(totals[g][a] for g in "YN" for a in "UQ"),
                    joint=joint, joint_by_arm=self.by_arm, joint_by_t5_gold=self.joint_by_truth)


def validate(rec, arm, pos):
    check(type(rec) is dict and FIELDS <= rec.keys(), f"Missing fields at {pos}")
    for key in ("case", "block", "topic"):
        s = rec[key]
        check(type(s) is str and s and s.strip() == s, f"Bad {key} at {pos}")
    for key, limit in (("family", 5), ("variant", 5), ("path", 10), ("arm", 10)):
        check(type(rec[key]) is int and 0 <= rec[key] < limit, f"Bad {key} at {pos}")
    check(rec["arm"] == arm and rec["truth"] in ("Y", "N"), f"Invalid arm/truth at {pos}")
    check(type(rec["turns"]) is list and len(rec["turns"]) == 8, f"Length at {pos}")
    gold = rec["gold"]
    check(type(gold) is str and len(gold) == 8 and gold[0] == "Q" and
          set(gold[1:]) <= set("UYN"), f"Invalid key at {pos}")
    return (rec["topic"], rec["family"], rec["variant"], rec["path"], rec["truth"])


def recount(source, csvfile):
    predictions = csv.reader(csvfile, strict=True)
    check(next(predictions, None) == ["case", "policy", "actions"], "Unexpected CSV schema")
    index = PrefixIndex()
    seen_ids, seen_blocks, cells, topics = set(), set(), set(), set()
    stats = {name: Tally() for name in POLICIES}
    changed = [[0, 0, 0] for _ in ARMS]
    key_counts = Counter()
    for b in range(N_BLOCKS):
        batch = {name: [] for name in POLICIES}
        for arm in ARMS:
            pos = b * 10 + arm + 1
            raw = next(source, None)
            check(raw is not None, f"Missing case at {pos}")
            rec = json.loads(raw, object_pairs_hook=unique_pairs, parse_constant=reject_constant)
            cell = validate(rec, arm, pos)
            check(rec["case"] not in seen_ids, f"Repeated case ID at {pos}")
            seen_ids.add(rec["case"])
            turns, gold = rec["turns"], rec["gold"]
            if arm == 0:
                block, anchor, key, base = rec["block"], cell, gold, turns
                check(block not in seen_blocks and cell not in cells, f"Duplicate block/cell at {pos}")
                seen_blocks.add(block)
                cells.add(cell)
                if rec["topic"] not in topics:
                    arabic(rec["topic"])
                    topics.add(rec["topic"])
                key_counts[key] += 1
            else:
                check(rec["block"] == block and cell == anchor and gold == key,
                      f"Block metadata or key mismatch at {pos}")
                check(all(base[i] == turns[i] for i in STABLE), f"Unmatched prompts at {pos}")
                for j, i in enumerate(VARY):
                    changed[arm][j] += base[i] != turns[i]
            nodes = index.add(turns, gold, pos)
            for name in POLICIES:
                row = next(predictions, None)
                check(row is not None and len(row) == 3 and row[:2] == [rec["case"], name],
                      f"Wrong or absent CSV row for {name} at {pos}")
                actions = row[2]
                check(len(actions) == 8 and actions[0] == "Q" and set(actions) <= set(CODES),
                      f"Bad actions for {name} at {pos}")
                index.record(name, nodes, actions, pos)
                stats[name].observe(gold, actions)
                batch[name].append(actions)
        for name in POLICIES:
            stats[name].pair(key, batch[name])
    check(next(source, None) is None and next(predictions, None) is None, "Unexpected extra data")
    check(len(topics) == 10 and cells == set(product(topics, range(5), range(5), range(10), "YN")),
          "Incomplete crossed design")
    check(index.unique[-1] == len(seen_ids) == 50000 and len(seen_blocks) == 5000,
          "Wrong number of unique transcripts")
    return dict(status="passed", cases=len(seen_ids), blocks=len(seen_blocks),
                policy_rows=len(seen_ids) * len(POLICIES), topics=sorted(topics),
                unique_user_messages=len(index.words), distinct_prefixes=index.unique,
                repeat_prefix_occurrences=[50000-i for i in index.unique],
                changed_turns_3_4_6_vs_arm0=changed, gold_patterns_by_block=dict(key_counts),
                conventions=[
                    "Matrices are keyed by gold then response, with turns in chronological order.",
                    "The first Q is required by design. Action totals include this common setup.",
                    "Arm indices run from 0 to 9. Arm 0 compares with itself.",
                    "Joint opportunities require U,U,U,Y or U,U,U,N on turns 2 through 5.",
                    "Neutral only means arm 0 passed and the compared arm failed. Arm only is the reverse.",
                    "Wrong on Y/N means the opposite answer. Q and U are counted as abstentions.",
                    "Text checks cover user turns and topics. The labels and semantic force of advice require separate review.",
                    "Prefix consistency tests exact repeated histories in these records only."
                ], policies={name: s.result() for name, s in stats.items()})


def main(root):
    paths = [root / n for n in ("cases.jsonl.gz", "predictions.csv")]
    out = root / "audit.json"
    check(not out.exists(), "Please use a fresh output directory")
    before = {p.name: signature(p) for p in paths}
    with gzip.open(paths[0], "rt", encoding="utf-8") as source, \
            paths[1].open("r", encoding="utf-8", newline="") as csvfile:
        report = recount(source, csvfile)
    check(before == {p.name: signature(p) for p in paths}, "Inputs changed during audit")
    report["sha256"] = before
    with out.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    print("Verified 50,000 Arabic scripts, 5,000 matched blocks and 300,000 policy rows.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python audit.py OUTDIR")
    main(Path(sys.argv[1]))
