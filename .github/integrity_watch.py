"""Read-only integrity checks for the dated SERI records.

Usage: python -B .github/integrity_watch.py PATH_TO_ENT_CHECKOUT
Temporary monitor. It reports only problems that repeat on 10 confirmation runs.
"""
import csv
import datetime
import hashlib
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.parse

# State of main verified on 2026-12-23 at 16:06 UTC.
BASELINE = "af8d399d2abb46c98d9b74c0fc920f37f137064e"
WINDOW_END = datetime.datetime(2026, 12, 24, 10, tzinfo=datetime.timezone.utc)
CONFIRMATIONS = 10
# Records published without a checksum manifest.
DIGESTS = {
    "archives/TBoS/002/record.bin": "bffa6728153fdc611080c4f49c2649ee0c324c0448bd85b2fb97d01dc1fbadbe",
    "archives/TBoS/003/record.bin": "f19b69b0a56df6ef18fe441a1a975a2bb1e7a2299571a9d3f996f59771809bf0",
    "archives/TBoS/003/A/record.bin": "f11c82e448145b9cd8a91e055a3722ad3fe69c95756ef3ff36e607ca3a77a5a1",
    "archives/TBoS/004/record.bin": "4c37bd4ce367c553f941dad9ea188b5c18bd99ba50e5966805e744c962bd49db",
}


def run(*args, cwd="."):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=600)


def tracked(*patterns):
    out = run("git", "ls-files", "-z", "--", *patterns).stdout
    return [pathlib.Path(name) for name in out.split("\0") if name]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def history():
    if run("git", "merge-base", "--is-ancestor", BASELINE, "HEAD").returncode:
        return ["baseline commit is missing from history (rewrite or force-push)"]
    log = run("git", "log", "--full-history", "--diff-merges=first-parent",
              "--format=commit %h %s", "--name-status", "--diff-filter=MDRT",
              f"{BASELINE}..HEAD", "--", "archives", "papers")
    if log.returncode:
        return [log.stderr.strip()]
    return [line for line in log.stdout.splitlines() if line]


def manifests():
    problems = []
    for manifest in tracked("*SHA256SUMS"):
        for line in manifest.read_text().splitlines():
            digest, name = line.split(None, 1)
            path = manifest.parent / name.lstrip("*")
            if sha256(path) != digest:
                problems.append(f"{path} does not match {manifest}")
    return problems


def volumes():
    problems = []
    for manifest in tracked("*volumes.json"):
        for volume in json.loads(manifest.read_text())["volumes"]:
            whole = hashlib.sha256()
            for part in volume["parts"]:
                path = manifest.parent / part["file"]
                data = path.read_bytes() if path.is_file() else b""
                whole.update(data)
                if hashlib.sha256(data).hexdigest() != part["sha256"]:
                    problems.append(f"{path} does not match {manifest}")
            if whole.hexdigest() != volume["sha256"]:
                problems.append(f"volume {volume['name']} does not match {manifest}")
    return problems


def baseline_digests():
    return [f"{name} changed or missing" for name, digest in DIGESTS.items()
            if sha256(pathlib.Path(name)) != digest]


def data_files():
    problems = []
    for path in tracked("*.json", "*.csv"):
        try:
            text = path.read_text(encoding="utf-8-sig")
            if path.suffix == ".json":
                json.loads(text)
            elif len({len(row) for row in csv.reader(io.StringIO(text))}) > 1:
                problems.append(f"{path} has uneven rows")
        except (OSError, ValueError, csv.Error) as error:
            problems.append(f"{path}: {error}")
    return problems


def links():
    problems = []
    own = r"(?:raw\.githubusercontent\.com/{r}/main|github\.com/{r}/(?:blob|tree)/main)/([^\s)\"'<>\]]*)"
    own = own.format(r="MUESdummy/SERI-ENT-Structural-Ethics")
    for path in tracked("*.md", "*.txt", "*.json"):
        text = path.read_text(encoding="utf-8")
        targets = re.findall(own, text)
        if path.suffix == ".md":
            relative = re.findall(r"\]\((?!https?:|#|mailto:)([^)\s#]+)", text)
            targets += [str(path.parent / target) for target in relative]
        for target in targets:
            name = urllib.parse.unquote(target.split("#")[0]).rstrip("/.,")
            if name and not pathlib.Path(name).exists():
                problems.append(f"{path} links to missing {name}")
    return problems


