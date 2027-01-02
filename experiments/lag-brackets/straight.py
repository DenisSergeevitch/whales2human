"""After scoring. Least mark tolerance compatible with an affine delay."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from statistics import median
import runpy

r = runpy.run_path(str(Path(__file__).with_name("rates.py")))


def points(call):
    return [((x+y)*500, (y-x)*1000) for x, y in zip(call.X[:5], call.Y[:5])]


def feasible(points, e):
    """Eliminate the common intercept. Return an admissible slope interval."""
    lo, hi = Q(-2), Q(2)
    for (x, y), (a, b) in combinations(sorted(points), 2):
        assert a > x
        lo = max(lo, (b-y-4*e)/(a-x))
        hi = min(hi, (b-y+4*e)/(a-x))
    return lo, hi


def tolerance(points):
    # For a fixed slope the required mark tolerance is one quarter of
    # the residual spread. Its minimum occurs at a breakpoint or end.
    slopes = {Q(-2), Q(2)}
    for (x, y), (a, b) in combinations(points, 2):
        s = (b-y)/(a-x)
        if abs(s) <= 2:
            slopes.add(s)

    def cost(s):
        residuals = [y-s*x for x, y in points]
        return (max(residuals)-min(residuals))/4
    e, slope = min((cost(s), s) for s in slopes)
    lo, hi = feasible(points, e)
    assert lo <= slope <= hi
    if e:
        lo, hi = feasible(points, e*Q(999999, 1000000))
        assert lo > hi

    # Exhibit shifts of each pair, in opposite directions, achieving e.
    res = [y-slope*x for x, y in points]
    offset = (max(res)+min(res))/2
    for (x, y), v in zip(points, res):
        shift = (v-offset)/2
        assert abs(shift) <= e and y-2*shift == slope*x+offset
    assert e <= cost(0)
    return e


def audit(triple):
    l, m, h = [points(c) for c in (triple.left, triple.mid, triple.right)]
    all_points = l+m+h
    constant = (max(y for _, y in all_points)-min(y for _, y in all_points))/4
    separate = max(map(tolerance, (l, m, h)))
    outer, shared = tolerance(l+h), tolerance(all_points)
    assert max(separate, outer) <= shared <= constant
    assert min(u-t for (t, _), (u, _) in zip(all_points, all_points[1:])) > 2*constant
    return constant, separate, outer, shared


def report(label, pairs):
    rows = [v for _, v in pairs]
    print(label, len(rows), "median", r["show"](map(median, zip(*rows))),
          "max", r["show"](map(max, zip(*rows))))
    for e in (Q(".1"), Q(1)):
        print("at", float(e), "ms", *(sum(x <= e for x in c) for c in zip(*rows)),
              "lost adding middle", sum(o <= e < s for _, _, o, s in rows),
              "lost sharing one line", sum(p <= e < s for _, p, _, s in rows))


if __name__ == "__main__":
    assert tolerance([(Q(1), Q(2)), (Q(2), Q(3)), (Q(3), Q(4))]) == 0
    assert tolerance([(Q(1), Q(2)), (Q(2), Q(4)), (Q(3), Q(4))]) == Q(1, 4)
    folder, axis = r["options"]()
    triples = r["bracket"](r["select"](folder, axis))
    sample = [(z, audit(z)) for z in triples]
    print("order: constant, separate, outer, shared. Tolerance per mark in ms")
    for day in sorted({z.mid.day for z in triples}):
        report(day, [(z, v) for z, v in sample if z.mid.day == day])
    report("all", sample)
    for op in (min, max):
        z, v = op(sample, key=lambda a: a[1][-1])
        print("example", z.left.ids, z.mid.ids, z.right.ids, r["show"](v))


def connected(triples):
    """Sets of triples that share at least one call, transitively."""
    parts = []
    for z in triples:
        touches = [p for p in parts if any(q.ids & z.ids for q in p)]
        parts = [p for p in parts if p not in touches]+[[z]+[q for part in touches for q in part]]
    return parts


def joint(label, parts):
    print(label, len(parts), "components")
    if label == "connected":
        print("sizes", *(len(p) for p in parts))
    spreads = []
    for part in parts:
        d = [v for z in part for call in (z.left, z.mid, z.right) for _, v in points(call)]
        spreads.append((max(d)-min(d))/4)
    print("minimum common mark tolerance for one constant per component", r["show"]([max(spreads)]))
    for e in (Q(".1"), Q(1)):
        totals = [0]*4
        counts = [0]*4
        for part in parts:
            sign = part[0].mid.sign
            assert all(z.mid.sign == sign for z in part)
            calls = {c.ids: c for z in part for c in (z.left, z.mid, z.right)}
            p = [point for c in calls.values() for point in points(c)]
            lo, hi = feasible(p, e)
            if sign < 0:
                lo, hi = -hi, -lo
            category = 0 if lo > hi else 1 if lo <= 0 <= hi else 2 if lo > 0 else 3
            totals[category] += 1
            counts[category] += len(part)
        print(float(e), "infeasible, zero possible, positive only, negative only",
              *totals, "triples", *counts)


if __name__ == "__main__":
    joint("separate", [[z] for z in triples])
    joint("no reuse", [[z] for z in r["disjoint"](triples)])
    joint("connected", connected(triples))


def separated(folder, triples):
    from bisect import bisect_left
    from itertools import accumulate
    src = r["read"](folder/"retag.csv")
    streams = {}
    for i, row in enumerate(src, 2):
        if row["Tag"] in {tag for pair in r["PAIRS"] for tag in pair}:
            t = [Q(row["TsTo"])] + [Q(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]
            streams.setdefault(row["Tag"], []).extend((v, i) for v in accumulate(t) if v > 0)
    for lst in streams.values():
        lst.sort()
    conflict = set()
    for z in triples:
        for c in (z.left, z.mid, z.right):
            for i, values in zip(c.ids, (c.X, c.Y)):
                lst = streams[src[i-2]["Tag"]]
                for x in values[:5]:
                    lo = bisect_left(lst, (x-Q(".003"), 0))
                    hi = bisect_left(lst, (x+Q(".003"), len(src)+2))
                    if any(j != i for _, j in lst[lo:hi]):
                        conflict.add(c.ids)
    print("calls with competing marks", len(conflict))
    return [z for z in triples if z.ids.isdisjoint(conflict)]


if __name__ == "__main__":
    clean = separated(folder, triples)
    r["report"]("no competing mark", clean)
    joint("connected clean", connected(clean))
