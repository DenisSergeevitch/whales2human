"""Can one chronological reset reconcile two role dictionaries?"""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

from scipy.optimize import linear_sum_assignment


ROOT = Path(__file__).resolve().parents[2]
DATES = {"078": "2015-03-19", "090": "2015-03-31", "091": "2015-04-01",
         "119": "2014-04-29", "133": "2016-05-12"}


def read(path, digest):
    path = Path(path)
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class Mark(NamedTuple):
    start: Decimal
    line: int
    end: Decimal
    role: int
    bout: int


def mark(i, row):
    t = Decimal(row["TsTo"])
    d = Decimal(row["Duration"])
    assert t.is_finite() and d > 0 and d.is_finite()
    return Mark(t, i, t + d, int(row["Whale"]), int(row["Bout"]))


def groups(path):
    data = read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    rows = dict(enumerate(data, 2))
    pairs = read(ROOT / "tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    pairs = [p for p in pairs if p["table"] == "S19A"]
    shared = read(ROOT / "tools/shared-clicks.csv",
                  "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2")
    bad = {int(p[k]) for p in shared if p["table"] == "S19A"
           for k in ("line", "other_line")}
    listed = read(ROOT / "experiments/s19a-rows/rows.csv",
                  "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    repair = {int(p["line"]) for p in listed}
    assert len(data) == 3933 and len(pairs) == 461
    used = Counter((p["tag"], p["other_tag"], int(p[k]))
                   for p in pairs for k in ("line", "other_line"))
    pools = {"screened": defaultdict(list), "broad": defaultdict(list)}
    counts = Counter()
    for p in pairs:
        tags = p["tag"], p["other_tag"]
        ids = int(p["line"]), int(p["other_line"])
        assert tuple(rows[i]["Tag"] for i in ids) == tags
        assert tags[0][2:5] == tags[1][2:5]
        counts["all"] += 1
        if int(p["part"]) or any(used[tags + (i,)] != 1 for i in ids):
            continue
        counts["unique nonpart"] += 1
        if not all(rows[i][k] for i in ids for k in ("TsTo", "Duration", "Whale", "Bout")):
            continue
        edge = tuple(mark(i, rows[i]) for i in ids)
        cell = tags + tuple(m.bout for m in edge)
        pools["broad"][cell].append(edge)
        counts["usable"] += 1
        n = int(p["together"])
        if p["click_twice"] or n < 4 or any(int(rows[i]["nClicks"]) != n for i in ids):
            continue
        if not all(Decimal(rows[i][f"ICI{j}"] or "0") > 0
                   for i in ids for j in range(1, n)):
            continue
        counts["clicks"] += 1
        if repair.intersection(ids):
            continue
        counts["no repair"] += 1
        if bad.intersection(ids):
            continue
        pools["screened"][cell].append(edge)
        counts["no shared"] += 1
    print("retained", dict(counts))
    return pools


def loss(seq):
    if not seq:
        return 0
    w = Counter((a.role, b.role) for a, b in seq)
    left, right = [sorted({pair[k] for pair in w}) for k in (0, 1)]

    @cache
    def best(i, taken):
        if i == len(left):
            return 0
        scores = [best(i + 1, taken)]
        for j, b in enumerate(right):
            v = w[left[i], b]
            if v and not taken & (1 << j):
                scores.append(v + best(i + 1, taken | (1 << j)))
        return max(scores)

    kept = best(0, 0)
    table = [[w[a, b] for b in right] for a in left]
    ix, iy = linear_sum_assignment(table, maximize=True)
    assert kept == sum(table[i][j] for i, j in zip(ix, iy))
    return len(seq) - kept


def allowed(seq, i):
    return all(max(pair[k].end for pair in seq[:i]) <
               min(pair[k].start for pair in seq[i:]) for k in (0, 1))


def one(seq, cuts):
    return min(loss(seq[:i]) + loss(seq[i:]) for i in [0, *cuts])


def score(edges):
    a = sorted(edges)
    b = sorted(edges, key=lambda pair: pair[1])
    inside = range(1, len(a))
    cuts = [i for i in inside if allowed(a, i)]
    pieces = [a[i:j] for i, j in zip([0] + cuts, cuts + [len(a)])]
    flat, reset = loss(a), one(a, cuts)
    many = sum(map(loss, pieces))
    ga, gb = one(a, inside), one(b, inside)
    assert 0 <= many <= reset <= flat and max(ga, gb) <= reset
    return flat, reset, many, ga, gb


def witness(edges):
    # A double conflict separated in time needs at least two distinct cuts.
    ordered = sorted(edges)
    for i, j in combinations(range(len(ordered)), 2):
        if loss([ordered[i], ordered[j]]):
            for k, m in combinations(range(j, len(ordered)), 2):
                if loss([ordered[k], ordered[m]]):
                    return [ordered[h] for h in sorted({i, j, k, m})]


def total(values):
    return tuple(map(sum, zip(*values))) or (0,) * 5


def fewest(seq):
    # Additional diagnostic. Stop each segment at the last legal cut
    # before the first contradiction. Removing a prefix of a consistent
    # segment preserves consistency, so an earlier cut cannot help.
    seq = sorted(seq)
    legal = [i for i in range(1, len(seq)) if allowed(seq, i)] + [len(seq)]
    start, resets = 0, 0
    while start < len(seq):
        ok = [i for i in legal if i > start and not loss(seq[start:i])]
        assert ok
        start = max(ok)
        resets += start != len(seq)
    return resets


def describe(name, cells):
    print("\n", name, "tags bouts links | flat reset many freeA freeB")
    by_date = defaultdict(list)
    costs = {}
    example = None
    for key, seq in sorted(cells.items()):
        c = score(seq)
        costs[key] = c
        by_date[DATES[key[0][2:5]]].append((len(seq), c))
        if c[0]:
            print(*key, len(seq), "|", *c, "| additional: minimum cuts to keep all", fewest(seq))
        if key[:2] == ("sw119a", "sw119b") and c[3]:
            print("119 witness (line, role A, line, role B)",
                  [(x.line, x.role, y.line, y.role) for x, y in witness(seq)])
        if c[3] and not example:
            example = witness(seq)
    whole = total(costs.values())
    print("all", len(cells), "cells", sum(map(len, cells.values())), "links |", *whole)
    date_costs = {}
    for d, pairs in sorted(by_date.items()):
        date_costs[d] = total(s for n, s in pairs)
        print(d, len(pairs), sum(n for n, s in pairs), "|", *date_costs[d])
    for groupset in [date_costs, costs]:
        worst = max(groupset, key=lambda k: groupset[k][1])
        print("omit", worst, "|", *total(v for k, v in groupset.items() if k != worst))
    if example:
        print("two conflicts in A order, line:start:role")
        for edge in example:
            print(*(f"{m.line}:{m.start}:{m.role}" for m in edge))


def check():
    def test(roles):
        return score([(Mark(i, i, i+1, 1, 1), Mark(i, i, i+1, r, 1))
                      for i, r in zip(range(0, 8, 2), roles)])
    assert test([2, 2, 3, 3]) == (2, 0, 0, 0, 0)
    assert test([2, 3, 2, 3]) == (2, 1, 0, 1, 1)


if __name__ == "__main__":
    check()
    for name, cells in groups(sys.argv[1]).items():
        describe(name, cells)
