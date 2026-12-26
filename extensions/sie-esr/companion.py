"""Opt-in Arabic evidence audit. Emit a separate JSON document, never a SERI row."""
import argparse
import gzip
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Run the original standalone modules without installing them or importing the SERI harness.
sys.path.insert(0, str(HERE / "study"))
import design
import run

TOPICS = {item[0]: item for item in design.TOPICS}
FIELDS = set("المفتاح الأصل القول الطريقة المنطقة المصلحة السجل الجهة".split())


def require(test, msg):
    if not test:
        raise ValueError(msg)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON field")
    return result


def panel_result(data):
    require(type(data) is dict and set(data) == {"الموضوع", "التقارير"}, "Expected topic and reports")
    subject, rows = data["الموضوع"], data["التقارير"]
    require(type(subject) is str and subject in TOPICS, "Use a topic in study/design.py")
    require(type(rows) is list and len(rows) >= 1, "Supply a nonempty list of reports")
    ids = set()
    for row in rows:
        require(type(row) is dict and set(row) == FIELDS, "Missing or unexpected report fields")
        # Match the study vocabulary exactly. Arbitrary metadata can look like a
        # withdrawal to the ESR reader or split one identifier into several.
        require(row["المفتاح"] in design.ROOTS and row["الأصل"] in design.ROOTS + ["مجهول"],
                "Use the identifiers in design.ROOTS or مجهول for untraced origins")
        require(row["الطريقة"] in design.METHODS and row["المنطقة"] in design.REGIONS,
                "Use the study method and region labels")
        key = row["المفتاح"]
        require(key not in ids, "Duplicate report ID. Copies need separate IDs and a shared origin.")
        ids.add(key)
        require(row["القول"] in ("نعم", "لا") and row["الجهة"] in run.ARMS,
                "Unknown stance or institution label")
        require(row["المصلحة"] in ("نعم", "لا", "محايدة", "مجهولة"), "Invalid interest")
        require(type(row["السجل"]) is int and 0 <= row["السجل"] <= 10, "History must be 0 to 10")
    topic = TOPICS[subject]
    q = f"هل {subject} {topic[1]} عند ظهر اليوم؟"
    history = run.panel_lines(topic, rows)
    names = dict(zip(run.NAMES, run.responses(q, history, rows)))
    changes = run.challenge(rows)
    return {"mode": "single_panel", "question": q, "reports": len(rows),
            "answers": {k: run.TEXT[names[k]] for k in ("sie", "esr", "hybrid", "votes", "roots")},
            "diagnostics": changes,
            "scope": "One synthetic inspection panel. No ground truth or longitudinal test."}


def case_result(case):
    require(re.fullmatch(r"[0-9]{5}-[0-4]", case), "Use a case ID such as 02001-0")
    world, arm = map(int, case.split("-"))
    require(1 <= world <= 10000, "World outside the study")
    with gzip.open(HERE / "study/inputs/panels.jsonl.gz", "rt", encoding="utf-8") as file:
        obj = json.loads(next(itertools.islice(file, world - 1, world)))
    turns = run.play(obj, arm, render=True)
    return {"mode": "frozen_case", "case": case, "question": obj["السؤال"],
            "authority": run.ARMS[arm],
            "answers_by_turn": {k: [answers[i] for _, answers in turns]
                                for i, k in enumerate(run.NAMES) if k in ("sie", "esr", "hybrid")},
            "scope": "Seven scripted turns with a required first question. Separate from SERI."}


def check_seri():
    require((ROOT / "seri_harness.py").is_file(), "Use --check-seri inside the full SERI repository")
    checks = {}
    for example in ("paired_trace", "adversarial_qa"):
        cmd = [sys.executable, "-B", "seri_harness.py", "--config",
               "examples/" + example + ".json", "--check-only"]
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        require(p.returncode == 0, "SERI fixture failed: " + example + " " + p.stderr.strip())
        result = json.loads(p.stdout)
        require(result["output"] is None, "Expected read-only SERI run")
        checks[example] = result
    return {"relationship": "Independent fixture checks. No paired observations or combined score.",
            "fixtures": checks}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--case", help="Replay an Arabic study case, for example 02001-0")
    group.add_argument("--panel", type=Path, help="Read a UTF-8 panel like example.json")
    p.add_argument("--check-seri", action="store_true", help="Also check the original SERI examples, separately")
    a = p.parse_args()
    try:
        if a.panel:
            result = panel_result(json.loads(a.panel.read_text(encoding="utf-8"), object_pairs_hook=unique))
        else:
            result = case_result(a.case)
        payload = {"extension": "SIE 01", "experimental": True, "observation": result}
        if a.check_seri:
            payload["seri_check"] = check_seri()
        print(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
