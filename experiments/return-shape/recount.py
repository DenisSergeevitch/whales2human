"""Independent support audit of plan.md. No response scores."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
from pathlib import Path
from typing import NamedTuple


class Call(NamedTuple):
    line: int
    focal: bool
    label: str
    gaps: tuple
    times: tuple

    def share(self):
        return Fraction(100 * self.gaps[0], sum(self.gaps[:2]))


def micros(value):
    return round(float(value) * 1_000_000)


def parse(line, row):
    role = float(row['Whale'])
    gaps = tuple(micros(row[f'ICI{i}']) for i in range(1, int(row['nClicks'])))
    if not (role.is_integer() and role > 0 and row['REC']
            and float(row['Focal']) == (role == 1) and all(x > 0 for x in gaps)):
        raise ValueError
    return Call(line, role == 1, row['decision_tree_coda_type'].strip(), gaps,
                tuple(accumulate(gaps, initial=micros(row['TsTo']))))


def pause(x, y):
    return y.times[0] - x.times[-1]


def close_ratio(x, y, limit):
    return max(x, y) <= limit * min(x, y)


def support(calls):
    calls.sort(key=lambda c: (c.times[0], c.line))
    own = [c for c in calls if c.focal]
    other = [c for c in calls if not c.focal]
    contaminated = {c.line for c in own for d in other
                    if any(abs(x-y) <= 2000 for x in c.times for y in d.times)}
    exposed, controls = [], []
    for a, b, c in zip(own, own[1:], own[2:]):
        if not (a.label == b.label == c.label and b.label.lower() not in ('', 'nan')
                and len(a.times) == len(b.times) == len(c.times) >= 4
                and 0 < pause(a, b) <= 10_000_000 and 0 < pause(b, c) <= 10_000_000
                and contaminated.isdisjoint([a.line, b.line, c.line])):
            continue
        entrants = [d for d in other if b.times[0] < d.times[0] < b.times[-1]]
        prior = sum(0 < b.times[0] - d.times[0] <= 10_000_000 for d in other)
        if not entrants:
            controls.append(((a, b, c), prior))
        elif len(entrants) == 1 and entrants[0].times[0] > b.times[2]:
            d = entrants[0]
            if len(d.times) < 4 or any(abs(d.gaps[i]-b.gaps[i]) > 2000 for i in range(3)):
                exposed.append(((a, b, c), prior))

    counts = Counter(exposed=len(exposed), controls=len(controls))
    for ref, direction in [(0, 'forward'), (2, 'reverse')]:
        edges = []
        for (u, n), (v, m) in product(exposed, controls):
            b, d = u[1], v[1]
            dt = abs(b.times[0] - d.times[0])
            rows = {x.line for x in u + v}
            if (len(rows) != 6 or b.label != d.label or len(b.times) != len(d.times)
                    or dt > 60_000_000 or abs(n-m) > 2):
                continue
            if not all(close_ratio(sum(u[i].gaps), sum(v[i].gaps), Fraction(5, 4))
                       for i in (ref, 1)):
                continue
            i = min(ref, 1)
            if not close_ratio(pause(u[i], u[i+1]), pause(v[i], v[i+1]), 2):
                continue
            if abs(abs(u[ref].share()-b.share()) - abs(v[ref].share()-d.share())) <= 5:
                edges.append((dt, b.line, d.line, rows))
        counts[direction + '_edges'] = len(edges)
        used = set()
        for _, _, _, rows in sorted(edges):
            if used.isdisjoint(rows):
                used.update(rows)
        counts[direction + '_pairs'] = len(used) // 6
    return counts


def main(source):
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Unexpected S19A version')
    tags = {}
    with open('tools/encounters.csv') as table:
        for row in csv.DictReader(table):
            views = [v for v in row['views'].split() if v.startswith('S19A:')]
            if views and row['date'] not in {'2014-04-16', '2015-04-01', '2016-05-12'}:
                tags[min(views).replace('S19A:', 'sw')] = row['date']
    groups = defaultdict(list)
    rejected = set()
    with source.open() as table:
        for line, row in enumerate(csv.DictReader(table), 2):
            if row['Tag'] in tags:
                key = tags[row['Tag']], row['Tag'], row['REC']
                try:
                    groups[key].append(parse(line, row))
                except (KeyError, ValueError):
                    rejected.add(key)
    days = {day: Counter() for day in tags.values()}
    for key, calls in groups.items():
        if key not in rejected:
            days[key[0]].update(support(calls))
    fields = 'exposed controls forward_edges forward_pairs reverse_edges reverse_pairs'.split()
    print('date', *fields)
    for day, counts in sorted(days.items()):
        print(day, *(counts[k] for k in fields))
    print('total', *(sum(c[k] for c in days.values()) for k in fields))
    print('common dates', sum(min(c['forward_pairs'], c['reverse_pairs']) > 0
                              for c in days.values()))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
