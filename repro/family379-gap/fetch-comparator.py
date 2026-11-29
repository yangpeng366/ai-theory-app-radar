#!/usr/bin/env python3
"""Re-fetch the eight Comparator sources of family 379 and rewrite the manifest.

    python repro/family379-gap/fetch-comparator.py --check   # compare only
    python repro/family379-gap/fetch-comparator.py           # rewrite files

`--check` never writes and never touches the network: it re-hashes the local
files against `comparator/manifest.json` and exits 1 on drift, which is what CI
and a reviewer want.  The fetching mode goes through the GitHub contents API
(`Accept: application/vnd.github.raw`); it resolves `main` when `--ref` is not
given, then records the resolved commit in the manifest.

Only the eight files listed in `FILES` are requested.  Nothing here compiles
Lean, and nothing here reads a `paper.pdf`.
"""

import argparse
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
COMPARATOR = os.path.join(HERE, "comparator")
MANIFEST = os.path.join(COMPARATOR, "manifest.json")

API = "https://api.github.com/repos/openai/math"
FILES = (
    "ArithmeticHierarchy.lean",
    "ExactFourier.lean",
    "MatrixExponent.lean",
    "MultitapeWeakETH.lean",
    "NearSquareRootMultiplication.lean",
    "Sunflower.lean",
    "UniformFourier.lean",
    "VPVNP.lean",
)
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
        path = os.path.join(COMPARATOR, name)
        if not os.path.isfile(path):
            problems.append("%s missing" % name)
            continue
        with open(path, "rb") as handle:
            blob = handle.read()
        if hashlib.sha256(blob).hexdigest() != listed[name]["sha256"]:
            problems.append("%s sha256" % name)
        if len(blob) != listed[name]["bytes"]:
            problems.append("%s bytes" % name)
    if problems:
        print("DRIFT: " + ", ".join(problems))
        return 1
    print("OK: 8/8 files match comparator/manifest.json (ref_sha=%s)" % manifest["ref_sha"])
    return 0


def fetch(ref):
    if ref is None:
        head = json.loads(get(API + "/commits/main", "application/vnd.github+json"))
        ref = head["sha"]
        print("resolved main -> %s" % ref)
    entries = []
    for name in FILES:
        url = "%s/contents/lean/ComparatorChallenges/%s?ref=%s" % (API, name, ref)
        blob = get(url, "application/vnd.github.raw")
        with open(os.path.join(COMPARATOR, name), "wb") as handle:
            handle.write(blob)
        entries.append({
            "name": name,
            "bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
            "lines": blob.count(b"\n") + 1,
            "sorrys": blob.decode("utf-8").count("sorry"),
        })
        print("%-32s %6d bytes  %d sorries" % (name, len(blob), entries[-1]["sorrys"]))
    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = json.load(handle)
    manifest["ref"] = ref
    manifest["ref_sha"] = ref
    manifest["files"] = entries
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print("wrote %s" % os.path.relpath(MANIFEST, HERE))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="offline: compare local files to the manifest")
    parser.add_argument("--ref", help="commit or branch to fetch (default: resolved main)")
    args = parser.parse_args(argv)
    if args.check:
        return check()
    return fetch(args.ref)


if __name__ == "__main__":
    sys.exit(main())
