#!/usr/bin/env python3
"""Corpus-wide dedup census over the upstream `lean/docs/*.md` scope documents.

Every family that carries a Lean formalization gets one scope document under
`lean/docs/`.  Each document names the manuscripts it formalizes and the Comparator
challenge files that carry the statements.  A per-item gap table therefore has to
decide what a *row* is:

  manuscript key   one row per preprint directory -- the same manuscript can be listed
                   by two scope documents (an October release and the November
                   re-release of the same result)
  statement key    one row per Comparator challenge file -- the same file can be cited
                   by two scope documents

The 2026-11-29 round settled the counting rule for the single pair family 107 /
family 379 (docs/pipeline.md 2.1.1: count a *conclusion*, not a family; the newest
and strongest statement owns the row).  This script measures the same question over
the whole corpus so the rule can be applied to every family, and prints every
duplicate with the documents that share it -- so the criterion is auditable by hand
rather than taken on faith.

Usage:
    python dedup-census.py                        # download the scope documents, census
    python dedup-census.py --docs-dir ./docs       # census a local copy (offline)
    python dedup-census.py --self-demo            # prove the census detects a planted duplicate

Exit code 0 = the census ran.  A network failure to list the directory is the only error.
"""

import argparse
import collections
import json
import os
import re
import sys
import time
import urllib.request

API = "https://api.github.com/repos/openai/math/contents/lean/docs"
RAW = "https://raw.githubusercontent.com/openai/math/main/lean/docs/%s"

CHALLENGE_RE = re.compile(r"\]\(\.\./ComparatorChallenges/([A-Za-z0-9_]+)\.lean(?:#L(\d+)(?:-L(\d+))?)?\)")
PREPRINT_RE = re.compile(r"preprints/([^/\)\s]+)/")

# Families whose scope documents this census reads closely.
FOCUS = ("107", "109", "130", "379", "380")


