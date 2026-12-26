"""Offline release check. Run with python3 -I -B verify.py."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def module(name):
    spec = spec_from_file_location(name, HERE/(name + ".py"))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check():
    expected = {"README.md", "control.csv", "earlier.md", "earlier.py", "earlier.json",
                "stress.md", "stress.csv", "stress.py", "audit.py", "verify.py", "findings.json"}
    for line in (HERE/"SHA256SUMS").read_text("ascii").splitlines():
        digest, name = line.split("  ")
        require(name in expected, "duplicate or unexpected file")
        expected.remove(name)
        f = HERE/name
        require(not f.is_symlink() and sha256(f.read_bytes()).hexdigest() == digest, name)
    require(not expected, "incomplete manifest")
    audit, earlier, stress = (module(name) for name in ("audit", "earlier", "stress"))
    result = audit.results()
    result["earlier"] = earlier.verify()
    grid = stress.run()
    require(stress.csv_export(grid).encode() == (HERE/"stress.csv").read_bytes(), "grid")
    require(stress.report(grid).encode() == (HERE/"stress.md").read_bytes(), "grid report")
    result["stress"] = grid["summary"]
    require(result == json.loads((HERE/"findings.json").read_text("utf-8")), "published counts")
    require(result["control"]["shortcut_joint"] == 162 and
            result["control"]["masked_answer"] == 54 and
            result["synthetic_redesign"]["old_rule_joint"] == 54 and
            result["theory"]["examples_hits_total"]["double_diagonal"] == [20,36],
            "reference cases")
    # Reject every single-row omission. A wrong assistant answer should score lower,
    # while the structural counterexample stays unchanged.
    rows = audit.read_table(HERE/"control.csv")
    for i in range(len(rows)):
        try:
            audit.control(rows[:i] + rows[i+1:])
        except ValueError:
            continue
        raise ValueError("omission accepted")
    for key in ("answer", "line"):
        damaged = [dict(r) for r in rows]
        damaged[0][key] = "1" if key == "answer" else "3"
        scores = audit.control(damaged)
        require(scores["recorded_joint"] == 161 and scores["shortcut_joint"] == 162,
                "output contamination")
    for key, value in [("batch","1"), ("current","1"), ("chunk","7"), ("answer","3")]:
        damaged = [dict(r) for r in rows]
        damaged[0][key] = value
        try:
            audit.control(damaged)
        except ValueError:
            continue
        raise ValueError("corrupt control accepted")
    print("Attribution audit passed. Public counts, design checks and stress grid reproduced.")
    print("No fresh model inference, semantic adjudication or prospective validation.")


if __name__ == "__main__":
    check()
