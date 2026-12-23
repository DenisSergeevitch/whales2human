"""Can the prior focal URN class guide borrowing another opening? See noise-weight-plan.md."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median

import openpyxl

DIGEST = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'
CUT = '2015-03-31'


@dataclass
class Mark:
    row: int
    tag: str
    rec: str
    t: F
    role: int | None
    urn: int | None
    gaps: tuple
    opening: bool


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Use S82R Results.xlsx as pinned in SOURCES.md')
    dates = defaultdict(list)
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    for i, r in enumerate(book['allcodas'].values, 1):
        if not isinstance(r[0], int) or not r[60]:
            continue
        gaps = tuple(F(str(v or 0)) for v in r[4:4+min(40, r[2]-1)])
        if not gaps or min(gaps) <= 0 or len(gaps) != r[2]-1:
            gaps = ()
        dates[r[49].date().isoformat()].append(
            Mark(i, r[60], r[1], F(str(r[58])), r[61], r[57], gaps, bool(r[2] >= 2 and r[4] and r[4] > 0)))
    book.close()
    return dates


def disputed(group):
    # Flag both focal credits even on a non-unique match.
    bad = set()
    for a, b in combinations((m for m in group if m.role == 1 and m.gaps), 2):
        if a.tag == b.tag or len(a.gaps) != len(b.gaps):
            continue
        if all(abs(g-h) <= F(1, 500) for g, h in zip(a.gaps, b.gaps)):
            bad.update((a.row, b.row))
    return bad


@dataclass
class Forecast:
    day: str
    ids: tuple
    z: int
    own: F
    move: F
    actual: F
    strict: bool
    age: F
    rec: str
    change: bool | None
    sham: int = -1

    def loss(self, w):
        return abs(self.actual-self.own-w*self.move)


def select(day, group, attrition):
    bad = disputed(group)
    tag = min(x.tag for x in group)
    seq = sorted((m for m in group if m.tag == tag), key=lambda x: (x.t, x.row))
    c = Counter(all_marks=len(group), disputed=len(bad), on_tag=len(seq))
    starts = Counter(x.t for x in seq)
    cases = []
    for i, (b, a) in enumerate(zip(seq, seq[1:])):
        if (b.role, a.role) != (1, 0):
            continue
        c['attempt'] += 1
        if starts[b.t] > 1 or starts[a.t] > 1:
            c['tie'] += 1
        elif b.urn not in (0, 1) or not b.gaps or not a.opening:
            c['invalid'] += 1
        elif a.t-b.t > 15:
            c['old'] += 1
        elif b.t+sum(b.gaps) >= a.t:
            c['unfinished'] += 1
        else:
            # Full-vector and same-day credit checks can look past the forecast time.
            c['before_source_audit'] += 1
            if not a.gaps:
                c['incomplete_A'] += 1
                continue
            if b.row in bad:
                c['prior_conflict'] += 1
                continue
            t2 = a.t + a.gaps[0]
            y = next((m for m in seq[i+2:] if m.role == 1), None)
            if y is None:
                c['no_later_mark'] += 1
            elif starts[y.t] > 1:
                c['target_tie'] += 1
            elif y.t <= t2:
                c['already'] += 1
            elif y.t > t2+5:
                c['late'] += 1
            elif not y.gaps:
                c['no_outcome'] += 1
            elif y.row in bad:
                c['target_conflict'] += 1
            else:
                c['scored'] += 1
                c['clicks_in_targets'] += 1+len(y.gaps)
                strict = b.rec == a.rec == y.rec and y.t-t2 >= F(1, 10)
                prior = next((m for m in reversed(seq[:i]) if m.role == 1), None)
                change = None
                if (prior and prior.gaps and prior.row not in bad and starts[prior.t] == 1
                        and prior.urn in (0, 1) and prior.t+sum(prior.gaps) < b.t <= prior.t+15):
                    change = prior.urn != b.urn
                cases.append(Forecast(day, (b.row, a.row, y.row), b.urn, 1000*b.gaps[0],
                                      1000*(a.gaps[0]-b.gaps[0]), 1000*y.gaps[0], strict, t2-b.t, y.rec, change))
    rotate(cases)
    attrition.update(c)
    print('select', day, tag, dict(c))
    return cases


def rotate(xs):
    for i, x in enumerate(xs):
        x.sham = xs[(i+len(xs)//2) % len(xs)].z


def optimum(xs, counts):
    # Each absolute loss is distance to a breakpoint times |A-B|.
    # The lowest weighted median clipped to [0,1] minimizes their sum.
    cuts = sorted(((x.actual-x.own)/x.move, abs(x.move)/counts[x.day])
                  for x in xs if x.move)
    half = sum(w for _, w in cuts)/2
    for v, w in cuts:
        half -= w
        if half <= 0:
            return max(0, min(1, v))
    return 0


def fit(xs, sham=False):
    counts = Counter(x.day for x in xs)
    w = optimum(xs, counts)
    a, b = (optimum([x for x in xs if (x.sham if sham else x.z) == z], counts)
            for z in (0, 1))
    gate = (a, b) if a >= b else (w, w)
    return w, (a, b), gate


def fmt(vs):
    return ' '.join(f'{float(v):.6f}' for v in vs)


def summary(group, weights, details, bounds=False):
    common, gate, fake = weights
    table = {}
    for day in sorted({x.day for x in group}):
        xs = [x for x in group if x.day == day]
        best, by_class, _ = fit(xs)
        losses = []
        for x in xs:
            row = [x.loss(w) for w in (0, common, gate[x.z], fake[x.sham], best, by_class[x.z])]
            losses.append(row)
            if details:
                print('case', day, *x.ids, x.z, x.sham, int(x.strict),
                      fmt((x.own, x.own+x.move, x.actual)), fmt(row))
        table[day] = list(map(mean, zip(*losses)))
        print('day', day, len(xs), 'ones', sum(x.z for x in xs),
              'MAEs', fmt(table[day]), 'oracle weights', fmt((best, *by_class)))
    if not table:
        print('no cases')
        return
    print('n', len(group), 'dates', len(table), 'ones', sum(x.z for x in group),
          'rotated changes', sum(x.z != x.sham for x in group),
          'wins/ties/losses vs own', dict(Counter(
              (x.loss(0) > x.loss(gate[x.z]))-(x.loss(0) < x.loss(gate[x.z])) for x in group)))
    print('MAEs own common gated sham date date-class', fmt(map(mean, zip(*table.values()))))
    if bounds and len(table) > 1:
        for d in table:
            vals = list(map(mean, zip(*(r for k, r in table.items() if k != d))))
            subset = [x for x in group if x.day != d]
            pair = fit(subset)[1]
            counts = Counter(x.day for x in subset)
            best = sum(x.loss(pair[x.z])/counts[x.day] for x in subset)/len(counts)
            print('omit', d, 'gain over own, common, sham', fmt(vals[j]-vals[2] for j in (0, 1, 3)),
                  'oracle fixed vs own, class vs day', fmt((vals[0]-best, vals[4]-vals[5])))
    w, free, _ = fit(group)
    sizes = Counter(x.day for x in group)
    print('pooled oracle weights common, class 0, class 1', fmt((w, *free)),
          'errors common, free by class', fmt(
              sum(x.loss(s[x.z])/sizes[x.day] for x in group)/len(sizes) for s in [(w, w), free]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx', type=Path)
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    data = read(args.xlsx)
    panels = []
    for early in (True, False):
        counts = Counter()
        panels.append([x for day in sorted(data) if (day <= CUT) == early
                       for x in select(day, data[day], counts)])
        print('panel', 'early' if early else 'later', dict(counts))
    train, test = panels
    w, free, gate = fit(train)
    fake = fit(train, sham=True)[2]
    print('trained common, free, gate, sham', fmt((w, *free, *gate, *fake)))
    for split, group in [('early', train), ('later', test), ('later restriction', [x for x in test if x.strict])]:
        print(split)
        summary(group, (w, gate, fake), args.details and split != 'later restriction',
                bounds=split == 'later')
    print('post hoc')
    cleaned = []
    for group in panels:
        ages = sorted(x.age for x in group)
        print('age seconds min median max', fmt((ages[0], median(ages), ages[-1])),
              'REC', len({x.rec for x in group}), 'class changes', dict(Counter(x.change for x in group)))
        keep = []
        for x in group:
            values = (x.own, x.own+x.move, x.actual)
            if min(values) < 1:
                print('tiny', x.day, x.ids, fmt(values))
            else:
                keep.append(x)
        cleaned.append(keep)
        for day in sorted({x.day for x in keep}):
            rotate([x for x in keep if x.day == day])
    w, free, gate = fit(cleaned[0])
    fake = fit(cleaned[0], sham=True)[2]
    print('refit common, free, gate, sham', fmt((w, *free, *gate, *fake)))
    summary(cleaned[1], (w, gate, fake), False)


if __name__ == '__main__':
    main()
