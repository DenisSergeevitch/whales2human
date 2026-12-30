"""Verify the 44-item certificate using only Python's standard library."""

from pathlib import Path
from fractions import Fraction
import json
import sys


def require(ok, what):
    if not ok:
        raise ValueError(what)


def verify(d):
    pairs = d["choices"]
    arcs = d["conflicts"]
    n = d["decisions"]
    scale = d["scale"]
    require((len(pairs), len(arcs), n, scale) == (44, 25, 2503, 10**9), "shape")
    require(all(type(i) is int for row in pairs + arcs for i in row), "non-integer")
    require(all(0 <= b < a <= scale and x in (0, 1) for a, b, x in pairs), "invalid choice")
    debit = [0] * len(pairs)
    for i, j, v, lower in arcs:
        require(0 <= i < len(pairs) and 0 <= j < len(pairs) and i != j and v > 0, "conflict")
        require(lower > 50000, "no strict timing conflict")
        require(pairs[i][2] + pairs[j][2] >= 1, "infeasible example")
        debit[i] += v
        debit[j] += v
    require(all(q <= a - b for q, (a, b, _) in zip(debit, pairs, strict=True)), "overcharged item")
    gross = sum(a for a, _, _ in pairs)
    charge = sum(v for _, _, v, _ in arcs)
    score = sum(b if x else a for a, b, x in pairs)
    require(gross == d["gross"] and gross - charge == score == d["ceiling_numerator"], "duality")
    bound = Fraction(score, n * scale)
    require(bound < Fraction(1, 200) < Fraction(gross, n * scale), "threshold")
    return gross, charge, score, bound


if __name__ == "__main__":
    p = (
        Path(sys.argv[1])
        if len(sys.argv) == 2
        else Path(__file__).resolve().with_name("order-certificate.json")
    )
    gross, charge, final, bound = verify(json.loads(p.read_text()))
    print("44 choices, 25 conflicts, 2503 minutes")
    print("Independent ceiling minus required loss", gross, "-", charge, "=", final)
    print("Upper bound", bound, float(bound), "<", 0.005)
