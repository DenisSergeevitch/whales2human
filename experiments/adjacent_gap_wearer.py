"""Bounds with all S01 role 1 positions fixed. Integer tenths of microseconds."""
from collections import Counter
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise, product
from pathlib import Path
import sys


def read(path):
    if not __debug__ or path.is_symlink() or path.stat().st_size > 3_000_000:
        raise ValueError("Check input and flags")
    data = path.read_bytes()
    if sha256(data).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError("Use the pinned S01 dialogue table")

    def ticks(value):
        t = Fraction(value) * 10**7
        assert t.denominator == 1
        return int(t)

    rows = []
    for line, row in enumerate(DictReader(data.decode().splitlines()), 2):
        t = ticks(row['TsTo'])
        end = t + sum(ticks(row[f'ICI{i}']) for i in range(1, int(row['nClicks'])))
        rows.append((row['REC'], t, int(row['Whale']), line, end))
    bouts = []
    for rec, t, role, line, end in sorted(rows):
        if not bouts or rec != bouts[-1][-1][0] or t - bouts[-1][-1][1] > 30 * 10**7:
            bouts.append([])
        bouts[-1].append((rec, t, role, line, end))
    return bouts


def same(gaps, labels, edges):
    return [gaps[i] for i in edges if gaps[i] and labels[i] == labels[i+1]]


def witness(labels, gaps, conflicts):
    """Swap non-1 labels for strict reductions at fixed S. No optimality claim."""
    a = list(labels)
    touches = [set() for _ in a]
    for i, j in conflicts:
        touches[i].add(j)
        touches[j].add(i)
    free = [i for i, label in enumerate(a) if label != 1]
    changed = True
    while changed:
        changed = False
        for i, j in combinations(free, 2):
            if a[i] == a[j]:
                continue
            edges = [k for k in {i-1, i, j-1, j} if 0 <= k < len(gaps)]
            before = same(gaps, a, edges)
            a[i], a[j] = a[j], a[i]
            after = same(gaps, a, edges)
            if (len(before) == len(after) and sum(after) < sum(before)
                    and all(a[k] != a[m] for k in (i, j) for m in touches[k])):
                changed = True
            else:
                a[i], a[j] = a[j], a[i]
    return a


def check(bouts, disjoint, keep_s, omit):
    total = []
    required = []
    optional = []
    feasible = []
    mobile = absent = 0
    for b in bouts:
        _, start, role, line, end = zip(*b)
        locked = line[0] == 3508
        if locked and omit:
            continue
        gaps = [y-x for x, y in pairwise(start)]
        total.extend(g for g in gaps if g)
        observed = same(gaps, role, range(len(gaps)))
        conflicts = []
        if disjoint and not locked:
            conflicts = [(i, j) for i, j in combinations(range(len(b)), 2)
                         if end[i] > start[j]]
        assert all(role[i] != role[j] for i, j in conflicts)
        counts = Counter(v for v in role if v != 1)
        if locked or len(counts) <= 1:
            required.extend(observed)
            feasible.extend(observed)
            continue

        mobile += 1
        absent += (1 not in role)
        aa = [g for i, g in enumerate(gaps) if g and role[i] == role[i+1] == 1]
        bb = [i for i, g in enumerate(gaps) if g and 1 not in role[i:i+2]]
        eligible = sorted(gaps[i] for i in bb if not disjoint or end[i] <= start[i+1])
        # Every switch within BB touches a minority position, each at most twice.
        n = sum(counts.values())
        lo = max(0, len(bb) - 2 * (n - max(counts.values())))
        hi = min(len(eligible), n - len(counts))
        assert lo <= len(observed) - len(aa) <= hi
        if keep_s:
            lo = hi = len(observed) - len(aa)
        required.extend(aa + eligible[:lo])
        optional.extend(eligible[lo:hi])

        a = witness(role, gaps, conflicts)
        assert all(g or (a[i], line[i]) < (a[i+1], line[i+1]) for i, g in enumerate(gaps))
        assert Counter(a) == Counter(role)
        assert all((x == 1) == (y == 1) for x, y in zip(a, role, strict=True))
        assert all(a[i] != a[j] for i, j in conflicts)
        new = same(gaps, a, range(len(gaps)))
        assert len(new) == len(observed)
        feasible.extend(new)

    def ratio(s, c):
        return Fraction(c * (N-s), s * (T-c))

    N, T = len(total), sum(total)
    s, c = len(required), sum(required)
    assert (mobile, absent) == (64, 30)
    assert 0 < s <= len(feasible) <= s + len(optional) < N
    best = (ratio(s, c), s, c)
    for gap in sorted(optional):
        s += 1
        c += gap
        best = min(best, (ratio(s, c), s, c))
    found = ratio(len(feasible), sum(feasible))
    assert 1 < best[0] <= found < Fraction(9, 5)
    print(disjoint, keep_s, omit, N, T, best[1], best[2], f'{float(best[0]):.8f}',
          len(feasible), sum(feasible), f'{float(found):.8f}')


if __name__ == '__main__':
    runs = read(Path(sys.argv[1]))
    assert len(runs) == 229
    print('disjoint fixed_S omit_3508 N T lower_S lower_C lower_R example_S example_C example_R')
    for flags in product([True, False], [True, False], [False, True]):
        check(runs, *flags)
