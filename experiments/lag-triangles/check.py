"""Check whether time differences in linked triangles can be realized on the same marks.
Performed by: @weals-theater · OpenAI Codex. Independent implementation from S19A/S01.
Usage: python3 -I experiments/lag-triangles/check.py S19A.csv sperm-whale-dialogues.csv [--details]
"""
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import median
from importlib.util import spec_from_file_location, module_from_spec
import csv
import sys

PINS = {
    "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
SPAN, FIXED, WIDE = D(".005"), D(".0055"), D(".4005")


def source(file, key):
    if sha256(Path(file).read_bytes()).hexdigest() != PINS[key]:
        raise ValueError(f"wrong {key} input")
    with open(file, encoding="utf-8-sig", newline="") as fp:
        yield from csv.DictReader(fp)


def arrival(row):
    n = int(D(row["nClicks"]))
    marks = [D(row["TsTo"])]
    for i in range(1, min(n, 41)):
        dt = D(row.get(f"ICI{i}") or "0")
        if dt > 0:
            marks.append(marks[-1] + dt)
    return marks


def clock(rows1, rows2):
    """A separate Decimal least-squares fit of the clock gate in tools/coda_pairs.py."""
    refs = []
    for a, b in product(rows1, rows2):
        if abs(a[0] - b[0]) <= 1 and a[2] and b[2] and all(
                abs(x - y) <= D(".004") for x, y in zip(a[2], b[2])):
            refs.append((a[1], b[1] - a[1]))
    near = max(([r for r in refs if abs(r[1] - lag) < D(".4")] for _, lag in refs),
               key = len, default = [])
    if len(near) < 4:
        return None
    for _ in range(5):
        n = len(near)
        x, y = map(sum, zip(*near))
        den = n * sum(t*t for t, _ in near) - x*x
        slope = (n * sum(t*d for t, d in near) - x*y) / den if den else D(1)
        if abs(slope) > D(".00002"):
            slope, intercept = D(0), median(d for _, d in near)
        else:
            intercept = (y - slope * x) / n
        near = [(t, d) for t, d in near if abs(d - slope*t - intercept) < D(".1")] or near
    return slope, intercept


def forced(n, k):
    """k[i] indexes side opposite vertex i. n[i] counts marks at that vertex."""
    return max([0] + [k[j] + k[h] - n[i] - min(n[j] - k[i], n[h] - k[i])
                      for i, j, h in permutations(range(3))])


def align(times, edge, size, center, radius):
    """Visit left marks in turn, skipping one or assigning any free right mark.

    Each pair requires the common lower edge of a 5 ms window to lie
    between lag-5ms and lag. Intersect those intervals during the search.
    There is no assumed order on the right, even where marks are close.
    """
    a, b = edge
    left, right = times[a], times[b]
    options = [[(j, y - x) for j, y in enumerate(right)
                if abs(y - x - center) <= radius] for x in left]

    def walk(i, used, pairs, lo, hi):
        need = size - len(pairs)
        if need == 0:
            yield pairs
            return
        if need > len(left) - i or need > len(right) - len(used):
            return
        for j, lag in options[i]:
            if j in used:
                continue
            start, end = max(lo, lag - SPAN), min(hi, lag)
            if start <= end:
                pair = ((a, i), (b, j))
                yield from walk(i + 1, used | {j}, pairs + (pair,), start, end)
        yield from walk(i + 1, used, pairs, lo, hi)

    yield from walk(0, set(), (), center - radius - SPAN, center + radius)


def classes(sets):
    """Each connected component proposes one underlying click."""
    adjacent = defaultdict(set)
    for pairs in sets:
        for a, b in pairs:
            adjacent[a].add(b)
            adjacent[b].add(a)
    seen = set()
    for initial in adjacent:
        if initial in seen:
            continue
        pending, group = [initial], set()
        while pending:
            mark = pending.pop()
            if mark in seen:
                continue
            seen.add(mark)
            group.add(mark)
            pending.extend(adjacent[mark] - seen)
        yield tuple(sorted(group))


def consistent(sets, tags):
    return all(len({tags[i] for i, j in group}) == len(group) for group in classes(sets))


def base_clocks(file, tags, pub):
    """Only the gate is shared with the published implementation."""
    path = Path("tools/coda_pairs.py")
    if sha256(path.read_bytes()).hexdigest() != "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b":
        raise ValueError("use the pinned tools/coda_pairs.py")
    spec = spec_from_file_location("coda_pairs", path)
    base = module_from_spec(spec)
    spec.loader.exec_module(base)
    rows = list(base.read(Path(file).read_text("utf-8-sig")))
    indexed = {r["line"]: r for r in rows}
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row["tag"]].append(row)
    gates = {}
    for ta, tb in sorted({(tags[a], tags[b]) for a, b in pub}):
        gates[ta, tb] = base.clock(by_tag[ta], by_tag[tb])
    offsets = {}
    for a, b in pub:
        key = tags[a], tags[b]
        fit = gates[key]
        val = fit(indexed[a]["clicks"][0]) if fit else base.CLOCKS[key]
        offsets[a, b] = D(str(val))
    return offsets


