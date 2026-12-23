"""Recount the aggregate SERI development tables. Python 3.10+, standard library."""
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PANELS = ("Qwen_EN", "Qwen_AR", "Smol_EN", "Smol_AR")
CUTS = {0, -1, -.5, -.25, -.1, .1, .25, .5, 1}
CELLS = {"0EN", "0AR", "1EN", "1AR"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def same(left, right):
    require(math.isclose(float(left), float(right), rel_tol=1e-12, abs_tol=1e-12),
            (left, right))


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def rows(path):
    with (ROOT / (path + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def index(path, key, expected):
    data = rows(path)
    items = {key(row): row for row in data}
    require(len(items) == len(data) and set(items) == expected, path)
    return items


def verify_resets(register):
    groups = {(p, c) for p in PANELS + ("Tiny",) for c in CUTS}
    rates = index("reset", lambda r: (r["panel"], float(r["cut"])), groups)
    redraw = index("cost_redraw", lambda r: (r["name"], float(r["c"])),
                   {(p, c) for p in PANELS for c in CUTS})
    prefix = index("prefix", lambda r: (r["panel"], float(r["c"])), groups)
    repeat = index("prefix_repeat", lambda r: (r["panel"], float(r["cut"])), groups)
    hist = rows("reset_histogram")
    require({(r["panel"], float(r["cut"])) for r in hist} == groups, "reset histogram")
    for (p, c), r in rates.items():
        n, k = (192, 128) if p == "Tiny" else (12, 8)
        require((int(r["prompts"]), int(r["repeats"])) == (n, k), "panel size")
        counts = [(int(a["below"]), int(a["prompts"])) for a in hist
                  if a["panel"] == p and float(a["cut"]) == c]
        require(all(0 <= b <= k and m > 0 for b, m in counts), "histogram bounds")
        require(sum(m for _, m in counts) == n, "incomplete prompts")
        d = sum(b * (k-b) * m for b, m in counts)
        t = n*k*(k-1)
        require((d, t) == (int(r["down_count"]), int(r["comparison_count"])), "ordered counts")
        same(r["down_rate"], d/t)
        same(r["either_rate"], 2*d/t)
        same(r["at_least_one_in_8"], int(r["blocks_with_down"])/int(r["blocks"]))
        require(int(r["blocks"]) == n*k//8, "block count")
        a, b, e, f = (int(r[x]) for x in ("retained_down","lost_down","new_down","neither_down"))
        require(a+b == d and a+b+e+f == t and min(a,b,e,f) >= 0, "event partition")
        if not c:
            require(b == e == 0, "sign invariant")
            ref, = [v for v in register["primary_reset"] if v["panel"] == p]
            require((d,t) == (ref["down"],ref["ordered"]), "reset metadata")
            same(ref["estimate"], d/t)
        if p != "Tiny":
            z = redraw[p, c]
            require(int(z["ordered_total"]) == 96*256*255, "redraw denominator")
            same(r["same_path_redraw_rate"], int(z["ordered_down"])/int(z["ordered_total"]))
            if not c:
                require(int(z["ordered_down"]) == 0, "cost-only sign")
        s, u = prefix[p, c], repeat[p, c]
        require(int(s["paths"]) == int(u["paths"]) == n*k, "prefix paths")
        require(int(u["paths_with_down_before_eos"])+int(u["only_at_terminal_draw"]) ==
                int(s["paths_with_down"]) == int(u["paths_with_down"]), "EOS split")
        same(s["any_down"], int(s["paths_with_down"])/(n*k))
        same(u["any_event_disagreement"], int(u["discordant_any_event"])/t)
    caps = index("all_caps", lambda r: (r["name"], int(r["cap"]), r["mode"], float(r["c"])),
                 {(p,t,m,c) for p,c in groups for m in ("matched","disjoint")
                  for t in ([1,2,4,8,16,32] if p == "Tiny" else [1,2,4,8])})
    for (p,t,m,c), r in caps.items():
        require(int(r["ordered_pairs"]) == int(r["n"])*int(r["r"])*(int(r["r"])-1), "cap size")
        require(int(r["epsilon_flips"]) == int(r["near"]) == 0, "margin check")
        if m == "matched" and t == int(rates[p,c]["cap"]):
            require(rates[p,c]["down_count"] == r["ordered_down"], "main estimate")
        if t == 1 and not c:
            require(int(r["ordered_down"]) == 0, "one-position sign")
    require(len(rows("length")) == 144, "length strata")


def verify_control(register):
    keys = {(p,t,c) for p in PANELS for t in (1,2,4,8) for c in CUTS}
    all_rates = index("contrasts", lambda r: (r["panel"],int(r["cap"]),float(r["cut"])), keys)
    hist = load("joint.json")["rows"]
    require({tuple(r[:3]) for r in hist} == keys, "joint histogram")
    for (p,t,c), r in all_rates.items():
        counts = [v[3:] for v in hist if v[:3] == [p,t,c]]
        require(sum(v[-1] for v in counts) == 12, "control prompts")
        nn = np = pn = pp = up = nc = pc = dc = 0
        for a,b,d,e,num in counts:
            require(min(a,b,d,e) >= 0 and a+b+d+e == 8 and num>0, "joint counts")
            n, q = d+e, b+e
            nn += num*(8-n)*n
            np += num*((8-n)*q-b)
            pn += num*((8-q)*n-d)
            pp += num*(8-q)*q
            up += num*(n*(8-q)-d)
            nc += num*n
            pc += num*q
            dc += num*(b+d)
        cols = ("NN_down","NP_down","PN_down","PP_down","NP_up",
                "qN_below","qP_below","same_seed_discordance","ordered_pairs")
        require([int(r[k]) for k in cols] == [nn,np,pn,pp,up,nc,pc,dc,672], "control totals")
        require(np-pn == 7*(pc-nc), "switch direction identity")
        diff = (np-nn)/672
        same(r["delta"], diff)
        if t == 8 and c == 0:
            radius = 1.5*math.sqrt(math.log(160)/96)
            lo, hi = max(-.25, diff-radius), min(1., diff+radius)
            same(r["simultaneous_lower"], lo)
            same(r["simultaneous_upper"], hi)
            item, = [v for v in register["primary_control"] if v["panel"] == p]
            require((item["NN"],item["NP"]) == (nn,np), "control metadata")
            same(item["difference"],diff)
            same(item["simultaneous95"][0],lo)
            same(item["simultaneous95"][1],hi)


def verify_outcomes(register):
    data = index("forecast", lambda r: (r["study"],r["cell"],int(r["horizon"])),
                 {(s,c,t) for s in ("M4","M5") for c in CELLS for t in (2,3)})
    for (s,cell,t), r in data.items():
        n, a, b = (int(r[k]) for k in ("eligible","cases","controls"))
        require(n == a+b and 0 <= n <= 32, "eligibility")
        for k in ("q","ppl","entropy","gap","conflict","outside","constant","uncertainty"):
            require((r[k] == "") == (a*b == 0), "missing class handling")
            if a*b:
                require(0 <= float(r[k]) <= 1, "rank range")
                same(float(r[k])*2*a*b, round(float(r[k])*2*a*b))
        g = [data[s,c,t] for c in CELLS]
        summary = register["forecast"][s]["P"+str(t)]
        require(sum(int(v["cases"]) for v in g) == summary["events"], "total events")
        require(sum(int(v["eligible"]) for v in g) == summary["eligible"], "total eligibility")
        macro = summary["four_cell_macro_auroc"]
        if all(v["q"] for v in g):
            same(macro, sum(float(v["q"]) for v in g)/4)
        else:
            require(macro is None, "incomplete macro")
    states = index("state_flags", lambda r: (r["cell"], int(r["horizon"]), float(r["c"])),
                   {(cell,t,c) for cell in CELLS for t in (2,3) for c in CUTS})
    for (cell,t,c), r in states.items():
        f = data["M5",cell,t]
        tp,fp,fn,tn = [int(r[x]) for x in ("TP","FP","FN","TN")]
        require(tp+fn == int(f["cases"]) and tn+fp == int(f["controls"]), "state labels")
        require(tp+fp == int(r["flagged"]), "flag count")
        if (tp+fn)*(tn+fp):
            auc = .5*(tp/(tp+fn)+tn/(tn+fp))
            same(r["binary_auroc"],auc)
            same(r["minus_q"],auc-float(f["q"]))
        else:
            require(r["binary_auroc"] == r["minus_q"] == "", "state undefined")


def main():
    for line in (ROOT/"SHA256SUMS").read_text().splitlines():
        digest, path = line.split(maxsplit=1)
        require(hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest, path)
    register = load("findings.json")
    require(register["operating_cutoff"] is None and not register["validated_forecast"], "scope")
    verify_resets(register)
    verify_control(register)
    verify_outcomes(register)
    print("Aggregate checks passed for the reset, control and forecast tables.")


if __name__ == "__main__":
    main()
