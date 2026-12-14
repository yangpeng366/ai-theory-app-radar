"""Offline regression tests for the corpus-wide scope census.

The census answers the question the conclusion ledger must be consistent with:
across the 248 pinned upstream scope documents, which families share a
Comparator statement or a manuscript?  These tests run entirely offline -- no
network, no Lean toolchain -- and drive the gate the way CI does.
"""

import importlib.util
import hashlib
import json
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CENSUS = os.path.join(HERE, "data", "corpus-overlap.json")
BUILDER = os.path.join(HERE, "build-corpus-census.py")
GATE = os.path.join(ROOT, "tools", "check_scope_census.py")
SCOPE_DIR = os.path.join(HERE, "evidence", "scope")
MANIFEST = os.path.join(SCOPE_DIR, "manifest.json")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def builder():
    return load(BUILDER, "build_corpus_census")


@pytest.fixture(scope="module")
def gate():
    return load(GATE, "check_scope_census")


@pytest.fixture(scope="module")
def census():
    with open(CENSUS, encoding="utf-8") as handle:
        return json.load(handle)


def test_census_passes_the_gate(census, gate):
    assert gate.check(census) == []


def test_gate_goes_red_on_each_mutation(census, gate):
    assert gate.self_demo(census) == 0


def test_the_census_is_reproducible_byte_for_byte(builder):
    fresh = builder.render(builder.build())
    with open(CENSUS, encoding="utf-8") as handle:
        stored = handle.read()
    assert stored == fresh


def test_there_are_exactly_three_co_managed_pairs(census):
    pairs = {tuple(sorted(pair["families"])) for pair in census["co_managed_pairs"]}
    assert pairs == {("107", "379"), ("109", "379"), ("130", "379")}


def test_every_co_managed_pair_involves_family_379(census):
    for pair in census["co_managed_pairs"]:
        assert "379" in pair["families"]
    for owners in census["shared_anchor_owners"].values():
        assert "379" in owners
    for owners in census["shared_manuscript_owners"].values():
        assert "379" in owners


def test_the_shared_statement_keys_are_exactly_the_three_pairs(census):
    keys = []
    for pair in census["co_managed_pairs"]:
        keys.extend(pair["shared_anchors"])
    assert sorted(keys) == sorted(census["shared_anchor_owners"])
    assert len(keys) == 11


def test_the_pinned_corpus_matches_its_manifest():
    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = json.load(handle)
    assert manifest["corpus"]["pinned_here"] == 252
    assert len(manifest["files"]) == 252
    for entry in manifest["files"]:
        path = os.path.join(SCOPE_DIR, entry["name"])
        with open(path, "rb") as handle:
            blob = handle.read().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        assert hashlib.sha256(blob).hexdigest() == entry["sha256"]
        assert hashlib.sha1(b"blob %d\0" % len(blob) + blob).hexdigest() == entry["git_blob_sha1"]