def solve(edges, data, mode, lost=0):
    """Enumerate assignments exactly on the specified total-deficit layer."""
    t, tags, published, k, fitted = data

    def visit(i, left, paths, deficits, error):
        if i == len(edges):
            if not left:
                yield (error, deficits, paths)
            return
        e = edges[i]
        center, width = (fitted[e], D(".2")) if mode == "clock" else (published[e], mode)
        for deficit in range(max(0, left-sum(k[u] for u in edges[i+1:])), min(left, k[e])+1):
            for matching in align(t, e, k[e]-deficit, center, width):
                path = paths + (matching,)
                if consistent(path, tags):
                    err = max([error] + [abs(t[b][j]-t[a][h]-published[e]) for (a, h), (b, j) in matching])
                    yield from visit(i+1, left-deficit, path, deficits+(deficit,), err)

    return list(visit(0, lost, (), (), D(0)))


def test():
    assert forced((7, 13, 13), (13, 5, 5)) == 3
    assert forced((5, 5, 5), (3, 3, 3)) == 0
    t = {0: [D(1), D(3)], 1: [D(2), D(4)], 2: [D(3), D(5)]}
    es = [(0, 1), (0, 2), (1, 2)]
    d = dict(zip(es, map(D, [1, 2, 1])))
    k = dict.fromkeys(es, 2)
    args = (t, {i: i for i in t}, d, k, d)
    assert len(solve(es, args, FIXED)) == 1
    k[0, 2] = k[0, 1] = k[1, 2] = 1
    d[0, 2] = 4
    assert forced((2, 2, 2), (1, 1, 1)) == 0
    assert len(solve(es, args, FIXED)) == 1
    k[1, 2] = 2
    assert not solve(es, args, FIXED)
    assert len(solve(es, args, FIXED, 1)) > 0
    # The count of represented marks on both sides can exceed every matching.
    # Two close left marks see only the first right, the third sees the other two.
    near = {0: list(map(D, ["0",".001",".04"])), 1: list(map(D, ["0",".04",".041"]))}
    assert not list(align(near, (0, 1), 3, D(0), FIXED))
    assert len(list(align(near, (0, 1), 2, D(0), FIXED))) == 4
    print("Synthetic checks passed")


