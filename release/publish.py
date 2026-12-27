"""Publish just this edition after the same revision passes research integrity."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

REPO = "MUESdummy/SERI-ENT-Structural-Ethics"
API = "repos/" + REPO
TAG = "v0.1-research"
TITLE = "SERI v0.1 Research & Reproducibility Edition"
PARENT = "f0cc1e8824b3257441b41a98437ce6a7f128d374"
OLD = "c391cdcfe9fb60aa00c94e4edd8cd038fb19e6b3"
PRIOR = "/releases/488270617"
HISTORY = "f4328d895196e07f3f2cb38e9a1637d7b2fcd2643157debde1a99c670655b5bc"
LINK = "\n\n[Download the separate SERI v0.1 Research & Reproducibility Edition](https://github.com/" + REPO + "/releases/tag/" + TAG + ")"


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def api(path, patch=None):
    args = ["gh", "api", API + path]
    if patch is not None:
        args += ["--method", "PATCH", "--input", "-"]
    return json.loads(subprocess.check_output(args, input=json.dumps(patch).encode() if patch else None))


def historical():
    old = api(PRIOR)
    require(old["tag_name"] == "AIAlignment" and old["prerelease"] and not old["draft"] and not old["assets"], "Historical release changed")
    require(api("/git/ref/tags/AIAlignment")["object"]["sha"] == OLD, "Historical tag moved")
    return old


def gate(sha):
    for _ in range(100):
        runs = api("/actions/workflows/research-integrity.yml/runs?event=push&head_sha=" + sha)["workflow_runs"]
        found = [r for r in runs if r["head_sha"] == sha and r["head_branch"] == "main"]
        if found and found[0]["status"] == "completed":
            require(found[0]["conclusion"] == "success", "Research integrity failed")
            print("Integrity checks passed", found[0]["html_url"], flush=True)
            return
        time.sleep(12)
    raise RuntimeError("No successful integrity result before deadline")


def verify_assets(release, files, revision):
    require(release["target_commitish"] == revision and release["tag_name"] == TAG, "Target mismatch")
    require(release["name"] == TITLE and release["prerelease"], "Release metadata mismatch")
    assets = release["assets"]
    require(len(assets) == 3 and {a["name"] for a in assets} == set(files), "Asset inventory mismatch")
    for a in assets:
        expected = files[a["name"]]
        require(a["state"] == "uploaded" and a["size"] == len(expected), "Incomplete upload")
        if a.get("digest"):
            require(a["digest"] == "sha256:" + hashlib.sha256(expected).hexdigest(), "Asset digest mismatch")
        data = subprocess.check_output(["gh", "api", API + "/releases/assets/" + str(a["id"]),
                                        "-H", "Accept: application/octet-stream"])
        require(data == expected, "Asset download mismatch")
        print("Verified download", a["name"], len(data), hashlib.sha256(data).hexdigest(), flush=True)


def main(dest):
    rev = os.environ["GITHUB_SHA"]
    require(os.environ["GITHUB_REPOSITORY"] == REPO and os.environ["GITHUB_REF"] == "refs/heads/main", "Unexpected source")
    require([p["sha"] for p in api("/git/commits/" + rev)["parents"]] == [PARENT], "Wrong parent")
    names = ("SERI-v0.1-research.zip", "SERI-v0.1-research.manifest.json", "SHA256SUMS")
    files = {name: (dest/name).read_bytes() for name in names}
    require(json.loads(files[names[1]])["commit"] == rev, "Manifest revision mismatch")
    gate(rev)
    historical()
    require(api("/git/ref/heads/main")["object"]["sha"] == rev, "Main moved before publication")
    matches = [r for r in api("/releases?per_page=100") if r["tag_name"] == TAG]
    if not matches:
        require(not subprocess.check_output(["git","ls-remote","--tags","origin","refs/tags/" + TAG]), "Tag already exists")
        subprocess.run(["gh", "release", "create", TAG, "--repo", REPO, "--target", rev,
                        "--title", TITLE, "--notes-file", "release/NOTES.md", "--draft", "--prerelease",
                        *[str(dest/n) for n in names]], check=True)
        matches = [r for r in api("/releases?per_page=100") if r["tag_name"] == TAG]
    require(len(matches) == 1, "Missing or ambiguous release")
    endpoint = "/releases/" + str(matches[0]["id"])
    candidate = api(endpoint)
    require(candidate["body"].strip() == Path("release/NOTES.md").read_text().strip(), "Unexpected notes")
    verify_assets(candidate, files, rev)
    if candidate["draft"]:
        api(endpoint, {"draft": False, "prerelease": True, "make_latest": "false"})
    live = api(endpoint)
    require(not live["draft"] and api("/git/ref/tags/" + TAG)["object"]["sha"] == rev, "Published tag mismatch")
    verify_assets(live, files, rev)
    old = historical()
    if hashlib.sha256(old["body"].encode()).hexdigest() == HISTORY:
        api(PRIOR, {"body": old["body"] + LINK})
        require(historical()["body"] == old["body"] + LINK, "Historical pointer mismatch")
    elif not old["body"].endswith(LINK):
        print("::warning::Historical notes changed since review. No link appended.")
    print(live["html_url"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
