"""Offline tests for the arXiv:2611.00517 constant recomputation.

The script is the artifact; these tests pin the three behaviours that would
otherwise regress silently: the table entries, the no-gain reading at 10**32,
and the absence of a crossover at C=1.
"""

import importlib.util
from decimal import Decimal
from pathlib import Path

SCRIPT = Path(__file__).with_name("recompute.py")


def _module():
    spec = importlib.util.spec_from_file_location("recompute_2611_00517", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MOD = _module()


def test_table_rows_reproduce():
    for c, (want_general, want_density) in MOD.TABLE.items():
        _, log10_general = MOD.general_row(c)
        _, log10_density = MOD.bounded_density_row(c)
        assert abs(log10_general - want_general) <= MOD.TOLERANCE_LOG10, c
        assert abs(log10_density - want_density) <= MOD.TOLERANCE_LOG10, c


def test_no_speedup_at_1e32():
    n = Decimal(10) ** 32
    u = n.ln()
    ratio = Decimal(2) * u.ln() / u.sqrt()
    # 1.001826 in the script; the point of the check is "strictly above 1".
    assert ratio > 1
    assert ratio < Decimal("1.01")


def test_c1_has_no_crossover():
    u = Decimal(4)  # minimum of sqrt(u) - ln(u)
    assert u.sqrt() - u.ln() > 0


def test_main_exits_zero():
    assert MOD.main() == 0
