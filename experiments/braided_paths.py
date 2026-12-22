"""Three tests of two propagation paths inside a paired overlap."""
from statistics import mean
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MS = 1_000_000  # nanoseconds
SEC = 1000 * MS


def ticks(x):
    return round(Decimal(x or '0') * SEC)


class Row(NamedTuple):
    line: int
    day: str
    tag: str
    start: int
    gaps: tuple
    credit: str

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def load():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.csv.read_bytes()).hexdigest() != PIN:
        raise ValueError('Expected pinned S19A')
    tags = defaultdict(list)
    with args.csv.open(encoding='utf-8', newline='') as src:
        for line, r in enumerate(csv.DictReader(src), 2):
            n, tag = int(r['nClicks']), r['Tag']
            day = r['Date'][-4:] + '-' + tag[2:5]
            g = tuple(ticks(r[f'ICI{i}']) for i in range(1, min(n, 41)))
            if not g or min(g) <= 0 or len(g) != n-1:
                g = ()
            tags[tag].append(Row(line, day, tag, ticks(r['TsTo']), g, r['Focal']))
    for tag in tags:
        tags[tag].sort(key=lambda x: (x.start, x.line))
    rows = [x for series in tags.values() for x in series]
    pairs = [(tags[a], tags[b]) for a, b in combinations(sorted(tags), 2)
             if tags[a][0].day == tags[b][0].day]
    print('rows complete >=4 tags dates tag-pairs', len(rows), sum(bool(x.gaps) for x in rows),
          sum(len(x.gaps) >= 3 for x in rows), len(tags), len({x.day for x in rows}), len(pairs))
    return pairs, args.details


def candidates(left, right, ms=2):
    return [(a, b) for a in left if len(a.gaps) >= 3 for b in right
            if len(a.gaps) == len(b.gaps)
            and all(abs(x-y) <= ms*MS for x, y in zip(a.gaps, b.gaps))]


def unique(edges):
    l, r = Counter(x for x, y in edges), Counter(y for x, y in edges)
    return [(x, y) for x, y in edges if l[x] == r[y] == 1]


def sample(pairs):
    counts = Counter()
    events = []
    for a, b in pairs:
        links = unique(candidates(a, b))
        counts['links'] += len(links)
        for (u, x), (v, y) in combinations(links, 2):
            if u.start < v.start < u.marks[-1]:
                counts['A overlaps'] += 1
                if x.start < y.start < x.marks[-1]:
                    counts['both'] += 1
                    if abs((v.start-u.start)-(y.start-x.start)) <= 100*MS:
                        counts['near'] += 1
                        z = u.marks+v.marks
                        if len(set(z)) == len(z):
                            events.append((u, v, x, y))
    print('selection', dict(counts), 'tests', len(events))
    return events


def paths(e):
    return [[(t, u-t) for t, u in zip(a.marks, b.marks)] for a, b in zip(e[:2], e[2:])]


def bound(seq, rate=6):
    # Pairwise inequalities are sufficient via the lower envelope of rate cones.
    return max([0]+[1000*abs(u-v)-rate*abs(t-s) for (t, u), (s, v) in combinations(seq, 2)])


def distinguish(first, second):
    threshold = 2000*MS
    feasible = max(bound(first), bound(second)) <= threshold
    pooled = first+second
    score = bound(pooled)
    raw = feasible and score > threshold
    robust = raw and all(bound(pooled[:k]+pooled[k+1:]) > threshold for k in range(len(pooled)))
    plant = feasible and bound(first+[(t, y+5*MS) for t, y in second]) > threshold
    return (int(raw), int(robust), int(plant), int(feasible)), score/(2000*MS)


def motion(first, second):
    # Fit two intercepts, leaving the target mark out of all centering.
    t0, y0 = first[0]
    series = [[((t-t0)/SEC, (y-y0)/MS) for t, y in g] for g in (first, second)]
    losses = []
    for side in (0, 1):
        for j, (t, y) in enumerate(series[side]):
            groups = [g[:] for g in series]
            groups[side].pop(j)
            xx, xy = [], []
            for i, g in enumerate(groups):
                a, b = map(mean, zip(*g))
                if i==side:
                    dt, dy = t-a, y-b
                xx.append(sum((x-a)**2 for x, z in g))
                xy.append(sum((x-a)*(z-b) for x, z in g))
            sign = 1-2*side
            both = sum(xy)/sum(xx)
            opposite = (xy[0]-xy[1])/sum(xx)
            # Fit a small common clock trend plus opposite travel trends.
            free = mean(p/q for p, q in zip(xy, xx))
            c = min(.05, max(-.05, free))
            drift = opposite-c*(xx[0]-xx[1])/sum(xx)
            slopes = [sign*opposite, both, 0, c+sign*drift]
            losses.append([(dy-dt*s)**2 for s in slopes])
    return tuple(map(mean, zip(*losses)))


def spread(values):
    n = len(values)
    return n*sum(x*x for x in values)-sum(values)**2


def costs(first, second):
    # Denominators fixed across partitions. Keep comparisons exact.
    a, b = len(first), len(second)
    def gaps(g):
        return [y[0]-x[0] for x, y in zip(g, g[1:])]
    return (b*spread([y for x, y in first])+a*spread([y for x, y in second]),
            (b-1)*spread(gaps(first))+(a-1)*spread(gaps(second)))


