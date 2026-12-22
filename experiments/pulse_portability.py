"""Cross-view checks of pulse spacing and a relative-size decision."""
from fractions import Fraction as F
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
    rec: str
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
                                 r['Focal']))
    for tag in tags:
        tags[tag].sort(key=lambda x: (x.start, x.line))
    rows = [x for series in tags.values() for x in series]
    pairs = [(tags[a], tags[b]) for a, b in combinations(sorted(tags), 2)
             if tags[a][0].day == tags[b][0].day]
    print('rows complete >=4 tags dates tag-pairs', len(rows), sum(bool(x.gaps) for x in rows),
          sum(len(x.gaps) >= 3 for x in rows), len(tags), len({x.day for x in rows}), len(pairs))
    return pairs, args.details, args.csv


def candidates(left, right, ms=2):
    return [(a, b) for a in left if len(a.gaps) >= 3 for b in right
            if len(a.gaps) == len(b.gaps)
            and all(abs(x-y) <= ms*MS for x, y in zip(a.gaps, b.gaps))]


def unique(edges):
    l, r = Counter(x for x, y in edges), Counter(y for x, y in edges)
    return [(x, y) for x, y in edges if l[x] == r[y] == 1]


def linked(rows, other, ms=2):
    whole = unique(candidates(rows, other, ms))
    kept = [(a, b) for a, b in whole
            if any(x != a and abs(a.start-x.start) <= 60*SEC and abs(b.start-y.start) <= 60*SEC
                   and abs((a.start-x.start)-(b.start-y.start)) <= 100*MS for x, y in whole)]
    return len(whole), kept


def pulse_data(path):
    raw = {}
    grids = defaultdict(lambda: {120:F(0), 125:F(0)})
    with path.open(encoding='utf-8', newline='') as src:
        for line, r in enumerate(csv.DictReader(src), 2):
            marks = []
            for i in range(1, min(40, int(r['nClicks']))+1):
                val = Decimal(r[f'IPI{i}'] or '0')
                if not val.is_finite() or val <= 0 or val == 65535:
                    marks.append(None)
                    continue
                q = F(val)
                marks.append(q)
                for rate in grids[r['Tag']]:
                    grids[r['Tag']][rate] += abs(q-F(round(q*rate), rate))
            raw[line] = r['Tag'], marks
    best = {tag:min(errors, key=errors.get) for tag, errors in grids.items()}
    print('grid choices', sorted(best.items()))
    rounded = {i:[F(round(x*best[t]), best[t]) if x else None for x in seq]
               for i, (t, seq) in raw.items()}
    return rounded, {i:seq for i, (tag, seq) in raw.items()}


def summary(seq, minimum=3):
    good = [x for x in seq if x]
    return median(good) if len(good) >= minimum else None


def catalogue(pairs):
    directed, probes = defaultdict(list), []
    stats = Counter()
    for left, right in pairs:
        raw, whole = linked(left, right)
        stats.update(unique=raw, kept=len(whole))
        for x, y in whole:
            if {x.credit, y.credit} == {'1.0', '0.0'}:
                a, b = (x, y) if x.credit=='1.0' else (y, x)
                directed[a.tag, b.tag].append((a, b))
                stats['directed'] += 1
            if x.credit == '0.0':
                probes.append((x, y, left))
            elif y.credit == '0.0':
                probes.append((y, x, right))
    print('links', dict(stats), 'nonfocal probes', len(probes))
    return directed, probes


def tag(v):
    return '+' if v > F(1, 10) else '-' if v < -F(1, 10) else '0'


def fmt(z):
    return [round(float(v), 7) for v in z]


