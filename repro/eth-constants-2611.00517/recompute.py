#!/usr/bin/env python3
"""Recompute the constants behind arXiv:2611.00517 (Table 1, general bound).

Upstream: F. Dias and Y. Lima, "Limits and Constants of OpenAI's Claimed ETH
Refutation", arXiv:2611.00517v1 (31 Oct 2026), section 4 and Table 1.

The note reads the general exponent of Theorem 1.1 of the OpenAI preprint as
``C * n * ln ln n / sqrt(ln n)``, all logarithms natural, and asks when that
beats the ``2**n`` of brute force:

    C * n * ln ln n / sqrt(ln n) < n   <=>   C * ln u < sqrt(u),   u = ln n.

``sqrt(u) - C*ln(u)`` decreases up to ``u = 4*C**2`` and increases after it, so
for ``C >= 2`` it has a last zero ``u_C``; beyond it the bound wins for good.
The bounded-density row is ``C*n/sqrt(ln n) < n  <=>  u > C**2``.

This script solves both crossovers with ``decimal`` (standard library only, no
network, no archived records) and compares the answer with the numbers printed
in Table 1.  It recomputes only the ``n ~ 1e32`` claim asked for in the radar
plan, plus the two neighbouring ``C`` values that make that claim checkable
against a table instead of against one rounded sentence.

Scope: this is arithmetic on the published inequality.  It does not re-derive
Theorem 1.1, does not verify the tensor-contraction constants of Proposition
4.1, and says nothing about whether the note's plain-terms reading of the
preprint is the preprint's own claim.

Usage:
    python repro/eth-constants-2611.00517/recompute.py
    python -m pytest repro/eth-constants-2611.00517 -q   (same checks, as tests)

Exit codes: 0 = every printed table entry reproduced; 1 = a check failed.
"""

import sys
from decimal import Decimal, getcontext

getcontext().prec = 60

TOLERANCE_LOG10 = Decimal("0.05")

# Table 1 of arXiv:2611.00517v1, rows used here: C -> (general, bounded density).
# Values are the printed ``n > 10**x`` exponents, not recomputed by the script.
TABLE = {
    2: (Decimal("32.2"), Decimal("1.7")),
    3: (Decimal("125.5"), Decimal("3.9")),
    10: (Decimal("3517.4"), Decimal("43.4")),
}

LN10 = Decimal(10).ln()


def last_general_root(c):
    """Return u_C, the last zero of sqrt(u) - c*ln(u) for c >= 2."""
    c = Decimal(c)
    # sqrt(u) - c*ln(u) is negative at its minimum u = 4c^2 for c >= 2, so walk
    # up until the increasing branch turns positive, keeping a bracket.
    hi = 4 * c * c
    lo = hi
    while hi.sqrt() - c * hi.ln() < 0:
        lo = hi
        hi *= 2
        if hi > Decimal(10) ** 7:
            raise ValueError(f"no last root found for C={c}")
    for _ in range(400):
        mid = (lo + hi) / 2
        # increasing branch: lo has f < 0, hi has f > 0
        if mid.sqrt() - c * mid.ln() < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def log10_of_exp(u):
    """log10(exp(u)) = u / ln(10)."""
    return u / LN10


def general_row(c):
    u = last_general_root(c)
    log10_n = log10_of_exp(u)
    return u, log10_n


def bounded_density_row(c):
    """C*n/sqrt(ln n) < n  <=>  u > C**2  =>  n > exp(C**2)."""
    u = Decimal(c) ** 2
    return u, log10_of_exp(u)


def main():
    failures = 0
    print(
        "upstream: arXiv:2611.00517v1, Table 1 "
        "(natural logarithms, polynomials ignored)"
    )
    print("general:  C*n*ln ln n/sqrt(ln n) < n  <=>  C*ln u < sqrt(u), u = ln n")
    print("density:  C*n/sqrt(ln n) < n        <=>  u > C^2")
    print()

    for c in sorted(TABLE):
        want_general, want_density = TABLE[c]
        u, got_general = general_row(c)
        _, got_density = bounded_density_row(c)
        ok_general = abs(got_general - want_general) <= TOLERANCE_LOG10
        ok_density = abs(got_density - want_density) <= TOLERANCE_LOG10
        status = "OK" if (ok_general and ok_density) else "MISMATCH"
        if status != "OK":
            failures += 1
        print(
            f"C={c:<3d} general u_C={u:.4f} "
            f"n>10^{got_general:.2f} (table {want_general})"
            f" | density n>10^{got_density:.2f} (table {want_density})  [{status}]"
        )

    # The headline sentence of the abstract: "beats 2^n only beyond n ~ 1e32".
    # At exactly 1e32 the general exponent must still be *above* n, otherwise the
    # engineering-silence reading is wrong at its own stated scale.
    n = Decimal(10) ** 32
    u = n.ln()
    ratio = Decimal(2) * u.ln() / u.sqrt()
    print()
    print(f"at n=10^32: 2*ln ln n/sqrt(ln n) = {ratio:.6f} * n  (must be > 1)")
    if ratio <= 1:
        failures += 1
        print("  MISMATCH: the bound would already beat brute force at 10^32")
    else:
        print(
            f"  OK: no speed-up at 10^32 "
            f"(bound is {(ratio - 1) * 100:.3f}% above 2^n)"
        )

    # C = 1 has no last root: sqrt(u) - ln(u) > 0 for every u > 0.  The note says
    # so explicitly ("For C=1 it is positive for every u>0"); its minimum is at
    # u = 4C^2 = 4.
    u1 = Decimal(4)
    gap = u1.sqrt() - u1.ln()
    print(f"C=1: min of sqrt(u)-ln(u) at u=4 is {gap:.6f} > 0 (no crossover)")
    if gap <= 0:
        failures += 1
        print("  MISMATCH: C=1 should have no last root")

    print()
    if failures:
        print(f"RESULT: FAIL ({failures} mismatch(es))")
        return 1
    print(
        f"RESULT: PASS (3/3 C values, both rows, "
        f"tolerance {TOLERANCE_LOG10} in log10)"
    )
    print("scope: arithmetic on the published inequality only; not a re-derivation of")
    print("Theorem 1.1, not a check of Proposition 4.1's tensor-contraction constants.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
