"""Separate recount by sample indices, plus the exploratory next-gap check."""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path


def parse(field):
    date, time = field.split()
    m, d, y = date.split("/")
    h, minute, seconds = time.split(":")
    s, ms = seconds.split(".")
    whole = int(h) * 3600 + int(minute) * 60 + int(s)
    return f"{y}-{int(m):02}-{int(d):02}", whole * 1000 + int(ms.ljust(3, "0"))


def gaps(t):
    return [t[k + 1] - t[k] for k in range(len(t) - 1)]


def admissible(x, y):
    return 985 * x - 2000 <= 1000 * y <= 1015 * x + 2000


def starts(g):
    return [i for i in range(len(g) - 5) if all(100 <= x <= 1000 for x in g[i : i + 6])]


def recount(x, y, reverse):
    edges = []
    ys = starts(y)
    for i in starts(x):
        for j in ys:
            for k in range(6):
                if not admissible(x[i + k], y[j + (5 - k if reverse else k)]):
                    break
            else:
                edges.append((i, j))
    left = Counter(i for i, j in edges)
    right = Counter(j for i, j in edges)
    chosen = []
    for i, j in edges:
        if left[i] == right[j] == 1 and all(
            i - u >= 7 and abs(j - v) >= 7 for u, v in chosen
        ):
            chosen.append((i, j))
    return chosen


def evaluate(a, b, links, reverse):
    x, y = gaps(a), gaps(b)
    offsets = []
    # All, starts already linked, within 1 s, missing, out of range, next hit, first hit.
    total, fresh = [0] * 7, [0] * 7
    for i, j in recount(x, y, reverse):
        d = b[j] - a[i]
        offsets.append(d)
        row = [1, (a[i], b[j]) in links, -440 <= d <= 440, 0, 0, 0, 0]
        if i + 6 == len(x) or j + 6 == len(y):
            row[3] = 1
        elif min(x[i + 6], y[j + 6]) < 100 or max(x[i + 6], y[j + 6]) > 1000:
            row[4] = 1
        else:
            row[5] = admissible(x[i + 6], y[j + 6])
            row[6] = admissible(x[i + 6], y[j])
        for k, n in enumerate(row):
            total[k] += n
        if not reverse and all((a[i + k], b[j + k]) not in links for k in range(7)):
            for k, n in enumerate(row):
                fresh[k] += n
    bounds = (max(offsets) - 560, min(offsets) + 560) if offsets else ()
    return total, fresh, bounds


def main(folder):
    raw = (folder / "Database_BeakedWhale.csv").read_bytes()
    if (
        sha256(raw).hexdigest()
        != "e78a4566a7f12f97a3e801694343800562102f107958142cf87ea1a2979f7dc7"
    ):
        raise ValueError("Wrong release")
    days = defaultdict(lambda: (set(), set(), set()))
    for line in raw.decode().splitlines()[1:]:
        (day, a), (other, b) = map(parse, line.split(",")[:2])
        days[day][0].add(a)
        days[other][1].add(b)
        if day == other:
            days[day][2].add((a, b))
    rows, diffs = [], []
    print(
        "date lower upper | forward / no row links / reverse:",
        "N linked inside missing outside next first",
    )
    for day, (a, b, links) in sorted(days.items()):
        f, subset, bound = evaluate(sorted(a), sorted(b), links, False)
        r, _, _ = evaluate(sorted(a), sorted(b), links, True)
        rows.append(f + subset + r)
        diffs.append(f[5] - f[6])
        if bound or r[0]:
            print(day, *(bound or ("-", "-")), *rows[-1])
    print("total", *map(sum, zip(*rows)))
    print(
        "next minus first, delete one", sum(diffs) - max(diffs), sum(diffs) - min(diffs)
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
