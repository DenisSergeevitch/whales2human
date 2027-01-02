"""T-3047: compare local changes on common marks and at the actual decisions."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Archive, S, FORK, groups, score

MS = S//1000


def clashes(rows):
    stream = sorted((v, r.line) for r in rows for v in r.clicks)
    return {k for (t, a), (u, b) in zip(stream, stream[1:])
            if a != b and u-t <= 2*MS for k in (a, b)}


def candidates(rr, ss):
    ix = groups((s for s in ss if s.complete), lambda s: s.n)
    for a in rr:
        if a.n < 3 or not a.complete:
            continue
        for b in ix[a.n]:
            peak = max(abs(x-y) for x, y in zip(a.gaps, b.gaps))
            if peak < 2*MS:
                yield a, b, peak


def mode(rows):
    h = Counter(round(Q(b.start-a.start, S)) for a, b in rows)
    vals = h.most_common(2)
    if vals and vals[0][1] >= 5 and (len(vals) < 2 or vals[0][1] > vals[1][1]):
        return vals[0][0]*S
    return None


def residual(raw, tight, block, key):
    def external(pair):
        x, y = key(pair)
        return x != block[0] and y != block[1]

    t = mode([p for p in raw if external(p)])
    if t is None:
        return None
    pts = [(a.start, b.start) for a, b in tight
           if external((a, b)) and abs(b.start-a.start-t)*2 <= 3*S]
    n = len(pts)
    if n < 5:
        return None
    sx, sy = map(sum, zip(*pts))
    denom = n*sum(x*x for x, _ in pts)-sx*sx
    if not denom:
        return None
    slope = Q(n*sum(x*y for x, y in pts)-sx*sy, denom)
    return lambda a, b: abs((b.start*n-sy)-slope*(a.start*n-sx)) <= n*50*MS


def loss(edges):
    counts = Counter(edges)
    left = sorted({a for a, _ in counts})

    @lru_cache(None)
    def best(i, used):
        if i == len(left):
            return 0
        keep = best(i+1, used)
        for (a, b), w in counts.items():
            if left[i] == a and not (used >> b & 1):
                keep = max(keep, w+best(i+1, used | (1 << b)))
        return keep

    return len(edges)-best(0, 0)


def describe(data, pairs, key, label, fork=False):
    slots = data.slot
    cost, changes = [], Counter()
    for (x, y), seq in sorted(groups(pairs, key).items()):
        edges = [(slots(a), slots(b)) for a, b in seq]
        cost.append(loss(edges))
        if fork and label == "strict" and cost[-1]:
            print("  FORK bout, PINCHY bout, n, lost, (FORK,PINCHY):counts",
                  y[-1], x[-1], len(edges), cost[-1], sorted(Counter((v,u) for u,v in edges).items()))
        for (a, b), (c, d) in zip(seq, seq[1:]):
            if 0 < c.start-a.start <= 7*S and 0 < d.start-b.start <= 7*S:
                changes[int(slots(a) != slots(c)), int(slots(b) != slots(d))] += 1
    print(label, "FORK-nonfocal" if fork else "all", len(pairs), len(cost),
          sum(v > 0 for v in cost), sum(cost), "adj 00/01/10/11",
          *(changes[i,j] for i in range(2) for j in range(2)))


def views(data):
    index = defaultdict(lambda: defaultdict(dict))
    key = lambda pair: tuple(data.block(r) for r in pair)
    print("each filter: links blocks incompatible-blocks lost, then 7s adjacencies")
    for x, y in combinations(sorted(data.tags), 2):
        assert (data.dates[x] == data.dates[y]) == (x[:-1] == y[:-1])
        if data.dates[x] != data.dates[y]:
            continue
        u, v = data.tags[x], data.tags[y]
        triples = list(candidates(u, v))
        raw = [(a, b) for a, b, _ in triples]
        t = mode(raw)
        if t is None:
            print(x, y, "no clock", len(raw))
            continue
        counts = Counter(r.line for p in raw for r in p)
        bad = clashes(u) | clashes(v)
        unique = [(a, b) for a, b in raw if all(
            counts[r.line] == 1 and r.line not in bad for r in (a, b))]
        tight = [(a, b) for a, b, peak in triples if
                 a.n >= 5 and peak < MS and (a, b) in unique]

        def near(pool, shift=0):
            return [p for p in pool if 2*abs(p[1].start-p[0].start-t-shift*S) <= 3*S]

        print(x, y, "candidates and decoys", len(raw), len(near(raw, -10)), len(near(raw, 10)))
        pairs = near(raw)
        assert len(set(r.line for p in pairs for r in p)) == 2*len(pairs)
        test = near(tight)
        fits = {k: residual(raw, tight, k, key) for k in groups(test, key)}
        ok = [p for p in test if fits[key(p)] and fits[key(p)](*p)]
        print("external clock passed unavailable", len(ok), sum(fits[key(p)] is None for p in test))
        for label, links in [("base", pairs), ("unique", near(unique)),
                             ("strict", test), ("external", ok)]:
            describe(data, links, key, label)
            if y == "sw090b":
                describe(data, [p for p in links if p[1].focal == 0], key, label, True)
            for a, b in links:
                index[label][a.line][y] = b
                index[label][b.line][x] = a
    return index


def support(data, cases, idx):
    freq = Counter()
    for c in cases:
        earlier, entrant = idx[c.a.line], idx[c.now.line]
        hits = earlier.keys() & entrant.keys()
        same = [(earlier[t], entrant[t]) for t in hits if data.block(earlier[t]) == data.block(entrant[t])]
        freq["n"] += 1
        freq["earlier"] += bool(earlier)
        freq["now"] += bool(entrant)
        freq["both"] += bool(hits)
        freq["block"] += bool(same)
        freq["focal"] += any(a.focal == b.focal == 1 for a, b in same)
        freq["agree"] += any((data.slot(a) == data.slot(b)) == (c.arm == "repeat") for a, b in same)
    return tuple(freq[k] for k in "n earlier now both block focal agree".split())


def run(root):
    data = Archive(root)
    cases = data.cases()
    index = views(data)
    print("opportunities: n earlier entrant both-on-one-tag same-block both-focal agreement")
    for version in ("base", "strict"):
        for title, rr in [("all", cases), ("FORK", [c for c in cases if c.who == FORK]),
                          ("matched", score(cases)[1])]:
            for arm in ("first", "back", "repeat"):
                sub = [c for c in rr if c.arm == arm]
                print(version, title, arm, support(data, sub, index[version]))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
