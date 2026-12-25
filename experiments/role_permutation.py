"""Minimum linked calls lost when reconciling two local role dictionaries."""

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
            tags[tag].append(Row(line, day, tag, ticks(r['TsTo']), g, r['REC'],
                                 r['Whale'], r['Focal']))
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


def catalog(pairs, ms):
    edges = []
    total = missing = 0
    for left, right in pairs:
        group = unique(candidates(left, right, ms))
        total += len(group)
        for a, b in group:
            if not all((a.role, b.role, a.rec, b.rec)):
                missing += 1
                continue
            if any(0 < a.start-x.start <= 60*SEC and 0 < b.start-y.start <= 60*SEC
                   and abs((b.start-a.start)-(y.start-x.start)) <= 100*MS
                   for x, y in group):
                edges.append((a, b))
    print('gap ms, unique, missing fields, anchored', ms, total, missing, len(edges))
    return edges


def fit(labels):
    # Enumerate partial injections, using only cells supported by a link.
    weights = Counter(labels)
    domain = sorted({a for a, b in labels})
    best, fits = -1, []

    def branch(i, mapping, score):
        nonlocal best, fits
        if i == len(domain):
            if score > best:
                best, fits = score, []
            if score == best:
                fits.append(mapping)
            return
        a = domain[i]
        branch(i+1, mapping, score)
        for x, b in weights:
            if a == x and b not in mapping.values():
                branch(i+1, {**mapping, a: b}, score + weights[a, b])

    branch(0, {}, 0)
    return len(labels) - best, fits


def summary(edges, details=False):
    cells, deployments = defaultdict(list), defaultdict(list)
    days = defaultdict(Counter)
    for a, b in edges:
        cells[a.tag, b.tag, a.rec, b.rec].append((a, b))
        deployments[a.tag, b.tag].append((a.role, b.role))
    if details:
        print('deployment losses', [(pair, len(g), fit(g)[0]) for pair, g in deployments.items()])
    for group in cells.values():
        n = len(group)
        day = group[0][0].day
        labels = [(a.role, b.role) for a, b in group]
        p, q = zip(*labels)
        loss, _ = fit(labels)
        null = sum(fit(list(zip(p, q[k:]+q[:k])))[0] for k in range(1, n))/max(n-1, 1)
        c = days[day]
        c.update(links=n, cells=1, multi=int(n > 1), varied=int(len(set(labels)) > 1),
                 losses=loss, conflicts=int(loss > 0), rotated=null)
        if details:
            print('cell', day, n, loss, round(null, 3), [(a.line, b.line) for a, b in group])
        for i, (a, b) in enumerate(labels):
            if n == 1:
                continue
            rest = labels[:i]+labels[i+1:]
            _, opts = fit(rest)
            choices = {m.get(a) for m in opts}
            baseline = min(Counter(y for x, y in rest).items(), key=lambda t: (-t[1], t[0]))[0]
            c['available'] += 1
            c['mode'] += baseline == b
            if None not in choices and len(choices) == 1:
                c['answered'] += 1
                c['hits'] += b in choices
                c['paired_mode'] += b == baseline
                if details and b not in choices:
                    print('miss', group[i][0].line, group[i][1].line, a, min(choices), b)
    if details:
        for day, counts in sorted(days.items()):
            print(day, dict(counts))
    print('all', dict(sum(days.values(), Counter())), 'deployment loss',
          sum(fit(g)[0] for g in deployments.values()))


def main():
    pairs, details = load()
    edges = catalog(pairs, 2)
    rows = {r for x, y in pairs for stream in (x, y) for r in stream if len(r.gaps) >= 3}
    used = {r for e in edges for r in e}
    for name, subset in [('at risk', rows), ('matched', used)]:
        print(name, len(subset), sorted(Counter(r.role for r in subset).items()))
    summary(edges, details)
    marked = {(r.tag, r.rec) for x, y in pairs for stream in (x, y)
              for r in stream if r.credit == '1.0'}
    coverage = defaultdict(list)
    for a, b in edges:
        label = ('B absent' if (b.tag, b.rec) not in marked else
                 'A absent' if (a.tag, a.rec) not in marked else 'both present')
        coverage[label].append((a, b))
    for label, group in sorted(coverage.items()):
        print(label)
        summary(group)
    summary(catalog(pairs, 1))
    print('lag spread <=1 ms')
    narrow = []
    for a, b in edges:
        lags = [y-x for x, y in zip(a.marks, b.marks)]
        if max(lags)-min(lags) <= MS:
            narrow.append((a, b))
    summary(narrow)
    print('single credit')
    summary([(a, b) for a, b in edges if {a.credit, b.credit} == {'0.0', '1.0'}])


if __name__ == '__main__':
    main()
