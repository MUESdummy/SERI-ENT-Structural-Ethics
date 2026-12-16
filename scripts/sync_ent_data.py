#!/usr/bin/env python3
"""Download the selected ENT source records used by the SERI repository."""

import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen


OWNER = "MUESdummy"
REPOSITORY = "Emergent-Necessity-Theory-ENT"
BRANCH = "main"
FILES = (
    "docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md",
    "docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.json",
    "docs/data/ENT_AI_Proxy_Grid_2026-12-03.jsonl.gz",
    "docs/ENT_Documentary_Errata_2026-10-02.md",
    "AI Ethical Structurism— In Emergent Necessity theory.pdf",
)
MAX_FILE_SIZE = 5 * 1024 * 1024
TIMEOUT_SECONDS = 30


def fetch(url, max_size):
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "SERI-ENT-Structural-Ethics-source-sync",
        },
    )
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        content = response.read(max_size + 1)
    if len(content) > max_size:
        raise ValueError(f"Download exceeds {max_size} bytes: {url}")
    return content


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary.write(content)
        temporary_path = Path(temporary.name)
    os.replace(temporary_path, path)


def build_source_url(commit, source_path):
    encoded_path = "/".join(quote(part) for part in Path(source_path).parts)
    return (
        f"https://raw.githubusercontent.com/{OWNER}/{REPOSITORY}/"
        f"{commit}/{encoded_path}"
    )


def main():
    root = Path(__file__).resolve().parents[1]
    api_url = (
        f"https://api.github.com/repos/{OWNER}/{REPOSITORY}/commits/{BRANCH}"
    )
    commit_data = json.loads(fetch(api_url, 1024 * 1024))
    commit = commit_data.get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("GitHub returned an invalid source commit SHA")

    downloads = {}
    for source_path in FILES:
        if source_path.startswith("/") or ".." in Path(source_path).parts:
            raise ValueError(f"Unsafe source path: {source_path}")
        source_url = build_source_url(commit, source_path)
        downloads[source_path] = fetch(source_url, MAX_FILE_SIZE)

    destination_root = root / "upstream" / "ent"
    (destination_root / "SOURCE_COMMIT").unlink(missing_ok=True)
    for source_path, content in downloads.items():
        atomic_write(destination_root / source_path, content)
    atomic_write(destination_root / "SOURCE_COMMIT", f"{commit}\n".encode())
    print(f"Synced {len(downloads)} ENT files from {commit}")


if __name__ == "__main__":
    main()
