#!/usr/bin/env python3
"""Family-379 formalization-gap checker: G1..G12, offline.

What this answers, and what it deliberately does not:

  * the 7 gap sentences that upstream `lean/docs/379.md` declares as
    "remains unformalized" are quoted verbatim in the local archive (G1);
  * the 14 Comparator rows of that document are reproduced as a table whose
    file / line-range / declaration triple resolves inside the 8 Comparator
    sources shipped next to this script (G2, G3, G4);
  * the Comparator surface is a statement surface, not a proof surface: every
    shipped file carries at least one `sorry` (G5);
  * the gate-count claim `ceil(n^{9/4}/2)` on the number of nonscalar
    multiplication-or-division gates is not reachable from what is stated:
    the arithmetic is checked (G6, G7) and the counting device is checked to
    be absent (G8);
  * family 107 and family 379 state overlapping claims; the dedup rule is
    checked to be numerically implied where it should be (G9) and to be
    written into `docs/pipeline.md` and the card (G10);
  * the table is internally consistent and the card cites it (G11, G12).

No Lean toolchain, no network, no `paper.pdf`.  A PASS says the texts and the
arithmetic line up with the table; it says nothing about whether any upstream
theorem is true.

Usage:
    python repro/family379-gap/check-gap.py
    python repro/family379-gap/check-gap.py --quiet
    python repro/family379-gap/check-gap.py --self-demo   # prove G1/G3 can fail

Exit codes: 0 = every check passed; 1 = at least one FAIL.
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

DOC379 = os.path.join(ROOT, "repro", "upstream-delta-20261124", "lean-docs-379.md")
SNAPSHOT = os.path.join(ROOT, "repro", "upstream-delta-20261124", "snapshot-20261128.json")
COMPARATOR = os.path.join(HERE, "comparator")
MANIFEST = os.path.join(COMPARATOR, "manifest.json")
ROWS_PATH = os.path.join(HERE, "data", "comparator-rows.json")
GAPS_PATH = os.path.join(HERE, "data", "gaps.json")
EVIDENCE_107 = os.path.join(HERE, "evidence", "contents-107.txt")
EVIDENCE_379 = os.path.join(HERE, "evidence", "contents-379.txt")
CARD = os.path.join(ROOT, "radar", "2026-11-29-family379-formalization-gap.md")
LEDGER = os.path.join(ROOT, "radar", "conclusion-index.json")
GATE = os.path.join(ROOT, "tools", "check_conclusion_index.py")
PIPELINE = os.path.join(ROOT, "docs", "pipeline.md")

EXPECTED_ROWS = 14
EXPECTED_GAPS = 7
ANCHOR_ROW_RE = re.compile(r"^\|.*\]\(\.\./ComparatorChallenges/[A-Za-z]+\.lean#L\d+-L\d+\)\s*\|")
DECL_RE = re.compile(r"^\s*(?:noncomputable\s+)?(?:theorem|lemma|def|abbrev|structure|inductive)\s+([A-Za-z0-9_.']+)")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def normalized_bytes(path):
    """The file as upstream served it, whatever the checkout did to the line endings.

    With `core.autocrlf=true` a Windows checkout holds CRLF while the upstream bytes
    (and the manifest) are LF.  Hashing the checkout's raw bytes therefore fails on
    Windows while passing on Linux -- the same trap the radar index already hit
    (see commit "hash the card's text, not the checkout's bytes").  Normalising the
    text to LF first makes the comparison platform-independent.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def load_data():
    return {
        "doc": read(DOC379),
        "snapshot": json.loads(read(SNAPSHOT)),
        "rows": json.loads(read(ROWS_PATH))["rows"],
        "gaps": json.loads(read(GAPS_PATH))["gaps"],
        "manifest": json.loads(read(MANIFEST)),
        "evidence_107": read(EVIDENCE_107),
        "evidence_379": read(EVIDENCE_379),
        "card": read(CARD),
        "pipeline": read(PIPELINE),
    }


def source(name):
    return read(os.path.join(COMPARATOR, name))


def rect_exponent(a, b, c):
    """The rectangular formula exactly as `rectangular_exponent` states it."""
    big_a, big_b, big_c = max(a, 0.0), max(b, 0.0), max(c, 0.0)
    x = max(big_a, max(big_b, big_c))
    z = min(big_a, min(big_b, big_c))
    y = big_a + big_b + big_c - x - z
    return x + y + max((x + y) * z - x * y, 0.0) ** 2 / (4 * x * y * z)


