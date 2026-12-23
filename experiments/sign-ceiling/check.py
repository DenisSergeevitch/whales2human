"""Verify pilot arithmetic and the named post hoc cases."""
from fractions import Fraction as Q
from itertools import product
from math import log, log1p, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import HOURS, MODELS, down, growth, save, tolerance
from pilot import FIELDS, screen


def visit(group, name, pairs, unequal, total):
    return dict(zip(FIELDS, map(str, (group, name, 3600, 3300, 2700, pairs, unequal, total))))


def examples(out):
    rows = []
    for dispersed in (True, False):
        data = []
        for i in range(154):
            nonzero = int(dispersed and i < 56)
            data.append(visit(i, 1, 1, nonzero, nonzero*(500 if i < 28 else 1000)))
        data.append(visit(154, 1, 126, 0 if dispersed else 56, 0 if dispersed else 42000))
        row = screen(data)
        assert row["possible_100"] == dispersed and row["possible_0"] == dispersed
        assert row["pairs"] == 280 and row["unequal"] == 56
        rows.append(dict(dispersed=int(dispersed), **row))
        if dispersed:
            save(out/"example.csv", data)
    save(out/"examples.csv", rows)

    # Empty visits count as effort. Empty groups contribute no factor.
    small = [visit("A", 1, 2, 1, 500), visit("A", 2, 1, 1, 1000),
             visit("B", 1, 0, 0, 0), visit("C", 1, 1, 0, 0)]
    z = screen(small)
    assert z["empty_visits"] == 1 and z["contributing"] == 2 and not z["enough_support"]
    assert abs(z["log_max_100"]-log((1+.45*(.625-.1))*.955)) < 1e-8
    empty = screen([visit(1, 1, 0, 0, 0)])
    assert empty["log_max_0"] == 0 and not empty["possible_0"]
    for bad in ([], small+small, [visit(1, 1, 0, 1, 100)], [visit(1, 1, 1, 1, 2001)]):
        try:
            screen(bad)
        except ValueError:
            continue
        raise AssertionError("invalid row accepted")

    # Enumerate all signs in an irregular panel, including a repeat visit.
    grouped = [[[.5, 0., 1.], [.25]], [[0., 1.]], [[1.8, 2.]], [[1.1]], [[1.2, 0.]]]
    observed = screen([visit(g, i, len(v), sum(t > 0 for t in v), round(sum(v)*1000))
                       for g, visits in enumerate(grouped) for i, v in enumerate(visits)])
    for t in (0, 100):
        def score(signs):
            s = iter(signs)
            return prod(1+.45*(sum(sum(x*next(s) for x in v)/len(v)
                                    for v in visits)/len(visits)-t/1000) for visits in grouped)
        best = max(map(score, product((-1, 1), repeat=11)))
        assert abs(log(best)-observed[f"log_max_{t}"]) < 1e-8


def stresses(out):
    rows = []
    for name, values in MODELS.items():
        for u in (Q(".19"), Q(".195"), Q(".20")):
            mu = u*sum(values)/len(values)
            one = (1-float(u))*log(.955)+float(u)*sum(log1p(.45*(float(v)-.1))
                                                      for v in values)/len(values)
            constant = log1p(.45*(float(mu)-.1))
            for h in HOURS:
                value, e = growth(name, u)[h], tolerance(h)
                rows.append(dict(model=name, fraction=float(u), hours=h,
                                 absolute_ms=round(float(1000*mu), 6), single_pair_log=round(one, 9),
                                 constant_mean_log=round(constant, 9),
                                 log_low=down(value-e), log_high=-down(-value-e)))
    save(out/"stresses.csv", rows)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    examples(folder)
    stresses(folder)
    print("examples, missing visits, invalid rows and direct signs checked")
