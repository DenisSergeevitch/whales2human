"""Calibrate second-recorder windows on earlier dates. See lag-window-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median


HASH = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
CUT = '2015-03-31'
METHODS = ('trend', 'hold', 'median', 'opposite')


@dataclass(frozen=True)
class Coda:
    line: int
    tag: str
    start: F
    gaps: tuple
    focal: bool

    @property
    def end(self):
        return self.start + sum(self.gaps)


@dataclass(frozen=True)
class Link:
    a: Coda
    b: Coda

    @property
    def offset(self):
        return 1000*(self.b.start-self.a.start)

    @property
    def rows(self):
        return self.a.line, self.b.line


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Use the S19A CSV in SOURCES.md')
    groups = defaultdict(list)
    with path.open(newline='', encoding='utf-8') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            date = row['Date'].replace('מרץ', '03').replace('מאי', '05')
            day = datetime.strptime(date, '%d-%m-%Y').date().isoformat()
            n = int(row['nClicks'])
            g = tuple(F(row.get(f'ICI{k}') or '0') for k in range(1, n))
            groups[day].append(Coda(i, row['Tag'], F(row['TsTo']),
                                    g if n >= 4 and min(g) > 0 else (),
                                    row['Focal'] == '1.0'))
    return groups


def pair(day, calls):
    by_count = defaultdict(list)
    for c in calls:
        if c.gaps:
            by_count[len(c.gaps)].append(c)
    possible = []
    degree = Counter()
    for group in by_count.values():
        for x, y in combinations(group, 2):
            if x.tag == y.tag or any(abs(u-v) > F(1, 500) for u, v in zip(x.gaps, y.gaps)):
                continue
            a, b = sorted((x, y), key=lambda v: v.tag)
            possible.append(Link(a, b))
            degree[a, b.tag] += 1
            degree[b, a.tag] += 1
    links = [c for c in possible if degree[c.a, c.b.tag] == degree[c.b, c.a.tag] == 1]
    used = {x for link in links for x in link.rows}
    print('log', day, 'rows, valid, possible, unique links, linked rows, clicks A',
          len(calls), sum(bool(c.gaps) for c in calls), len(possible),
          len(links), len(used), sum(1+len(c.a.gaps) for c in links))
    return links


def forecast(t, earlier, counts):
    """Use A time in seconds and known completed links only."""
    pool = [x for x in earlier if t-x.a.start <= 90 and x.a.end <= t-1]
    if not pool:
        counts['no recent'] += 1
        return
    new = pool[-1]
    far = [x for x in pool if new.a.start-x.a.start >= 10]
    if not far:
        counts['no older'] += 1
        return
    old = far[-1]
    if old.a.end >= new.a.start or old.b.end >= new.b.start:
        counts['overlap'] += 1
        return
    if abs(new.offset-old.offset) > 100:
        counts['clock'] += 1
        return
    step = (new.offset-old.offset)*(t-new.a.start)/(new.a.start-old.a.start)
    centers = new.offset+step, new.offset, median(x.offset for x in pool), new.offset-step
    return centers, old, new, pool


def errors(day, links, remove, details):
    by_tags = defaultdict(list)
    excluded = Counter()
    for q in links:
        if remove and q.a.focal and q.b.focal:
            excluded['dual'] += 1
        else:
            by_tags[q.a.tag, q.b.tag].append(q)
    rows = []
    locators = set()
    for tags, log in sorted(by_tags.items()):
        log.sort(key=lambda q: (q.a.start, q.a.line))
        for i, q in enumerate(log):
            result = forecast(q.a.start, log[:i], excluded)
            if result is None:
                continue
            centers, old, new, pool = result
            if any(x.b.end >= q.b.start for x in pool):
                excluded['flag B order (kept)'] += 1
            err = tuple(abs(c-q.offset) for c in centers)
            rows.append(err)
            locators.update(q.rows)
            if details:
                print('case', day, *tags, *old.rows, *new.rows, *q.rows,
                      'errors ms', *(f'{float(v):.9f}' for v in err))
    print('flow', day, 'cases, target rows', len(rows), len(locators), dict(excluded))
    return rows


def quantile(group):
    """Lower weighted 90th percentile, equal mass per date."""
    obs = sorted((v, F(1, len(d))) for d in group for v in d)
    mass = 0
    for v, w in obs:
        mass += w
        if mass >= F(9, 10)*len(group):
            return v
    raise ValueError('No calibration cases')


def calibrate(early):
    return tuple(quantile([[r[k] for r in group] for group in early.values()])
                 for k in range(len(METHODS)))


def evaluate(label, groups, radii):
    if not groups:
        print('no cases', label)
        return
    for k, (name, r) in enumerate(zip(METHODS, radii)):
        scores, rates = [], []
        for day, rows in groups.items():
            misses = [max(0, row[k]-r) for row in rows]
            hits = misses.count(0)
            scores.append(2*r+20*mean(misses))
            rates.append(F(hits, len(rows)))
            if label in ('early', 'later'):
                print(day, name, hits, '/', len(rows), 'score', round(float(scores[-1]), 6))
        print(label, name, 'radius coverage score',
              *(f'{float(x):.6f}' for x in (r, mean(rates), mean(scores))))


def without(g, omit):
    return {d: v for d, v in g.items() if d != omit}


def main(path, later, details):
    calls = read(path)
    logs = {day: pair(day, calls[day]) for day in sorted(calls) if day <= CUT or later}
    for remove in (False, True):
        print('omit doubly credited', remove)
        early, test = {}, {}
        for day, links in logs.items():
            rows = errors(day, links, remove, details)
            if rows:
                (early if day <= CUT else test)[day] = rows
        r = calibrate(early)
        evaluate('early', early, r)
        if later:
            evaluate('later', test, r)
            for day in test:
                evaluate('omit '+day, without(test, day), r)
            if len(early) > 1:
                for day in early:
                    evaluate('refit without '+day, test, calibrate(without(early, day)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv', type=Path)
    p.add_argument('--later', action='store_true')
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    main(args.csv, args.later, args.details)
