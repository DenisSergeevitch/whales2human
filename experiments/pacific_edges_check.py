"""Check a --details run by direct row lookup and integer arithmetic."""
import csv
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction


def load(path, screen):
    groups = defaultdict(list)
    with open(path, encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        next(rows)
        for i, r in enumerate(rows, 2):
            n = int(r[10])
            if n not in (5, 6) or len(r[6]) != 10:
                continue
            date = datetime.strptime(r[6], "%Y-%m-%d").date()
            if date.year != int(r[5]):
                continue
            gaps = tuple(int(Decimal(x)*10**9) for x in r[12:11+n])
            if min(gaps) <= 0:
                continue
            key = (n, r[4], date)
            if screen and any(max(map(abs, (a-b for a, b in zip(gaps, v)))) < 2000000
                              for _, _, v in groups[key]):
                continue
            groups[key].append((i, r[3], gaps))
    return groups


def nearest(x, refs, normalized):
    sx = sum(x) if normalized else 1
    num, den = 0, 0
    for r in refs:
        sr = sum(r) if normalized else 1
        candidate = sum(abs(a*sr-b*sx) for a, b in zip(x, r))
        if not den or candidate*den < num*sr:
            num, den = candidate, sr
    return Fraction(num, den*sx)


def check(path, lines, screen):
    expected = {}
    for line in lines.splitlines():
        z = line.split()
        if z and z[0] == "case":
            expected[int(z[1])] = z[4], list(map(float, z[5:8]))
    groups = load(path, screen)
    total = len(expected)
    for (n, loc, d), targets in groups.items():
        if n != 6:
            continue
        prior = [day for size, area, day in groups if size == 5 and area == loc and day < d]
        if not prior:
            continue
        bank = groups[5, loc, max(prior)]
        if screen and {v[1] for v in bank} & {v[1] for v in targets}:
            continue
        fives = [v[-1] for v in bank]
        for line, _, g in targets:
            values = []
            for refs, normalized in [(fives, True), ([x[::-1] for x in fives], True), (fives, False)]:
                delta = nearest(g[1:], refs, normalized)-nearest(g[:-1], refs, normalized)
                bound = Fraction(1, 10**12) if normalized else 0
                values.append(0.5 if abs(delta) <= bound else float(delta > 0))
            assert expected.pop(line) == (str(max(prior)), values), line
    assert not expected
    print("checked", total)


if __name__ == "__main__":
    with open(sys.argv[2]) as stream:
        first, second = stream.read().split("screen True")
    check(sys.argv[1], first, False)
    check(sys.argv[1], second, True)
