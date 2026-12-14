#!/usr/bin/env python3
"""Re-fetch the eight Comparator sources of family 379 and rewrite the manifest.

    python repro/family379-gap/fetch-comparator.py --check                  # compare only
    python repro/family379-gap/fetch-comparator.py --verify <sha>           # compare with upstream
    python repro/family379-gap/fetch-comparator.py                           # rewrite files

`--check` never writes and never touches the network: it re-hashes the local
files against `comparator/manifest.json` and exits 1 on drift, which is what CI
and a reviewer want.  The fetching mode goes through the GitHub contents API
(`Accept: application/vnd.github.raw`); it resolves `main` when `--ref` is not
given, then records the resolved commit in the manifest.

`--verify <sha>` fetches the same eight files at that commit and compares them
with the local copy **without writing anything**.  Two digests are compared,
each against the same kind: the sha256 of the local file against the sha256 of
the upstream bytes, and the git blob sha1 of the upstream bytes against the
blob sha1 the contents API publishes for that path.  A blob sha1 is never equal
to a sha256, and treating the two as comparable reports every file as changed
when nothing changed (2026-12-15; see AGENTS.md, 实践与调试).

Only the eight files listed in `FILES` are requested.  Nothing here compiles
Lean, and nothing here reads a `paper.pdf`.
"""

import argparse
import hashlib
import json
import os
import datetime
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


def blob_sha1(data):
    """The git blob object id of `data` -- the digest the contents API publishes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def normalized(data):
    """The bytes with the line endings normalised to LF.

    A checkout is not the same bytes everywhere: `core.autocrlf=true` gives a
    CRLF working copy on Windows and an LF one on Linux, so the digest of the
    raw file would differ per platform.  The manifest records the upstream LF
    bytes; both digests are taken over the normalised text.
    """
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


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
            blob = normalized(handle.read())
        if hashlib.sha256(blob).hexdigest() != listed[name]["sha256"]:
            problems.append("%s sha256" % name)
        if len(blob) != listed[name]["bytes"]:
            problems.append("%s bytes" % name)
    if problems:
        print("DRIFT: " + ", ".join(problems))
        return 1
    print("OK: 8/8 files match comparator/manifest.json (ref_sha=%s)" % manifest["ref_sha"])
    return 0


def verify(ref):
    """Compare the upstream sources at `ref` with the local copies; write nothing."""
    listing = json.loads(get("%s/contents/lean/ComparatorChallenges?ref=%s" % (API, ref),
                             "application/vnd.github+json").decode("utf-8"))
    upstream = {item["name"]: item for item in listing if item["name"].endswith(".lean")}
    changed = []
    for name in FILES:
        url = "%s/contents/lean/ComparatorChallenges/%s?ref=%s" % (API, name, ref)
        blob = normalized(get(url, "application/vnd.github.raw"))
        path = os.path.join(COMPARATOR, name)
        if not os.path.isfile(path):
            changed.append(name)
            print("%-32s MISSING locally" % name)
            continue
        with open(path, "rb") as handle:
            local = normalized(handle.read())
        same_sha = hashlib.sha256(local).hexdigest() == hashlib.sha256(blob).hexdigest()
        same_blob = blob_sha1(local) == upstream.get(name, {}).get("sha")
        if same_sha and same_blob:
            print("%-32s identical (sha256 + blob sha1)" % name)
            continue
        changed.append(name)
        print("%-32s CHANGED (sha256 %s, blob sha1 %s)"
              % (name, "same" if same_sha else "differs", "same" if same_blob else "differs"))
    if changed:
        print("verify: %d file(s) differ from upstream %s" % (len(changed), ref[:12]))
        return 1
    print("verify: %d/%d file(s) identical to upstream %s" % (len(FILES), len(FILES), ref[:12]))
    return 0


def fetch(ref):
    if ref is None:
        head = json.loads(get(API + "/commits/main", "application/vnd.github+json"))
        ref = head["sha"]
        print("resolved main -> %s" % ref)
    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = json.load(handle)
    previous_sha = {entry["name"]: entry["sha256"] for entry in manifest.get("files", [])}
    previous_ref = manifest.get("ref_sha")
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
            "git_blob_sha1": blob_sha1(blob),
            "lines": blob.count(b"\n") + 1,
            "sorrys": blob.decode("utf-8").count("sorry"),
        })
        print("%-32s %6d bytes  %d sorries" % (name, len(blob), entries[-1]["sorrys"]))
    changed = sorted(entry["name"] for entry in entries
                   if previous_sha.get(entry["name"]) not in (None, entry["sha256"]))
    manifest["ref"] = ref
    manifest["ref_sha"] = ref
    manifest["files"] = entries
    manifest["fetched_at"] = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
    manifest["previous_ref_sha"] = previous_ref
    manifest["content_changed_since_previous_pin"] = changed
    print("pin %s: %d file(s), %d byte-changed since %s"
          % (ref[:12], len(entries), len(changed), (previous_ref or "?")[:12]))
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print("wrote %s" % os.path.relpath(MANIFEST, HERE))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="offline: compare local files to the manifest")
    parser.add_argument("--verify", metavar="REF",
                        help="compare the local copies with upstream REF; write nothing")
    parser.add_argument("--ref", help="commit or branch to fetch (default: resolved main)")
    args = parser.parse_args(argv)
    if args.check:
        return check()
    if args.verify:
        return verify(args.verify)
    return fetch(args.ref)


if __name__ == "__main__":
    sys.exit(main())
