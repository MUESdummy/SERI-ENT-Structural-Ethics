"""Build the three assets from a clean tagged checkout. Output must be a new external directory."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
v = runpy.run_path(str(ROOT / "release/verify.py"))
require, folder, manifest = v["require"], v["FOLDER"], v["MANIFEST"]


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def build(dest):
    require(not dest.is_relative_to(ROOT), "Choose a new directory outside the checkout")
    revision = git("rev-parse", "HEAD").decode().strip()
    paths = []
    for entry in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        if name.startswith(b"archives/TBoS/"):
            continue
        path = name.decode("utf-8")
        require(meta.startswith(b"100644 blob "), "Unexpected mode or object " + path)
        paths.append(path)
    # Check index and working copy separately, including the export rule.
    require(not git("diff", "--no-ext-diff", "--name-only", "HEAD", "--", *paths), "Changed tracked file")
    require(not git("diff", "--cached", "--name-only", "HEAD"), "Staged edit")
    listed = v["inventory"](ROOT, revision, paths)
    dest.mkdir()
    data = (json.dumps(listed, ensure_ascii=False, indent=2) + "\n").encode()
    (dest / manifest).write_bytes(data)
    bundle = folder + ".zip"
    with ZipFile(dest / bundle, "x", compression=ZIP_STORED) as z:
        for item in listed["files"] + [{"path": manifest, "sha256": sha256(data).hexdigest()}]:
            path = item["path"]
            payload = data if path == manifest else (ROOT / path).read_bytes()
            require(sha256(payload).hexdigest() == item["sha256"], "Source changed during build")
            info = ZipInfo(folder + "/" + path, (2026, 12, 27, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, payload)
    checksums = "".join(sha256((dest / f).read_bytes()).hexdigest() + "  " + f + "\n" for f in [bundle, manifest])
    (dest / "SHA256SUMS").write_bytes(checksums.encode())
    print(len(paths), "files in commit", revision, "\n" + checksums)


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
