"""Independent recount. Integer ticks and complete enumeration of link graphs."""
import csv
import sys
from decimal import Decimal
from itertools import product, combinations
from pathlib import Path


def read(end):
    with open(Path(sys.argv[1]) / ("hawaii-codas" + end + ".csv"),
              encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def ticks(s):
    n = Decimal(s)*1000000
    assert n == int(n)
    return int(n)


def data():
    scale = {r["encounter"]: ticks(r["ratio"]) for r in read("-encounters")}
    codes = read("")
    a, b = [read(f"-judge-windows-{i}") for i in (1, 2)]
    raw = read("-windows")
    dates = sorted({r["encounter"] for r in raw})
    panels, credited = [], []
    for row in raw:
        e, x = row["encounter"], ticks(row["start"])
        if e == dates[-1] and x >= 77164*1000000:
            continue
        views = [[(ticks(r["time"]), ticks(r["height"])*scale[e]) for r in source
                  if r["window"] == row["window"] and r["time"] != "none"]
                 for source in (a, b)]
        targets = []
        for i, c in enumerate(codes):
            if c["encounter"] == e and ticks(c["start"]) < x+10000000 and ticks(c["end"]) > x:
                targets.append((ticks(c["start"])-x, ticks(c["delay_ms"])*1000000))
                credited.append(i)
        panels.append((views+[targets], abs(scale[e])))
    print("Independent integer check. Reused catalogue rows across windows:",
          len(credited)-len(set(credited)))
    return panels


def alternatives(sets, i, j, scale, factor):
    # factor 1, 2 or 4 represents half, original or twice the tolerances.
    edges = [(u, v) for u, (s, h) in enumerate(sets[i])
             for v, (t, k) in enumerate(sets[j])
             if abs(s-t) < 150000*factor and abs(h-k) < 30000*factor*scale]
    maps = [x for n in range(len(edges)+1) for subset in combinations(edges, n)
            if len(x := dict(subset)) == n == len(set(x.values()))]
    return edges, maps


def recount(groups, scale, factor):
    graph = [alternatives(groups, i, j, scale, factor)
             for i, j in ((0, 1), (0, 2), (1, 2))]
    pairs = [cand for _, cand in graph]
    maxes = [[m for m in cand if len(m) == max(map(len, cand))] for cand in pairs]
    ab, ac = [edges for edges, _ in graph[:2]]
    readers = [i for i, _ in ab]
    cat_read = [i for i, _ in ac]
    old = len(set(readers)), len(set(readers)&set(cat_read))
    dup = (old[0] - len(maxes[0][0]), old[1] -
           max((len(set(m)&set(n)) for m, n in product(*maxes[:2])), default=0))
    a, b, c = map(len, groups)
    aa = {len(set(m)&set(n)) for m, n in product(*maxes[:2])}
    bb = {len(set(m.values())&set(n)) for m, n in product(maxes[0], maxes[2])}
    # A shared triple must occur on every pair, and vice versa.
    tuples = set()
    for p, q, r in product(*pairs):
        u, v, w = len(p), len(q), len(r)
        t = sum(x in q and r.get(y) == q[x] for x, y in p.items())
        if (t != len(set(p)&set(q)) or t != len(set(p.values())&set(r))
                or t != len(set(q.values())&set(r.values()))):
            continue
        tuples.add((u+v+w, a-u-v+t, b-u-w+t, u-t, c-v-w+t, v-t, w-t, t))
    return aa, bb, {e[1:] for e in tuples if e[0] == max(tuples)[0]}, old, dup


def sum_all(sets):
    return {tuple(map(sum, zip(*items))) for items in product(*sets)}


if __name__ == "__main__":
    panel = data()
    assert len(panel) == 36
    for inside in (False, True):
        for factor in (1, 2, 4):
            results = [recount([a, b, [v for v in c if v[0] >= 0 or not inside]], z, factor)
                       for (a, b, c), z in panel]
            aa, bb, joint, old, dup = zip(*results)
            stats = sum_all(joint)
            print("Onset-only", inside, "factor/2", factor, "joint", sorted(stats))
            if factor == 2:
                assert stats == {(4, 8, 7, 21 if inside else 23, 0, 1, 7)}
                assert {sum(v) for v in product(*aa)} == {6, 7}
                assert {sum(v) for v in product(*bb)} == {7}
                if not inside:
                    print("Original both / listed", tuple(map(sum, zip(*old))))
                    print("Excess over one-to-one maxima", tuple(map(sum, zip(*dup))))
                    assert tuple(map(sum, zip(*old))) == (15, 8)
    print("Independent enumeration complete.")
