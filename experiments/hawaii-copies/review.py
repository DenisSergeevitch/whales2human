"""Post-score diagnostics requested in review. Use the original selected pairs."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from runpy import run_path
import sys


def starts(names, clock):
    delta = [clock(y)-clock(x) for x, y in combinations(sorted(names), 2)
             if x[:13] == y[:13]]
    print(len(names), "files, start pairs under 60 and 90 s:",
          sum(d < 60000 for d in delta), sum(d < 90000 for d in delta))


def paired(s, original, controls, solvers):
    first = {}
    for c in original:
        if c.kind == "survey":
            first.setdefault(c.minute, c)
    starts({r["minute"] for r in s["rows"]("whale_clicks")}, s["clock"])
    starts({c.minute for c in original}, s["clock"])
    starts(set(first), s["clock"])
    donor = [c for c in controls if c.kind == "other-time"]
    cases = list(first.values()) + donor
    results = s["solve"](solvers[0], cases)
    assert results == s["solve"](solvers[1], cases)
    orig = dict(zip(first, results[:len(first)], strict=True))
    swaps = {c.minute: row for c, row in zip(donor, results[len(first):], strict=True)}
    print("counts at 12 then 24 ms/s, 50%, 30%, 15%")
    for name, v in (("first", list(orig.values())), ("common", [orig[m] for m in swaps]),
                    ("other-time", list(swaps.values()))):
        print(name, len(v), *map(sum, zip(*v)))
    print("both, original only, other-time only, neither")
    for i in range(6):
        counts = Counter((orig[m][i], swaps[m][i]) for m in swaps)
        print(*(counts[k] for k in [(1,1), (1,0), (0,1), (0,0)]))


def tie_check(s, controls, solver):
    clean = [c for c in controls if c.kind in ("near", "far")]
    print("clean controls, exact 5 ms training boundary, held before and after refit")
    by = {label: Counter() for label in ("near", "far")}
    for c, row in zip(clean, s["solve"](solver, clean), strict=True):
        _, p, q, den = row[:4]
        a, b = Fraction(p, den), Fraction(q, den)
        x, y = s["window"](c.a, 0), s["window"](c.b, 0)
        u, v = s["window"](c.a, 1), s["window"](c.b, 1)
        assert row[0] >= s["quota"](x, y)
        by[c.kind]["total"] += 1
        by[c.kind]["edge"] += any(abs(a+b*t-d) == 5000 for t,d in s["hits"](x,y,a,b))
        by[c.kind]["vertex"] += len(s["hits"](u,v,a,b)) >= s["quota"](u,v)
        fit = s["fit"](row[:4], x, y, False)
        by[c.kind]["refit"] += len(s["hits"](u,v,*fit)) >= s["quota"](u,v)
    for label, counts in by.items():
        print(label, *(counts[k] for k in ("total", "edge", "vertex", "refit")))


if __name__ == "__main__":
    score = run_path(str(Path(__file__).with_name("score.py")))
    survey, _ = score["read"]()
    controls = list(score["controls"](survey))
    paired(score, survey, controls, sys.argv[1:3])
    tie_check(score, controls, sys.argv[3])
