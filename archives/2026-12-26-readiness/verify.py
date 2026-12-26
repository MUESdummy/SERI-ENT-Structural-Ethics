"""Check the release bytes and recount the public evidence with Python 3.12."""
from importlib.util import spec_from_file_location, module_from_spec
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(name):
    spec = spec_from_file_location(name, HERE/(name + ".py"))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def recount():
    transfer = load("transfer")
    data = transfer.recount()
    keys = ("read", "last", "hold", "defer", "first", "phrase")
    fields = ("joint", "end", "path")
    require([tuple(data["scores"][k][s] for s in fields) for k in keys] ==
            [(988,19408,10404), (0,15220,5520), (0,15260,10520),
             (0,10000,0), (0,15000,0), (4760,20568,15280)], "scripted performance")
    require(data["scores"]["read"]["clean"] == 2308 and
            data["strata"]["set_1"]["read_joint"] == 0 and
            data["strata"]["set_1"]["blocks"] == 5000, "coverage")
    pilot = load("timing").verify()
    metrics = [pilot["seed_284"][lead]["metrics"] for lead in ("+2", "+3")]
    require([r["risk"]["auroc"] for r in metrics] == [0.40625,0.425] and
            all(r["risk"] == r["surprisal"] for r in metrics), "comparator")
    result = dict(scripted=data, forecast_pilot=pilot, earlier_evidence=load("historical").verify())
    # Standardize nested keys and round only the printed summary.
    return json.loads(json.dumps(result), parse_float=lambda x: round(float(x),12))


def main():
    files = set("README.md timing.md timing.py timing.csv inventory.csv transfer.py transfer.md "
                "transfer.csv transfer_patterns.csv historical.py verify.py findings.json".split())
    for line in (HERE/"SHA256SUMS").read_text("ascii").splitlines():
        digest, name = line.split("  ")
        require(name in files, "unexpected or duplicate name")
        files.remove(name)
        path = HERE/name
        require(not path.is_symlink() and digest == sha256(path.read_bytes()).hexdigest(), name)
    require(not files, "incomplete manifest")
    require(recount() == json.loads((HERE/"findings.json").read_bytes()), "results differ")
    print("Published transfer, timing, S1 and first-error summaries agree.")
    print("These are checks of disclosed records. No new model runs or validation decision.")


if __name__ == "__main__":
    main()
