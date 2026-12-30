"""Whole-call limits with fixed joint labels and optionally screened observations."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from itertools import accumulate, pairwise, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calls as src
import margin as m
from score import test


def reduce_table(left, right):
    """Minimum score by deletions, nonties (capped at 10) and excerpts (at 2)."""
    out = {}
    for (i, u, a), s in left.items():
        for (j, v, b), t in right.items():
            key = i+j, min(10, u+v), min(2, a+b)
            out[key] = min(out.get(key, s+t), s+t)
    return out


def remove(marks, q):
    edges = [(1 << i | 1 << j, z*m.value(x-q*y))
             for i, j, x, y, z in m.pairs(marks) if z and m.value(x-q*y)]
    result = {}
    for mask in range(1 << len(marks)):
        retained = [v for k, v in edges if not k & mask]
        key = mask.bit_count(), min(10, len(retained)), int(bool(retained))
        cost = sum(retained)
        result[key] = min(result.get(key, cost), cost)
    return result


def deletions(groups, fixed):
    state = {(0, 0, 0): 0}
    for block in m.split(groups):
        best = {}
        for q in ([F(1)] if fixed else m.rates(block, only_opposite=True)):
            current = {(0, 0, 0): 0}
            for rows in block:
                current = reduce_table(current, remove(rows, q))
            for k, value in current.items():
                best[k] = min(best.get(k, value), value)
        state = reduce_table(state, best)
    first = min(i for (i, _, _), s in state.items() if s <= 0)
    guarded = min((i for (i, n, k), s in state.items() if n == 10 and k == 2 and s <= 0),
                  default=None)
    return first, guarded


def zones(rows):
    lo, hi = min(x for x, _, _ in rows), max(x for x, _, _ in rows)
    cuts = {lo, hi}
    for x, _, _ in rows:
        cuts.update(t for t in (x-30, x+30) if lo < t < hi)
    result = []
    for a, b in pairwise(sorted(cuts)):
        near = [z for x, _, z in rows if abs(2*x-a-b) < 60]
        result.append((a, b, near.count(1), near.count(0)))
    return result


def capacity(rows, h):
    """Maximum number of new opposite-role edges from h unlisted decisions."""
    spans = zones(rows)
    if not spans:
        return None
    return max(a*nb+(h-a)*na+a*(h-a)*(max(u, x)-min(v, y) < 30)
               for (u, v, _, nb), (x, y, na, _) in product(spans, repeat=2)
               for a in range(h+1))


def additions(groups, base):
    if base <= 0:
        return 0
    if not any(zones(rows) for rows in groups.values()):
        return None
    # A nonempty gap contains a point near at least one original call.
    # Up to base new calls of the opposite role already suffice.
    best = [0]*(base+1)
    for rows in groups.values():
        if not zones(rows):
            continue
        extra = [capacity(rows, i) for i in range(base+1)]
        best = [max(best[h-i]+extra[i] for i in range(h+1)) for h in range(base+1)]
    return next(i for i, v in enumerate(best) if v >= base)


def limits(groups):
    for fixed in (True, False):
        score = (sum(m.moved(block, F(1), F(0)) for block in m.split(groups))
                 if fixed else m.timing(groups, 0))
        print("Fixed" if fixed else "Rates", "initial, delete, delete guarded, insert",
              score, *deletions(groups, fixed), additions(groups, score))


def screen(path):
    rows = src.parse(path, F, True)
    linked, sig = src.compile_rows(rows, F)
    shared, bad = set(), set()
    events = []
    for x in rows:
        if len(x.gaps) != x.n-1 or any(u < F(15, 1000) for u in x.gaps):
            bad.add(x.line)
        for t in accumulate(x.gaps, initial=x.t):
            events.append((x.day, x.tag, t, x.line))
    # Each row's marks are already at least 15 ms apart unless bad.
    events.sort()
    for i, (day, tag, t, line) in enumerate(events):
        j = i-1
        while j >= 0:
            dt, k, v, other = events[j]
            if (dt, k) != (day, tag) or t-v > F(1, 1000):
                break
            if line != other:
                shared.update((line, other))
            j -= 1
    counts = Counter()
    groups = {}
    for day in src.HELD:
        for x, y in linked[day]:
            _, g = src.classify([(x, y)], sig, F(25, 1000))
            if not g:
                continue
            if day == (2015, 78) or (day == (2015, 91) and x.t <= 6432):
                counts["clock"] += 1
            elif x.worn and y.worn:
                counts["both"] += 1
            elif {x.line, y.line} & bad:
                counts["clicks"] += 1
            elif {x.line, y.line} & shared:
                counts["shared"] += 1
            else:
                counts["retained"] += 1
                for k, values in g.items():
                    groups.setdefault(k, []).extend(values)
    print("Joint decisions after screening", dict(counts))
    return groups


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    path = parser.parse_args().s19a
    rows = src.parse(path, F, False)
    linked, sig = src.compile_rows(rows, F)
    # The exact grid previously picked 25 microseconds. Do not refit after edits.
    joint = {k: v for d in src.HELD
             for k, v in src.classify(linked[d], sig, F(25, 1000))[1].items()}
    print("Original exact")
    limits(joint)
    clean = screen(path)
    test("Screened", clean)
    limits(clean)


if __name__ == "__main__":
    main()
