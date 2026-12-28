"""Check if pair counts can share the same click indices. See plan.md, Python 3.11+."""
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import lru_cache
from itertools import accumulate, combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIDTH, RAD = D(".005"), D(".0055")
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
INPUTS = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}


def read(path, digest):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Expected SHA-256 {digest} for {Path(path).name}")
    return data.decode("utf-8-sig")


def guard(n, k, signed_lags, radius=RAD):
    """Simple receiver cycle. Integers for sizes and quotas. Decimal seconds.
    Edge i goes from i to (i+1) modulo cycle length. True flags impossibility.
    """
    if len(n) < 3 or len(n) != len(k) or len(n) != len(signed_lags) or radius < 0:
        raise ValueError("One size, quota and signed lag per vertex, nonnegative radius")
    if any(x < 0 or x > min(n[i], n[(i+1) % len(n)]) for i,x in enumerate(k)):
        raise ValueError("Invalid pair quota")
    forced = max(0, max(n) + sum(k) - sum(n))
    gap = abs(sum(signed_lags))
    return forced, gap, bool(forced and gap > len(n) * radius)


def choices(left, right, size, centre, radius):
    """Anchor on first lag in sorted order so no matching occurs twice."""
    if size == 0:
        yield ()
        return
    lags = sorted((y-x, i, j) for i, x in enumerate(left) for j, y in enumerate(right)
                  if abs(y-x-centre) <= radius)
    end = 0
    for idx, (start, i, j) in enumerate(lags):
        while end < len(lags) and lags[end][0] <= start + WIDTH:
            end += 1
        for rest in combinations(lags[idx+1:end], size-1):
            pairs = [(i, j)] + [(u, v) for _, u, v in rest]
            if all(len(set(col)) == size for col in zip(*pairs)):
                yield tuple(sorted(pairs))


def extend(index, ab, chosen, tag):
    """Merge classes of marks. No class may revisit a tag at a different mark."""
    index = index.copy()
    for ij in chosen:
        u, v = zip(ab, ij)
        both = index.get(u, {u}) | index.get(v, {v})
        if len({tag[r] for r, i in both}) != len(both):
            return None
        for w in both:
            index[w] = both
    return index


def optimize(edges, quota, options, tag, times, printed, trace):
    # Enumerate by total quota loss. Count all compatible assignments on ties.
    order = sorted(edges, key=lambda e: (quota[e], e))
    total = sum(quota[e] for e in edges)

    def visit(at, remaining, classes, losses, worst):
        if at == len(order):
            if remaining == 0:
                yield tuple(losses[e] for e in edges), worst, classes
            return
        e = a, b = order[at]
        for drop in range(min(quota[e], remaining)+1):
            if at+1 == len(order) and drop != remaining:
                continue
            losses[e] = drop
            for matching in options(e, drop):
                joined = extend(classes, e, matching, tag)
                if joined is not None:
                    cost = max((abs(times[b][j]-times[a][i]-printed[e])
                                for i, j in matching), default=D(0))
                    yield from visit(at+1, remaining-drop, joined, losses, max(worst, cost))

    for loss in range(total+1):
        counts = Counter()
        best = None
        for drops, cost, classes in visit(0, loss, {}, {}, D(0)):
            counts[drops] += 1
            best = cost if best is None else min(best, cost)
            if trace:
                print("  optimal", drops, sorted(set(tuple(sorted(v)) for v in classes.values())))
        if counts:
            print(" loss", loss, "of", total, "assignments", counts.total(),
                  "minimax ms", best * 1000, "loss vectors", sorted(counts.items()))
            return loss


def clocks(text, tag, times):
    # Use the upstream algorithm only for the narrow alternative-search gate.
    source = ROOT / "tools" / "coda_pairs.py"
    read(source, "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b")
    sys.path.insert(0, str(source.parent))
    import coda_pairs
    by_tag = defaultdict(list)
    for row in coda_pairs.read(text):
        by_tag[row["tag"]].append(row)

    @lru_cache(None)
    def model(a, b):
        return coda_pairs.clock(by_tag[a], by_tag[b])

    def offset(a, b):
        f = model(tag[a], tag[b])
        x = f(float(times[a][0])) if f else coda_pairs.CLOCKS[tag[a], tag[b]]
        return D(str(x))
    return offset


