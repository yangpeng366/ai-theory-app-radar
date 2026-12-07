"""Offline regression tests for the cross-family conclusion ledger.

The gate itself lives in `tools/check_conclusion_index.py`; these tests drive
it the way CI does, with no network and no Lean toolchain.  They also pin the
facts the ledger rests on, so a change upstream that moves a scope document
shows up as a failing test rather than as a silent rewrite of the ledger.
"""

import importlib.util
import json
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LEDGER = os.path.join(ROOT, "radar", "conclusion-index.json")
DERIVE = os.path.join(HERE, "derive-conclusion-index.py")
GATE = os.path.join(ROOT, "tools", "check_conclusion_index.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def derive():
    return load(DERIVE, "derive_conclusion_index")


@pytest.fixture(scope="module")
def gate():
    return load(GATE, "check_conclusion_index")


@pytest.fixture(scope="module")
def ledger():
    with open(LEDGER, encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(scope="module")
def derived(derive):
    return derive.derive(["107", "109", "130", "379"])


def test_ledger_passes_the_gate(ledger, derived, gate):
    assert gate.check(ledger, derived) == []


def test_gate_goes_red_on_each_mutation(ledger, derived, gate):
    assert gate.self_demo(ledger, derived) == 0


def test_every_co_managed_pair_shares_the_same_anchors(derived):
    pairs = {(p["claimant"], p["implied"]): p for p in derived["pairs"]}
    expected = {
        ("379", "107"): 3,
        ("379", "109"): 4,
        ("379", "130"): 4,
    }
    for key, count in expected.items():
        assert key in pairs, "no derived pair for %s" % (key,)
        assert len(pairs[key]["shared_anchors"]) == count


def test_the_implied_scope_prose_survives_inside_the_claimant(derived):
    pairs = {(p["claimant"], p["implied"]): p for p in derived["pairs"]}
    for key in (("379", "107"), ("379", "109"), ("379", "130")):
        assert pairs[key]["scope_text_coverage"] >= 0.95
        reverse = pairs[(key[1], key[0])]["scope_text_coverage"]
        assert reverse < 0.95, "the implication direction is not decided for %s" % (key,)


def test_every_anchor_is_a_statement_surface(ledger):
    for entry in ledger["entries"]:
        for anchor in entry["anchors"]:
            path = os.path.join(HERE, "comparator", anchor["file"])
            with open(path, encoding="utf-8") as handle:
                text = handle.read().replace("\r\n", "\n")
            assert "sorry" in text, "%s carries no `sorry`" % anchor["file"]
            lines = text.splitlines()
            window = "\n".join(lines[anchor["start"] - 1:anchor["end"]])
            for decl in anchor["decls"]:
                assert decl in window, "%s is not at %s" % (decl, anchor)


def test_the_ledger_claims_every_anchor_of_the_claimant_family(ledger, derived):
    claimed = set()
    for entry in ledger["entries"]:
        if entry["claimant_family"] != "379":
            continue
        for anchor in entry["anchors"]:
            claimed.add("%s#L%s-L%s" % (anchor["file"], anchor["start"], anchor["end"]))
    assert claimed == set(derived["families"]["379"]["anchors"])