def analyze(data, pulses, details=False, series=None):
    directed, probes = data
    med = {i:summary(seq) for i, seq in pulses.items()}
    m = lambda r:med[r.line]
    first = defaultdict(list)
    flags = Counter()
    for group in directed.values():
        usable = [(a, b) for a, b in group if m(a) and m(b)]
        for a, b in group:
            flags['missing A'] += not m(a)
            flags['missing B'] += not m(b)
        for a, b in usable:
            odd_even = [summary(pulses[r.line][k::2], 2) for r in (a, b) for k in (0, 1)]
            if all(odd_even):
                scores = tuple(abs(t-u) for t, u in zip(odd_even[::2], odd_even[1::2]))
                first[1, a.day].append(scores)
                if details:
                    print('H1', a.line, b.line, fmt(scores))
            # Both records must already have ended. Recency follows the A end.
            history = sorted(((x, y) for x, y in usable if x.marks[-1] < a.start
                              and y.marks[-1] < b.start), key=lambda z:z[0].marks[-1])[-3:]
            if len(history) != 3:
                flags['short history'] += 1
                continue
            u, v = zip(*history)
            changes = [m(y)-m(x) for x, y in history]
            delta = m(b)-m(a)
            h2 = (abs(delta-median(changes)), abs(delta), abs(delta-changes[-1]))
            x0, y0 = median(map(m, u)), median(map(m, v))
            dx, dy = m(a)-x0, m(b)-y0
            h3 = (abs(dy-dx), abs(dy), abs(dy+dx), abs(dy-(m(u[-1])-x0)))
            first[2, a.day].append(h2)
            first[3, a.day].append(h3)
            if details:
                print('H2/H3', a.line, b.line, [(x.line, y.line) for x, y in history], fmt(h2), fmt(h3))
    print('excluded', dict(flags))
    for h in (1, 2, 3):
        daily = []
        for (k, day), values in sorted(first.items()):
            if h==k:
                daily.append(list(map(mean, zip(*values))))
                if details:
                    print('date', h, day, len(values), fmt(daily[-1]))
        def average(v):
            return fmt(map(mean, zip(*v)))
        print('test', h, sum(len(v) for (k, d), v in first.items() if k==h), len(daily),
              average(daily), 'omit', [average(daily[:i]+daily[i+1:]) for i in range(len(daily))])
    counts = Counter()
    dates = defaultdict(Counter)
    for a, b, left in probes:
        if not m(a) or not m(b):
            counts['missing view'] += 1
            continue
        prior = sorted([x for x in left if x.credit=='1.0' and x.gaps and m(x)
                        and x.marks[-1]<a.start], key=lambda x:x.marks[-1])[-5:]
        if len(prior)<5:
            counts['no reference'] += 1
            continue
        base = median(map(m, prior))
        origin, other = tag(m(a)-base), tag(m(b)-base)
        counts[origin+other] += 1
        dates[a.day][origin+other] += 1
        if details:
            print('H4', a.line, b.line, [r.line for r in prior], origin+other, fmt([base, m(a), m(b)]))
    if series:
        contacts(first, pulses, directed)
        rotations(probes, med, series, details=details)
        rotations(probes, med, series, True, details)
    print('H4 total', dict(counts))
    for d, z in sorted(dates.items()):
        print('H4 date', d, dict(z))
        rest = counts-z
        size = sum(rest[x+y] for x in '+-' for y in '+-0')
        baseline = max(sum(rest[x+y] for y in '+-0') for x in '+-')
        print('H4 omit', d, rest['++']+rest['--'], baseline, size)



def contacts(first, pulses, directed):
    for j in [0, 1]:
        all_rows = [pair[j] for group in directed.values() for pair in group]
        bad = lambda v:v and not 2 <= v <= 5
        print('pulses side', j, 'missing', sum(v is None for r in all_rows for v in pulses[r.line]),
              'outside', sum(bool(bad(v)) for r in all_rows for v in pulses[r.line]),
              'in rows', sum(any(bad(v) for v in pulses[r.line]) for r in all_rows))
    for j in (1, 2, 3):
        values = [v for (k, day), v in first.items() if k==j]
        daily = [[mean(min(x, F(1, 10)) for x in col) for col in zip(*g)] for g in values]
        print('capped', j, fmt(map(mean, zip(*daily))))
        if j==1:
            trials = [e for group in values for e in group]
            print('H1 win tie', sum(x<y for x, y in trials), sum(x==y for x, y in trials),
                  'medians', fmt(map(median, zip(*trials))))