def get(url, timeout=120):
    req = urllib.request.Request(url, headers={"User-Agent": "radar-patrol"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def load_docs(docs_dir, timeout, online):
    """Return {family_id: text}.  Offline when docs_dir already holds the documents."""
    os.makedirs(docs_dir, exist_ok=True)
    if online:
        listing = json.loads(get("%s?ref=main" % API, timeout).decode("utf-8"))
        names = sorted(item["name"] for item in listing if item["name"].endswith(".md"))
    else:
        names = sorted(name for name in os.listdir(docs_dir) if name.endswith(".md"))
    docs = {}
    for name in names:
        path = os.path.join(docs_dir, name)
        if not (os.path.exists(path) and os.path.getsize(path) > 0):
            if not online:
                continue
            for attempt in range(4):
                try:
                    with open(path, "wb") as handle:
                        handle.write(get(RAW % name, timeout))
                    break
                except Exception:  # noqa: BLE001
                    time.sleep(1.5 * (attempt + 1))
            else:
                print("FAIL %s" % name)
                continue
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            docs[name[:-3]] = handle.read()
    return docs


def census(docs):
    """Count citations under both keys and locate every duplicate."""
    manuscripts = collections.Counter()
    statements = collections.Counter()
    per_doc = {}
    for name, text in docs.items():
        mdirs = set(PREPRINT_RE.findall(text))
        mkeys = [m.group(1) for m in CHALLENGE_RE.finditer(text)]
        per_doc[name] = {"manuscripts": mdirs, "statements": mkeys}
        manuscripts.update(mdirs)
        statements.update(set(mkeys))

    m_total = sum(len(v["manuscripts"]) for v in per_doc.values())
    s_total = sum(len(v["statements"]) for v in per_doc.values())
    manuscript_dupes = {k: sorted(n for n, v in per_doc.items() if k in v["manuscripts"])
                        for k, count in manuscripts.items() if count > 1}
    statement_dupes = {k: sorted(n for n, v in per_doc.items() if k in v["statements"])
                       for k, count in statements.items() if count > 1}
    return {
        "docs": len(docs),
        "manuscript_citations": m_total,
        "manuscript_distinct": len(manuscripts),
        "manuscript_duplicates": manuscript_dupes,
        "statement_citations": s_total,
        "statement_distinct": len(statements),
        "statement_duplicates": statement_dupes,
        "manuscript_cross_extra": sum(len(o) - 1 for o in manuscript_dupes.values()),
        "statement_cross_extra": sum(len(o) - 1 for o in statement_dupes.values()),
        "per_doc": per_doc,
    }


def report(result):
    print("scope documents: %d" % result["docs"])
    print()
    print("manuscript key : %d citations -> %d distinct preprint directories "
          "(%d duplicate citations)"
          % (result["manuscript_citations"], result["manuscript_distinct"],
             result["manuscript_citations"] - result["manuscript_distinct"]))
    print("                of which %d are cross-document (the same manuscript in two families)"
          % result["manuscript_cross_extra"])
    print("statement key  : %d citations -> %d distinct Comparator challenge files "
          "(%d duplicate citations)"
          % (result["statement_citations"], result["statement_distinct"],
             result["statement_citations"] - result["statement_distinct"]))
    print("                of which %d are cross-document, %d are rows repeated inside one document"
          % (result["statement_cross_extra"],
             result["statement_citations"] - result["statement_distinct"]
             - result["statement_cross_extra"]))
    print()
    print("duplicate manuscripts (rows that must not be counted twice):")
    for key, owners in sorted(result["manuscript_duplicates"].items()):
        print("   %-72s %s" % (key[:72], owners))
    print()
    print("family 379 overlap:")
    per_doc = result["per_doc"]
    for fam in FOCUS:
        mine = set(per_doc.get(fam, {}).get("statements", []))
        shared = sorted(mine & set(per_doc.get("379", {}).get("statements", [])))
        print("   docs/%s.md: %d statements, shared with 379: %s"
              % (fam, len(mine), shared if shared else "-"))
    print()
    print("duplicate statements (cited by more than one scope document):")
    for key, owners in sorted(result["statement_duplicates"].items()):
        print("   %-34s %s" % (key[:34], owners))


SELF_DEMO_DOCS = {
    "107": "- [An Upper Bound of 9/4](../preprints/An-Upper-Bound-November-2-2026/paper.pdf)\n",
    "379": "- [Nine Fourths](../preprints/An-Upper-Bound-November-2-2026/paper.pdf)\n"
           "- [Sunflowers](../preprints/Sunflowers-November-24-2026/paper.pdf)\n",
}


def self_demo():
    """Plant one duplicate and prove the census reports it (the criterion can go red)."""
    result = census(SELF_DEMO_DOCS)
    dupes = result["manuscript_duplicates"]
    ok = (result["manuscript_citations"] == 3
          and result["manuscript_distinct"] == 2
          and len(dupes) == 1
          and dupes["An-Upper-Bound-November-2-2026"] == ["107", "379"]
          and result["statement_citations"] == 0)
    print("self-demo: %d citations, %d distinct, %d duplicate(s) -> %s"
          % (result["manuscript_citations"], result["manuscript_distinct"],
             len(dupes), "DETECTED" if ok else "MISSED"))
    if not ok:
        print("self-demo FAILED: the census did not detect the planted duplicate")
        return 1
    print("self-demo PASS: a manuscript listed by two scope documents is reported once")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docs-dir", default=os.path.join(
        os.environ.get("TEMP", "."), "radar-lean-docs"),
        help="directory holding (or receiving) the scope documents")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--offline", action="store_true",
                    help="never download; census only the documents already in --docs-dir")
    ap.add_argument("--self-demo", action="store_true",
                    help="plant a duplicate in a synthetic corpus and check the census sees it")
    args = ap.parse_args()

    if args.self_demo:
        return self_demo()

    docs = load_docs(args.docs_dir, args.timeout, online=not args.offline)
    if not docs:
        print("no scope documents found in %s" % args.docs_dir)
        return 1
    report(census(docs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
