"""Verify the committed archive without opening sealed records or writing their contents."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "archives/TBoS/"
BASE = "469395358a03dc65543a5f0d34a77342b8b56096"
TREE = "2c44553c38669755ca5e74892d6a30e3b063af8b"

SUCCESSOR = "bd30165a2ad7b1242a5093a6adfec0d219d886f7"
SUCCESSOR_TREE = "7db6c328c493bda8a4ba5a2963db92b03a965d65"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def inventory(ref):
    files = {}
    for item in git("ls-tree", "-rz", ref, "--", PREFIX).split(b"\0"):
        if item:
            meta, name = item.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            require((mode, kind) == ("100644", "blob"), "unexpected entry type")
            files[name.decode()[len(PREFIX):]] = oid
    return files


def unique(pairs):
    values = dict(pairs)
    require(len(values) == len(pairs), "duplicate key")
    return values


def check_inventory(original, current):
    require(all(current.get(p) == h for p, h in original.items()), "reviewed entry changed or missing")


def verify(files, read):
    manifests = sorted(p for p in files if p.endswith(".json"))
    seen = set()
    groups = 0
    for manifest in manifests:
        doc = json.loads(read(manifest), object_pairs_hook=unique)
        legacy = manifest == "001/volumes.json"
        if legacy:
            require(doc["version"] == "TBoS/001", "unexpected archive version")
            volumes = doc["volumes"]
        else:
            require(type(doc["format"]) is int and doc["format"] == 1, "unexpected manifest format")
            volumes = [doc]
        require(isinstance(volumes, list) and volumes, "empty manifest")
        for volume in volumes:
            groups += 1
            digest = hashlib.sha256()
            size = 0
            require(isinstance(volume["parts"], list) and volume["parts"], "empty volume")
            for part in volume["parts"]:
                path = "001/" + part["file"] if legacy else part["path"]
                require(path in files and path.endswith(".bin") and path not in seen, "missing or duplicate part")
                seen.add(path)
                block = read(path)
                require(type(part["bytes"]) is int and len(block) == part["bytes"], "part length mismatch")
                require(hashlib.sha256(block).hexdigest() == part["sha256"], "part digest mismatch")
                digest.update(block)
                size += len(block)
            if not legacy:
                require(type(volume["bytes"]) is int and volume["bytes"] == size, "volume length mismatch")
            require(volume["sha256"] == digest.hexdigest(), "volume digest mismatch")
    opaque = set(files) - seen - set(manifests)
    for path in sorted(opaque):
        require(path.endswith(".bin") and len(read(path)) > 0, "unsupported or empty standalone file")
    return dict(manifests=len(manifests), groups=groups, parts=len(seen), standalone=len(opaque))


def main():
    require(git("rev-parse", BASE + ":" + PREFIX[:-1]).decode().strip() == TREE, "wrong baseline tree")
    require(git("rev-parse", SUCCESSOR + ":" + PREFIX[:-1]).decode().strip() == SUCCESSOR_TREE,
            "wrong successor tree")
    original, base, head = inventory(BASE), inventory(SUCCESSOR), inventory("HEAD")
    require(len(original) == 530 and len(base) == 536, "wrong baseline scope")
    check_inventory(original, base)
    check_inventory(base, head)
    with subprocess.Popen(["git", "--no-replace-objects", "cat-file", "--batch"], cwd=ROOT,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def read(path):
            oid = head[path]
            proc.stdin.write((oid + "\n").encode())
            proc.stdin.flush()
            actual, kind, n = proc.stdout.readline().decode().strip().split()
            require(actual == oid and kind == "blob", "incorrect object")
            payload = proc.stdout.read(int(n))
            require(len(payload) == int(n) and proc.stdout.read(1) == b"\n", "short read")
            require(hashlib.sha1(b"blob " + n.encode() + b"\0" + payload).hexdigest() == oid, "Git object mismatch")
            return payload

        with closing(proc.stdin):
            counts = verify(head, read)
        require(proc.wait() == 0, "Git read failed")
    if counts["standalone"] > 4:
        print("::warning::Additional standalone archive data need a manifest review")
    print(json.dumps(dict(scope="committed bytes only", protected_base_files=len(base), **counts)))


if __name__ == "__main__":
    main()
