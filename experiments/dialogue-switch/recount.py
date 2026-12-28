"""Independent recount for the pinned inputs, integer nanoseconds and direct scans."""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import groupby, pairwise

TOL = 2_000_000


def ns(value):
    return int(Decimal(value or 0) * 10**9)


def load(path):
    tags = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][:6]
            t = ns(r["TsTo"])
            if tag == "sw133a" and "Bout" not in r:
                t -= ns("7446.3355")
            clicks = [t]
            for k in range(1, int(r["nClicks"])):
                gap = ns(r.get("ICI" + str(k)))
                if gap <= 0:
                    clicks = []
                    break
                clicks.append(clicks[-1] + gap)
            boundary = {"sw091a": 6432, "sw078c": 16346}.get(tag, 10**9)
            tags[tag].append(
                (t, line, (r["REC"], r.get("Bout"), t >= boundary * 10**9), r["Whale"], clicks)
            )
    return {tag: sorted(rows) for tag, rows in tags.items()}


def same(x, y):
    return len(x) == len(y) and all(abs(u - v) <= TOL for u, v in zip(x, y))


def recount(a, b):
    # Generate the complete onset graph. No nearest-neighbour tie breaking.
    candidates = [
        (i, j) for i, x in enumerate(a) for j, y in enumerate(b) if abs(x[0] - y[0]) <= TOL
    ]
    left = Counter(i for i, j in candidates)
    right = Counter(j for i, j in candidates)
    pairs = [
        (i, j)
        for i, j in candidates
        if left[i] == right[j] == 1 and len(a[i][4]) >= 3 and same(a[i][4], b[j][4])
    ]
    assert all(a[i][3] == b[j][3] for i, j in pairs)
    counts = Counter(whole=len(pairs))

    # Count changes of native section and ties cumulatively within each stream.
    def blocks(rows):
        block = 0
        for i, row in enumerate(rows):
            if i and (row[0] == rows[i - 1][0] or row[2] != rows[i - 1][2]):
                block += 1
            yield block

    p, q = list(blocks(a)), list(blocks(b))
    for _, run in groupby(pairs, key=lambda pair: (p[pair[0]], q[pair[1]])):
        anchors = list(run)
        begin = 0
        for k, ((i, j), (u, v)) in enumerate(pairwise(anchors)):
            if max(a[u][0] - a[i][0], b[v][0] - b[j][0]) > 8 * 10**9:
                begin = k + 1
                continue
            seen = {a[l][3] for l, _ in anchors[begin : k + 1]}
            if len(seen) < 2:
                counts["early"] += 1
                continue
            counts["edges"] += 1
            counts["mapped"] += a[u][3] in seen
            if (a[i + 1][3] == a[i][3]) == (b[j + 1][3] == b[j][3]):
                continue
            print("native difference", a[i][1], b[j][1])
            counts["diff"] += 1
            if len(a[i + 1][4]) == 1:
                assert not left[i + 1]
                counts["singleton"] += 1
            else:
                # Locate the other parts anew, including interleaved trains.
                for fragment in a[i + 1 : u]:
                    hits = [
                        (x[1], y[1])
                        for x in a[:i]
                        if x[4] and x[2] == fragment[2]
                        for y in b[:j]
                        if abs(x[0] - y[0]) <= TOL and same(x[4] + fragment[4], y[4])
                    ]
                    print("fragment", fragment[1], hits)
                    assert len(hits) == 1
                    counts["parts"] += 1
    return counts


if __name__ == "__main__":
    first, second = map(load, sys.argv[1:])
    total = sum((recount(rows, second[tag]) for tag, rows in first.items()), Counter())
    print(total)
    assert total == Counter(
        whole=3712, early=811, edges=2517, mapped=2457, diff=4, singleton=3, parts=2
    )
