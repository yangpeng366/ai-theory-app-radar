#!/usr/bin/env python3
"""Gate: `radar/conclusion-index.json` still describes the pinned upstream evidence.

The conclusion ledger is the machine-readable half of the counting rule in
`docs/pipeline.md` 2.1.1: it says which conclusion belongs to which family,
which older family is implied by it, and on what evidence.  A ledger nobody
checks is just prose with JSON punctuation, so this gate checks it against the
*files* it cites:

  1. **The pinned evidence is intact.**  Every scope document and every
     Comparator source the ledger relies on still hashes to the value recorded
     in `evidence/scope/manifest.json` and `comparator/manifest.json`.
  2. **Every anchor points at a statement.**  The Comparator file exists, the
     line range is inside it, the recorded declarations are on those lines,
     and the file carries at least one `sorry` -- i.e. it is a statement
     surface, not a proof surface.
  3. **Co-management is real.**  When an entry says family B is implied by
     family A, the two scope documents must cite the *same* Comparator file
     with the *same* line range, and B's scope prose must survive inside A's
     (token coverage >= 0.95).  The reverse direction must fail that test, or
     the two families would be reversed.
  4. **The ledger is complete and non-duplicating.**  Every Comparator anchor
     of the claimant family is claimed by exactly one entry, no anchor is
     claimed twice, no entry counts a conclusion twice, and no pair of
     families is implied in both directions.
  5. **Nothing is left unaccounted for.**  Every manuscript that only the
     implied family lists has an explicit disposition, and every merged
     sub-conclusion points at a manuscript the pair really shares.
  6. **The stored overlap snapshot matches a fresh derivation.**
     `repro/family379-gap/derive-conclusion-index.py` recomputes it from the
     pinned scope documents; a difference means the ledger is stale.

Usage:
    python tools/check_conclusion_index.py
    python tools/check_conclusion_index.py --quiet      # table only on failure
    python tools/check_conclusion_index.py --self-demo  # prove the gate can go red

Exit codes: 0 = the ledger holds; 1 = at least one violation.
"""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LEDGER = os.path.join(ROOT, "radar", "conclusion-index.json")
CENSUS = os.path.join(ROOT, "repro", "family379-gap", "data", "corpus-overlap.json")
DERIVE = os.path.join(ROOT, "repro", "family379-gap", "derive-conclusion-index.py")
COMPARATOR = os.path.join(ROOT, "repro", "family379-gap", "comparator")
SCOPE_MANIFEST = os.path.join(ROOT, "repro", "family379-gap", "evidence", "scope", "manifest.json")
COMPARATOR_MANIFEST = os.path.join(COMPARATOR, "manifest.json")

SCHEMA = "ai-theory-app-radar/conclusion-index"
# How much of the implied family's scope prose has to survive inside the
# claimant's prose before the two may be called the same statement.
MIN_COVERAGE = 0.95

REQUIRED_ENTRY_FIELDS = (
    "id", "statement", "claimant_family", "implied_families", "counted_as",
    "evidence_level", "anchors", "shared_manuscripts", "implication",
    "merged_sub_conclusions", "implied_manuscript_accounting", "boundary",
)
REQUIRED_ROOT_FIELDS = ("schema", "schema_version", "upstream", "rule", "entries", "overlap")
DECL_RE = re.compile(r"\b(?:theorem|lemma|def|abbrev|structure|inductive)\s+([A-Za-z0-9_.']+)")


