#!/usr/bin/env python3
"""Derive the co-management structure of the families that share a scope document.

`docs/pipeline.md` 2.1.1 counts a *conclusion*, not a family number.  That rule
was written for one pair (family 107 / family 379) and then generalised by hand.
This script does the generalisation mechanically, from pinned evidence only:

  * `evidence/scope/<family>.md` -- the upstream scope documents, pinned at
    commit 3344da5 by fetch-scope-docs.py;
  * `comparator/<file>.lean`      -- the Comparator challenge sources, pinned by
    fetch-comparator.py.

For every pair (claimant, implied) it reports:

  * the manuscripts both scope documents list (shared) and the ones only the
    implied family lists (unique) -- a manuscript is the preprint directory in
    the markdown link;
  * the Comparator challenge files both scope documents cite **with the same
    line range** -- that is the machine-level evidence that the two families
    carry the *same* Lean statement, not merely a similarly named one;
  * how much of the implied family's scope text survives verbatim inside the
    claimant's scope text (token coverage) -- "same statement" needs the prose
    too, because the scope text is where the strength of a claim lives.

Nothing here reaches the network and nothing writes into the repository; the
conclusion ledger (`radar/conclusion-index.json`) stores the result and
`tools/check_conclusion_index.py` checks the ledger against it.

Usage:
    python repro/family379-gap/derive-conclusion-index.py                     # the four focus families
    python repro/family379-gap/derive-conclusion-index.py --families all      # the whole corpus
    python repro/family379-gap/derive-conclusion-index.py --docs-dir DIR      # census another directory
    python repro/family379-gap/derive-conclusion-index.py --out /tmp/overlap.json

Exit codes: 0 = derived; 1 = the pinned evidence is missing or unreadable.
"""

import argparse
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCOPE_DIR = os.path.join(HERE, "evidence", "scope")
COMPARATOR_DIR = os.path.join(HERE, "comparator")

MANUSCRIPT_RE = re.compile(r"preprints/([^/\)\s]+)/")
LINK_RE = re.compile(
    r"\[([^\]]*)\]\(\.\./ComparatorChallenges/([A-Za-z0-9_]+)\.lean(?:#L(\d+)(?:-L(\d+))?)?\)")
HEADING_RE = re.compile(r"^#{2,3}\s+(.*?)\s*$")
FENCE_RE = re.compile(r"^```")


def normalize(text):
    """Collapse whitespace so a paragraph can be compared across documents."""
    return " ".join(text.split())


def tokens(text):
    return normalize(text).split(" ")


def read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def split_blocks(section):
    """Split a scope section into (subsection, kind, text) blocks.

    Paragraphs are separated by blank lines, fenced blocks are kept verbatim as
    their own block, and `### ` headings start a new subsection.
    """
    blocks = []
    subsection = ""
    buffer = []
    in_fence = False
    fence_lines = []

    def flush_paragraph():
        if not buffer:
            return
        text = "\n".join(buffer).strip()
        if text:
            blocks.append({"subsection": subsection, "kind": "paragraph", "text": text})
        del buffer[:]

    for line in section.splitlines():
        if FENCE_RE.match(line):
            if in_fence:
                fence_lines.append(line)
                blocks.append({"subsection": subsection, "kind": "fence",
                               "text": "\n".join(fence_lines)})
                fence_lines = []
                in_fence = False
            else:
                flush_paragraph()
                in_fence = True
                fence_lines = [line]
            continue
        if in_fence:
            fence_lines.append(line)
            continue
        heading = HEADING_RE.match(line)
        if heading:
            flush_paragraph()
            subsection = heading.group(1)
            continue
        if not line.strip():
            flush_paragraph()
            continue
        buffer.append(line)
    flush_paragraph()
    if in_fence and fence_lines:
        blocks.append({"subsection": subsection, "kind": "fence", "text": "\n".join(fence_lines)})
    return blocks


