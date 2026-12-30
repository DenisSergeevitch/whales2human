"""A finite upper bound for sharing a bivariate monotone accept rule."""

import bisect
import math
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assess
import bounds


def lamps(trials):
    w = bounds.wt(trials)
    den = math.lcm(*(x.denominator for _, x in w))
    rows = []
    for a, z in w:
        if a["margin"] <= assess.EPS:
            continue
        rows.append(
            (
                a["best"],
                int(a["part"] != "correct"),
                a["margin"],
                int(a["row"]),
                int(a["omitted"]),
                a["part"],
                int(z * den),
            )
        )
    return sorted(rows, reverse=True), den


def pair(data, f, b):
    rows, den = data
    d = math.lcm(f.denominator, b.denominator)
    factor = {"bad": int(b * d), "false": int(f * d)}
    mass = 0
    edges = []
    active = []
    for _, negative, margin, ref, j, kind, units in rows:
        if negative:
            capacity = factor[kind] * units
            if capacity:
                bisect.insort(active, (margin, ref, j, capacity))
            continue
        need = d * units
        mass += need
        slot = bisect.bisect_left(active, (margin,))
        while need and slot < len(active):
            high, u, v, available = active.pop(slot)
            z = min(need, available)
            edges.append((ref, j, u, v, z))
            mass -= z
            need -= z
            if available > z:
                active.insert(slot, (high, u, v, available - z))
    scale = den * d
    cap = F(mass, scale) + f / 10 + b / 20
    return cap, f, b, edges, scale


def certificate(d, sol):
    cap, f, b, edges, scale = sol
    print("Prices missing, wrong", f, b)
    print("Edges, denominator", len(edges), scale)
    print(f"Monotone upper bound {cap} = {float(cap):.12f}")
    with (d / "witness.tsv").open("w") as out:
        print(
            "f",
            "b",
            "scale",
            "source",
            "omit",
            "other",
            "drop",
            "units",
            sep="\t",
            file=out,
        )
        for edge in edges:
            print(f, b, scale, *edge, sep="\t", file=out)

    return cap
