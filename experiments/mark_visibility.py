"""Receiver labels versus shared annotation. See mark-visibility-plan.md."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import openpyxl


@dataclass(frozen=True)
class Mark:
    row: int
    rec: str
    t: D
    gaps: tuple
    role: int | None
    urn: int | None


def source(path):
    if sha256(path.read_bytes()).hexdigest() != 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29':
        raise ValueError('Expected the S82R workbook pinned in SOURCES.md')
    groups = defaultdict(lambda: defaultdict(list))
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    for i, r in enumerate(book['allcodas'].values, 1):
        if not isinstance(r[0], int) or not r[60]:
            continue
        gaps = tuple(D(str(x or 0)) for x in r[4:4+min(r[2]-1, 40)])
        if r[2] < 4 or len(gaps) != r[2]-1 or min(gaps) <= 0:
            gaps = ()
        groups[r[49].date().isoformat()][r[60]].append(
            Mark(i, r[1], D(str(r[58])), gaps, r[61], r[57]))
    book.close()
    return groups


def close(x, y):
    return all(abs(a-b) <= D('.002') for a, b in zip(x, y))


@dataclass(frozen=True)
class Case:
    direction: tuple
    a: Mark
    b: Mark
    age: D
    hits: tuple
    near: tuple
    disputed: bool


def select(direction, aa, bb, show, blind):
    a = sorted((x for x in aa if x.gaps), key=lambda x: (x.t, x.row))
    b = [y for y in bb if y.gaps]
    candidates = {x: [y for y in b if len(y.gaps) == len(x.gaps)
                      and close(x.gaps, y.gaps)] for x in a}
    degree = Counter(y for ys in candidates.values() for y in ys)
    anchors = [(x, ys[0]) for x, ys in candidates.items()
               if len(ys) == 1 and degree[ys[0]] == 1]
    if blind:
        anchors = [(x, candidates[x]) for x in a]
    flow = Counter(queries=len(a), anchor_pool=len(anchors))
    cases = []
    for x in a:
        left = [(p, q) for p, q in anchors if 0 < x.t-p.t <= 60 and (not blind or x.t-p.t >= 1)]
        right = [(p, q) for p, q in anchors if 0 < p.t-x.t <= 60 and (not blind or p.t-x.t >= 1)]
        if not left or not right:
            flow['unbracketed'] += 1
            continue
        u, v = left[-1]
        w, z = right[0]
        if blind:
            if len(v) != 1 or len(z) != 1:
                flow['no_anchor'] += 1
                continue
            v, z = v[0], z[0]
        before, after = v.t-u.t, z.t-w.t
        if v.t >= z.t or abs(before-after) > D('.1'):
            flow['clock'] += 1
            continue
        t = x.t + (before+after)/2
        near = [y for y in bb if abs(y.t-t) <= D('.1')]
        hits = tuple(y for y in near if y in candidates[x])
        flow['placed'] += 1
        flow['anchor_in_window'] += v in near or z in near
        flow['exact'] += bool(hits)
        flow['ambiguous'] += len(hits) > 1
        flow['two_focal'] += x.role == 1 and any(y.role == 1 for y in hits)
        flow['prefix'] += any(y.gaps and close(x.gaps[:3], y.gaps[:3]) for y in near)
        flow['time'] += bool(near)
        for shift in (-5, 5):
            flow[f'decoy{shift}'] += any(abs(y.t-t-shift) <= D('.1') for y in candidates[x])
        prior = [y for y in bb if y.role == 1 and D('.2') <= t-y.t <= 30]
        label = None
        if not prior:
            flow['no_prior'] += 1
        else:
            label = max(prior, key=lambda y: y.t)
            if label.urn not in (0, 1) or sum(y.t == label.t for y in prior) != 1:
                flow['unusable'] += 1
            else:
                disputed = x.role == 1 and any(y.role == 1 for y in candidates[x])
                cases.append(Case(direction, x, label, t-label.t, hits, tuple(near), disputed))
        if show:
            print('rows', *direction, x.row, u.row, v.row, w.row, z.row,
                  'projected', t, 'near', [y.row for y in near],
                  'exact', [y.row for y in hits], 'prior', label.row if label else '-')
    print(*direction, dict(flow), 'by class', counts(cases))
    return cases, flow


def counts(cases):
    return [(sum(bool(c.hits) for c in cases if c.b.urn == k),
             sum(c.b.urn == k for c in cases)) for k in (0, 1)]


def bounds(name, cases, key):
    groups = defaultdict(list)
    for c in cases:
        groups[c.direction, key(c)].append(c)
    totals = Counter()
    by_day = defaultdict(Counter)
    for (direction, _), g in groups.items():
        (x, a), (y, b) = counts(g)
        n = min(a, b)
        if n:
            # Choose n members of each class. Pair order cancels in the sum.
            low = max(0, n-a+x) - min(n, y)
            high = min(n, x) - max(0, n-b+y)
            result = dict(pairs=n, low=low, high=high)
            if name == 'planned':
                closest = min((abs(c.a.t-d.a.t), c.a.row, d.a.row)
                              for c in g if c.b.urn == 0 for d in g if d.b.urn == 1)
                print('stratum', *direction, key(g[0]), counts(g), 'closest', *closest,
                      'no onset', sum(not c.near for c in g))
            totals.update(result)
            by_day[direction[0]].update(result)
    print(name, len(cases), counts(cases), dict(totals) or 'no pairs',
          'days', {d: dict(c) for d, c in by_day.items()})
    for day, day_sum in by_day.items():
        left = totals['pairs'] - day_sum['pairs']
        if left:
            print('omit', day, left, *(totals[k]-day_sum[k] for k in ('low', 'high')))


def panel(groups, show, blind):
    print("clock", "query-blind" if blind else "reciprocal")
    rows = [m for tags in groups.values() for marks in tags.values() for m in marks]
    print('tagged, complete, tags, dates', len(rows), sum(bool(x.gaps) for x in rows),
          sum(map(len, groups.values())), len(groups))
    total = Counter()
    cases, sham = [], []
    for day, tags in sorted(groups.items()):
        for a, b in permutations(sorted(tags), 2):
            block, flow = select((day, a, b), tags[a], tags[b], show, blind)
            total.update(flow)
            cases.extend(block)
            for i, c in enumerate(block):
                sham.append(replace(c, b=block[i-1].b))
    print('total', dict(total))
    print('labelled distinct A, A clicks, B priors, B hits',
          len({c.a for c in cases}), sum(len(x.gaps)+1 for x in {c.a for c in cases}),
          len({c.b for c in cases}), len({y for c in cases for y in c.hits}))

    def key(c):
        return c.a.role, len(c.a.gaps)

    bounds('planned', cases, key)
    bounds('any onset', [replace(c, hits=c.near) for c in cases], key)
    bounds('same B prior excerpt', cases, lambda c: (key(c), c.b.rec))
    bounds('same excerpt', cases, lambda c: (key(c), c.a.rec))
    if blind:
        return
    bounds('no double credit', [c for c in cases if not c.disputed], key)
    print('outcomes in labelled set', Counter((bool(c.hits), bool(c.near)) for c in cases))
    bounds('10 seconds', [c for c in cases if c.age <= 10], key)
    bounds('rotation', sham, key)
    bounds('direction only', cases, lambda c: ())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('workbook', type=Path)
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    groups = source(args.workbook)
    for blind in (False, True):
        panel(groups, args.details, blind)
