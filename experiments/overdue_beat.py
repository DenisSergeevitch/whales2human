"""Local-clock timing study. See overdue-beat-plan.md. Output is private.

All decisions use rational milliseconds. Absolute errors are converted to
floats only for reporting. CSV row numbers count the header as one.
"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path
from statistics import mean


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DATES = dict(sw106a='2014-04-16', sw114b='2014-04-24', sw119a='2014-04-29',
             sw061b='2015-03-02', sw078a='2015-03-19', sw085a='2015-03-26',
             sw090a='2015-03-31', sw103a='2016-04-12')
# Suspected tag releases in seconds, copied from experiments/dive.py.
FLAGS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
             sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
GRIDS = dict(beat=(1, 0), half=(1, F(1, 2)), short=(F(4, 5), 0), long=(F(6, 5), 0))


@dataclass(frozen=True)
class Row:
    line: int
    role: int
    marks: tuple


def load(path, digest, margin):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Input checksum mismatch: ' + path.name)
    later = digest == S19A
    tags = {u[:5]: u for u in DATES if (u == 'sw103a') == later}
    groups, other, audit = defaultdict(list), defaultdict(list), defaultdict(Counter)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row['REC']
            tag = rec[:6]
            view = tags.get(tag[:5])
            if not view or (later and tag != view):
                continue
            n, role = int(row['nClicks']), int(row['Whale'])
            if later and (row['Tag'] != tag or row['Date'] != '12-04-2016'
                          or (F(row['Focal']) == 1) != (role == 1)):
                raise ValueError(f'Inconsistent metadata on line {line}')
            gaps = tuple(F(row[f'ICI{i}'])*1000 for i in range(1, n))
            t = F(row['TsTo'])*1000
            if n < 1 or t < 0 or any(g <= 0 for g in gaps):
                raise ValueError(f'Invalid mark on line {line}')
            a = audit[tag]
            a.update(rows=1, clicks=n)
            if tag in FLAGS and t+sum(gaps) >= (FLAGS[tag]-margin)*1000:
                a.update(cut=1, cut_clicks=n)
                continue
            if tag == view:
                groups[rec].append(Row(line, role, tuple(accumulate(gaps, initial=t))))
                a.update(kept=1, kept_clicks=n)
            elif role == 1:
                other[view, n].append(gaps)
    if {rec[:6] for rec in groups} != set(tags.values()):
        raise ValueError('Missing deployment')
    disputed = set()
    for rec, rows in groups.items():
        tag = rec[:6]
        audit[tag]['recs'] += 1
        for r in rows:
            if r.role != 1:
                continue
            gaps = [y-x for x, y in zip(r.marks, r.marks[1:])]
            if any(all(abs(x-y) < 2 for x, y in zip(gaps, match))
                   for match in other[tag, len(r.marks)]):
                disputed.add(r.line)
                audit[tag]['disputed'] += 1
    return groups, disputed, audit


def regular(a, b):
    return 30 <= min(a, b) and max(a, b) <= 300 and 5*max(a, b) <= 6*min(a, b)


def ordinary(delta, p):
    return 3*p <= 4*delta <= 5*p


def doubled(delta, p):
    return 7*p <= 4*delta <= 9*p


def pattern(r, i, p, events, count, holes, rec):
    """Retrospective diagnostics. Never used to decide who qualifies."""
    z = r.marks
    if i+1 == len(z):
        count['end'] += 1
        return 'end'
    t = z[i]
    gap = z[i+1]-t
    count['last_gap_hits'] += ordinary(gap, t-z[i-1])
    count['left_band'] += 5*p <= 4*gap < 7*p
    count['right_band'] += 9*p < 4*gap <= 11*p
    if ordinary(gap, p):
        count['timely'] += 1
        if i+2 < len(z):
            count['hide'] += 1
            found = doubled(z[i+2]-t, p)
            count['recovered'] += found
            count['hide_with_followup'] += i+3 < len(z)
            count['recovered_normal'] += (found and i+3 < len(z)
                                          and ordinary(z[i+3]-z[i+2], p))
        return 'timely'
    if 4*gap < 3*p:
        count['early'] += 1
        return 'early'
    count['late'] += 1
    if not doubled(gap, p):
        return 'late'
    normal = i+2 < len(z) and ordinary(z[i+2]-z[i+1], p)
    count['double'] += 1
    count['double_normal'] += normal
    others = [(u, s.line, j+1) for u, s, j in events if s.role != r.role and t < u < z[i+1]]
    window = [(line, j) for u, line, j in others if ordinary(u-t, p)]
    after = [(line, j) for u, line, j in others if 4*(u-t) > 5*p]
    holes.append(dict(rec=rec, a=r.line, k=i+1, period=p, ratio=gap/p, normal=normal,
                      in_window=window, after=after))
    return 'double_normal' if normal else 'double'


def candidates(rec, rows, disputed, c, holes):
    """At each deadline take the last other-role mark, never a replacement."""
    events = sorted(((u, r, j) for r in rows for j, u in enumerate(r.marks)),
                    key=lambda e: (e[0], e[1].line))
    times = [e[0] for e in events]
    for a in rows:
        z = a.marks
        for i in range(2, len(z)):
            c['prefixes'] += 1
            t = z[i]
            if not regular(t-z[i-1], z[i-1]-z[i-2]):
                c['irregular'] += 1
                continue
            if a.line in disputed:
                c['disputed_a'] += 1
                continue
            c['regular'] += 1
            p = (t-z[i-2])/2
            d = t+5*p/4
            label = pattern(a, i, p, events, c, holes, rec)
            last = bisect_right(z, d)-1
            if last > i and z[i+1]-t < 3*p/4:
                c['too_early'] += 1
                continue
            if last > i+1:
                c['extra_a'] += 1
                continue
            lo, hi = bisect_left(times, z[i-2]), bisect_right(times, d)
            local = events[lo:hi]
            if any(r.role == a.role and r != a for _, r, _ in local):
                c['competing_a'] += 1
                continue
            latest = next((events[m] for m in range(hi-1, -1, -1)
                           if events[m][1].role != a.role), None)
            if latest is None:
                c['no_b'] += 1
                continue
            b, row, j = latest
            if (a.role == 1) == (row.role == 1):
                c['roles'] += 1
            elif bisect_right(times, b)-bisect_left(times, b) > 1:
                c['tie'] += 1
            elif row.line in disputed:
                c['disputed_b'] += 1
            elif any(r != a and r != row for _, r, _ in local):
                c['third'] += 1
            elif j < 1:
                c['first_b'] += 1
            elif not 30 <= (q := b-row.marks[j-1]) <= 300:
                c['pace_b'] += 1
            elif b+q < d+p/8:
                c['expired'] += 1
            else:
                yield (d, a.line, i+1), (row.line, j+1), (a, row, t, p, b+q, last == i, label)


def nearest(t, period, x):
    left = t + ((x-t)//period)*period
    return left if x-left <= period/2 else left+period


def cases(rec, rows, disputed, c, holes):
    seen = set()
    for (d, line, k), key, data in sorted(candidates(rec, rows, disputed, c, holes)):
        if key in seen:
            c['repeat'] += 1
            continue
        seen.add(key)
        a, row, t, p, x, over, label = data
        j = key[1]
        y = row.marks[j] if j < len(row.marks) else None
        c['decisions'] += 1
        c['unscored' if y is None else 'scored'] += 1
        grid = {name: nearest(t+offset*p, scale*p, x)
                for name, (scale, offset) in GRIDS.items()}
        pred = {name: max(d, x+(g-x)/4) for name, g in grid.items()}
        close = any(abs(u-v) <= 2 for u in a.marks for v in row.marks)
        yield dict(day=DATES[rec[:6]], rec=rec, a=line, k=k, b=row.line, j=j, overdue=over,
                   kind=label, close=close, p=p, deadline=d, own=x, guesses=pred, y=y,
                   planted=grid['beat'] if grid['beat'] >= d else grid['beat']+p)


def errors(r, name='beat', plant=None):
    y = r['y']
    if plant:
        y = r['planted'] if plant == 'all' or r['overdue'] else r['own']
    own, both = abs(y-r['own']), abs(y-r['guesses'][name])
    return own, both, both if r['overdue'] else own


def scores(rows, name='beat', plant=None):
    if not rows:
        return {}
    own, both, repair = map(mean, zip(*(errors(r, name, plant) for r in rows)))
    return dict(n=len(rows), overdue=sum(r['overdue'] for r in rows),
                own=own, always=both, repair=repair, phase_gain=own-both,
                repair_gain=own-repair, vs_always=both-repair)


def byday(rows, name='beat', plant=None):
    groups = defaultdict(list)
    for r in rows:
        groups[r['day']].append(r)
    return {d: scores(rs, name, plant) for d, rs in sorted(groups.items())}


def equal(days):
    if not days:
        return {}
    return {key: mean(d[key] for d in days.values())
            for key in next(iter(days.values())) if key not in ('n', 'overdue')}


def stats(rows, name='beat', plant=None):
    days = byday(rows, name, plant)
    return dict(n=len(rows), dates=len(days), pooled=scores(rows, name, plant), equal=equal(days))


def flips(values):
    observed = sum(values)
    hits = sum(sum(a*b for a, b in zip(values, signs)) >= observed
               for signs in product((-1, 1), repeat=len(values)))
    return dict(hits=hits, total=2**len(values), tail=hits/2**len(values))


def report(trials):
    timed = [r for r in trials if r['y'] is not None]
    out = dict(cells=Counter(('overdue' if r['overdue'] else 'timely')
                             + ('_missing' if r['y'] is None else '_scored') for r in trials))
    if not timed:
        return out
    days = byday(timed)
    recs = Counter(r['rec'] for r in timed)
    largest = max(sorted(recs), key=recs.get)
    tests = dict(no_close=lambda r: not r['close'], late50=lambda r: r['y']-r['deadline'] >= 50,
                 drop_largest=lambda r: r['rec'] != largest, overdue=lambda r: r['overdue'],
                 timely=lambda r: not r['overdue'], ends=lambda r: r['kind'] == 'end',
                 delayed=lambda r: r['overdue'] and r['kind'] != 'end',
                 double_normal=lambda r: r['kind'] == 'double_normal')
    tests.update({f'k{k}': lambda r, k=k: min(6, r['k']) == k for k in range(3, 7)})
    return dict(**out, days=days, grids={g: stats(timed, g) for g in GRIDS},
                omit={d: equal({u: s for u, s in days.items() if u != d}) for d in days},
                largest=largest, recs=len(recs), pairs=len({(r['a'], r['b']) for r in timed}),
                a_rows=len({r['a'] for r in timed}), b_rows=len({r['b'] for r in timed}),
                flips={k: flips([d[k] for d in days.values()])
                       for k in ('phase_gain', 'repair_gain', 'vs_always')},
                checks={k: stats([r for r in timed if keep(r)]) for k, keep in tests.items()},
                positive={v: stats(timed, plant=v) for v in ('all', 'repair')})


def panel(path, digest, margin=30):
    groups, disputed, audit = load(path, digest, margin)
    daily, trials, holes = defaultdict(Counter), [], []
    for rec, rows in sorted(groups.items()):
        trials.extend(cases(rec, rows, disputed, daily[DATES[rec[:6]]], holes))
    return dict(tags=audit, coverage=daily, total=sum(daily.values(), Counter()),
                results=report(trials), holes=holes, trials=trials)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    data = dict(s01=panel(args.s01, S01), s19a=panel(args.s19a, S19A),
                no_margin=panel(args.s01, S01, 0))
    print(json.dumps(data, default=float, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
