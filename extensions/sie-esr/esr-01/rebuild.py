"""Rebuild original ESR archives locally without distributing trained weights."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
FREEZE = "SERI_ESR_01_Freeze.zip"
FULL = "SERI_ESR_01.zip"
WEIGHTS = {"gru_171.npz", "gru_284.npz"}


def check(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}. Check the files and runtime.")


def prepare(recipe, root):
    names = set()
    for row in recipe["entries"]:
        name = row["name"]
        if name in names or ".." in Path(name).parts or Path(name).is_absolute():
            raise ValueError(f"Invalid archive entry {name}")
        names.add(name)
        if name in WEIGHTS:
            continue
        src = HERE / "study" / name
        check(src, row["sha256"])
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, root / name)
    if not WEIGHTS <= names:
        raise ValueError("Missing neural controls")


def build_archive(root, name, recipe):
    output = root / name
    with ZipFile(output, "x") as z:
        for row in recipe["entries"]:
            src = root / row["name"]
            check(src, row["sha256"])
            member = ZipInfo(row["name"], tuple(row["modified"]))
            member.external_attr = 0o100644 << 16
            z.writestr(member, src.read_bytes(), ZIP_DEFLATED, compresslevel=6)
    check(output, recipe["sha256"])
    print("Verified", name, recipe["sha256"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-only", action="store_true", help="Use only pre-run study inputs")
    parser.add_argument("--replay", action="store_true", help="Compare all fourteen study outputs")
    parser.add_argument("--save", type=Path, help="Write verified original ZIPs to a new local directory")
    args = parser.parse_args()
    if args.replay and args.freeze_only:
        parser.error("The original freeze has no outcomes to replay.")
    if args.save and args.save.exists():
        parser.error("Choose a new directory outside the repository.")
    if args.save and args.save.resolve().is_relative_to(HERE.parent):
        parser.error("Keep reconstructed archives outside the extension.")
    recipes = json.loads((HERE / "archives.json").read_bytes())
    names = [FREEZE] if args.freeze_only else [FREEZE, FULL]
    env = dict(os.environ, PYTHONPATH="", PYTHONHASHSEED="1901", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prepare(recipes[names[-1]], root)
        # Isolate training from all study scenarios, keys and predictions.
        train = root / "build"
        train.mkdir()
        shutil.copyfile(HERE / "train.py", train / "train.py")
        shutil.copyfile(root / "model.py", train / "model.py")
        subprocess.run([sys.executable, "-B", "train.py"], cwd=train, env=env, check=True)
        for filename in WEIGHTS:
            shutil.copyfile(train / filename, root / filename)
        for name in names:
            build_archive(root, name, recipes[name])
        if args.replay:
            subprocess.run([sys.executable, "-B", "replay.py"], cwd=root, env=env, check=True)
        if args.save:
            args.save.mkdir()
            for name in names:
                shutil.copyfile(root / name, args.save / name)


if __name__ == "__main__":
    main()
