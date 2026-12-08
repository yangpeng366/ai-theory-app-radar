#!/usr/bin/env python3
"""Build `repro/family379-gap/data/corpus-overlap.json`, the corpus-wide census.

The conclusion ledger (`radar/conclusion-index.json`) answers "which family owns
which conclusion" for the families it covers.  This file answers the wider
question it has to be consistent with: **across the whole upstream corpus, are
there other families that share a Comparator statement or a manuscript with
family 379?**

The census is derived from the pinned scope documents in
`evidence/scope/` -- 248 files at `openai/math` @ 3344da5 -- with two keys:

  statement key    the Comparator challenge file *and* the line range, i.e. the
                   exact Lean statement a scope document points at;
  manuscript key   the preprint directory a scope document lists.

Two families are co-managed when they share at least one key.  The output is
deterministic (sorted keys, no timestamps, no absolute paths), so the gate can
rebuild it and diff it byte for byte.

Usage:
    python repro/family379-gap/build-corpus-census.py
    python repro/family379-gap/build-corpus-census.py --stdout
    python repro/family379-gap/build-corpus-census.py --out /tmp/census.json

Exit codes: 0 = census written; 1 = the pinned corpus is unusable.
"""

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DERIVE = os.path.join(HERE, "derive-conclusion-index.py")
SCOPE_DIR = os.path.join(HERE, "evidence", "scope")
OUT = os.path.join(HERE, "data", "corpus-overlap.json")

SCHEMA = "ai-theory-app-radar/scope-census"
SCHEMA_VERSION = 1


def load_derive():
    spec = importlib.util.spec_from_file_location("derive_conclusion_index", DERIVE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    derive = load_derive()
    result = derive.derive(None, docs_dir=SCOPE_DIR)
    census = result["census"]
    manifest_path = os.path.join(SCOPE_DIR, "manifest.json")
    with open(manifest_path, encoding="utf-8") as handle:
        manifest = json.load(handle)

    return {
        "schema": SCHEMA,
        "schema_version": SCHEMA_VERSION,
        "upstream": {
            "repo": manifest["repo"],
            "ref_sha": manifest["ref_sha"],
            "scope_docs": "repro/family379-gap/evidence/scope",
        },
        "criteria": {
            "statement_key": "Comparator 挑战文件 + 行号区间（三元组）",
            "manuscript_key": "preprint 目录名",
            "co_managed": "两族共用同一语句键或同一稿件键",
            "note": "按「挑战文件名」去重的旧口径会把同一文件里的多个行区间算作一条；"
                    "本普查按三元组，故语句数与 12-05 普查的读数不同，两者不矛盾。",
        },
        "counts": {
            "documents": census["documents"],
            "manuscript_citations": census["manuscript_citations"],
            "manuscript_distinct": census["manuscript_distinct"],
            "manuscript_shared": census["manuscript_shared"],
            "anchor_citations": census["anchor_citations"],
            "anchor_distinct": census["anchor_distinct"],
            "anchor_shared": census["anchor_shared"],
            "co_managed_pairs": len(census["co_managed_pairs"]),
        },
        "shared_anchor_owners": census["shared_anchor_owners"],
        "shared_manuscript_owners": census["shared_manuscript_owners"],
        "co_managed_pairs": census["co_managed_pairs"],
        "directed_pairs": [
            {
                "claimant": pair["claimant"],
                "implied": pair["implied"],
                "shared_anchor_keys": pair["shared_anchor_keys"],
                "shared_manuscripts": pair["shared_manuscripts"],
                "scope_text_coverage": pair["scope_text_coverage"],
            }
            for pair in result["pairs"]
        ],
    }


def render(census):
    return json.dumps(census, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=None, help="output path (default: %s)" % OUT)
    parser.add_argument("--stdout", action="store_true", help="print the census instead of writing it")
    args = parser.parse_args(argv)

    try:
        census = build()
    except (IOError, ValueError) as error:
        print("census: %s" % error, file=sys.stderr)
        return 1
    text = render(census)
    if args.stdout:
        sys.stdout.write(text)
        return 0
    out = args.out or OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    counts = census["counts"]
    print("census: %d document(s), %d co-managed pair(s), %d shared statement key(s)"
          % (counts["documents"], counts["co_managed_pairs"], counts["anchor_shared"]))
    print("wrote %s" % os.path.relpath(out, ROOT).replace(os.sep, "/"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
