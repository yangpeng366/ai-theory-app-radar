#!/usr/bin/env python3
"""Check whether the pinned Comparator anchors still point at the same declarations.

The conclusion ledger cites statements by *file and line range*
(`MatrixExponent.lean#L106-L107`).  Those line ranges were read from the
Comparator sources pinned at commit 3344da5.  Upstream keeps editing those
files, so a line range that is correct today may point somewhere else next
week -- and a ledger that quietly points elsewhere is worse than no ledger.

This script fetches the same Comparator sources at a current commit and, for
every anchor the ledger records, compares three things with the pinned copy:

  declaration   the declaration names recorded in the ledger still stand in
                the pinned file (checked offline, always);
  same range    the upstream file still has the same declaration at the *same*
                line range -- the anchor is still the statement it claims;
  moved         the declaration still exists upstream, but at a different
                line range -- the anchor needs re-pointing.

Usage:
    python repro/family379-gap/check-anchor-drift.py
    python repro/family379-gap/check-anchor-drift.py --ref <sha>
    python repro/family379-gap/check-anchor-drift.py --json

Exit codes: 0 = every anchor still points at the same declaration; 1 = at
least one anchor drifted (or a fetch failed).
"""

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COMPARATOR = os.path.join(HERE, "comparator")
LEDGER = os.path.join(ROOT, "radar", "conclusion-index.json")
API = "https://api.github.com/repos/openai/math"
DEFAULT_REF = "main"
USER_AGENT = "ai-theory-app-radar/family379-gap"
DECL_RE = re.compile(r"^\s*(?:noncomputable\s+)?(?:theorem|lemma|def|abbrev|structure|inductive)\s+([A-Za-z0-9_.']+)")


def get(url, timeout=60, accept=None):
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def normalized(data):
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def declarations(lines):
    """The declaration names on each line of a file."""
    found = {}
    for number, line in enumerate(lines, start=1):
        match = DECL_RE.match(line)
        if match:
            name = match.group(1)
            # A declaration may be namespace-qualified (`theorem Foo.bar`); the
            # ledger records the bare name, so index both (same convention as G3).
            found.setdefault(name, []).append(number)
            found.setdefault(name.rsplit(".", 1)[-1], []).append(number)
    return found


def resolve(ref):
    payload = json.loads(get("%s/commits/%s" % (API, ref)).decode("utf-8"))
    return payload["sha"], payload["commit"]["committer"]["date"]


def anchors_from_ledger():
    with open(LEDGER, encoding="utf-8") as handle:
        ledger = json.load(handle)
    anchors = []
    for entry in ledger["entries"]:
        for anchor in entry["anchors"]:
            anchors.append({
                "entry": entry["id"],
                "file": anchor["file"],
                "start": anchor["start"],
                "end": anchor["end"],
                "decls": list(anchor.get("decls", [])),
            })
    return anchors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ref", default=DEFAULT_REF, help="upstream commit or branch (default: main)")
    parser.add_argument("--json", action="store_true", help="print the findings as JSON")
    args = parser.parse_args(argv)

    sha, date = resolve(args.ref)
    print("upstream %s = %s (%s)" % (args.ref, sha, date))

    anchors = anchors_from_ledger()
    files = sorted({anchor["file"] for anchor in anchors})
    upstream = {}
    for name in files:
        data = get("%s/contents/lean/ComparatorChallenges/%s?ref=%s" % (API, name, sha),
                   accept="application/vnd.github.raw")
        upstream[name] = normalized(data).decode("utf-8").splitlines()

    findings = []
    drifted = 0
    for anchor in anchors:
        path = os.path.join(COMPARATOR, anchor["file"])
        with open(path, "rb") as handle:
            pinned = normalized(handle.read()).decode("utf-8").splitlines()
        current = upstream[anchor["file"]]
        pinned_decls = declarations(pinned)
        current_decls = declarations(current)
        window = "\n".join(current[anchor["start"] - 1:anchor["end"]])
        status = "same"
        detail = ""
        for decl in anchor["decls"]:
            if decl not in pinned_decls:
                status = "unknown-in-pin"
                detail = "%s is not declared in the pinned file" % decl
            elif decl not in current_decls:
                status = "gone-upstream"
                detail = "%s no longer exists upstream" % decl
            elif decl not in window:
                where = current_decls[decl][0]
                status = "moved"
                detail = "%s is now at L%d (anchor says L%d-L%d)" % (decl, where, anchor["start"], anchor["end"])
        findings.append({
            "entry": anchor["entry"],
            "file": anchor["file"],
            "anchor": "L%d-L%d" % (anchor["start"], anchor["end"]),
            "decls": anchor["decls"],
            "status": status,
            "detail": detail,
            "pinned_sha256": hashlib.sha256("\n".join(pinned).encode("utf-8")).hexdigest()[:16],
            "upstream_sha256": hashlib.sha256("\n".join(current).encode("utf-8")).hexdigest()[:16],
        })
        if status != "same":
            drifted += 1

    if args.json:
        print(json.dumps({"ref": sha, "date": date, "findings": findings}, ensure_ascii=False, indent=2))
    else:
        for finding in findings:
            print("%-38s %-24s %-18s %s" % (finding["entry"], finding["file"], finding["anchor"],
                                            finding["status"] if finding["status"] == "same"
                                            else "%s: %s" % (finding["status"], finding["detail"])))
        print("anchors: %d, drifted: %d" % (len(findings), drifted))
    return 1 if drifted else 0


if __name__ == "__main__":
    sys.exit(main())