def load_derive_module():
    spec = importlib.util.spec_from_file_location("derive_conclusion_index", DERIVE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def normalized_bytes(path):
    """The file's bytes with the line endings normalised to LF.

    A checkout is not the same bytes everywhere: `core.autocrlf=true` gives a
    CRLF working copy on Windows and an LF one on Linux, so a digest of the
    raw file would differ per platform.  Normalising first describes the file's
    content rather than one checkout's line endings.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def anchor_key(anchor):
    return "%s#L%s-L%s" % (anchor["file"], anchor["start"], anchor["end"])


def check_evidence(problems):
    """The pinned scope documents and Comparator sources must be intact."""
    scope = read_json(SCOPE_MANIFEST)
    for entry in scope["files"]:
        path = os.path.join(SCOPE_MANIFEST.rsplit("scope", 1)[0], "scope", entry["name"])
        if not os.path.isfile(path):
            problems.append("scope document missing: %s" % entry["name"])
            continue
        blob = normalized_bytes(path)
        if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
            problems.append("scope document drifted: %s" % entry["name"])
    comparator = read_json(COMPARATOR_MANIFEST)
    for entry in comparator["files"]:
        path = os.path.join(COMPARATOR, entry["name"])
        if not os.path.isfile(path):
            problems.append("Comparator source missing: %s" % entry["name"])
            continue
        blob = normalized_bytes(path)
        if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
            problems.append("Comparator source drifted: %s" % entry["name"])


def check_structure(ledger, problems):
    for field in REQUIRED_ROOT_FIELDS:
        if field not in ledger:
            problems.append("ledger has no %r field" % field)
    if ledger.get("schema") != SCHEMA:
        problems.append("ledger schema is %r, expected %r" % (ledger.get("schema"), SCHEMA))
    if ledger.get("schema_version") != 1:
        problems.append("ledger schema_version is %r, expected 1" % ledger.get("schema_version"))
    entries = ledger.get("entries")
    if not isinstance(entries, list) or not entries:
        problems.append("ledger has no entries")
        return
    seen = set()
    for entry in entries:
        for field in REQUIRED_ENTRY_FIELDS:
            if field not in entry:
                problems.append("entry %r has no %r field" % (entry.get("id"), field))
        if entry.get("id") in seen:
            problems.append("duplicate entry id: %r" % entry.get("id"))
        seen.add(entry.get("id"))
        if entry.get("counted_as") != 1:
            problems.append("entry %r counts the conclusion %r times, expected 1"
                            % (entry.get("id"), entry.get("counted_as")))
        if not entry.get("statement"):
            problems.append("entry %r has no statement" % entry.get("id"))
        if not entry.get("boundary"):
            problems.append("entry %r has no boundary declaration" % entry.get("id"))
        if not entry.get("implied_families"):
            if entry.get("implication", {}).get("basis") != "family-exclusive":
                problems.append("entry %r has no implied family and is not family-exclusive"
                                % entry.get("id"))


def check_anchors(ledger, problems):
    """Every anchor must point at a real declaration on a real statement file."""
    used = {}
    for entry in ledger.get("entries", []):
        for anchor in entry.get("anchors", []):
            key = anchor_key(anchor)
            if key in used:
                problems.append("anchor %s claimed twice (%s and %s)" % (key, used[key], entry["id"]))
            used[key] = entry["id"]
            path = os.path.join(COMPARATOR, anchor["file"])
            if not os.path.isfile(path):
                problems.append("entry %r cites a missing Comparator file: %s" % (entry["id"], anchor["file"]))
                continue
            with open(path, encoding="utf-8") as handle:
                lines = handle.read().replace("\r\n", "\n").splitlines()
            start, end = anchor["start"], anchor["end"]
            if not (1 <= start <= end <= len(lines)):
                problems.append("entry %r cites %s#L%s-L%s, outside the file (%d lines)"
                                % (entry["id"], anchor["file"], start, end, len(lines)))
                continue
            window = "\n".join(lines[start - 1:end])
            for decl in anchor.get("decls", []):
                if decl not in window:
                    problems.append("entry %r: %s is not declared at %s" % (entry["id"], decl, key))
            if not DECL_RE.search(window):
                problems.append("entry %r: %s carries no declaration" % (entry["id"], key))
            text = "\n".join(lines)
            if "sorry" not in text:
                problems.append("entry %r: %s has no `sorry` -- it is not a statement surface"
                                % (entry["id"], anchor["file"]))


def check_completeness(ledger, derived, problems):
    """Every Comparator anchor of a claimant family is claimed exactly once."""
    for family, info in derived["families"].items():
        entries = [e for e in ledger.get("entries", []) if e.get("claimant_family") == family]
        if not entries:
            continue
        claimed = set()
        for entry in entries:
            for anchor in entry.get("anchors", []):
                claimed.add(anchor_key(anchor))
        upstream = set(info["anchors"])
        missing = sorted(upstream - claimed)
        extra = sorted(claimed - upstream)
        for key in missing:
            problems.append("family %s cites %s but no ledger entry claims it" % (family, key))
        for key in extra:
            problems.append("ledger claims %s for family %s, which its scope document does not cite"
                            % (key, family))


def check_co_management(ledger, derived, problems):
    """Shared anchors, shared manuscripts and the coverage thresholds."""
    pairs = {(p["claimant"], p["implied"]): p for p in derived["pairs"]}
    for entry in ledger.get("entries", []):
        claimant = entry.get("claimant_family")
        for implied in entry.get("implied_families", []):
            key = (claimant, implied)
            if key not in pairs:
                problems.append("entry %r: %s and %s share nothing in the pinned scope documents"
                                % (entry["id"], claimant, implied))
                continue
            pair = pairs[key]
            shared = set(pair["shared_anchor_keys"])
            for anchor in entry.get("anchors", []):
                if anchor_key(anchor) not in shared:
                    problems.append("entry %r: %s is not cited by both %s and %s"
                                    % (entry["id"], anchor_key(anchor), claimant, implied))
            for name in entry.get("shared_manuscripts", []):
                if name not in pair["shared_manuscripts"]:
                    problems.append("entry %r: manuscript %s is not listed by both %s and %s"
                                    % (entry["id"], name, claimant, implied))
            accounting = {row.get("manuscript") for row in entry.get("implied_manuscript_accounting", [])}
            only_implied = set(pair["implied_only_manuscripts"])
            for name in sorted(only_implied - accounting):
                problems.append("entry %r: manuscript %s is listed only by %s and has no disposition"
                                % (entry["id"], name, implied))
            for name in sorted(accounting - only_implied):
                problems.append("entry %r: manuscript %s is accounted for but %s does not list it alone"
                                % (entry["id"], name, implied))
            known = set(pair["shared_manuscripts"]) | only_implied
            for sub in entry.get("merged_sub_conclusions", []):
                source = sub.get("source")
                if source is not None and source not in known:
                    problems.append("entry %r: merged sub-conclusion cites an unknown manuscript %s"
                                    % (entry["id"], source))
                if not sub.get("numeric_check"):
                    problems.append("entry %r: merged sub-conclusion %r has no numeric check"
                                    % (entry["id"], sub.get("text")))
    # The direction of the implication must survive the prose test both ways.
    for (claimant, implied), pair in pairs.items():
        entry = next((e for e in ledger.get("entries", [])
                      if e.get("claimant_family") == claimant and implied in e.get("implied_families", [])), None)
        if entry is None:
            continue
        coverage = entry.get("implication", {}).get("scope_text_coverage")
        reverse = entry.get("implication", {}).get("reverse_scope_text_coverage")
        if coverage is None or coverage < MIN_COVERAGE:
            problems.append("entry %r: %s's scope prose does not survive in %s's (coverage %r < %s)"
                            % (entry["id"], implied, claimant, coverage, MIN_COVERAGE))
        if reverse is not None and reverse >= MIN_COVERAGE:
            problems.append("entry %r: %s's scope prose also survives in %s's (reverse coverage %r) -- "
                            "the implication direction is not decided"
                            % (entry["id"], claimant, implied, reverse))
        if coverage is not None:
            derived_coverage = pair["scope_text_coverage"]
            if abs(float(coverage) - derived_coverage) > 1e-6:
                problems.append("entry %r: recorded coverage %r differs from the derived %r"
                                % (entry["id"], coverage, derived_coverage))


def check_antisymmetry(ledger, problems):
    directions = set()
    for entry in ledger.get("entries", []):
        for implied in entry.get("implied_families", []):
            direction = (entry.get("claimant_family"), implied)
            if (implied, entry.get("claimant_family")) in directions:
                problems.append("families %s and %s are implied in both directions" % direction)
            directions.add(direction)


def check_corpus_census(ledger, problems):
    """The ledger must agree with the corpus-wide census.

    The ledger says which families are co-managed; the census says which families
    are co-managed *in the whole corpus*.  If the census finds a pair the ledger
    does not record, the ledger is incomplete; if the ledger records a pair the
    census does not find, the ledger is wrong.
    """
    pointer = ledger.get("rule", {}).get("corpus_census")
    if not pointer:
        problems.append("the ledger does not point at a corpus census")
        return
    path = os.path.join(ROOT, pointer.replace("/", os.sep))
    if not os.path.isfile(path):
        problems.append("the corpus census %s does not exist" % pointer)
        return
    with open(path, encoding="utf-8") as handle:
        census = json.load(handle)
    ledger_pairs = set()
    for entry in ledger.get("entries", []):
        for implied in entry.get("implied_families", []):
            ledger_pairs.add(tuple(sorted((entry.get("claimant_family"), implied))))
    census_pairs = {tuple(sorted(pair["families"])) for pair in census.get("co_managed_pairs", [])}
    for pair in sorted(census_pairs - ledger_pairs):
        problems.append("the corpus census found a co-managed pair the ledger does not record: %s" % (pair,))
    for pair in sorted(ledger_pairs - census_pairs):
        problems.append("the ledger records a co-managed pair the corpus census does not find: %s" % (pair,))


def check_overlap_snapshot(ledger, derived, problems):
    """The stored overlap must equal a fresh derivation from the pinned files."""
    pairs = {(p["claimant"], p["implied"]): p for p in derived["pairs"]}
    stored = ledger.get("overlap", {}).get("pairs", [])
    stored_keys = [(p.get("claimant"), p.get("implied")) for p in stored]
    if len(set(stored_keys)) != len(stored_keys):
        problems.append("overlap snapshot lists the same pair twice")
    for pair in stored:
        key = (pair.get("claimant"), pair.get("implied"))
        fresh = pairs.get(key)
        if fresh is None:
            problems.append("overlap snapshot has an unknown pair: %s -> %s" % key)
            continue
        for field in ("shared_manuscripts", "implied_only_manuscripts"):
            if list(pair.get(field, [])) != list(fresh[field]):
                problems.append("overlap snapshot %s -> %s: %s differs from the derivation"
                                % (key[0], key[1], field))
        stored_anchors = [anchor_key(a) for a in pair.get("shared_anchors", [])]
        if stored_anchors != list(fresh["shared_anchor_keys"]):
            problems.append("overlap snapshot %s -> %s: shared anchors differ from the derivation"
                            % (key[0], key[1]))
        if abs(float(pair.get("scope_text_coverage", -1)) - fresh["scope_text_coverage"]) > 1e-6:
            problems.append("overlap snapshot %s -> %s: scope coverage differs from the derivation"
                            % (key[0], key[1]))
        reverse = pairs.get((key[1], key[0]))
        if reverse is not None:
            if abs(float(pair.get("reverse_scope_text_coverage", -1)) - reverse["scope_text_coverage"]) > 1e-6:
                problems.append("overlap snapshot %s -> %s: reverse coverage differs from the derivation"
                                % (key[0], key[1]))


def check(ledger, derived):
    problems = []
    check_evidence(problems)
    check_structure(ledger, problems)
    check_anchors(ledger, problems)
    check_completeness(ledger, derived, problems)
    check_co_management(ledger, derived, problems)
    check_antisymmetry(ledger, problems)
    check_corpus_census(ledger, problems)
    check_overlap_snapshot(ledger, derived, problems)
    return problems


def self_demo(ledger, derived):
    """Break the ledger on purpose and prove the gate notices."""
    def mutate(entries):
        broken = copy.deepcopy(ledger)
        broken["entries"] = entries(broken["entries"])
        return broken

    cases = []

    def steal_anchor(entries):
        entries[0]["anchors"][0] = {"file": "MatrixExponent.lean", "start": 106, "end": 108,
                                     "decls": ["square_exponent"]}
        return entries

    def falsify_coverage(entries):
        entries[0]["implication"]["scope_text_coverage"] = 0.5
        return entries

    def double_count(entries):
        entries[1]["anchors"].append(dict(entries[0]["anchors"][0]))
        return entries

    def drop_disposition(entries):
        entries[0]["implied_manuscript_accounting"] = []
        return entries

    def count_twice(entries):
        entries[0]["counted_as"] = 2
        return entries

    def reverse_direction(entries):
        entries[0]["implied_families"] = ["109"]
        return entries

    cases.append(("claims an anchor the implied family does not cite", steal_anchor))
    cases.append(("records a coverage the prose does not have", falsify_coverage))
    cases.append(("claims the same anchor twice", double_count))
    cases.append(("leaves a manuscript without a disposition", drop_disposition))
    cases.append(("counts one conclusion twice", count_twice))
    cases.append(("reverses the implication direction", reverse_direction))

    failures = 0
    for title, mutation in cases:
        problems = check(mutate(mutation), derived)
        if problems:
            print("self-demo %-46s -> DETECTED (%s)" % (title, problems[0]))
        else:
            print("self-demo %-46s -> MISSED" % title)
            failures += 1
    if failures:
        print("self-demo FAILED: %d mutation(s) went unnoticed" % failures)
        return 1
    print("self-demo PASS: %d mutation(s) all detected" % len(cases))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quiet", action="store_true", help="table only on failure")
    parser.add_argument("--self-demo", action="store_true", help="prove the gate can go red")
    args = parser.parse_args(argv)

    if not os.path.isfile(LEDGER):
        print("conclusion-index: %s does not exist" % LEDGER, file=sys.stderr)
        return 1
    ledger = read_json(LEDGER)
    derive = load_derive_module()
    families = ledger.get("overlap", {}).get("families") or ["107", "109", "130", "379"]
    try:
        derived = derive.derive(families)
    except (IOError, ValueError) as error:
        print("conclusion-index: cannot derive the overlap: %s" % error, file=sys.stderr)
        return 1

    if args.self_demo:
        return self_demo(ledger, derived)

    problems = check(ledger, derived)
    if problems:
        print("conclusion-index: FAIL (%d problem(s))" % len(problems))
        for problem in problems:
            print("  - %s" % problem)
        return 1
    entries = ledger.get("entries", [])
    co_managed = sum(1 for e in entries if e.get("implied_families"))
    anchors = sum(len(e.get("anchors", [])) for e in entries)
    print("conclusion-index: PASS (%d entries, %d co-managed, %d anchors, %d families)"
          % (len(entries), co_managed, anchors, len(families)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
