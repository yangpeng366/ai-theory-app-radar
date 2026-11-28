#!/usr/bin/env python3
"""Reconcile the openai/math 2026-11-23/24 increment (families 379, 380).

Three modes
-----------
  python check-delta.py            # offline: check the recorded snapshot
  python check-delta.py --fetch    # live: re-read upstream, diff against snapshot
  python check-delta.py --write    # live: rewrite snapshot-<date>.json

What is checked (all arithmetic on recorded or freshly fetched counters):

  C1  headline counters move by the same amount as the recorded baseline
  C2  preprint directory count moves by the number of new dirs named in history
  C3  manuscripts counter vs the number of manuscript titles listed in history
  C4  the formalization percentage printed in history.md vs the manuscript counter
  C5  every new preprint dir is registered as a source in lean/formalization.yaml
  C6  the naive `^**NNN.` heading regex undercounts (two families use <a name> anchors)

C3 and C4 are the kind of thing that only shows up when you count words against
numbers; they are reported as WARN when they disagree, because a release note and
a counter may legitimately diverge.  Any FAIL makes the script exit 1.

No third-party dependencies beyond PyYAML (already required by this repo's tooling).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "snapshot-20261128.json"

REPO = "openai/math"
API = "https://api.github.com/repos/%s/contents/" % REPO
RAW = "https://raw.githubusercontent.com/%s/main/" % REPO

# The ten preprint directories the release notes point at (7 + 2 + 1).
NEW_DIRS = [
    "Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026",
    "Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026",
    "Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026",
    "The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026",
    "The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026",
    "The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026",
    "An-exponential-bound-for-sunflowers-November-24-2026",
    "Strongly-polynomial-linear-programming-November-24-2026",
    "Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026",
    "VP-and-VNP-are-different-November-23-2026",
]

# baseline = repro/upstream-snapshot.json as committed after 2026-11-01
BASELINE = {"manuscripts": 721, "families": 373, "preprint_dirs": 751}


def _raw(path: str) -> str:
    req = urllib.request.Request(
        API + path, headers={"Accept": "application/vnd.github.raw", "User-Agent": "radar"}
    )
    return urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "replace")


def _api(path: str):
    req = urllib.request.Request(API + path, headers={"User-Agent": "radar"})
    return json.load(urllib.request.urlopen(req, timeout=90))


def collect() -> dict:
    import yaml

    contents = _raw("CONTENTS.md")
    history = _raw("history.md")
    formalization = _raw("lean/formalization.yaml")

    head = re.search(r"\*\*(\d+) manuscripts covering (\d+) result families\.\*\*", contents)
    if not head:
        raise SystemExit("cannot find headline counters in CONTENTS.md")
    manuscripts, families = int(head.group(1)), int(head.group(2))

    fam_docs = {f: _raw("lean/docs/%s.md" % f) for f in ("379", "380")}
    dirs = [x["name"] for x in _api("preprints") if x["type"] == "dir"]

    doc = yaml.safe_load(formalization)
    source_ids = [s.get("id", "") for s in doc.get("sources", [])]

    def sha(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    per_family = {}
    for fam, text in fam_docs.items():
        rows = [
            ln for ln in text.splitlines()
            if ln.startswith("|") and "---" not in ln and "Result" not in ln
        ]
        per_family[fam] = {
            "comparator_rows": len(rows),
            "unformalized": [
                re.sub(r"\s+", " ", m.group(0)).strip()
                for m in re.finditer(r"[^.\n]*(?:unformalized|not formalized)[^.\n]*\.", text)
            ],
        }

    return {
        "schema": "ai-theory-app-radar/upstream-delta",
        "schema_version": 1,
        "fetched_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "repo": REPO,
        "baseline": dict(BASELINE),
        "current": {
            "manuscripts": manuscripts,
            "families": families,
            "preprint_dirs": len(dirs),
            "formalization_sources": len(source_ids),
        },
        "receipts": {
            "CONTENTS.md": {"bytes": len(contents.encode("utf-8")), "sha256": sha(contents)},
            "history.md": {"bytes": len(history.encode("utf-8")), "sha256": sha(history)},
            "lean/formalization.yaml": {"bytes": len(formalization.encode("utf-8")), "sha256": sha(formalization)},
            "lean/docs/379.md": {"bytes": len(fam_docs["379"].encode("utf-8")), "sha256": sha(fam_docs["379"])},
            "lean/docs/380.md": {"bytes": len(fam_docs["380"].encode("utf-8")), "sha256": sha(fam_docs["380"])},
        },
        "history_sections_new": ["November 23, 2026", "November 24, 2026"],
        "history_claims": {
            "added_manuscripts_1124": 9,
            "added_manuscripts_1123": 1,
            "titles_listed_1124": 9,
            "new_families": [379, 380],
            "formalization_prose": "300 / 719 = ~42%",
            "formalization_numerator": 300,
            "formalization_denominator": 719,
            "formalization_percent_stated": 42.0,
        },
        "new_dirs": NEW_DIRS,
        "new_dirs_present": [d for d in NEW_DIRS if d in dirs],
        "formalized_new_dirs": [d for d in NEW_DIRS if any(d in s for s in source_ids)],
        "anchored_families": sorted(
            int(n) for n in re.findall(r'<a name="family-(\d+)"></a>\*\*\d{3}\.', contents)
        ),
        "headings_total": len(re.findall(r"\*\*\d{3}\.", contents)),
        "headings_line_start": len(re.findall(r"^\*\*\d{3}\.", contents, re.M)),
        "family_docs": per_family,
    }


def check(snap: dict) -> list[tuple[str, str, str]]:
    """Return [(id, verdict, detail)] with verdict in PASS/WARN/FAIL."""
    out: list[tuple[str, str, str]] = []
    base, cur = snap["baseline"], snap["current"]
    hist = snap["history_claims"]

    d_ms = cur["manuscripts"] - base["manuscripts"]
    d_fam = cur["families"] - base["families"]
    d_dir = cur["preprint_dirs"] - base["preprint_dirs"]
    new_dirs = snap["new_dirs_present"]
    n_new = len(snap["new_dirs"])
    added_titles = hist["added_manuscripts_1124"] + hist["added_manuscripts_1123"]

    new_fams = hist["new_families"]
    anchored_top = max(snap["anchored_families"]) if snap["anchored_families"] else -1
    out.append((
        "C1",
        "PASS" if (d_fam == len(new_fams) and anchored_top == max(new_fams)) else "FAIL",
        "families %d->%d (delta %+d) vs %d families announced %s; highest anchored family %d"
        % (base["families"], cur["families"], d_fam, len(new_fams), new_fams, anchored_top),
    ))
    out.append((
        "C1b",
        "PASS" if d_ms == d_dir - 1 else "FAIL",
        "manuscripts %d->%d (delta %+d) vs preprint dirs %d->%d (delta %+d)"
        % (base["manuscripts"], cur["manuscripts"], d_ms,
           base["preprint_dirs"], cur["preprint_dirs"], d_dir),
    ))

    out.append((
        "C2",
        "PASS" if d_dir == n_new == len(new_dirs) else "FAIL",
        "preprint dirs %d->%d (delta %+d); %d named new dirs, %d seen in listing"
        % (base["preprint_dirs"], cur["preprint_dirs"], d_dir, n_new, len(new_dirs)),
    ))

    if d_ms == added_titles:
        out.append(("C3", "PASS", "manuscript delta %+d equals the %d titles listed in history" % (d_ms, added_titles)))
    else:
        out.append((
            "C3",
            "WARN",
            "manuscript delta %+d != %d titles listed in history (9 on 11-24 + 1 on 11-23); "
            "one manuscript is unaccounted for in the counter" % (d_ms, added_titles),
        ))

    denom = hist["formalization_denominator"]
    pct = 100.0 * hist["formalization_numerator"] / denom
    ok_pct = abs(pct - hist["formalization_percent_stated"]) < 0.5
    if ok_pct and denom == cur["manuscripts"]:
        out.append(("C4", "PASS", "%d/%d = %.1f%% matches the %d manuscripts counted now"
                    % (hist["formalization_numerator"], denom, pct, cur["manuscripts"])))
    else:
        out.append((
            "C4",
            "WARN",
            "history prints '%s' -> %.1f%% (arithmetic fine) but denominator %d != current %d "
            "manuscripts; the printed ratio is stale by %d"
            % (hist["formalization_prose"], pct, denom, cur["manuscripts"], cur["manuscripts"] - denom),
        ))

    formalized = snap["formalized_new_dirs"]
    out.append((
        "C5",
        "PASS" if len(formalized) == n_new else "FAIL",
        "%d/%d new dirs registered in lean/formalization.yaml (%d sources registered in total)"
        % (len(formalized), n_new, cur["formalization_sources"]),
    ))

    anchored = snap["anchored_families"]
    line_start, total = snap["headings_line_start"], snap["headings_total"]
    out.append((
        "C6",
        "PASS" if line_start < total and total == cur["families"] else "FAIL",
        "families anchored with <a name>: %s; bold headings %d, of which line-start %d "
        "(a naive ^**NNN. count undercounts by %d)"
        % (anchored, total, line_start, total - line_start),
    ))

    return out


def self_demo(snap: dict) -> None:
    """Prove the checker can go red: flip one counter in memory and re-run C2."""
    broken = json.loads(json.dumps(snap))
    broken["current"]["preprint_dirs"] += 1
    results = check(broken)
    bad = [r for r in results if r[1] != "PASS"]
    print("\nSELF-DEMO (preprint_dirs +1): %s" % ("red as expected" if bad else "STILL GREEN -- checker is blind"))
    for rid, verdict, detail in bad:
        print("  %s %s %s" % (rid, verdict, detail))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true", help="re-read upstream and print a drift report")
    ap.add_argument("--write", action="store_true", help="rewrite the snapshot from upstream")
    ap.add_argument("--self-demo", action="store_true", help="mutate a counter in memory to show the checker goes red")
    args = ap.parse_args()

    if args.write:
        snap = collect()
        SNAPSHOT.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print("wrote %s" % SNAPSHOT)

    if not SNAPSHOT.exists():
        print("missing %s -- run with --write first" % SNAPSHOT)
        return 2

    snap = json.loads(SNAPSHOT.read_text(encoding="utf-8"))

    if args.fetch:
        live = collect()
        print("== drift vs snapshot ==")
        for key in ("manuscripts", "families", "preprint_dirs", "formalization_sources"):
            a, b = snap["current"][key], live["current"][key]
            print("  %-22s snapshot=%-6d live=%-6d %s" % (key, a, b, "same" if a == b else "CHANGED"))
        for key, rec in snap["receipts"].items():
            lrec = live["receipts"].get(key)
            same = lrec and lrec["sha256"] == rec["sha256"]
            print("  %-26s %s" % (key, "same" if same else "CHANGED"))
        snap = live

    print("== openai/math 2026-11-23/24 increment ==")
    results = check(snap)
    for rid, verdict, detail in results:
        print("  %s %-4s %s" % (rid, verdict, detail))

    fails = [r for r in results if r[1] == "FAIL"]
    warns = [r for r in results if r[1] == "WARN"]
    print("\nRESULT: %s (%d checks, %d FAIL, %d WARN)"
          % ("FAIL" if fails else "PASS", len(results), len(fails), len(warns)))

    if args.self_demo:
        self_demo(snap)

    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
