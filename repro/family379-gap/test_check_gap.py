"""Offline regression tests for `check-gap.py` (family 379).

Import by path: the module is named `check-gap.py`, which is not an identifier.
Every check runs on the files already in the clone; no network, no Lean.
"""

import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("family379_check_gap", os.path.join(HERE, "check-gap.py"))
assert SPEC is not None and SPEC.loader is not None
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


def test_every_check_passes():
    data = CHECK.load_data()
    failures = []
    for _stage, cid, function in CHECK.CHECKS:
        ok, detail = function(data)
        if not ok:
            failures.append("%s: %s" % (cid, detail))
    assert not failures, "; ".join(failures)


def test_check_count_is_twelve():
    assert len(CHECK.CHECKS) == 12
    assert [cid for _stage, cid, _fn in CHECK.CHECKS] == [
        "G%d" % n for n in range(1, 13)]


def test_gate_bound_is_the_ceiling():
    assert CHECK.gate_bound(2) == 3
    assert CHECK.gate_bound(16) == 256
    assert CHECK.gate_bound(81) == 9842
    assert CHECK.gate_bound(82) == 10117


def test_rectangular_formula_endpoints():
    assert CHECK.rect_exponent(1, 1, 1) == 2.25
    assert CHECK.rect_exponent(1, 1, 0.5) == 2.0
    assert abs(CHECK.rect_exponent(1, 0.709, 1) - 2.0616093088857546) < 1e-12


def test_checker_can_go_red():
    assert CHECK.self_demo() == 0