def parse_scope_doc(path):
    """Return the parsed shape of one upstream scope document."""
    text = read(path)
    scope_match = re.search(r"^##\s+Scope\s*$", text, re.MULTILINE)
    links_match = re.search(r"^##\s+Comparator links\s*$", text, re.MULTILINE)
    if not scope_match or not links_match:
        raise ValueError("%s: no Scope / Comparator links section" % path)
    scope_section = text[scope_match.end():links_match.start()]
    links_section = text[links_match.end():]

    manuscripts = sorted(set(MANUSCRIPT_RE.findall(text)))
    links = []
    for label, name, start, end in LINK_RE.findall(links_section):
        links.append({
            "label": normalize(label),
            "file": name + ".lean",
            "start": int(start) if start else None,
            "end": int(end) if end else (int(start) if start else None),
        })
    title = ""
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break

    blocks = split_blocks(scope_section)
    scope_text = "\n\n".join(block["text"] for block in blocks)
    return {
        "family": os.path.basename(path)[:-3],
        "title": title,
        "manuscripts": manuscripts,
        "links": links,
        "blocks": blocks,
        "scope_text": scope_text,
        "anchors": sorted({(link["file"], link["start"], link["end"]) for link in links}),
    }


def coverage(needle, haystack):
    """Fraction of `needle`'s tokens that appear in `haystack`, in order.

    This is "how much of the implied family's wording survives inside the
    claimant's wording".  It is 1.0 for a verbatim inclusion and drops when the
    claimant words the same statement differently (family 379 writes
    `omega_MM = omega(F;1,1,1) = 9/4` where family 107 writes
    `omega(F;1,1,1) = 9/4`).
    """
    a = tokens(needle)
    b = tokens(haystack)
    if not a:
        return 1.0
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    matched = sum(size for _, _, size in matcher.get_matching_blocks())
    return matched / float(len(a))


def anchor_key(anchor):
    return "%s#L%s-L%s" % (anchor[0], anchor[1], anchor[2])