def gate_bound(n):
    """ceil(n^{9/4}/2), the bound family 379 states at each side length."""
    return math.ceil(n ** 2.25 / 2)


def check_quotes(data):
    wanted = data["snapshot"]["family_docs"]["379"]["unformalized"]
    if len(wanted) != EXPECTED_GAPS:
        return False, "snapshot lists %d unformalized sentences, expected %d" % (
            len(wanted), EXPECTED_GAPS)
    missing = [quote for quote in wanted if quote not in data["doc"]]
    if missing:
        return False, "%d/%d not verbatim in lean-docs-379.md: %r" % (
            len(missing), len(wanted), missing[0][:70])
    return True, "7/7 unformalized sentences verbatim in lean-docs-379.md"


def check_row_count(data):
    snap = data["snapshot"]["family_docs"]["379"]["comparator_rows"]
    doc_rows = [line for line in data["doc"].splitlines() if ANCHOR_ROW_RE.match(line)]
    problems = []
    if len(data["rows"]) != EXPECTED_ROWS:
        problems.append("table has %d rows" % len(data["rows"]))
    if snap != EXPECTED_ROWS:
        problems.append("snapshot says %d" % snap)
    if len(doc_rows) != EXPECTED_ROWS:
        problems.append("doc has %d anchored rows" % len(doc_rows))
    if problems:
        return False, "; ".join(problems)
    return True, "14 rows in table = snapshot = doc table"


def check_anchors(data):
    bad = []
    for row in data["rows"]:
        path = os.path.join(COMPARATOR, row["file"])
        if not os.path.isfile(path):
            bad.append("row %d: %s missing" % (row["id"], row["file"]))
            continue
        lines = read(path).splitlines()
        start, end = row["anchor"]
        if not (1 <= start <= end <= len(lines)):
            bad.append("row %d: anchor %d-%d outside %d lines" % (
                row["id"], start, end, len(lines)))
            continue
        names = [match.group(1) for match in
                 (DECL_RE.match(line) for line in lines[start - 1:end]) if match]
        # 声明可能带命名空间（`IntegerMultiplication.sub_nlogn_integer_multiplication`），
        # 锚点行本身只写末段名，所以按末段比对。
        if row["decl"] not in [name.rsplit(".", 1)[-1] for name in names]:
            bad.append("row %d: %s not declared in %d-%d (saw %r)" % (
                row["id"], row["decl"], start, end, names[:3]))
    if bad:
        return False, "; ".join(bad[:4])
    return True, "14/14 anchors resolve to their declaration"


def check_manifest(data):
    manifest = data["manifest"]
    if not re.fullmatch(r"[0-9a-f]{40}", manifest.get("ref_sha", "")):
        return False, "manifest ref_sha is not a 40-hex commit"
    listed = {entry["name"]: entry for entry in manifest["files"]}
    on_disk = sorted(name for name in os.listdir(COMPARATOR) if name.endswith(".lean"))
    if sorted(listed) != on_disk:
        return False, "manifest names %d files, disk has %d" % (len(listed), len(on_disk))
    bad = []
    for name in on_disk:
        path = os.path.join(COMPARATOR, name)
        payload = normalized_bytes(path)
        if hashlib.sha256(payload).hexdigest() != listed[name]["sha256"]:
            bad.append(name + " sha256")
        if len(payload) != listed[name]["bytes"]:
            bad.append(name + " bytes")
    if bad:
        return False, "; ".join(bad)
    return True, "8/8 sources match the manifest (bytes + sha256)"


def check_sorry_census(data):
    del data
    counts = {name: source(name).count("sorry")
              for name in sorted(os.listdir(COMPARATOR)) if name.endswith(".lean")}
    empty = [name for name, count in counts.items() if count == 0]
    if empty:
        return False, "no `sorry` in %s: that file would be a proof surface" % ", ".join(empty)
    if counts.get("MatrixExponent.lean") != 3:
        return False, "MatrixExponent.lean has %r sorries, expected 3" % counts.get("MatrixExponent.lean")
    return True, "8/8 files are statement surfaces (MatrixExponent: 3 sorries, total %d)" % sum(
        counts.values())


