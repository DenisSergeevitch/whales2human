"""Independent primary replay. Decimal arithmetic and right-to-left placement."""

import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from itertools import permutations, groupby
from pathlib import Path
from typing import NamedTuple


MS = D('0.001')


class Coda(NamedTuple):
    i: int
    rec: str
    w: bool
    n: int
    t: D
    pattern: tuple
    clicks: tuple

    def end(self):
        return self.t+self.clicks[-1]


def blocks(path, tools):
    # Use the project date register instead of matching a second table.
    raw = defaultdict(list)
    with open(path, encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if not r['Focal']:
                continue
            train, gaps = [D(0)], []
            for j in range(1, min(41, int(r['nClicks']))):
                v = D(r['ICI'+str(j)] or '0')
                if v <= 0:
                    break
                train.append(train[-1]+v)
                gaps.append(v)
            raw[r['Tag']].append(Coda(i, r['REC'], D(r['Focal']) == 1, int(r['nClicks']),
                                      D(r['TsTo']), tuple(gaps), tuple(train)))
    with open(Path(tools)/'encounters.csv', encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            ranked = [(-sum(y.w for y in raw['sw'+z.split(':')[1]]), 'sw'+z.split(':')[1])
                      for z in r['views'].split() if z.startswith('S19A:')]
            if not ranked:
                continue
            tag = min(ranked)[1]
            data = sorted(raw[tag], key=lambda z: z.t)
            others = [u for u in data if not u.w]

            def signatures(x):
                # Check all O rows without bisection.
                values = {}
                for other in others:
                    dt = x.t-other.t
                    if dt > max(2, other.clicks[-1]+MS) or -dt > max(2, x.clicks[-1]+MS):
                        continue
                    a = min(abs(dt-(v-u)) for u in x.clicks for v in other.clicks) <= MS
                    b = (abs(dt) <= 2 and x.n == other.n and
                         len(x.pattern) == len(other.pattern) and
                         max((abs(p-q) for p, q in zip(x.pattern, other.pattern)),
                             default=0) <= 10*MS)
                    if a or b:
                        values[other.i] = (a, b)
                return values

            original = {x.i: signatures(x) for x in data if x.w}
            excluded = {i for v in original.values() for i in v}
            kept = [v for v in data if v.i not in excluded]
            k = 0
            while k < len(kept):
                group = [kept[k]]
                tail = kept[k].end()
                k += 1
                while k < len(kept) and kept[k].t-30 <= tail:
                    tail = max(tail, kept[k].end())
                    group.append(kept[k])
                    k += 1
                w, o = [z for z in group if z.w], [z for z in group if not z.w]
                if min(len(w), len(o)) >= 2 and tail-group[0].t >= 25:
                    yield date.fromisoformat(r['date']), w, o, group[0].t, tail, original, signatures


def movable_batches(ws):
    # Collect consecutive edges by index difference.
    good = {i for i, x in enumerate(ws) if 3 <= x.n <= 41 and len(x.pattern) == x.n-1
            and min(x.pattern) >= 15*MS}
    edges = [i for i, (x, y) in enumerate(zip(ws, ws[1:]))
             if i in good and i+1 in good and x.rec == y.rec and 2*MS <= y.t-x.end() <= 30]
    for k, same in groupby(enumerate(edges), key=lambda z: z[1]-z[0]):
        ids = [i for j, i in same]
        for j in range(0, len(ids), 4):
            yield ws[ids[j]:ids[min(j+3, len(ids)-1)]+2]


def measures(ws, others):
    return tuple(sum(abs(w.t-o.t) < limit*MS for w in ws for o in others)
                 for limit in (150, 300))


def shift(w, others, left, right, r):
    # Integrate the periodic indicator using a cumulative primitive.
    span = right-left
    lo = max(left, w.t-r*MS)
    width = min(right, w.t+r*MS)-lo

    def area(t):
        k, rem = divmod(t-lo, span)
        if rem < 0:
            k, rem = k-1, rem+span
        return k*width+min(width, rem)
    return Q(sum(area(o.t+10)-area(o.t+2)+area(o.t-2)-area(o.t-10)
                 for o in others))/16


def independent(path, tools, parts, by_day):
    actual = {}
    counts = defaultdict(list)
    original = Q(0)
    n = 0
    for day, ws, os, left, right, masks, flags in blocks(path, tools):
        original += sum(shift(x, os, left, right, 150) for x in ws)
        n += measures(ws, os)[0]
        for group in movable_batches(ws):
            orient = set(permutations(a.t-b.end() for a, b in zip(group[1:], group)))
            allowed = []
            for sequence in orient:
                reversed_batch = [group[-1]]
                for i in reversed(range(len(sequence))):
                    v = group[i]
                    new = reversed_batch[-1].t-sequence[i]-v.clicks[-1]
                    placed = v._replace(t=new)
                    if new != v.t and flags(placed) != masks[v.i]:
                        break
                    reversed_batch.append(placed)
                else:
                    allowed.append(reversed_batch[::-1])
            indices = [i for i, x in enumerate(group) if any(v[i].t != x.t for v in allowed)]
            use = [group[i] for i in indices]
            scores = Counter(measures([v[i] for i in indices], os) for v in allowed)
            avg = tuple(sum((shift(x, os, left, right, r) for x in use), Q(0))
                        for r in (150, 300))
            counts[day].append(scores)
            actual.setdefault(day, []).append((len(orient), len(allowed), len(use),
                                                measures(use, os), scores, avg))
    for day, pair in by_day.items():
        ours = [b for b in parts if b.day == day]
        compare = [(p.offered, p.orders, p.moved, p.observed[:2],
                    Counter((n, t) for n, t, hits in p.outcomes), (p.expected, p.wide)) for p in ours]
        assert actual.get(day, []) == compare

        # Multiply polynomials in the two counts independently, by T first.
        target = sum(z.observed[1] for z in ours)
        h = {0: {0: 1}}
        for g in reversed(counts[day]):
            new = defaultdict(Counter)
            for (hit, all_pairs), weight in g.items():
                for previous, inner in h.items():
                    a = new[previous+all_pairs]
                    for before, ways in inner.items():
                        a[before+hit] += weight*ways
            h = new
        full = Counter()
        for row in h.values():
            full.update(row)
        assert h[target] == pair[1] and full == pair[0]
    return n, original


def audit(path, tools, parts, by_day, benchmark):
    with localcontext() as ctx:
        ctx.prec = 80
        assert independent(path, tools, parts, by_day) == benchmark
    print('Independent groups, shift integrals and primary distributions passed.')
