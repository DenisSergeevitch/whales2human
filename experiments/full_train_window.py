"""Frozen whole-train search using the range of previous delays."""
from statistics import mean, median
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
            tags[tag].append(Row(line, day, tag, ticks(r['TsTo']), g,
                                 r['Focal']))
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


def lags(link):
    a, b = link
    return [y-x for x,y in zip(a.marks, b.marks)]


def catalog(pairs, ms):
    trials = []
    counts = Counter()
    for left, right in pairs:
        group = unique(candidates(left, right, ms))
        counts['links'] += len(group)
        for a,b in group:
            prior = [(x,y) for x,y in group
                     if a.start-x.start <= 30*SEC and a.start-x.marks[-1] >= SEC//2]
            if not prior:
                counts['no prior'] += 1
                continue
            start = max(x.start for x,y in prior)
            latest = [(x,y) for x,y in prior if x.start == start]
            if len(latest) != 1:
                counts['tie'] += 1
                continue
            x,y = latest[0]
            counts['B incomplete'] += int(y.marks[-1] >= b.start)
            trials.append(((x,y),(a,b)))
    print('catalog', ms, dict(counts))
    return trials


def score(name, trials, radius=1, details=False):
    daily = defaultdict(list)
    points = set()
    for ref, target in trials:
        prev, now = lags(ref), lags(target)
        # Every valid shift lies in [lo,hi], possibly empty.
        lo, hi = max(now)-radius*MS, min(now)+radius*MS
        low, high = min(prev), max(prev)
        mid = (low+high)/2
        shifts = (prev[-1], mid, prev[0], median(prev), 2*prev[-1]-mid)
        hits = [int(lo <= shift <= hi) for shift in shifts]
        hits += [int(max(lo,low) <= min(hi,high)), int(lo <= hi)]
        daily[ref[0].day].append(hits)
        points.update((ref, target))
        if details:
            print('rows', *(r.line for r in ref+target), len(prev), len(now),
                  ''.join(map(str, hits)), 'spread', (max(now)-min(now))/MS)
    if not trials:
        print(name, 'empty')
        return
    scores = []
    for day, values in sorted(daily.items()):
        scores.append(list(map(mean, zip(*values))))
        if details:
            print(day, len(values), list(map(sum, zip(*values))))
    if details:
        print('omission gains', [round(mean(row[1]-row[0] for j,row in enumerate(scores)
                                             if j != i), 5) for i in range(len(scores))])
    print(name, len(trials), len(points), len(daily),
          list(map(sum, zip(*(v for g in daily.values() for v in g)))),
          [round(mean(series), 6) for series in zip(*scores)],
          sorted(Counter((r[0],r[1]) for g in daily.values() for r in g).items()))


def main():
    pairs, details = load()
    trials = catalog(pairs, 2)
    print('last midrange first median reverse range-oracle free-oracle')
    score('primary', trials, details=details)
    score('B complete', [(u,v) for u,v in trials if u[1].marks[-1] < v[1].start])
    score('B guarded', [(u,v) for u,v in trials if u[1].marks[-1]+SEC//2 <= v[1].start])
    counts = Counter(u[0].day for u,v in trials)
    score('>=10/date', [(u,v) for u,v in trials if counts[u[0].day] >= 10])
    supported = set()
    for left, right in pairs:
        group = unique(candidates(left, right))
        for a,b in group:
            if any(0 < a.start-x.start <= 60*SEC and 0 < b.start-y.start <= 60*SEC
                   and abs((b.start-a.start)-(y.start-x.start)) <= 100*MS
                   for x,y in group):
                supported.add((a,b))
    score('supported', [(u,v) for u,v in trials if u in supported])
    for radius in (0.5, 2):
        score(f'{radius}ms', trials, radius)
    score('>=6', [(u,v) for u,v in trials if len(u[0].gaps) >= 5])
    score('single', [(u,v) for u,v in trials if {r.credit for r in u} == {'1.0','0.0'}
                     and all(a.credit == b.credit for a,b in zip(u,v))])
    chosen, seen = [], set()
    for u,v in trials:
        if not seen.intersection(u+v):
            seen.update(u+v)
            chosen.append((u,v))
    score('disjoint', chosen)
    score('4ms gaps', catalog(pairs, 4))


if __name__ == '__main__':
    main()
