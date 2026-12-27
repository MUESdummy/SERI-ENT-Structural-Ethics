"""Check an extracted SERI release asset, then optionally recount and replay."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TAG = "v0.1-research"
FOLDER = "SERI-" + TAG
MANIFEST = FOLDER + ".manifest.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inventory(root, revision, paths):
    require(re.fullmatch("[0-9a-f]{40}", revision), "Invalid Git revision")
    paths = sorted(paths)
    require(len(paths) == len(set(p.casefold() for p in paths)), "Duplicate names")
    files = []
    for name in paths:
        p = root / name
        require(name == p.relative_to(root).as_posix() and "\\" not in name and
                ".." not in p.parts and not name.startswith(("archives/TBoS/", ".git/"))
                and name != MANIFEST and p.resolve() == p and p.is_file(), "Invalid file " + name)
        content = p.read_bytes()
        files.append(dict(path=name, bytes=len(content), sha256=hashlib.sha256(content).hexdigest()))
    return {"tag": TAG, "commit": revision, "format": 1, "files": files}


def verify():
    manifest = ROOT / MANIFEST
    require(manifest.is_file() and not manifest.is_symlink(),
            "Use the named research ZIP on the release page. GitHub's source archives omit the generated inventory.")
    expected = json.loads(manifest.read_bytes())
    paths = []
    for p in ROOT.rglob("*"):
        require(not p.is_symlink(), "Unexpected symlink " + str(p))
        if not p.is_dir() and p != manifest:
            paths.append(p.relative_to(ROOT).as_posix())
    actual = inventory(ROOT, expected["commit"], paths)
    if expected != actual:
        old = {r["path"]: r for r in expected["files"]}
        new = {r["path"]: r for r in actual["files"]}
        changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
        raise ValueError("Inventory mismatch. Check the manifest and these paths " + repr(changed[:10]))
    print("Verified", len(paths), "files at", actual["commit"], flush=True)


def perform(script, *args):
    path = ROOT / script
    subprocess.run([sys.executable, "-IB", path.name, *args], cwd=path.parent, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recount", action="store_true", help="Recount the two extension studies from saved rows")
    parser.add_argument("--full", action="store_true", help="Also run tests, archive checks and both full replays")
    options = parser.parse_args()
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"  # Child interpreters also run in the checked tree.
    require(__debug__ and not os.environ.get("PYTHONOPTIMIZE"), "Disable Python optimization")
    verify()
    extension = "extensions/sie-esr/"
    if options.recount or options.full:
        perform(extension + "audit_studies.py", "--check")
    if options.full:
        from importlib.metadata import version
        for package, want in [("numpy", "2.3.5"), ("jsonschema", "4.26.0")]:
            require(version(package) == want, "Install the tested requirements in REPRODUCE.md")
        subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=ROOT, check=True)
        for study in ("2026-12-19-paired", "2026-12-19-s1", "2026-12-19-sampling",
                      "2026-12-24-first-errors", "2026-12-26-attribution", "2026-12-26-foundation-04",
                      "2026-12-26-readiness", "2026-12-26-units"):
            script = "recount.py" if study.endswith("paired") else "verify.py"
            perform("archives/" + study + "/" + script)
        perform(extension + "test_audit_studies.py")
        perform(extension + "test_companion.py")
        perform(extension + "esr-01/rebuild.py", "--replay")
        perform(extension + "study/replay.py")
        print("Completed both replays. No new model sample or independent assessment.", flush=True)
    if options.recount or options.full:
        verify()


if __name__ == "__main__":
    main()
