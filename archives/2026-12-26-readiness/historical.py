"""Recount the earlier public S1 loss and first-error evidence from a SERI checkout."""
import csv
import json
from pathlib import Path
from math import isclose
from statistics import fmean

ARCHIVES = Path(__file__).resolve().parents[1]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify():
    s1 = ARCHIVES/"2026-12-19-s1"
    with (s1/"losses.csv").open(encoding="utf-8", newline="") as src:
        rows = list(csv.DictReader(src))
    panels = sorted({r["panel"] for r in rows})
    require(len(rows) == 384 and len(panels) == 4 and all(
        sorted(int(r["item"]) for r in rows if r["panel"] == p) == list(range(1, 97))
        for p in panels), "S1 support")
    ref = json.loads((s1/"findings.json").read_bytes())
    out = {}
    for name in ("full", "two_codes", "gap"):
        gains = {panel: fmean(float(r["baseline"])-float(r[name])
                              for r in rows if r["panel"] == panel) for panel in panels}
        gain = fmean(gains.values())
        reported = ref["gains"][name]["pooled"]["items"]
        require(isclose(gain, reported["mean"], abs_tol=1e-12), "stored gain")
        require(all(isclose(val, ref["gains"][name][k]["items"]["mean"], abs_tol=1e-12)
                    for k,val in gains.items()), "stored panel gains")
        omitted = {k: fmean(gains[p] for p in panels if p != k) for k in panels}
        out[name] = dict(by_panel=gains, gain=gain, positive_panels=sum(g>0 for g in gains.values()),
                         relative_percent=100*gain/fmean(float(r["baseline"]) for r in rows),
                         omit=omitted, archived_interval=reported["interval95"])
    require(out["full"]["positive_panels"] == out["two_codes"]["positive_panels"] == 2 and
            out["full"]["archived_interval"][0] < 0 and not ref["primary_advances"] and
            out["two_codes"]["omit"]["SmolLM2_AR"] < 0, "progression")
    events = json.loads((ARCHIVES/"2026-12-24-first-errors"/"findings.json").read_bytes())
    ev = events["events"]["first_wrong"]["evaluation"]
    require(ev["events"] == sum(ev["by_turn"].values()) == 11, "onsets")
    for h in (2, 3):
        n = sum(count for turn, count in ev["by_turn"].items() if int(turn)-h > 1)
        require(n == ev["leads"][str(h)]["after_opening"] == 0, "post-opening coverage")
    return dict(losses=out, first_errors=ev)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
