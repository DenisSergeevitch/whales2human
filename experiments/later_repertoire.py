"""T-82. Does a companion improve a forecast for the next observed day?"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations, islice
from pathlib import Path
from statistics import median, fmean
from typing import NamedTuple

import openpyxl


class Call(NamedTuple):
    key: int
    day: object
    rec: str
    unit: str
    whale: str
    gaps: tuple

    @property
    def quick(self):
        return int(self.gaps[0] <= 180000)


def load(folder):
    src = folder / 'S01' / 'DominicaCodas.csv'
    sheet = folder / 'Results.xlsx'
    for file, digest in [
        (src, '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
        (sheet, 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'),
    ]:
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Check version of {file.name}')
    book = openpyxl.load_workbook(sheet, read_only=True, data_only=True)
    rows = book['allcodas'].values
    header = next(rows)
    calls = []
    with src.open(encoding='utf-8-sig') as f:
        for i, record in enumerate(islice(csv.DictReader(f), 4930), 1):
            other = dict(zip(header, next(rows)))
            day = datetime.strptime(record['Date'], '%d/%m/%Y').date()
            n = int(record['nClicks'])
            assert int(record['codaNUM2018']) == other['codaNUM2018'] == i
            assert n == other['nClicks'] and day == other['Date'].date()
            assert 2005 <= day.year <= 2012 and other['REC']
            for name in ['Unit', 'IDN']:
                assert record[name] == str(other[name])
            gaps = tuple(round(float(record[f'ICI{j}']) * 1e6) for j in range(1, n))
            assert gaps[0] == round(other['ICI1'] * 1e6) and gaps[0] > 0
            calls.append(Call(i, day, other['REC'], record['Unit'], record['IDN'], gaps))
    book.close()
    assert len(calls) == 4930
    units = defaultdict(set)
    for c in calls:
        if c.whale.isdigit() and len(c.whale) == 4:
            units[c.whale].add(c.unit)
    known = [c for c in calls if len(units.get(c.whale, ())) == 1]
    anonymous = [c for c in calls if c.whale == '0']
    excluded = Counter(c.whale for c in calls if c not in known and c.whale != '0')
    print('calls clicks days recordings known anonymous excluded', len(calls),
          sum(len(c.gaps)+1 for c in calls), len({c.day for c in calls}),
          len({c.rec for c in calls}), len(known), len(anonymous), dict(excluded))
    return known, anonymous


def clean(known, tolerance):
    groups = defaultdict(list)
    for c in known:
        if len(c.gaps) >= 3:
            groups[c.day, len(c.gaps)].append(c)
    drop = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.whale != b.whale and all(abs(x-y) <= tolerance
                                         for x, y in zip(a.gaps, b.gaps)):
                drop.update((a.key, b.key))
    return sorted((c for c in known if c.key not in drop), key=lambda c: (c.day, c.key))


def update(prior, weight, calls):
    return (weight*prior + sum(c.quick for c in calls)) / (weight + len(calls))


class Trial(NamedTuple):
    b: str
    unit: str
    day: object
    target: object
    today_n: int
    later_n: int
    actual: float
    predictions: dict
    partners: dict
    shared_unknown: int


def trials(calls, anonymous):
    calendar = defaultdict(lambda: defaultdict(list))
    for c in calls:
        calendar[c.whale][c.day].append(c)
    scored = []
    issued = set()
    exposure = set()
    for b, dates in calendar.items():
        days = sorted(dates)
        for day, target in zip(days, days[1:]+[None]):
            today = dates[day]
            unit = today[0].unit
            recs = {c.rec for c in today}
            others = [c for c in calls if c.unit == unit and c.whale != b]
            partners = defaultdict(list)
            for c in others:
                if c.day == day and c.rec in recs:
                    partners[c.whale].append(c)
                    exposure.add(c.rec)
            if not partners:
                continue
            issued.add((b, day))
            u = update(.5, 2, [c for c in others if c.day < day])
            h = update(.5, 2, [c for d in days if d < day for c in dates[d]])
            p = update(h, 4, today)
            q, r, alt = {}, {}, {}
            unknown = set()
            for a, shared in partners.items():
                past = [c for c in others if c.whale == a and c.day < day]
                q[a] = update(u, 5, past)
                r[a] = update(q[a], 5, shared)
                names = {c.rec for c in shared}
                same = [c for c in anonymous if c.day == day and c.rec in names]
                alt[a] = update(q[a], 5, same)
                unknown.update(c.key for c in same)
            pred = {label: .75*p + .25*fmean(values.values())
                    for label, values in [('C', q), ('F', r), ('ambient', alt)]}
            pred.update(P=p, repeat=update(0, 0, today))
            if target:
                later = dates[target]
                scored.append(Trial(b, unit, day, target, len(today), len(later),
                                    update(0, 0, later), pred, dict(partners), len(unknown)))
    print('identities calls B-days shared-recordings issued missing', len(calendar),
          len(calls), sum(map(len, calendar.values())), len(exposure),
          len(issued), len(issued)-len(scored))
    return sorted(scored, key=lambda x: (x.target, x.b))


def weights(group):
    counts = Counter(t.target for t in group)
    return [1 / (len(counts)*counts[t.target]) for t in group]


def delta(t, label='C'):
    return (t.predictions[label]-t.actual)**2 - (t.predictions['F']-t.actual)**2


def gain(group, label='C'):
    return sum(w*delta(t, label) for w, t in zip(weights(group), group)) if group else None


def null(group, calls):
    by_id = defaultdict(list)
    for c in calls:
        by_id[c.whale].append(c)
    rng = random.Random(81)
    observed = gain(group)
    tail = 0
    for _ in range(999):
        shifted = {}
        for whale in sorted(by_id):
            seq = by_id[whale]
            k = rng.randrange(len(seq))
            for c, donor in zip(seq, seq[k:]+seq[:k]):
                shifted[c.key] = donor.quick
        value = 0
        for w, t in zip(weights(group), group):
            changes = [sum(shifted[c.key]-c.quick for c in part)/(5+len(part))
                       for part in t.partners.values()]
            f = t.predictions['F'] + .25*fmean(changes)
            value += w*((t.predictions['C']-t.actual)**2 - (f-t.actual)**2)
        tail += value >= observed - 1e-12
    return (tail+1)/1000


def summary(group, name):
    print(name, 'n dates B saving', len(group), len({t.target for t in group}),
          len({t.b for t in group}), gain(group))


def report(group, calls, details):
    summary(group, 'primary')
    if not group:
        return
    delays = [(t.target-t.day).days for t in group]
    print('lag days min median max, crossing from <=2007', min(delays), median(delays),
          max(delays), sum(t.day.year < 2008 <= t.target.year for t in group))
    print('B today / later calls, forecasts with unknown control, wins ties losses',
          sum(t.today_n for t in group), sum(t.later_n for t in group),
          sum(t.shared_unknown > 0 for t in group), sum(delta(t)>0 for t in group),
          sum(delta(t)==0 for t in group), sum(delta(t)<0 for t in group))
    for label in group[0].predictions:
        mse = sum(w*(t.predictions[label]-t.actual)**2 for w,t in zip(weights(group),group))
        var = sum(w*t.actual*(1-t.actual) for w,t in zip(weights(group),group))
        print(label, 'MSE Brier', round(mse, 8), round(mse+var, 8))
    for field in ('target', 'day', 'b', 'unit'):
        for key in sorted({getattr(t, field) for t in group}):
            keep = [t for t in group if getattr(t, field) == key]
            rest = [t for t in group if getattr(t, field) != key]
            print(field, key, len(keep), 'saving', gain(keep), 'without', gain(rest))
    print('shift upper tail', null(group, calls))
    for name, subset in [
        ('short', [t for t in group if (t.target-t.day).days <= 30]),
        ('later issue', [t for t in group if t.day.year >= 2008]),
    ]:
        if subset:
            summary(subset, name)
            print('MSE', {label: round(sum(w*(t.predictions[label]-t.actual)**2
                                           for w, t in zip(weights(subset), subset)), 8)
                          for label in subset[0].predictions})
    summary([t for t in group if min(t.today_n, t.later_n) >= 3], 'three')
    if details:
        print('unit B from to n later_n actual C F ambient P repeat saving A:n unknown')
        for t in group:
            print(t.unit, t.b, t.day, t.target, t.today_n, t.later_n,
                  *(round(x, 8) for x in [t.actual, *t.predictions.values(), delta(t)]),
                  ','.join(f'{a}:{len(part)}' for a, part in t.partners.items()),
                  t.shared_unknown)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    known, anonymous = load(args.folder)
    for tolerance in (0, 2000):
        valid = clean(known, tolerance)
        print('tolerance us', tolerance, 'removed', len(known)-len(valid))
        tests = trials(valid, anonymous)
        for late in (False, True):
            group = [t for t in tests if (t.target.year >= 2008) == late]
            print('later' if late else 'development')
            if tolerance:
                summary(group, 'approximate')
            else:
                report(group, valid, args.details)
