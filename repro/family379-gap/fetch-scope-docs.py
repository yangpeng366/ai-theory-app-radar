#!/usr/bin/env python3
"""Pin the `lean/docs/<family>.md` scope documents of the co-managed families.

The cross-family census (dedup-census.py) can only tell *which* families share a
Comparator challenge file if it can read every scope document, and that means
the network.  For the conclusion ledger to be checkable offline -- and for a
reviewer to see the exact wording behind a counting decision -- the four
documents that matter are pinned into the repository:

    107.md  109.md  130.md  379.md

They are fetched through the GitHub contents API
(`Accept: application/vnd.github.raw`) at a 40-hex commit, so the bytes are
reproducible and independent of `main` moving.  `evidence/scope/manifest.json`
records the commit, the byte count and the sha256 of every file.

    python repro/family379-gap/fetch-scope-docs.py --check   # offline, no writes
    python repro/family379-gap/fetch-scope-docs.py           # refetch and rewrite

`--check` never writes and never touches the network: it re-hashes the local
files against the manifest and exits 1 on drift, which is what CI wants.

Only scope documents are fetched.  Nothing here compiles Lean, and nothing here
reads a `paper.pdf`.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SCOPE = os.path.join(HERE, "evidence", "scope")
MANIFEST = os.path.join(SCOPE, "manifest.json")

API = "https://api.github.com/repos/openai/math"
# openai/math commit the family-379 review set was taken from; the eight
# Comparator sources in comparator/manifest.json carry the same ref_sha.
PINNED_REF = "3344da59991ed94f9ba711217b29c1d760badfa6"
FILES = ("107.md", "109.md", "130.md", "379.md")
USER_AGENT = "ai-theory-app-radar/family379-gap"


def get(url, accept, timeout=60):
    request = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def check():
    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = json.load(handle)
    listed = {entry["name"]: entry for entry in manifest["files"]}
    problems = []
    for name in FILES:
        path = os.path.join(SCOPE, name)
        if not os.path.isfile(path):
            problems.append("%s missing" % name)
            continue
        with open(path, "rb") as handle:
            blob = handle.read()
        # Normalise the line endings first: `core.autocrlf=true` gives a CRLF
        # working copy on Windows and an LF one on Linux, while the manifest
        # records the upstream LF bytes.  Hashing the checkout's raw bytes is the
        # trap that `G4` in check-gap.py already hit (see the 2026-12-05 round note).
        blob = blob.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        if hashlib.sha256(blob).hexdigest() != listed[name]["sha256"]:
            problems.append("%s sha256" % name)
        if len(blob) != listed[name]["bytes"]:
            problems.append("%s bytes" % name)
    if problems:
        print("DRIFT: " + ", ".join(problems))
        return 1
    print("OK: %d/%d scope documents match evidence/scope/manifest.json (ref_sha=%s)"
          % (len(FILES), len(FILES), manifest["ref_sha"]))
    return 0


def fetch(ref):
    os.makedirs(SCOPE, exist_ok=True)
    entries = []
    for name in FILES:
        url = "%s/contents/lean/docs/%s?ref=%s" % (API, name, ref)
        blob = get(url, "application/vnd.github.raw")
        with open(os.path.join(SCOPE, name), "wb") as handle:
            handle.write(blob)
        text = blob.decode("utf-8", errors="replace")
        entries.append({
            "name": name,
            "family": name[:-3],
            "bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
            "lines": blob.count(b"\n") + 1,
            "manuscripts": len(set(re.findall(r"preprints/([^/\)\s]+)/", text))),
            "challenge_refs": len(set(re.findall(r"\.\./ComparatorChallenges/([A-Za-z0-9_]+)\.lean", text))),
        })
        print("%-10s %6d bytes  %2d manuscripts  %2d challenge files"
              % (name, len(blob), entries[-1]["manuscripts"], entries[-1]["challenge_refs"]))
    manifest = {
        "schema": "ai-theory-app-radar/family379-scope-docs",
        "schema_version": 1,
        "repo": "openai/math",
        "ref": ref,
        "ref_sha": ref,
        "source": "https://api.github.com/repos/openai/math/contents/lean/docs/<name> "
                  "(Accept: application/vnd.github.raw)",
        "caveat": "取件按 40 位 sha 钉版；sha256 是本地实际字节。scope 文档是上游的 "
                  "自然语言陈述面，不是 Lean 证明体。",
        "files": entries,
    }
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print("wrote %s" % os.path.relpath(MANIFEST, HERE))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="offline: compare local files to the manifest")
    parser.add_argument("--ref", default=PINNED_REF, help="commit to fetch (default: the pinned sha)")
    args = parser.parse_args(argv)
    if args.check:
        return check()
    return fetch(args.ref)


if __name__ == "__main__":
    sys.exit(main())
