"""Check expanded ranks by the direct 16 comparisons per pair, no floats in ranks."""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(path, digest):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return list(csv.reader(data.decode("utf-8-sig").splitlines()))[1:]


def load(path):
    links = rows(HERE.parents[1] / "tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    excluded = {max(int(r[2]), int(r[4])) for r in links if r[0] == "DominicaCodas"}
    table = rows(path, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    by = defaultdict(list)
    for i, row in enumerate(table, 2):
        if i in excluded or row[13] != "1+1+3" or int(row[2]) != 5:
            continue
        g = [Decimal(s) * 10000000 for s in row[4:8]]
        if min(g) <= 0 or Decimal(row[8] or "0") > 0:
            continue
        assert all(int(v) == v for v in g)
        d, m, y = map(int, row[1].replace("/", "-").split("-"))
        by[f"{y:04d}-{m:02d}-{d:02d}"].append(tuple(map(int, g)))
    return {d: calls for d, calls in by.items() if len(calls) >= 6}


def centered(values):
    v = sorted(values)
    return [bisect_left(v, t) + bisect_right(v, t) - len(v) for t in values]


def direct(calls):
    n = len(calls)
    r = centered([a+b+c+d for a, b, c, d in calls])
    outer = centered([a+d for a, b, c, d in calls])
    signs = [0] * n
    first = last = both = 0
    for i, j in combinations(range(n), 2):
        a, b, c, d = calls[i]
        e, f, g, h = calls[j]
        z = (c*f > g*b) - (c*f < g*b)
        signs[i] += z
        signs[j] -= z
        dx = r[i] - r[j]
        if not dx:
            continue
        for top in (c, d):
            for bottom in (b, a):
                for other_top in (g, h):
                    for other_bottom in (f, e):
                        p = top * other_bottom
                        q = other_top * bottom
                        both += dx * ((p > q) - (p < q))
        for x in (b, a):
            for y in (f, e):
                first += dx * ((c*y > g*x) - (c*y < g*x))
        for x in (c, d):
            for y in (g, h):
                last += dx * ((x*f > y*b) - (x*f < y*b))
    m = n * (n*n-1) // 3
    observed = sum(a*b for a, b in zip(signs, r))
    denom = math.sqrt(m * sum(x*x for x in r))
    outer_denom = math.sqrt(m * sum(x*x for x in outer))
    spearman = observed / math.sqrt(sum(x*x for x in r) * sum(x*x for x in signs))
    return (spearman, observed / denom, first / (4*denom), last / (4*denom),
            both / (16*denom), 0, sum(a*b for a, b in zip(signs, outer)) / outer_denom)


def main(path):
    days = load(path)
    report = {r.split()[0]: r.split()[1:] for r in (HERE / "result.txt").read_text().splitlines()
              if r.startswith("20")}
    assert set(report) == set(days) and len(days) == 56
    actual = expected = 0.
    for date, records in sorted(days.items()):
        calculated = direct(records)
        line = report[date]
        assert len(line) == 8 and int(line[0]) == len(records)
        assert all(abs(x - float(y)) <= 5.01e-9 for x, y in zip(calculated, line[1:]))
        actual += calculated[1]
        expected += calculated[4]
    print(len(days), "dates checked, retained", f"{expected/actual:.8f}")


if __name__ == "__main__":
    main(sys.argv[1])