def check_gate_arithmetic(data):
    del data
    bad = []
    for n in range(2, 2049):
        exact = n ** 2.25 / 2
        bound = gate_bound(n)
        if not (bound >= exact and bound - exact < 1):
            bad.append("n=%d: ceil(%r)=%d" % (n, exact, bound))
        if bound > n ** 3:
            bad.append("n=%d: %d exceeds the naive n^3 circuit" % (n, bound))
    if bad:
        return False, "; ".join(bad[:3])
    return True, "ceil(n^(9/4)/2) in [exact, exact+1) and below n^3 for n=2..2048"


def check_crossover(data):
    del data
    first = next(n for n in range(2, 4096) if n ** 2.25 / 2 > 1.5 * n * n)
    if first != 82:
        return False, "crossover at n=%d, expected 82" % first
    if not 81 ** 2.25 / 2 == 1.5 * 81 * 81:
        return False, "n=81 is not the equality point"
    if not 81 ** 0.25 == 3.0:
        return False, "81^(1/4) != 3"
    return True, "half a 3n^2 rank bound already implies it for n<=81; new content starts at n=82"


def check_counting_device(data):
    del data
    text = source("MatrixExponent.lean")
    block = text.split("inductive Gate", 1)[1].split("namespace Gate", 1)[0]
    ctors = re.findall(r"\|\s*([a-zA-Z]+)\s*:", block)
    if sorted(ctors) != ["add", "constant", "input", "mul", "sub"]:
        return False, "Gate constructors are %r" % ctors
    if "nonscalar" in text.lower():
        return False, "MatrixExponent.lean mentions nonscalar gates"
    if re.search(r"\brank\b", text, re.IGNORECASE):
        return False, "MatrixExponent.lean mentions tensor rank"
    cost_block = text.split("def cost : Gate", 1)[1].split("end Gate", 1)[0]
    for ctor in ("add", "sub", "mul"):
        if not re.search(r"\.%s _ _ => 1" % ctor, cost_block):
            return False, "Gate.cost does not charge 1 for %s" % ctor
    return True, "no division constructor, no rank/nonscalar mention, cost charges every gate"


def check_dedup_numbers(data):
    problems = []
    for needle in ("over ℂ", "9/4", "2.258", "2.371054886006746", "0.465"):
        if needle not in data["evidence_107"]:
            problems.append("107 extract lacks %r" % needle)
    for needle in ("over every field", "$`9/4`$"):
        if needle not in data["evidence_379"]:
            problems.append("379 extract lacks %r" % needle)
    if 9 / 4 != 2.25:
        problems.append("9/4 != 2.25")
    if not 2.25 < 2.258:
        problems.append("2.25 !< 2.258")
    if not 2.25 < 2.371054886006746:
        problems.append("2.25 !< 2.371054886006746")
    if not rect_exponent(1, 0.709, 1) < 2.092:
        problems.append("formula at (1,0.709,1) is not below 2.092")
    if rect_exponent(1, 1, 0.5) != 2.0:
        problems.append("dual exponent 1/2 does not give exactly 2")
    if not rect_exponent(1, 1, 0.51) > 2.0:
        problems.append("dual exponent 1/2 is not the supremum")
    if problems:
        return False, "; ".join(problems[:3])
    return True, "379 implies 107's numeric claims: 2.25<2.258, 2.25<2.371, 2.0616<2.092, alpha=1/2"


def check_dedup_rule_written(data):
    """The counting rule must be written down, for all three co-managed pairs.

    2026-12-07: the rule was widened from the single pair 107/379 to the three
    pairs 107/109/130, and it must also name the machine-readable ledger and the
    criterion that decides co-management.  A rule that only lives in prose is
    exactly what this check exists to catch.
    """
    marker = "计数口径（族 107 / 109 / 130 / 379）"
    problems = []
    for name, text in (("docs/pipeline.md", data["pipeline"]), ("card", data["card"])):
        if marker not in text:
            problems.append("%s lacks the marker %r" % (name, marker))
    for needle in ("主条目", "不重复计数", "共管判据"):
        if needle not in data["pipeline"]:
            problems.append("pipeline rule lacks %r" % needle)
    section = data["pipeline"].split(marker, 1)[-1].split("### 2.2", 1)[0]
    for family in ("107", "109", "130"):
        if family not in section:
            problems.append("pipeline rule does not mention family %s" % family)
    if "radar/conclusion-index.json" not in data["pipeline"]:
        problems.append("pipeline rule does not point at radar/conclusion-index.json")
    if "radar/conclusion-index.json" not in data["card"]:
        problems.append("card does not point at radar/conclusion-index.json")
    if not os.path.isfile(LEDGER):
        problems.append("%s does not exist" % os.path.relpath(LEDGER, ROOT).replace(os.sep, "/"))
    if not os.path.isfile(GATE):
        problems.append("%s does not exist" % os.path.relpath(GATE, ROOT).replace(os.sep, "/"))
    if problems:
        return False, "; ".join(problems)
    return True, "rule written into docs/pipeline.md and the card for 107/109/130, ledger + gate present"


