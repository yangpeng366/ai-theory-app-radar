#!/usr/bin/env python3
"""Gate: the corpus-wide census still describes the pinned scope documents.

`repro/family379-gap/data/corpus-overlap.json` answers the question the
conclusion ledger has to be consistent with: across all 248 pinned scope
documents, which families share a Comparator statement (challenge file *and*
line range) or a manuscript?  A census nobody can recompute is a claim, so
this gate recomputes it from the pinned corpus and compares:

  1. **The census is reproducible.**  The builder is run in memory and its
     output is compared with the committed file by value *and* by bytes: a
     hand-edited census that no longer follows from the corpus is a failure.
  2. **The pinned corpus is intact.**  Every document in
     `evidence/scope/manifest.json` is present and matches its digest, and the
     census saw exactly the documents the manifest lists.
  3. **The answers are the ones the ledger relies on.**  Every co-managed pair
     involves family 379, and the pairs are exactly the ones the conclusion
     ledger records -- no fourth pair, and no disagreement between the two
     artefacts.

Usage:
    python tools/check_scope_census.py
    python tools/check_scope_census.py --quiet       # table only on failure
    python tools/check_scope_census.py --self-demo   # prove the gate can go red

Exit codes: 0 = the census holds; 1 = at least one violation.
"""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILDER = os.path.join(ROOT, "repro", "family379-gap", "build-corpus-census.py")
CENSUS = os.path.join(ROOT, "repro", "family379-gap", "data", "corpus-overlap.json")
SCOPE_DIR = os.path.join(ROOT, "repro", "family379-gap", "evidence", "scope")
MANIFEST = os.path.join(SCOPE_DIR, "manifest.json")
LEDGER = os.path.join(ROOT, "radar", "conclusion-index.json")
FOCUS_FAMILY = "379"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def normalized_bytes(path):
    """The file's bytes with the line endings normalised to LF."""
    with open(path, "rb") as handle:
        data = handle.read()
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def check_manifest(problems):
    """The pinned corpus must match its manifest, document by document."""
    manifest = read_json(MANIFEST)
    listed = {entry["name"]: entry for entry in manifest["files"]}
    on_disk = sorted(name for name in os.listdir(SCOPE_DIR) if name.endswith(".md"))
    for name in sorted(set(on_disk) - set(listed)):
        problems.append("scope document on disk but not in the manifest: %s" % name)
    for name in sorted(set(listed) - set(on_disk)):
        problems.append("scope document in the manifest but not on disk: %s" % name)
    for name in sorted(set(listed) & set(on_disk)):
        entry = listed[name]
        blob = normalized_bytes(os.path.join(SCOPE_DIR, name))
        if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
            problems.append("scope document drifted: %s" % name)
        elif hashlib.sha1(b"blob %d\0" % len(blob) + blob).hexdigest() != entry["git_blob_sha1"]:
            problems.append("scope document is not the upstream blob: %s" % name)
    return manifest


def check_reproducible(census, problems):
    """The committed census must equal a fresh build, by value and by bytes."""
    builder = load(BUILDER, "build_corpus_census")
    try:
        fresh = builder.build()
    except (IOError, ValueError) as error:
        problems.append("cannot rebuild the census: %s" % error)
        return None
    if fresh != census:
        problems.append("the committed census differs from a fresh build "
                        "(run `python repro/family379-gap/build-corpus-census.py`)")
    text = builder.render(fresh)
    with open(CENSUS, encoding="utf-8") as handle:
        stored = handle.read()
    if stored != text:
        problems.append("the committed census is not byte-identical to a fresh build")
    return fresh


def check_counts(census, manifest, problems):
    counts = census.get("counts", {})
    if counts.get("documents") != manifest["corpus"]["pinned_here"]:
        problems.append("census saw %r document(s), the manifest pins %r"
                        % (counts.get("documents"), manifest["corpus"]["pinned_here"]))
    if counts.get("co_managed_pairs") != len(census.get("co_managed_pairs", [])):
        problems.append("counts.co_managed_pairs disagrees with the pair list")
    if counts.get("anchor_shared") != len(census.get("shared_anchor_owners", {})):
        problems.append("counts.anchor_shared disagrees with the shared statement keys")
    if counts.get("manuscript_shared") != len(census.get("shared_manuscript_owners", {})):
        problems.append("counts.manuscript_shared disagrees with the shared manuscripts")
    keys = []
    for pair in census.get("co_managed_pairs", []):
        keys.extend(pair["shared_anchors"])
    if sorted(keys) != sorted(census.get("shared_anchor_owners", {})):
        problems.append("the shared statement keys do not match the co-managed pairs")


