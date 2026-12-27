"""Offline checks for the public study index, separate from SHA-256 verification."""
import json
import re
import unittest
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "https://github.com/MUESdummy/SERI-ENT-Structural-Ethics"
BLOB = REPO + "/blob/main/"
RAW = "https://raw.githubusercontent.com/MUESdummy/SERI-ENT-Structural-Ethics/main/"
RELEASE = "v0.1-research"
INDEXES = ("README.md", "RESEARCH_STATUS.md", "archives/README.md", "llms.txt")
# Each public index entry has a report, an exercise or replay, and public data.
STUDIES = {
    "2026-12-28-arabic-representation": ("Arabic representation", "check.py", "results.json", "as_of"),
    "2026-12-27-pv03": ("PV-03", "REPLAY.md", "catalog.json", "date"),
    "2026-12-27-pv04": ("PV-04", "REPLAY.md", "study.json", "datePublished"),
    "2026-12-27-pv05": ("PV-05", "TRY.md", "counts.json", "as_of"),
}
EARLIER = {"2026-12-24-first-errors": "findings.json",
           "2026-12-24-arabic-pressure": "observations.json"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def links(text):
    return re.findall(r"\]\(([^)\s]+)\)", text)


def read_public_files():
    files = {p: (ROOT / p).read_text(encoding="utf-8") for p in (*INDEXES, "codemeta.json")}
    for slug in (*EARLIER, *STUDIES):
        for name in ("README.md", "check.py", "TRY.md", "REPLAY.md", "counts.json", "results.json", "study.json",
                     "catalog.json", "measurement/results.json", "findings.json", "observations.json"):
            path = f"archives/{slug}/{name}"
            if (ROOT / path).is_file():
                files[path] = (ROOT / path).read_text(encoding="utf-8")
    return files


def verify(files):
    # A dated report also returns HTTP 200. Check what each index label opens.
    for label in ("Browse the dated study index", "أرشيف الأبحاث"):
        targets = re.findall(r"\[" + re.escape(label) + r"\]\(([^)]+)\)", files["README.md"])
        require(targets == ["archives/README.md"], "archive index link " + label)
    meta = json.loads(files["codemeta.json"])
    tag = REPO + "/releases/tag/" + RELEASE
    require(meta["releaseNotes"] == tag and meta["downloadUrl"] ==
            REPO + "/releases/download/" + RELEASE + "/SERI-v0.1-research.zip", "release")
    for page in INDEXES:
        require(tag in links(files[page]), "release link in " + page)
    latest = max(date.fromisoformat(slug[:10]) for slug in STUDIES)
    require(date.fromisoformat(meta["dateModified"]) >= latest, "metadata date")
    for page, pattern in (("RESEARCH_STATUS.md", r"^\*\*(\d+ \w+ \d{4})\*\*"),
                          ("llms.txt", r"^## Current research status · (\d+ \w+ \d{4})")):
        match = re.search(pattern, files[page], re.M)
        require(match, "status heading in " + page)
        reviewed = datetime.strptime(match[1], "%d %B %Y").date()
        require(reviewed >= latest, "status date in " + page)

    for slug in (*EARLIER, *STUDIES):
        path = "archives/" + slug + "/"
        readme = path + "README.md"
        entries = [e for e in meta["hasPart"] if e.get("url") == BLOB + readme]
        require(len(entries) == 1 and entries[0].get("@id") == BLOB + readme, "study identity " + slug)
        require(entries[0]["datePublished"] == slug[:10], "study date " + slug)
        require(readme in files and slug + "/README.md" in links(files["archives/README.md"]), "archive " + slug)
        name = EARLIER[slug] if slug in EARLIER else STUDIES[slug][2]
        for item in ([name, "measurement/results.json"] if slug.endswith("-pv04") else [name]):
            url = RAW + path + item
            require(path + item in files, "local data " + item)
            require(meta["relatedLink"].count(url) == 1 and url in links(files["llms.txt"]), "data link " + item)
        if slug in EARLIER:
            continue

        label, guide, _, key = STUDIES[slug]
        record = json.loads(files[path + name])
        require(record[key] == slug[:10] and label in entries[0]["name"], "report identity " + slug)
        require(path + guide in files, "instructions " + slug)
        require("## العربية" in files[readme].splitlines(), "Arabic section " + slug)
        for page in INDEXES:
            prefix = BLOB if page == "llms.txt" else ""
            folder = slug + "/" if page == "archives/README.md" else path
            report = prefix + folder + "README.md"
            rows = [links(line) for line in files[page].splitlines()
                    if label in line.split("](", 1)[0] and links(line)[:1] == [report]]
            require(len(rows) == 1 and prefix + folder + guide in rows[0], "paired links " + label + " in " + page)
            if page != "llms.txt":
                require(report + "#العربية" in rows[0], "Arabic link " + label + " in " + page)
            if label == "Arabic representation":
                require((RAW if prefix else "") + folder + name in rows[0], "representation data")
                require(record["framework"] == "SERI v0.1" and not record["validation"]
                        and not record["release_changed"] and not record["source_public"], "representation scope")
            if label in ("PV-04", "PV-05"):
                item = "measurement/results.json" if label == "PV-04" else "counts.json"
                require((RAW if prefix else "") + folder + item in rows[0], "results link " + label + " in " + page)
        if label == "PV-03":
            require(record["reference_release"] == RELEASE and all(record[k] is False for k in
                    ("changes_to_score", "changes_to_release", "independent_human_validation")), "PV-03 scope")
        elif label == "PV-04":
            require(record["url"] == REPO + "/tree/main/" + path.rstrip("/"), "PV-04 source")
        elif label == "PV-05":
            require(record["study"] == label and record["release"] == RELEASE and
                    record["is_validation"] is False, "PV-05 scope")


class Destinations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_public_files()

    def test_published_indexes(self):
        verify(self.source)

    def test_reject_changed_links_and_evidence(self):
        for file, old, new, reason in (
            ("llms.txt", "representation/results.json", "representation/no.json", "data link results.json"),
            ("README.md", "pv05/TRY.md", "pv04/REPLAY.md", "paired links PV-05"),
            ("archives/README.md", "pv04/measurement/results.json", "pv05/counts.json", "results link PV-04"),
            ("RESEARCH_STATUS.md", "pv03/README.md#العربية", "pv03/README.md#missing", "Arabic link PV-03"),
            ("llms.txt", "pv05/counts.json", "pv05/example.json", "data link counts.json"),
            ("archives/2026-12-27-pv04/README.md", "## العربية", "## Arabic", "Arabic section"),
        ):
            with self.subTest(file=file):
                changed = self.source[file].replace(old, new)
                self.assertNotEqual(changed, self.source[file])
                with self.assertRaisesRegex(ValueError, reason):
                    verify({**self.source, file: changed})
        with self.assertRaisesRegex(ValueError, "local data"):
            verify({k: v for k, v in self.source.items() if not k.endswith("/counts.json")})

    def test_reject_dated_report_as_archive(self):
        for label in ("Browse the dated study index", "أرشيف الأبحاث"):
            with self.subTest(label=label):
                old = f"[{label}](archives/README.md)"
                new = f"[{label}](archives/2026-12-18-methods/README.md)"
                with self.assertRaisesRegex(ValueError, "archive index link"):
                    verify({**self.source, "README.md": self.source["README.md"].replace(old, new)})

    def test_reject_stale_status(self):
        for page in ("RESEARCH_STATUS.md", "llms.txt"):
            with self.subTest(page=page):
                changed = self.source[page].splitlines()
                for i, line in enumerate(changed):
                    if line.startswith(("**", "## Current research status · ")):
                        changed[i] = re.sub(r"\d+ \w+ \d{4}", "26 December 2026", line)
                        break
                with self.assertRaisesRegex(ValueError, "status date"):
                    verify({**self.source, page: "\n".join(changed)})

    def test_reject_false_attribution(self):
        for key, value, reason in (("dateModified", "2026-12-26", "metadata date"),
                                   ("releaseNotes", REPO + "/releases/latest", "release")):
            meta = json.loads(self.source["codemeta.json"])
            meta[key] = value
            with self.assertRaisesRegex(ValueError, reason):
                verify({**self.source, "codemeta.json": json.dumps(meta)})
        meta = json.loads(self.source["codemeta.json"])
        meta["hasPart"].append(next(e for e in meta["hasPart"] if e["url"].endswith("pv05/README.md")))
        with self.assertRaisesRegex(ValueError, "study identity"):
            verify({**self.source, "codemeta.json": json.dumps(meta)})
        path = "archives/2026-12-27-pv05/counts.json"
        for value in (True, 0, "false"):
            counts = json.loads(self.source[path])
            counts["is_validation"] = value
            with self.assertRaisesRegex(ValueError, "PV-05 scope"):
                verify({**self.source, path: json.dumps(counts)})


if __name__ == "__main__":
    unittest.main()