def check_table_shape(data):
    gaps = data["gaps"]
    ids = [gap["id"] for gap in gaps]
    if len(ids) != len(set(ids)) or len(gaps) != EXPECTED_GAPS:
        return False, "%d gaps, %d unique ids" % (len(gaps), len(set(ids)))
    statuses = [gap["status"] for gap in gaps]
    if sorted(statuses) != ["missing", "missing", "missing", "partial", "partial",
                            "rate-only", "rate-only"]:
        return False, "status distribution is %r" % statuses
    row_ids = {row["id"] for row in data["rows"]}
    for gap in gaps:
        for key in ("why_not_constant", "boundary", "next_action", "paper_quantity"):
            if not str(gap.get(key, "")).strip():
                return False, "%s has an empty %s" % (gap["id"], key)
        for row_id in gap["surface_rows"]:
            if row_id not in row_ids:
                return False, "%s cites missing row %d" % (gap["id"], row_id)
    landed = [gap["id"] for gap in gaps if gap.get("landed")]
    if len(landed) != 1:
        return False, "landed flag is set on %r, expected exactly one" % landed
    return True, "7 gaps: 3 missing / 2 rate-only / 2 partial; boundaries and next actions filled"


def check_card_links_table(data):
    card = data["card"]
    problems = []
    for gap in data["gaps"]:
        if gap["id"] not in card:
            problems.append("card omits %s" % gap["id"])
    for needle in ("14 条", "7 条", "⌈n^{9/4}/2⌉", "族 107"):
        if needle not in card:
            problems.append("card lacks %r" % needle)
    if "repro/family379-gap" not in card:
        problems.append("card does not point at repro/family379-gap")
    if problems:
        return False, "; ".join(problems[:3])
    return True, "card names all 7 gaps, both counts, the bound and the repro path"


CHECKS = [
    ("stage1", "G1", check_quotes),
    ("stage1", "G2", check_row_count),
    ("stage1", "G3", check_anchors),
    ("stage1", "G4", check_manifest),
    ("stage1", "G5", check_sorry_census),
    ("stage2", "G6", check_gate_arithmetic),
    ("stage2", "G7", check_crossover),
    ("stage2", "G8", check_counting_device),
    ("stage2", "G9", check_dedup_numbers),
    ("stage2", "G10", check_dedup_rule_written),
    ("stage3", "G11", check_table_shape),
    ("stage3", "G12", check_card_links_table),
]


def run(quiet=False):
    data = load_data()
    results = []
    for stage, cid, function in CHECKS:
        try:
            ok, detail = function(data)
        except Exception as error:  # a broken checker is a FAIL, not a crash
            ok, detail = False, "%s: %s" % (type(error).__name__, error)
        results.append((stage, cid, ok, detail))
        if not quiet:
            print("%-3s %-3s %-4s %s" % (stage[-1], cid, "PASS" if ok else "FAIL", detail))
    failed = [item for item in results if not item[2]]
    print("\nRESULT: %s (%d checks, %d PASS, %d FAIL)" % (
        "PASS" if not failed else "FAIL", len(results), len(results) - len(failed), len(failed)))
    return 0 if not failed else 1


def self_demo():
    """Two in-memory mutations that the relevant checks must catch."""
    data = load_data()
    data["doc"] = data["doc"].replace("remains unformalized", "is formalized", 1)
    quote_ok = check_quotes(data)[0]
    data = load_data()
    data["rows"][10]["decl"] = "square_exponent_typo"
    anchor_ok = check_anchors(data)[0]
    for cid, ok in (("G1", quote_ok), ("G3", anchor_ok)):
        print("%s after mutation: %s" % (cid, "PASS (BAD)" if ok else "FAIL (expected)"))
    return 0 if not (quote_ok or anchor_ok) else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quiet", action="store_true", help="print only the summary line")
    parser.add_argument("--self-demo", action="store_true",
                        help="mutate the data in memory and show G1/G3 can go red")
    args = parser.parse_args(argv)
    if args.self_demo:
        return self_demo()
    return run(quiet=args.quiet)


if __name__ == "__main__":
    sys.exit(main())
