"""Count close exchanges that reverse an overlap in ordered two-row click sets."""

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
    rec: str
    role: str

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
                                 r['REC'], r['Whale']))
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


class Boundary(NamedTuple):
    first: Row
    second: Row
    times: tuple
    membership: tuple

    @property
    def pause(self):
        return self.second.start-self.first.marks[-1]

    @property
    def strict(self):
        return len(set(self.times)) == len(self.times) and self.pause != 0


def boundaries(rows):
    for x,y in zip(rows,rows[1:]):
        if (x.rec == y.rec and x.rec and min(len(x.gaps), len(y.gaps)) >= 2
                and x.start < y.start and y.start-x.marks[-1] <= SEC):
            times, membership = zip(*sorted((t,k) for k,z in enumerate((x,y)) for t in z.marks))
            yield Boundary(x, y, times, membership)


def spread(x, y):
    diff = [b-a for a,b in zip(x,y)]
    return (max(diff)-min(diff))/MS


def assignments(x, limit):
    # Keep first onset earlier, permitting a changed time for either start.
    result = {x.membership: 0}
    for i,j in combinations(range(len(x.times)),2):
        if x.membership[i] != x.membership[j] and x.times[j]-x.times[i] <= limit*MS:
            seq = list(x.membership)
            seq[i],seq[j] = seq[j],seq[i]
            if seq[0] == 0:
                result[tuple(seq)] = (x.times[j]-x.times[i])/MS
    return result


def catalog(pairs):
    stats = Counter()
    for left,right in pairs:
        anchors = unique(candidates(left,right))
        xs,ys = list(boundaries(left)), list(boundaries(right))
        stats.update(A=len(xs), B=len(ys))
        records = []
        for a in xs:
            for b in ys:
                if any(len(p.gaps) != len(q.gaps) for p,q in zip(a[:2],b[:2])):
                    continue
                stats['counts'] += 1
                width = spread(a.times,b.times)
                if width > 4:
                    continue
                stats['shape'] += 1
                prior = [(x,y) for x,y in anchors if a.times[0]-x.start <= 60*SEC
                         and x.marks[-1] < a.times[0] and y.marks[-1] < b.times[0]]
                if not prior:
                    continue
                t = max(x.start for x,y in prior)
                last = [(x,y) for x,y in prior if x.start == t]
                if len(last) != 1:
                    stats['tied anchors'] += 1
                    continue
                x,y = last[0]
                gap = (b.times[0]-a.times[0])-(y.start-x.start)
                stats['placed'] += 1
                records.append((a,b,width,gap,x.line,y.line))
        yield records, left, right
    print('tag-pair opportunities', dict(stats))


def rival(x, y, limit):
    changes = [i for i,(a,b) in enumerate(zip(x.membership,y.membership)) if a != b]
    if len(changes) != 2:
        return False
    i,j = changes
    return all(z.times[j]-z.times[i] <= limit*MS for z in (x,y))


def score(data, limit=50, width=4, details=False):
    days, used, decoys = defaultdict(Counter), set(), Counter()
    radii = []
    for group, left, right in data:
        good = [(a,b) for a,b,w,g,_,_ in group if w <= width and abs(g) <= 50*MS]
        match = set(unique(good))
        decoys['candidates'] += len(good)
        shifted = set()
        for s in range(-10,11):
            if s:
                fake = [(a,b) for a,b,w,g,_,_ in group if w <= width and abs(g-s*SEC) <= 50*MS]
                shifted.update(a for a,b in fake)
                decoys['raw'] += len(fake)
                decoys['unique'] += len(unique(fake))
        for a,b,w,g,r,t in group:
            if (a,b) not in match:
                continue
            rows = a[:2]+b[:2]
            used.update(rows)
            c = days[a.first.day]
            c['matched'] += 1
            if not a.strict or not b.strict:
                c['tie'] += 1
                continue
            rigid = spread(a.first.marks+a.second.marks,b.first.marks+b.second.marks)
            flips = a.pause*b.pause < 0
            overlap = a.pause < 0
            shared = assignments(a,limit).keys() & assignments(b,limit).keys()
            if details and not flips:
                one, two = (assignments(z,float('inf')) for z in (a,b))
                costs = [max(one[m],two[m]) for m in one.keys() & two.keys()
                         if (tuple(sorted(m)) != m) != overlap]
                if costs:
                    radii.append((min(costs), a.first.line, b.first.line))
            if details:
                across = min(abs(x-y) for z in (a,b)
                             for x in z.first.marks for y in z.second.marks)
                outside = min(abs(x-y) for z,stream in ((a,left),(b,right))
                              for r0 in stream if r0 not in z[:2]
                              for x in z.times for y in r0.marks)
                for ms in (2,50):
                    c['inside '+str(ms)] += across <= ms*MS
                    c['outside '+str(ms)] += outside <= ms*MS
                print('nearest inside outside', a.first.line, across/MS, outside/MS)
            signs = {tuple(sorted(z)) != z for z in shared}
            fragile = not flips and (not overlap) in signs
            repeat = flips and rival(a,b,limit) and rigid > width and a not in shifted
            c['reversal' if flips else 'overlap' if overlap else 'pause'] += 1
            c['repeat'] += int(repeat)
            c['different'] += a.membership != b.membership
            c['both signs'] += len(signs) == 2
            c['fragile'] += fragile
            c['roles differ both'] += all(z.first.role != z.second.role for z in (a,b))
            if details:
                print('rows', *(x.line for x in rows), 'anchor', r,t,
                      'pauses', a.pause/MS, b.pause/MS, 'spread', w, rigid,
                      'shared', len(shared), sorted(signs), 'repeat', repeat)
    print('limit width', limit, width, dict(sum(days.values(),Counter())),
          'distinct rows', len(used), 'matches', dict(decoys))
    if details:
        print("reversible", sorted(radii))
        for day,c in sorted(days.items()):
            print(day,dict(c))


def main():
    pairs, details = load()
    data = list(catalog(pairs))
    score(data, details=details)
    score(data, limit=25)
    score(data, limit=100)
    score(data, width=2)


if __name__ == '__main__':
    main()