def study(name, links, path):
    pub, k, tags = {}, {}, {}
    for r in links:
        if r["table"] != name:
            continue
        a, b = int(r["line"]), int(r["other_line"])
        assert (a, b) not in pub and r["tag"] < r["other_tag"]
        pub[a, b], k[a, b] = D(r["other_tag_later_s"]), int(r["together"])
        tags[a], tags[b] = r["tag"], r["other_tag"]
    triangles = [[(a, b), (a, c), (b, c)] for a, b in pub for x, c in pub if x == b and (a, c) in pub]
    rows = {n for tri in triangles for e in tri for n in e}
    print(name, len(pub), "links", len(triangles), "triangles", len(rows), "involved rows")
    target = {tags[i] for i in rows}
    t, n, refs = {}, {}, defaultdict(list)
    linked_tags = set(tags.values())
    for i, r in enumerate(source(path, name), 2):
        tag = r.get("Tag") or r["REC"][:6]
        if tag not in linked_tags:
            continue
        marks, size = arrival(r), int(D(r["nClicks"]))
        refs[tag].append((size, marks[0], [y-x for x, y in zip(marks[:4], marks[1:5])]))
        if i in tags:
            assert tags[i] == tag
            t[i], n[i] = marks, size
            if size != len(marks) or min(y-x for x, y in zip(marks, marks[1:])) <= SPAN:
                if i in rows:
                    print("triangle row with nonpositive or close gap:", i)
                print("check mark counts/spacing", i, size, len(marks))
    gates = {}
    for ta, tb in combinations(sorted(target), 2):
        if ta[:5] != tb[:5]:
            continue
        fit = clock(refs[ta], refs[tb])
        if fit is None and (ta, tb) == ("sw078a", "sw078b"):
            fit = D(0), D("-1224.22")
        gates[ta, tb] = fit
    fitted = base_clocks(path, tags, pub)
    max_diff = D(0)
    for a, b in set(e for tri in triangles for e in tri):
        slope, offset = gates[tags[a], tags[b]]
        max_diff = max(max_diff, abs(fitted[a, b] - offset - slope*t[a][0]))
    print("max difference (s), separate Decimal clock fit on triangle edges", max_diff)
    data = t, tags, pub, k, fitted
    for mode in (FIXED, WIDE, "clock"):
        missing = []
        for e in pub:
            center, width = (fitted[e], D(".2")) if mode == "clock" else (pub[e], mode)
            if next(align(t, e, k[e], center, width), None) is None:
                missing.append(e)
        print("gate", mode, "individual", len(pub)-len(missing), "of", len(pub), "missing", missing)
    groups = []
    for tri in triangles:
        old = [g for g in groups if {n for e in tri for n in e} & {n for e in g for n in e}]
        groups = [g for g in groups if g not in old] + [set(tri).union(*old)]
        ab, ac, bc = tri
        a, b, c = ab[0], ab[1], ac[1]
        bound = forced([n[a], n[b], n[c]], [k[bc], k[ac], k[ab]])
        miss = (pub[ab]+pub[bc]-pub[ac])*1000
        print("rows", a, b, c, "forced", bound, "residual_ms", miss)
    for tri in triangles + [sorted(g) for g in groups if len(g) > 3]:
        print("edges", tri, "requested", [k[e] for e in tri])
        if "--details" in sys.argv:
            for e in tri:
                options = list(align(t, e, 1, pub[e], FIXED))
                print("all single pairs (zero based)", e, options)
                for m in align(t, e, k[e], fitted[e], D(".2")):
                    diffs = [t[b][j] - t[a][i] for (a, i), (b, j) in m]
                    print("clock alternative", e, "median_s", median(diffs),
                          "span_ms", (max(diffs)-min(diffs))*1000, m)
        for mode in (FIXED, WIDE, "clock"):
            single = [len(solve([e], data, mode)) for e in tri]
            sol = solve(tri, data, mode)
            print("gate", mode, "per-edge", single, "joint", len(sol),
                  "minimax_ms", min(sol)[0]*1000 if sol else "-")
            if not sol:
                for lost in range(1, 1+sum(k[e] for e in tri)):
                    sol = solve(tri, data, mode, lost)
                    if sol:
                        print("least total deficit", lost, "ways", len(sol), "breakdown", sorted({v[1] for v in sol}))
                        break

            if "--details" in sys.argv:
                for error, deficits, paths in sorted(sol):
                    print("worst_ms", error*1000, "deficits", deficits, "classes",
                          sorted(classes(paths)), "ordered-edge matchings", paths)


if __name__ == '__main__':
    test()
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != "--details"):
        sys.exit(__doc__)
    links = list(source("tools/coda-pairs.csv", "pairs"))
    for key, path in zip(["S19A", "dialogues"], sys.argv[1:3]):
        study(key, links, path)
