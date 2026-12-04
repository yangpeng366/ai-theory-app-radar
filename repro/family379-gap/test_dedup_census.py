"""Offline regression tests for `dedup-census.py` (family 379).

Import by path: the module is named `dedup-census.py`, which is not an identifier.
Every case runs on synthetic scope documents held in memory; no network, no Lean.
"""

import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location(
    "family379_dedup_census", os.path.join(HERE, "dedup-census.py"))
assert SPEC is not None and SPEC.loader is not None
CENSUS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CENSUS)


def _doc(*manuscripts, **statements):
    """One scope document: manuscript bullets plus a Comparator links table."""
    lines = []
    for name in manuscripts:
        lines.append("- [%s](../../preprints/%s/paper.pdf)" % (name, name))
    if statements:
        lines.append("")
        lines.append("## Comparator links")
        lines.append("")
        lines.append("| Result | Comparator statement |")
        lines.append("| --- | --- |")
        for label, challenge in statements.items():
            lines.append("| %s | [%s](../ComparatorChallenges/%s.lean#L1-L2) |"
                         % (label, challenge, challenge))
    return "\n".join(lines) + "\n"


def test_manuscript_cited_by_two_documents_is_a_duplicate():
    docs = {"107": _doc("Paper-A"), "379": _doc("Paper-A", "Paper-B")}
    result = CENSUS.census(docs)
    assert result["manuscript_citations"] == 3
    assert result["manuscript_distinct"] == 2
    assert result["manuscript_duplicates"] == {"Paper-A": ["107", "379"]}


def test_corpus_without_duplicates_has_no_duplicates():
    docs = {"107": _doc("Paper-A"), "379": _doc("Paper-B"), "380": _doc("Paper-C")}
    result = CENSUS.census(docs)
    assert result["manuscript_duplicates"] == {}
    assert result["manuscript_citations"] == result["manuscript_distinct"] == 3


def test_statement_key_counts_challenge_files():
    docs = {"107": _doc("Paper-A", square="MatrixExponent"),
            "379": _doc("Paper-B", square="MatrixExponent", fft="ExactFourier")}
    result = CENSUS.census(docs)
    assert result["statement_citations"] == 3
    assert result["statement_distinct"] == 2
    assert result["statement_duplicates"] == {"MatrixExponent": ["107", "379"]}


def test_rows_repeated_inside_one_document_are_counted_but_not_duplicated():
    """Two table rows naming the same challenge file are two citations but one item."""
    docs = {"379": _doc("Paper-A", square="MatrixExponent", dual="MatrixExponent")}
    result = CENSUS.census(docs)
    assert result["statement_citations"] == 2
    assert result["statement_distinct"] == 1
    assert result["statement_duplicates"] == {}
    assert result["statement_cross_extra"] == 0


def test_self_demo_detects_the_planted_duplicate():
    assert CENSUS.self_demo() == 0
