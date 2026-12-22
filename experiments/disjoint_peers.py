"""T-843. Maximum sets of W01 comparisons sharing no annotated call."""
import csv
import runpy
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from scipy.optimize import LinearConstraint, milp

w01 = runpy.run_path(str(Path(__file__).with_name("closing.py")))


def load(path):
    calls = list(w01["calls"]("dominica", path))
    # Recover source lines before eligibility, preserving W01 arithmetic.
    with path.open(newline="", encoding="utf-8-sig") as stream:
        lines = [i for i, r in enumerate(csv.DictReader(stream), 2)
                 if r["REC"][:6] in w01["DATES"] and int(r["nClicks"]) >= 9]
    seen = []
    index = []
    for i, (day, tag, g) in zip(lines, w01["source_rows"]("dominica", path), strict=True):
        if any(day == d and tag != t and len(g) == len(h)
               and max(abs(a-b) for a, b in zip(g, h)) < .002 for d, t, h in seen):
            continue
        seen.append((day, tag, g))
        if w01["opening"](g) is not None and max(g[:2]) <= .23 + 1e-10:
            q = [round(a, 7) for a in g]
            if w01["opening"](q) is not None:
                index.append((i, (day, q, w01["opening"](q))))
    assert [row for _, row in index] == calls
    print("Rows reaching nine, retained, eligible:", len(lines), len(seen), len(index))
    return index


def compare(group, limit):
    edges = {}
    issued = correct = matched = hits = 0
    expected = Fraction()
    for i, (g, pace) in group.items():
        k = next((k for k in range(8, len(g)+1) if g[k-1] >= .1), None)
        if k is None:
            continue
        issued += 1
        hit = len(g)-k <= 2
        correct += hit
        peers = []
        for j, (h, p) in group.items():
            if len(h) < k or max(h[7:k]) >= .1:
                continue
            dt, dp = abs(sum(g[:k])-sum(h[:k])), abs(pace-p)
            if dt <= .1 and dp <= .01:
                peers.append((dt+4*dp, j, len(h)-k <= 2))
        near = sorted(peers, key=lambda x: x[0])[:limit]
        if near:
            matched += 1
            hits += hit
            expected += Fraction(sum(x[2] for x in near), len(near))
            for _, j, other in near:
                edges[i, j] = hit-other
    return (issued, correct, matched, hits, expected), edges


def bounds(edges):
    if not edges:
        return 0, 0, 0
    # Binary variable for each comparison. Each call gets a single
    # capacity shared between its forecast and control appearances.
    vertices = sorted({v for edge in edges for v in edge})
    used = [[int(v in edge) for edge in edges] for v in vertices]
    cap = LinearConstraint(used, 0, 1)

    def select(cost, constraints):
        opt = milp(cost, integrality=1, constraints=constraints,
                   options={"mip_rel_gap": 0})
        if not opt.success:
            raise RuntimeError(opt.message)
        chosen = [e for e, x in zip(edges, opt.x) if x > .5]
        if len({v for e in chosen for v in e}) != 2*len(chosen):
            raise ValueError("Call reused")
        return chosen

    size = len(select([-1]*len(edges), cap))
    fixed = LinearConstraint([[1]*len(edges)], size, size)
    gains = []
    for sign in (1, -1):
        chosen = select([sign*y for y in edges.values()], [cap, fixed])
        assert len(chosen) == size
        gains.append(sum(edges[e] for e in chosen))
        if "--details" in sys.argv:
            print("minimum" if sign == 1 else "maximum", chosen)
    return size, *gains


def audit(rows, limit):
    print("Peer limit", limit)
    totals, base = [], []
    for day in sorted(set(w01["DATES"].values())):
        group = {i: (g, p) for i, (d, g, p) in rows if d == day}
        original, edges = compare(group, limit)
        base.append(original)
        uses = Counter(j for _, j in edges)
        result = bounds(edges)
        totals.append(result)
        print(day, "original", original, "edges", len(edges), "peers", len(uses),
              "reused", sum(n > 1 for n in uses.values()),
              "both roles", len(set(uses) & {i for i, _ in edges}), "bounds", result)
        if "--details" in sys.argv:
            print("peer multiplicity", dict(uses))
            print("edge surplus", edges)
    print("Base", tuple(map(sum, zip(*base))))
    n, a, b = map(sum, zip(*totals))
    print("Pairs, min, max", n, a, b)
    print("Omit one date, lower bounds", [a-x[1] for x in totals])


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    for cap in (3, None):
        audit(data, cap)