def cell_support(groups, swap, details):
    """Post-review audit. Keep the existing order and each decision's own base."""
    summary = defaultdict(Counter)
    for rows in groups.values():
        n = len(rows)
        if n < 2:
            continue
        day = rows[0][4]
        assert all(r[4] == day for r in rows)
        minus = sum(r[1] == '-' for r in rows)
        kind = 'mixed' if 0 < minus < n else 'one'
        bases = len({r[2] for r in rows})
        hit = [[int(tag(q[3]-r[2]) == r[1]) for q in rows] for r in rows]
        totals = [sum(hit[i][(i+k) % n] for i in range(n)) for k in range(n)]
        moved = len(set(totals)) > 1
        # A matrix with zero rectangular differences is row effect + column
        # effect. Its diagonal sum is invariant to every column permutation.
        variable = any(hit[i][j]+hit[0][0] != hit[i][0]+hit[0][j]
                       for i in range(1, n) for j in range(1, n))
        assert variable or not moved
        expected = F(sum(totals[1:]), n-1)
        for group in ('all', day):
            for name in ('either', kind):
                summary[group, name].update(cells=1, trials=n, minus=minus, plus=n-minus,
                                            same=totals[0], rotated=expected,
                                            bases=int(bases>1), shift=int(moved),
                                            shift_rows=n*int(moved), perm=int(variable),
                                            perm_rows=n*int(variable))
        if details:
            print('H4 cell', swap, day, kind, 'lines', [r[5:] for r in rows],
                  'minus plus bases', minus, n-minus, bases, 'totals', totals,
                  'any permutation changes total', variable)
    for (group, name), z in sorted(summary.items()):
        print('H4 support', swap, group, name, dict(z), 'gain', z['same']-z['rotated'])


def rotations(probes, med, series, swap=False, details=False):
    groups = defaultdict(list)
    credits = defaultdict(Counter)
    extremes = Counter()
    for a, b, left in probes:
        if swap:
            if b.credit != '0.0':
                continue
            a, b, left = b, a, series[b.tag]
        if not med[a.line] or not med[b.line]:
            continue
        prior = sorted((x for x in left if x.gaps and med[x.line] and x.credit=='1.0'
                        and x.marks[-1]<a.start), key=lambda x:x.marks[-1])[-5:]
        if len(prior)<5:
            continue
        base = median(med[x.line] for x in prior)
        origin = tag(med[a.line]-base)
        if origin=='0':
            continue
        other = tag(med[b.line]-base)
        credits[b.credit][origin+other] += 1
        if other != '0' and other != origin:
            extremes['reversals'] += 1
            extremes['extreme median'] += any(not 2 <= med[z.line] <= 5 for z in (a, b))
        groups[a.tag, b.tag, a.rec, b.rec].append((a.start, origin, base, med[b.line], a.day, a.line, b.line))
    counts = Counter()
    for g in groups.values():
        g.sort()
        if len(g)==1:
            counts['single'] += 1
            continue
        counts['cells'] += 1
        for i, (t, y, base, pulse, *_) in enumerate(g):
            counts['trials'] += 1
            counts['same'] += tag(pulse-base)==y
            counts['rotated'] += mean(tag(p-base)==y for j, (_, _, _, p, *_) in enumerate(g) if i!=j)
    print('H4 reversal checks', swap, dict(extremes))
    print('H4 swap', swap, [(c, dict(z)) for c, z in credits.items()], dict(counts))
    cell_support(groups, swap, details)


def main():
    pairs, details, path = load()
    data = catalogue(pairs)
    grid, raw = pulse_data(path)
    series = {g[0].tag:g for p in pairs for g in p}
    analyze(data, grid, details, series)
    print('No grid rounding')
    analyze(data, raw)


if __name__ == '__main__':
    main()