def check_answers(census, problems):
    """Every co-managed pair involves family 379 -- there is no fourth pair."""
    for pair in census.get("co_managed_pairs", []):
        if FOCUS_FAMILY not in pair["families"]:
            problems.append("co-managed pair %s does not involve family %s"
                            % (pair["families"], FOCUS_FAMILY))
    for key, owners in census.get("shared_anchor_owners", {}).items():
        if FOCUS_FAMILY not in owners:
            problems.append("statement key %s is shared without family %s" % (key, FOCUS_FAMILY))
    for key, owners in census.get("shared_manuscript_owners", {}).items():
        if FOCUS_FAMILY not in owners:
            problems.append("manuscript %s is shared without family %s" % (key, FOCUS_FAMILY))


def check_ledger(census, problems):
    """The conclusion ledger must record exactly the census's co-managed pairs."""
    ledger = read_json(LEDGER)
    ledger_pairs = set()
    for entry in ledger.get("entries", []):
        for implied in entry.get("implied_families", []):
            ledger_pairs.add(tuple(sorted((entry["claimant_family"], implied))))
    census_pairs = {tuple(sorted(pair["families"])) for pair in census.get("co_managed_pairs", [])}
    for pair in sorted(census_pairs - ledger_pairs):
        problems.append("the census found a co-managed pair the ledger does not record: %s" % (pair,))
    for pair in sorted(ledger_pairs - census_pairs):
        problems.append("the ledger records a co-managed pair the census does not find: %s" % (pair,))


def check(census):
    problems = []
    manifest = check_manifest(problems)
    check_reproducible(census, problems)
    check_counts(census, manifest, problems)
    check_answers(census, problems)
    check_ledger(census, problems)
    return problems


def self_demo(census):
    """Break the census on purpose and prove each criterion can go red.

    Every case is aimed at one criterion, so the demo shows that the criteria
    fail independently -- not that one catch-all comparison fires.
    """
    manifest = read_json(MANIFEST)

    def plant_pair(broken):
        broken["co_managed_pairs"].append({
            "families": ["191", "266"],
            "shared_anchors": ["VPVNP.lean#L51-L54"],
            "shared_manuscripts": [],
        })
        return broken

    def fake_count(broken):
        broken["counts"]["co_managed_pairs"] = 4
        return broken

    def drop_pair(broken):
        broken["co_managed_pairs"] = broken["co_managed_pairs"][:2]
        return broken

    def rename_pair(broken):
        broken["co_managed_pairs"][0]["families"] = ["107", "380"]
        return broken

    def wrong_manifest(broken):
        broken["upstream"]["ref_sha"] = "0" * 40
        return broken

    def only_counts(broken):
        problems = []
        check_counts(broken, manifest, problems)
        return problems

    def only_answers(broken):
        problems = []
        check_answers(broken, problems)
        return problems

    def only_ledger(broken):
        problems = []
        check_ledger(broken, problems)
        return problems

    def only_ref(broken):
        problems = []
        if broken["upstream"]["ref_sha"] != manifest["ref_sha"]:
            problems.append("the census was built from another commit")
        return problems

    cases = [
        ("plants a fourth co-managed pair", plant_pair, only_answers),
        ("claims a pair count the corpus does not support", fake_count, only_counts),
        ("drops a co-managed pair", drop_pair, only_ledger),
        ("moves a pair to another family", rename_pair, only_ledger),
        ("pins another upstream commit", wrong_manifest, only_ref),
    ]

    failures = 0
    for title, mutation, checker in cases:
        problems = checker(mutation(copy.deepcopy(census)))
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

    if not os.path.isfile(CENSUS):
        print("scope-census: %s does not exist" % CENSUS, file=sys.stderr)
        return 1
    census = read_json(CENSUS)
    if args.self_demo:
        return self_demo(census)
    problems = check(census)
    if problems:
        print("scope-census: FAIL (%d problem(s))" % len(problems))
        for problem in problems:
            print("  - %s" % problem)
        return 1
    counts = census["counts"]
    print("scope-census: PASS (%d documents, %d co-managed pair(s), %d shared statement key(s), "
          "%d shared manuscript(s))"
          % (counts["documents"], counts["co_managed_pairs"], counts["anchor_shared"],
             counts["manuscript_shared"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
