"""Aggregate reproduction, comparison matching and sensitivity to timing or roles."""

from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calls as src
import margin as m


def original(groups):
    counts = [0]*5
    for marks in groups.values():
        for _, _, x, y, sign in m.pairs(marks):
            if not sign:
                continue
            score = sign*m.value(x-y)
            counts[1-score] += 1
            if abs(x-y) > F(2, 1000)+F(6, 1000)*max(abs(x), abs(y)):
                counts[3 if score > 0 else 4] += 1
    return counts


def test(name, groups):
    n = sum(map(len, groups.values()))
    c, t, d, mc, md = original(groups)
    print(name, "calls agrees ties opposes motion+ motion-", n, c, t, d, mc, md)
    if not (c+d):
        print("No initial direction")
        return
    for fixed in (True, False):
        score = m.support(groups, fixed)
        free, keep = m.changes(groups, fixed)
        label = "fixed" if fixed else "rates"
        print(label, "size range, score range, disjoint favorable range, worst fraction", *score)
        for tag, curve in (("free", free), ("balanced", keep)):
            k = next((i for i, x in enumerate(curve) if x <= 0), None)
            print(label, tag, "initial, after <=1, calls to erase, score before/at",
                  curve[0], curve[1], k, curve[k-1:k+1] if k else "-")
    for us in (0, 50, 500):
        print("Time", us, "us, score range", m.timing(groups, us), m.timing(groups, us, True))
    k = m.first_loss(groups)
    print("First whole us, score before/at", k, m.timing(groups, k-1) if k else "-", m.timing(groups, k))


def scopes(held):
    active, order, nt = [], {}, {}
    for key, rows in held.items():
        c, _, d, _, _ = original({key: rows})
        nt[key] = c+d
        order[key] = min(t for t, _, _ in rows)
        if c+d:
            active.append(key)
    active.sort(key=lambda k: (k[0][0], order[k]))
    print()
    test("All", held)
    for i, day in enumerate(src.HELD, 1):
        test("Date"+str(i), {k: v for k, v in held.items() if k[0][0] == day})
    for i, key in enumerate(active, 1):
        test("Excerpt"+str(i), {key: held[key]})
    largest = max(active, key=nt.get)
    day = max(src.HELD, key=lambda x: sum(n for k, n in nt.items() if k[0][0] == x))
    test("OmitExcerpt"+str(active.index(largest)+1), {k: v for k, v in held.items() if k != largest})
    test("OmitDate"+str(src.HELD.index(day)+1), {k: v for k, v in held.items() if k[0][0] != day})


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    p = parser.parse_args().s19a
    print("Binary64")
    earlier = src.sample(p, float)
    src.original(earlier, float)
    print("Exact decimal")
    raw = src.sample(p, F)
    src.original(raw, F)
    same = {k: [(float(x), float(y), z) for x, y, z in v] for k, v in raw.items()}
    assert same == earlier
    print("All held decisions and times agree after binary64 conversion", True)
    boundary = moved = 0
    for marks in raw.values():
        for i, j, x, y, sign in m.pairs(marks):
            if sign and abs(x-y) == m.EPS:
                boundary += 1
                u, v = (i, j) if sign > 0 else (j, i)
                a, b, _ = marks[u]
                c, d, _ = marks[v]
                moved += float(a)-float(b) < float(c)-float(d)-float(m.EPS)
    print("Exact 100 us ties, classified as positive by binary64", boundary, moved)
    print("Exclude the 59 late marks and repeat exactly")
    reduced = src.sample(p, F, True)
    src.original(reduced, F)
    print("All scored groups unchanged", raw == reduced)
    scopes(raw)
    if raw != reduced:
        scopes(reduced)


if __name__ == "__main__":
    main()
