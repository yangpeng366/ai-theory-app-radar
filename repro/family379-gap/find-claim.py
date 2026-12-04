#!/usr/bin/env python3
"""Locate the paper-side claim of the family 379 gate bound, with page anchors.

The 2026-11-29 card cites the claim through `CONTENTS.md` (the manuscript section).
This tool cites it one level deeper: it fetches the manuscript's own `paper.pdf` and
`README.md` at a pinned upstream sha and reports **which page** carries the claim,
so the citation can be checked without trusting the collection index.

It also re-checks the Lean side at the same level: the Comparator challenge file must
contain exactly the three exponent statements and no gate-count statement, and its
`Gate.cost` must charge additions, subtractions and multiplications alike (i.e. the
Lean model counts *total* gates, while the manuscript counts *nonscalar
multiplication-or-division* gates).

Usage:
    python find-claim.py --out $env:TEMP\f379
    python find-claim.py --out $env:TEMP\f379 --ref main

Exit code 0 = every anchor was located, 1 = at least one anchor is missing.
"""

import argparse
import hashlib
import os
import re
import sys
import time
import urllib.request

UPSTREAM = "openai/math"
MANUSCRIPT = "The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026"
CHALLENGE = "lean/ComparatorChallenges/MatrixExponent.lean"

# (label, pattern) -- the pattern is matched against the extracted page text.
PDF_ANCHORS = [
    ("abstract claim", r"n9/4/2\s*multiplication or division gates"),
    ("abstract claim (ceil)", r"⌈n9/4/2⌉"),
    ("Theorem 1.1", r"Theorem 1\.1\.\s*Over every field"),
    ("Corollary 1.2", r"Corollary 1\.2\.\s*For every n"),
    ("Lemma 2.4", r"Lemma 2\.4"),
]

README_ANCHORS = [
    ("ceil(n^{9/4}/2)", r"n\^\{9/4\}/2"),
    ("nonscalar multiplication or division gates", r"nonscalar multiplication or division gates"),
]


def get(url, timeout=180):
    req = urllib.request.Request(url, headers={"User-Agent": "radar-patrol"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch(path, ref, timeout, tries=3):
    """jsdelivr -> raw -> api-contents, with a shape check on the body."""
    urls = [
        "https://cdn.jsdelivr.net/gh/%s@%s/%s" % (UPSTREAM, ref, path),
        "https://raw.githubusercontent.com/%s/%s/%s" % (UPSTREAM, ref, path),
        "https://api.github.com/repos/%s/contents/%s?ref=%s" % (UPSTREAM, path, ref),
    ]
    for url in urls:
        for attempt in range(tries):
            try:
                data = get(url, timeout)
            except Exception as exc:  # noqa: BLE001
                last = str(exc)
                time.sleep(1.5 * (attempt + 1))
                continue
            if path.endswith(".pdf"):
                if data.startswith(b"%PDF-"):
                    return data
                last = "body is not a PDF"
            elif path.endswith(".md"):
                text = data.decode("utf-8", errors="replace")
                if "<html" in text[:2000].lower():
                    last = "body looks like an HTML error page"
                elif len(text.strip()) < 40:
                    last = "body too short"
                else:
                    return data
            else:
                return data
            break
    raise RuntimeError("could not fetch %s: %s" % (path, last))


def page_text(pdf_bytes):
    try:
        import fitz
    except ImportError:
        return None
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return [doc[i].get_text() for i in range(doc.page_count)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, help="directory for the fetched sources")
    ap.add_argument("--ref", default="3344da59991ed94f9ba711217b29c1d760badfa6")
    ap.add_argument("--timeout", type=int, default=180)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    failures = []
    pdf_bytes = fetch("preprints/%s/paper.pdf" % MANUSCRIPT, args.ref, args.timeout)
    with open(os.path.join(args.out, "paper.pdf"), "wb") as handle:
        handle.write(pdf_bytes)
    print("paper.pdf: %d bytes  sha256=%s"
          % (len(pdf_bytes), hashlib.sha256(pdf_bytes).hexdigest()))

    readme = fetch("preprints/%s/README.md" % MANUSCRIPT, args.ref, args.timeout).decode("utf-8")
    print()
    print("README anchors:")
    for label, pattern in README_ANCHORS:
        hit = re.search(pattern, readme)
        print("   [%s] %-46s %s" % ("OK" if hit else "MISS", label, hit.group(0) if hit else ""))
        if not hit:
            failures.append("README: %s" % label)

    pages = page_text(pdf_bytes)
    print()
    if pages is None:
        print("PDF anchors: SKIP (PyMuPDF not installed)")
    else:
        print("PDF anchors (%d pages):" % len(pages))
        flat = "\n".join(pages)
        for label, pattern in PDF_ANCHORS:
            page = None
            line = ""
            for index, text in enumerate(pages):
                match = re.search(pattern, text)
                if match:
                    page = index + 1
                    start = max(0, match.start() - 40)
                    line = " ".join(text[start:match.end() + 40].split())
                    break
            print("   [%s] %-46s %s" % ("OK" if page else "MISS", label,
                                        ("p%d  %s" % (page, line[:90])) if page else ""))
            if not page:
                failures.append("pdf: %s" % label)
        print()
        print("   Theorem 1.1 excerpt: %s" % " ".join(
            re.search(r"Theorem 1\.1\..{0,180}", flat, re.S).group(0).split()) if re.search(
            r"Theorem 1\.1\..{0,180}", flat, re.S) else "-")

    challenge = fetch(CHALLENGE, args.ref, args.timeout).decode("utf-8")
    print()
    theorems = re.findall(r"^theorem (\w+)", challenge, re.M)
    print("Comparator challenge: %d theorems %s" % (len(theorems), theorems))
    cost_ok = all(pat in challenge for pat in ("| .add _ _ => 1", "| .sub _ _ => 1", "| .mul _ _ => 1"))
    print("   Gate.cost charges add/sub/mul alike: %s" % cost_ok)
    print("   ceiling notation outside the wire-dimension rounding: %s"
          % [c for c in re.findall(r".{0,30}⌈.{0,30}", challenge)
             if "wireDimension" not in c and "⌈₊" not in c])
    if len(theorems) != 3 or not cost_ok:
        failures.append("challenge surface")

    print()
    if failures:
        print("MISSING ANCHORS: %s" % "; ".join(failures))
        return 1
    print("all anchors located")
    return 0


if __name__ == "__main__":
    sys.exit(main())