def verifiers(ent):
    commands = [
        (".", ["-m", "unittest", "discover", "-s", "tests"]),
        ("archives/2026-12-19-s1", ["verify.py"]),
        ("archives/2026-12-19-sampling", ["verify.py"]),
        ("archives/2026-12-19-paired", ["recount.py"]),
    ]
    problems = []
    for cwd, args in commands:
        result = run(sys.executable, "-B", *args, cwd=cwd)
        if result.returncode:
            stderr = result.stderr
            if args[:2] == ["-m", "unittest"]:
                stderr = re.sub(r"(?m)^(Ran \d+ tests? in )\d+(?:\.\d+)?s$",
                                r"\g<1><time>s", stderr)
            problems.append(f"{cwd} {' '.join(args)}: {stderr.strip()[-300:]}")
    result = run(sys.executable, "-I", "-B", "papers/ent-bench-v04/verify_seri.py", ent, ".")
    published = pathlib.Path("papers/ent-bench-v04/seri_check.json")
    if result.returncode:
        problems.append(f"verify_seri.py: {result.stderr.strip()[-300:]}")
    elif json.loads(result.stdout) != json.loads(published.read_text()):
        problems.append("verify_seri.py output differs from seri_check.json")
    return problems


def attempt(check):
    try:
        return check()
    except Exception as error:  # a crashing check is a finding, not a reason to stop
        return [f"{type(error).__name__}: {error}"]


def main(ent):
    now = datetime.datetime.now(datetime.timezone.utc)
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and now > WINDOW_END:
        print("Watch window ended. Remove the integrity-watch files.")
        return 0
    head = run("git", "rev-parse", "--short", "HEAD").stdout.strip()
    report = [f"## Integrity watch: {head} at {now:%Y-%m-%d %H:%M} UTC", ""]
    failed = False
    checks = {
        "History is append-only": history,
        "Checksum manifests": manifests,
        "Split volumes": volumes,
        "Unmanifested records": baseline_digests,
        "JSON and CSV files": data_files,
        "In-repository links": links,
        "Tests and verifiers": lambda: verifiers(ent),
    }
    for title, check in checks.items():
        problems = attempt(check)
        if not problems:
            report.append(f"- PASS: {title}")
            continue
        repeats = dict.fromkeys(problems, 0)
        for _ in range(CONFIRMATIONS):
            observed = set(attempt(check))
            for problem in repeats:
                repeats[problem] += problem in observed
        confirmed = any(count == CONFIRMATIONS for count in repeats.values())
        failed |= confirmed
        label = "FAIL" if confirmed else "INTERMITTENT"
        report.append(f"- {label}: {title}")
        ordered = sorted(repeats, key=lambda problem: repeats[problem], reverse=True)
        for problem in ordered[:20]:
            count = repeats[problem]
            label = "FAIL" if count == CONFIRMATIONS else "INTERMITTENT"
            report.append(f"  - {label} (repeated {count}/{CONFIRMATIONS}): {problem}")
        if len(ordered) > 20:
            report.append(f"  - {len(ordered) - 20} more problem(s) omitted")
    added = run("git", "diff", "--name-only", "--diff-filter=A", BASELINE, "HEAD",
                "--", "archives", "papers").stdout.split("\n")
    added = [name for name in added if name]
    if added:
        report += ["", f"Note: {len(added)} file(s) added since the baseline:"]
        report += [f"- {name}" for name in added[:20]]
    text = "\n".join(report) + "\n"
    print(text)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(text)
    return int(failed)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(str(pathlib.Path(sys.argv[1]).resolve())))