def recover(first, second, screen=False):
    marks = sorted(first+second)
    if len(marks)>16:
        return None
    true = costs(first, second)
    rank = [0, 0]
    n = 0
    for idx in combinations(range(1, len(marks)), len(first)-1):
        inside = {0, *idx}
        x = [m for i, m in enumerate(marks) if i in inside]
        y = [m for i, m in enumerate(marks) if i not in inside]
        if x[-1][0] <= y[0][0]:
            continue
        if screen and not compatible(x, y):
            continue
        n += 1
        for i, s in enumerate(costs(x, y)):
            rank[i] += s <= true[i]
    return n, *rank


def test(event):
    first, second = paths(event)
    return distinguish(first, second), motion(first, second), recover(first, second)


def reciprocal(e):
    return tuple(x.credit for x in e) in [('1.0', '0.0', '0.0', '1.0'),
                                         ('0.0', '1.0', '1.0', '0.0')]


def summary(label, events, data):
    if not events:
        print(label, 'empty')
        return
    groups = defaultdict(list)
    h1, h3 = [], []
    for e in events:
        (separate, bound_ms), losses, group = data[e]
        groups[e[0].day].append(losses)
        h1.append(separate)
        if group:
            n, x, y = group
            h3.append((int(x==1), int(y==1), 1/n, n))
    daily = [list(map(mean, zip(*g))) for g in groups.values()]
    print(label, len(events), 'H1', list(map(sum, zip(*h1))),
          'H2', [round(mean(v), 8) for v in zip(*daily)],
          'H3', len(h3), [round(sum(v), 6) for v in zip(*h3)])



def free_pairing(e, series):
    # With increasing predicted B times, uncrossing a permutation cannot
    # increase maximum error. Sort separately, even after arbitrary deletions.
    a, b = [sorted(x for r in group for x in r.marks) for group in (e[:2], e[2:])]
    def paired(x, y):
        return list(zip(x, (v-u for u, v in zip(x, y))))
    def best(drop, rate=6):
        return min(bound(paired(x, y), rate) for x in combinations(a, len(a)-drop)
                   for y in combinations(b, len(b)-drop))/(2000*MS)
    base, one = best(0), best(1)
    drop = 0 if base <= 1 else 1
    while drop and best(drop) > 1:
        drop += 1
    near = min(abs(t-s) for r in e for t in r.marks for q in series[r.tag]
               if q not in e for s in q.marks)/MS
    i, j = max(combinations(range(len(a)), 2),
              key=lambda k:bound([paired(a, b)[m] for m in k]))
    print('free', e[0].line, 'optimal', base, one, 'drop', drop, '12ms/s', best(0, 12), best(1, 12),
          'ranks', i+1, j+1, 'interval ms', (a[j]-a[i])/MS, (b[j]-b[i])/MS, 'near', near)


def compatible(x, y):
    def good(g):
        return all(t+u < s+v and abs(v-u) <= 2*MS for (t, u), (s, v) in zip(g, g[1:]))
    return (good(x) and good(y) and abs(x[0][1]-y[0][1]) <= 100*MS
            and sum(x[0]) < sum(y[0]) < sum(x[-1]))


def largest_gap(first, second):
    z = sorted(first+second, key=lambda item:item[1])
    gaps = [v-u for (x, u), (y, v) in zip(z, z[1:])]
    i = gaps.index(max(gaps))+1
    return gaps.count(max(gaps))==1 and set(z[:i]) in (set(first), set(second))


def challenge(events, data, pairs, details):
    series = {rows[0].tag:rows for p in pairs for rows in p}
    checks = Counter()
    for e in events:
        first, second = paths(e)
        if data[e][0][0][0]:
            free_pairing(e, series)
        if not data[e][2]:
            continue
        n, x, y = recover(first, second, True)
        assert n>=1
        checks.update(total=n, unique=int(n==1), gap_split=int(largest_gap(first, second)))
        if n>1:
            checks.update(choices=1, lag=int(x==1), pace=int(y==1), chance=1/n)
        marks = sorted(first+second)
        by_time = dict(zip((t for t, u in marks), sorted(t+u for t, u in marks)))
        groups = [[(t, by_time[t]-t) for t, u in z] for z in (first, second)]
        new = recover(*groups)[1]==1
        checks.update(rank_group=int(new), changed=int(new!=(data[e][2][1]==1)))
        if details:
            print('rescreened', e[0].line, n, x, y, 'pooled rank hit', new)
    print('checks', dict(checks))


def main():
    pairs, details = load()
    events = sample(pairs)
    data = {e:test(e) for e in events}
    print('overlap marks', sum(len(r.gaps)+1 for e in events for r in e[:2]),
          'unique links', len({(a, b) for e in events for a, b in zip(e[:2], e[2:])}))
    if details:
        for e in events:
            print('case', *(r.line for r in e), reciprocal(e), *data[e])
    summary('primary', events, data)
    challenge(events, data, pairs, details)
    for day in sorted({e[0].day for e in events}):
        summary(day, [e for e in events if e[0].day==day], data)
        summary('omit '+day, [e for e in events if e[0].day!=day], data)
    kept, seen = [], set()
    for e in events:
        if not seen.intersection(e):
            kept.append(e)
            seen.update(e)
    summary('disjoint', kept, data)
    summary('reciprocal credits', [e for e in events if reciprocal(e)], data)


if __name__ == '__main__':
    main()