def derive(families, docs_dir=None):
    """Read the pinned scope documents and derive the co-management structure.

    `families` is a list of family numbers; `None` means "every document in the
    directory", which is how the whole upstream corpus is censused.
    """
    docs = {}
    if families is None:
        directory = docs_dir or SCOPE_DIR
        if not os.path.isdir(directory):
            raise IOError("no scope document directory: %s" % directory)
        families = sorted(name[:-3] for name in os.listdir(directory) if name.endswith(".md"))
    else:
        directory = docs_dir or SCOPE_DIR
    for family in families:
        path = os.path.join(directory, "%s.md" % family)
        if not os.path.isfile(path):
            raise IOError("missing pinned scope document: %s" % path)
        docs[family] = parse_scope_doc(path)

    pairs = []
    for claimant in families:
        for implied in families:
            if claimant == implied:
                continue
            left = docs[claimant]
            right = docs[implied]
            shared_anchors = sorted(set(left["anchors"]) & set(right["anchors"]))
            shared_manuscripts = sorted(set(left["manuscripts"]) & set(right["manuscripts"]))
            if not shared_anchors and not shared_manuscripts:
                continue
            pairs.append({
                "claimant": claimant,
                "implied": implied,
                "shared_anchors": [
                    {"file": name, "start": start, "end": end} for name, start, end in shared_anchors
                ],
                "shared_anchor_keys": [anchor_key(a) for a in shared_anchors],
                "claimant_only_anchors": [
                    anchor_key(a) for a in sorted(set(left["anchors"]) - set(right["anchors"]))
                ],
                "implied_only_anchors": [
                    anchor_key(a) for a in sorted(set(right["anchors"]) - set(left["anchors"]))
                ],
                "shared_manuscripts": shared_manuscripts,
                "claimant_only_manuscripts": sorted(set(left["manuscripts"]) - set(right["manuscripts"])),
                "implied_only_manuscripts": sorted(set(right["manuscripts"]) - set(left["manuscripts"])),
                "scope_text_coverage": round(coverage(right["scope_text"], left["scope_text"]), 6),
                "comparator_files": sorted({a[0] for a in shared_anchors}),
            })
    anchor_owners = {}
    manuscript_owners = {}
    for family, doc in docs.items():
        for anchor in doc["anchors"]:
            anchor_owners.setdefault(anchor_key(anchor), []).append(family)
        for manuscript in doc["manuscripts"]:
            manuscript_owners.setdefault(manuscript, []).append(family)
    shared_anchors = {key: sorted(owners) for key, owners in anchor_owners.items() if len(owners) > 1}
    shared_manuscripts = {key: sorted(owners) for key, owners in manuscript_owners.items() if len(owners) > 1}
    unordered = {}
    for pair in pairs:
        key = tuple(sorted((pair["claimant"], pair["implied"])))
        entry = unordered.setdefault(key, {"families": list(key), "shared_anchors": [], "shared_manuscripts": []})
        entry["shared_anchors"].extend(pair["shared_anchor_keys"])
        entry["shared_manuscripts"].extend(pair["shared_manuscripts"])
    for entry in unordered.values():
        entry["shared_anchors"] = sorted(set(entry["shared_anchors"]))
        entry["shared_manuscripts"] = sorted(set(entry["shared_manuscripts"]))
    distinct_manuscripts = set(manuscript_owners)
    distinct_anchors = set(anchor_owners)
    census = {
        "documents": len(docs),
        "manuscript_citations": sum(len(doc["manuscripts"]) for doc in docs.values()),
        "manuscript_distinct": len(distinct_manuscripts),
        "manuscript_shared": len(shared_manuscripts),
        "anchor_citations": sum(len(doc["anchors"]) for doc in docs.values()),
        "anchor_distinct": len(distinct_anchors),
        "anchor_shared": len(shared_anchors),
        "shared_anchor_owners": shared_anchors,
        "shared_manuscript_owners": shared_manuscripts,
        "co_managed_pairs": [unordered[key] for key in sorted(unordered)],
    }
    return {
        "families": {
            family: {
                "title": doc["title"],
                "manuscripts": doc["manuscripts"],
                "anchors": [anchor_key(a) for a in doc["anchors"]],
            }
            for family, doc in docs.items()
        },
        "pairs": pairs,
        "census": census,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--families", default="107,109,130,379",
                        help="comma separated family numbers (default: 107,109,130,379)")
    parser.add_argument("--docs-dir", default=None,
                        help="directory holding the scope documents (default: the pinned evidence directory)")
    parser.add_argument("--census", action="store_true",
                        help="print the corpus census summary instead of the pair list")
    parser.add_argument("--out", default=None, help="write the derived JSON here")
    args = parser.parse_args(argv)

    families = None if args.families.strip() == "all" else [
        part.strip() for part in args.families.split(",") if part.strip()]
    try:
        result = derive(families, docs_dir=args.docs_dir)
    except (IOError, ValueError) as error:
        print("derive: %s" % error, file=sys.stderr)
        return 1

    text = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        try:
            shown = os.path.relpath(args.out, HERE)
        except ValueError:
            shown = args.out
        print("derive: wrote %s" % shown.replace(os.sep, "/"))
    else:
        sys.stdout.write(text)
    for pair in result["pairs"]:
        print("  %s -> %s: %d shared anchor(s), %d shared manuscript(s), scope coverage %.4f"
              % (pair["claimant"], pair["implied"], len(pair["shared_anchors"]),
                 len(pair["shared_manuscripts"]), pair["scope_text_coverage"]))
    if args.census:
        census = result["census"]
        print("census: %d document(s); manuscripts %d citations -> %d distinct (%d shared);"
              % (census["documents"], census["manuscript_citations"], census["manuscript_distinct"],
                 census["manuscript_shared"]))
        print("        statements %d citations -> %d distinct (%d shared)"
              % (census["anchor_citations"], census["anchor_distinct"], census["anchor_shared"]))
        print("co-managed pairs: %d" % len(census["co_managed_pairs"]))
        for pair in census["co_managed_pairs"]:
            print("  %s + %s: %d shared anchor(s), %d shared manuscript(s)"
                  % (pair["families"][0], pair["families"][1],
                     len(pair["shared_anchors"]), len(pair["shared_manuscripts"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
