"""Independent S19A reader and finite suppression check. Only the standard library."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict, namedtuple
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, combinations
from pathlib import Path

TAGS = "061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b 119a 133a 134a".split()
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
Call = namedtuple("Call", "key tag rec role nominal gaps start end clicks review")
Term = namedtuple("Term", "call partners protected mass")
# A time is an integer in units of one second / S. Use 16 places from the
# decimal source, then repeat with individual times and gaps rounded to 6.


def read(path, S):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S19A release")

    def ticks(x):
        return round(Decimal(x or 0)*S)

    with path.open(encoding="utf-8-sig") as f:
        for key, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            t = ticks(r["TsTo"])
            all_gaps = [ticks(r[f"ICI{i}"]) for i in range(1, min(n, 41))]
            review = tuple(accumulate(all_gaps[:39], initial=t))
            cut = next((i for i, x in enumerate(all_gaps) if x <= 0), len(all_gaps))
            gaps = tuple(all_gaps[:cut])
            clicks = tuple(accumulate(gaps, initial=t))
            yield Call(key, r["Tag"][2:], r["REC"], r["Focal"], n, gaps, t,
                       clicks[-1], clicks, review)


def witness(a, b, S):
    x, y = sorted((a, b), key=lambda c: (c.start, c.key))
    return any(S//1000 <= min(abs(t-u) for u in x.review) < S//50 for t in y.review)


def broad(data, S):
    records = defaultdict(list)
    for c in data:
        records[c.rec].append(c)
    near = {}
    n = 0
    for rows in records.values():
        for a, b in combinations(rows, 2):
            if max(a.start, b.start) <= min(a.review[-1], b.review[-1]):
                n += 1
                if abs(a.start-b.start) < 3*S//20:
                    near[tuple(sorted((a.key, b.key)))] = witness(a, b, S)
    print("review overlaps, near, marked", n, len(near), sum(near.values()))
    assert (n, len(near), sum(near.values())) == (965, 262, 130)
    return near


def clusters(data, S):
    for tag in TAGS:
        own = [r for r in data if r.tag == tag and r.role == "1.0"]
        marks = sorted(t for r in own for t in r.clicks)
        kept = own.copy()
        for r in data:
            if r.tag != tag or r.role != "0.0":
                continue
            if any(bisect_right(marks, t+S//1000) > bisect_left(marks, t-S//1000)
                   for t in r.clicks):
                continue
            if any(abs(r.start-w.start) <= 2*S and r.nominal == w.nominal
                   and len(r.gaps) == len(w.gaps)
                   and all(abs(x-y) <= S//100 for x, y in zip(r.gaps, w.gaps)) for w in own):
                continue
            kept.append(r)
        groups = []
        end = -100*S
        for r in sorted(kept, key=lambda r: (r.start, r.key)):
            if r.start > end + 30*S:
                groups.append([])
            groups[-1].append(r)
            end = max(end, r.end)
        for g in groups:
            count = sum(r.role == "1.0" for r in g)
            if 2 <= count <= len(g)-2 and max(r.end for r in g)-g[0].start >= 25*S:
                yield g


def exposure(w, other, left, right, S):
    # Clip the target interval to the physical span BEFORE lifting it to
    # the real line. Integrate with the cumulative length of allowed shifts.
    def cdf(z):
        return max(0, min(8*S, z+10*S)) + max(0, min(8*S, z-2*S))
    lo = max(w-3*S//20, left) - other
    hi = min(w+3*S//20, right) - other
    length = right-left
    return sum(cdf(hi+k) - cdf(lo+k) for k in (-length, 0, length))


def terms(groups, S):
    for g in groups:
        left, right = g[0].start, max(r.end for r in g)
        wear = [r for r in g if r.role == "1.0"]
        for c in g:
            if c.role != "0.0":
                continue
            close = [w for w in wear if abs(c.start-w.start) < 3*S//20]
            mass = sum(exposure(w.start, c.start, left, right, S) for w in wear)
            yield Term(c, close, any(witness(w, c, S) for w in close), mass)


def panel(path, S):
    data = list(read(path, S))
    ref = broad(data, S)
    groups = list(clusters(data, S))
    rows = list(terms(groups, S))
    checks = {tuple(sorted((r.call.key, w.key))): witness(r.call,w,S)
              for r in rows for w in r.partners}
    observed = len(checks)
    expected = sum(r.mass for r in rows)/(16*S)
    gate = len(groups), sum(map(len, groups)), observed, round(expected, 1)
    print("clusters, rows, observed, expected", *gate[:3], expected)
    assert gate == (65, 2559, 116, 48.4)
    common = checks.keys() & ref.keys()
    print("paired, marked in target, marked in both", len(common), sum(checks.values()),
          sum(checks[k] and ref[k] for k in common))
    assert len(common) == len(checks) and all(checks[k] == ref[k] for k in common)
    return groups, rows


def optimum(rows, S, verbose=False):
    # Each qualifying pair here has distinct endpoints. Removing d rows
    # lowers the numerator by d, so at each d remove the smallest masses.
    candidates = [r for r in rows if r.partners]
    n = len(candidates)
    assert all(len(r.partners) == 1 for r in candidates)
    assert len({r.partners[0].key for r in candidates}) == n
    mass = sum(r.mass for r in rows)
    movable = sorted((r for r in candidates if not r.protected), key=lambda r: (r.mass, r.call.key))
    ratios = [Fraction((n-i)*16*S, mass-removed)
              for i, removed in enumerate(accumulate([r.mass for r in movable], initial=0))]
    k = min(range(len(ratios)), key=ratios.__getitem__)
    cut = next((i for i, r in enumerate(ratios) if r <= Fraction(133,100)), None)
    # Count protected removals separately, allowing every suspect subset.
    locked = sorted((r.mass for r in candidates if r.protected))
    released = next(i for i, z in enumerate(accumulate(locked, initial=0))
                    if any((n-i-j)*16*S*100 <= 133*(mass-z-removed)
                           for j, removed in enumerate(accumulate([r.mass for r in movable], initial=0))))
    print(n, len(movable), "min after", k, float(ratios[k]), "reach 1.33", cut, "releases", released)
    if verbose:
        for j in sorted({0, k} | (set() if cut is None else {cut-1, cut})):
            omit = {x.call.key for x in movable[:j]}
            left = [x for x in rows if x.call.key not in omit]
            obs = sum(len(x.partners) for x in left)
            exp = Fraction(sum(x.mass for x in left), 16*S)
            assert obs/exp == ratios[j]
            print("removed, retained observed, expected, ratio", j, obs, float(exp), float(ratios[j]))
            if j:
                r = movable[j-1]
                w = r.partners[0]
                print("last removed: tag, other row, wearer row, mass",
                      r.call.tag, r.call.key, w.key, r.mass/(16*S))
        print("min exact", ratios[k])
    assert k == len(movable)
    return movable, cut


def merge(data, chosen):
    # Suppress the other row and move every one of its marks onto the
    # wearer partner. No rounding or inference about a missing mark.
    gone = {r.call.key for r in chosen}
    move = {r.partners[0].key: r.call for r in chosen}
    assert len(gone) == len(move) == len(chosen)
    for c in data:
        if c.key in gone:
            continue
        if c.key in move:
            t = tuple(sorted(c.clicks + move[c.key].clicks))
            gaps = tuple(b-a for a, b in zip(t, t[1:]))
            assert min(gaps) > 0
            c = c._replace(clicks=t, review=t, start=t[0], end=t[-1], nominal=len(t), gaps=gaps)
        yield c


def retest(path, rows, movable, cut, S):
    raw = list(read(path, S))
    print("tied at crossing", sum(r.mass == movable[cut-1].mass for r in movable))
    print("certificate: other row numbers, header = 1", sorted(r.call.key for r in movable[:cut]))
    for mode, chosen in (("all", movable),
                         ("wearer first", [r for r in movable if r.partners[0].start < r.call.start])):
        rebuilt = list(clusters(list(merge(raw, chosen)), S))
        selected = list(terms(rebuilt, S))
        obs = sum(len(r.partners) for r in selected)
        expected = Fraction(sum(r.mass for r in selected), 16*S)
        before = {r.call.key for r in rows} - {r.call.key for r in chosen}
        after = {r.call.key for r in selected}
        print("merge", mode, len(chosen), "moved", sum(r.call.start < r.partners[0].start for r in chosen),
              "clusters/rows", len(rebuilt), sum(map(len, rebuilt)), "retained", obs, float(expected),
              float(obs/expected), "other lost/gained", len(before-after), len(after-before))


def viability(groups, rows, movable, S):
    """Post hoc exhaustive check BEFORE the second application of tag screens.

    Pair spans overlap, so merging their marks leaves both the cluster
    span and the gaps between occupied spans unchanged. Check the counts.
    """
    byrow = {r.call.key: r for r in rows}
    pool = {r.call.key for r in movable}
    # At each budget retain the largest shift integral. Each merger removes
    # exactly one near pair and creates none, verified below for every pair.
    best = {0: (0, ())}
    tried = rejected = 0
    for g in groups:
        other = [byrow[c.key] for c in g if c.role == "0.0"]
        options = [r for r in other if r.call.key in pool]
        left, right = g[0].start, max(c.end for c in g)
        # Moving a wearer onset changes its comparisons with every
        # remaining other row. Precompute the per-pair changes.
        change = {}
        for r in options:
            a = r.partners[0].start
            b = min(a, r.call.start)
            for z in other:
                if r == z:
                    continue
                t = z.call.start
                assert abs(t-b) >= 3*S//20 and abs(t-a) >= 3*S//20
                change[r.call.key, z.call.key] = (exposure(b, t, left, right, S)
                                                   - exposure(a, t, left, right, S))
        local = {}
        for k in range(len(options)+1):
            for subset in combinations(options, k):
                tried += 1
                if len(other)-k < 2:
                    rejected += 1
                    continue
                gone = tuple(r.call.key for r in subset)
                mass = sum(z.mass + sum(change[i, z.call.key] for i in gone)
                           for z in other if z.call.key not in gone)
                if mass > local.get(k, (-1, ()))[0]:
                    local[k] = mass, gone
        nxt = {}
        for k, (a, q) in local.items():
            for j, (b, v) in best.items():
                if a+b > nxt.get(j+k, (-1, ()))[0]:
                    nxt[j+k] = a+b, v+q
        best = nxt
    print("local subsets and nonviable", tried, rejected)
    n = sum(len(r.partners) for r in rows)
    ratios = {k: Fraction((n-k)*16*S, m) for k, (m, _) in best.items()}
    cut = min(k for k in ratios if ratios[k] <= Fraction(133, 100))
    for k in (cut-1, cut, min(ratios, key=ratios.get)):
        mass, keys = best[k]
        # Replay the chosen local mergers directly, without relying on deltas.
        chosen = [byrow[i] for i in keys]
        rebuilt = [sorted(merge(g, [r for r in chosen if r.call in g]), key=lambda c: c.start)
                   for g in groups]
        direct = list(terms(rebuilt, S))
        assert sum(r.mass for r in direct) == mass
        assert sum(len(r.partners) for r in direct) == n-k
        print("before rescreen: merges, observed, expected, ratio, earlier starts",
              k, n-k, mass/(16*S), float(ratios[k]),
              sum(r.call.start < r.partners[0].start for r in chosen))


def protection(rows, movable, S):
    # Post hoc: how many more rows must be protected to force R > 1.33?
    # Every suppression strictly reduces O - 1.33 E. To test a set of
    # extra protections, remove ALL remaining candidates. At each size,
    # keeping the smallest shift masses maximizes R, the largest minimizes it.
    assert all(100*16*S > 133*r.mass for r in movable)
    retained = sum(r.mass for r in rows) - sum(r.mass for r in movable)
    n = sum(len(r.partners) for r in rows) - len(movable)
    for why, order in (("best choice", movable), ("any choice", movable[::-1])):
        results = [Fraction((n+k)*16*S, retained+m)
                   for k, m in enumerate(accumulate([r.mass for r in order], initial=0))]
        k = next(i for i, z in enumerate(results) if z > Fraction(133, 100))
        print("added protections", why, k, "before, after", float(results[k-1]), float(results[k]))


def run(path, S):
    groups, rows = panel(path, S)
    movable, cut = optimum(rows, S, True)
    if S == 10**16:
        retest(path, rows, movable, cut, S)
        viability(groups, rows, movable, S)
        protection(rows, movable, S)
        for tag in TAGS + ["090a 091a"]:
            print("without", tag, end=" ")
            optimum([r for r in rows if r.call.tag not in tag.split()], S)


if __name__ == "__main__":
    for S in (10**16, 10**6):
        run(Path(sys.argv[1])/"S19A/dswp-2014-2016-retagged-maor-2025.csv", S)