def audit(table, rows, path, trace=False):
    tag, n, lag, k = {}, {}, {}, {}
    for r in rows:
        if r["table"] == table:
            e = a, b = int(r["line"]), int(r["other_line"])
            tag[a], tag[b] = r["tag"], r["other_tag"]
            n[a], n[b] = int(r["clicks"]), int(r["other_clicks"])
            lag[e], k[e] = D(r["other_tag_later_s"]), int(r["together"])
            assert tag[a] < tag[b]
    triangles = []
    for a, b in k:
        for x, c in k:
            if x == b and (a, c) in k:
                edges = ((a, b), (b, c), (a, c))
                triangles.append(edges)
                check = guard([n[a], n[b], n[c]], [k[e] for e in edges],
                              [lag[a,b], lag[b,c], -lag[a,c]])
                print(table, (a, b, c), check)
    if not path:
        return
    text = read(path, INPUTS[table])
    times = {}
    for i, r in enumerate(csv.DictReader(io.StringIO(text)), 2):
        if i not in tag:
            continue
        assert (r.get("Tag") or r["REC"][:6]) == tag[i] and int(D(r["nClicks"])) == n[i]
        gaps = [D(r.get(f"ICI{j}") or 0) for j in range(1, min(n[i], 41))]
        times[i] = list(accumulate((g for g in gaps if g > 0), initial=D(r["TsTo"])))
    offset = clocks(text, tag, times)
    linked = {r for tri in triangles for e in tri for r in e}
    print(table, "linked rows with count mismatches", [r for r in sorted(tag) if len(times[r]) != n[r]],
          "triangle min separation ms", min((y-x)*1000 for r in linked for x,y in zip(times[r], times[r][1:])))
    groups = list(triangles)
    clusters = []
    for t in triangles:
        hit = set(t)
        for old in clusters.copy():
            if {i for e in old for i in e} & {i for e in t for i in e}:
                hit |= old
                clusters.remove(old)
        clusters.append(hit)
    groups.extend(tuple(sorted(c)) for c in clusters if len(c) > 3)
    for version in ("printed", "clock", "relaxed"):
        @lru_cache(None)
        def options(e, drop):
            a, b = e
            centre, radius = lag[e], RAD
            if version == "clock":
                centre, radius = offset(a, b), D(".2")
            if version == "relaxed":
                radius = D(".4005")
            return tuple(choices(times[a], times[b], k[e]-drop, centre, radius))

        print(table, version, "pair failures of", len(k), [e for e in k if not options(e, 0)])
        for group in groups:
            print(version, group, end="")
            optimize(group, k, options, tag, times, lag, trace)


def tests():
    assert guard([5]*3, [5]*3, [1, 2, -3]) == (5, 0, False)
    assert not guard([8]*3, [3]*3, [1, 1, -3])[2]
    assert guard([7,13,13], [5,13,5], [1,1,-3]) == (3, 1, True)
    assert not guard([5]*3, [5]*3, [0,D(".0165"),0])[2]
    assert not list(choices([0,1], [0,D(".001")], 2, 0, RAD))
    tags = dict(enumerate("ABC"))
    c = extend({}, (0,1), [(0,0)], tags)
    c = extend(c, (1,2), [(0,0)], tags)
    assert extend(c, (0,2), [(1,0)], tags) is None
    assert extend(c, (0,2), [(0,0)], tags) == c


if __name__ == "__main__":
    tests()
    paths = [a for a in sys.argv[1:] if a != "--trace"]
    if len(paths) not in (0,2):
        sys.exit("audit.py [R.csv D.csv] [--trace]")
    pair_text = read(ROOT / "tools" / "coda-pairs.csv", PAIRS)
    for name, arg in zip(INPUTS, paths or [None]*2):
        audit(name, csv.DictReader(io.StringIO(pair_text)), arg, "--trace" in sys.argv)
