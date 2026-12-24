"""Compare public revision 4 with matched SERI, ENT and wiki histories. Offline."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess

from check_publication_20261224 import run as check_register

ROOT = Path(__file__).resolve().parents[2]
SERI = "469395358a03dc65543a5f0d34a77342b8b56096"
ENT = "895b90a4798ffded9f0d34e4671c4f5f388e7bcc"
WIKI = "bca0d15b7ce52ff661ef912c2e4971469d673761"
OLD_WIKI = "c09af60f649f20764e9a5e08e978cb752e127cff"
WIKI_TREE = "672054f8c1a56b55f1069579511df98a599c656f"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def git(repo, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", repo, *args])


def read(repo, rev, path):
    git(repo, "merge-base", "--is-ancestor", rev, "HEAD")
    committed = git(repo, "cat-file", "blob", rev + ":" + path)
    require(git(repo, "cat-file", "blob", "HEAD:" + path) == committed == (repo / path).read_bytes(),
            "release changed, review as a successor: " + path)
    return committed


class Links(HTMLParser):
    def __init__(self, data):
        super().__init__()
        self.ids = []
        self.links = []
        self.feed(data.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)
            if key == "href" and value and value.startswith("#"):
                self.links.append(value)


def verify(ent, wiki, capture):
    lock = json.loads(read(ROOT, SERI, "tracking/release/tracker-3.json"))
    for path in lock["sources"].values():
        read(ROOT, SERI, path)
    require(git(wiki, "rev-parse", WIKI + "^").decode().strip() == OLD_WIKI, "wrong wiki parent")
    for revision in (WIKI, "HEAD"):
        require(git(wiki, "rev-parse", revision + "^{tree}").decode().strip() == WIKI_TREE,
                "different wiki edition")
    name = "SERI-First-Errors-2026-12-24.md"
    require(read(wiki, WIKI, name) == read(ent, ENT, "docs/wiki/" + name), "wiki first-error source")
    for path in ("seri.html", "seri-ar.html", "seri-tracker.html", "seri-tracker-ar.html"):
        source = Links(read(ent, ENT, path))
        actual = Links((capture / path[:-5]).read_bytes())
        require(actual.ids == source.ids and actual.links == source.links, "navigation mismatch: " + path)
        require(len(set(actual.ids)) == len(actual.ids), "duplicate anchor")
        require(all(ref[1:] in actual.ids for ref in actual.links if len(ref) > 1), "unresolved anchor")
    for key in ("pairs", "feed", "records"):
        path = "seri-tracker-" + key + ".json"
        require((capture / path).read_bytes() == read(ent, ENT, path), "capture mismatch: " + key)
    pairs = json.loads((capture / "seri-tracker-pairs.json").read_bytes())
    require(pairs == json.loads(read(ROOT, SERI, "archives/2026-12-19-sampling/joint.json")), "pairs")
    require(read(ROOT, SERI, "archives/2026-12-24-first-errors/findings.json") ==
            read(ent, ENT, "tracking/release/first-errors-2026-12-24.json"), "first-error counts")
    register = json.loads((capture / "seri-tracker-records.json").read_bytes())
    records = register["records"]
    fallback = [r for r in records if r["key"] == "fallback"]
    require(len(fallback) == 1 and fallback[0]["status"] == "open", "method disagreement lost")
    text = read(ROOT, SERI, "README.md").decode()
    require("binary segmentation if no window qualifies" in text and
            "that run contributes no cutoff" in text, "separate fallback policies")
    feed = json.loads((capture / "seri-tracker-feed.json").read_bytes())
    require(feed["revision"] == 4 and len(feed["fingerprints"]) == 31, "different feed edition")
    for key, path in lock["sources"].items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == feed["fingerprints"][key], key)
    check_register(ent, capture)
    print("Verified revision 4, both languages, public pairs, first errors, wiki and separate policies.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for key in ("ent", "wiki", "capture"):
        cli.add_argument(key, type=Path)
    a = cli.parse_args()
    verify(a.ent.resolve(), a.wiki.resolve(), a.capture.resolve())
