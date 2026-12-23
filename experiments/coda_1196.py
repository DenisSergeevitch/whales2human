"""Changing the denominator of T-1120. All internal times are integer ms."""
from bisect import bisect_right
from collections import Counter
from math import isfinite
from pathlib import Path
from typing import NamedTuple
import runpy
import sys


class Warning(NamedTuple):
    tag: str
    s: int
    row: int
    age: int
    pitch: int
    status: str
    direct: int
    full: int
    including_wait: int
    from15: int
    from53: int
    by_A_end: int


def switch_by(track, i, limit, horizon):
    """Return −1 for unresolved, 0 for absent and 1 for a recorded switch."""
    end = track[i].end
    if end > min(horizon, limit):
        return -1 if limit < horizon else 0
    if i+1 < len(track) and track[i+1].start <= limit:
        nxt = track[i+1]
        return int(nxt.label == 'BUZZ' and nxt.start <= end+1000)
    return 0 if end+1000 <= limit else -1


def warnings(api, data, day, shift):
    start, stop, _, delay = api['SCHEDULE'][day]
    lo, hi = start*1000, stop*1000
    tags = {day+'a': data[day+'a'],
            day+'b': [m._replace(start=m.start+shift*1000, end=m.end+shift*1000)
                      for m in data[day+'b']]}
    rows = []
    for a, b in (tuple(tags), tuple(reversed(tags))):
        B = tags[b]
        starts = [r.start for r in B]
        for first in tags[a]:
            if first.label != 'RC':
                continue
            # Unique multiple of 15 s for which end falls in (s,s+15].
            s = (first.end-1)//15000*15000
            if s < lo or s+15000 > hi:
                continue
            i = bisect_right(starts, s)-1
            if i < 0:
                continue
            second = B[i]
            if not all(r.start >= lo and r.start+5000 <= s < r.end and r.label == 'RC'
                       and isfinite(r.pitch) and isfinite(r.depth) for r in (first, second)):
                continue
            t = s + (15+delay)*1000
            status = ('outside' if t > hi else 'early' if second.end <= t else
                      'censored' if t+91000 > hi else 'kept')
            any_time = switch_by(B, i, hi, t+90000)
            direct = 0 if second.end <= t else any_time
            full = int(t < second.end <= t+90000 and api['switch'](B, i))
            if direct >= 0:
                assert full == direct
            if status == 'censored':
                print('edge', shift, b, second.row, 'time left ms', hi-t,
                      'slack beyond adjacency ms', hi-second.end-1000, 'direct', direct)
            sign = int(second.pitch > 0) - int(second.pitch < 0)
            # Post hoc. Both schedules use identical offsets and a 90 s horizon.
            fixed = [switch_by(B, i, hi, s+lag+90000) if second.end > s+lag else 0
                     for lag in (15000, 53000)]
            rows.append(Warning(b, s, second.row, s-second.start, sign, status,
                                direct, full, any_time, *fixed,
                                int(any_time == 1 and second.end <= first.end)))
    # Compare all complete warning labels against the published calculation.
    original = [r for r in api['collect'](data, day, shift, 0) if r.cue]
    assert sorted((r.tag, r.s, r.row, r.direct) for r in rows if r.status == 'kept') == sorted(
        (r.b, r.s, r.brow, int(r.event == 'direct')) for r in original)
    return sorted(rows)


def age(r):
    return int(r.age >= 15000) + int(r.age >= 30000)


def rates(rows):
    """Survivors, loose low/high, refined low/high, full, arbitrary high, earlier low/high."""
    n = len(rows)
    complete = [r for r in rows if r.status == 'kept']
    known = sum(r.direct for r in complete)
    unresolved = sum(r.status in ('censored', 'outside') for r in rows)
    return (known/len(complete) if complete else float('nan'),
            known/n, (known+unresolved)/n,
            sum(r.direct == 1 for r in rows)/n, sum(r.direct != 0 for r in rows)/n,
            sum(r.full for r in rows)/n, (known+n-len(complete))/n,
            sum(r.including_wait == 1 for r in rows)/n, sum(r.including_wait != 0 for r in rows)/n)


def fmt(values):
    return ' '.join(f'{100*v:.6f}' for v in values)


def contrast(label, groups, weights=None):
    pair = []
    for rows in groups:
        p = rates(rows)
        if weights:
            cells = [[r for r in rows if age(r) == k] for k in range(3)]
            if not all(any(r.status == 'kept' for r in cell) for cell in cells):
                print('unsupported', label, rows[0].tag[:3])
                return
            p = [sum(weights[i]*v for i,v in enumerate(column))/weights.total()
                 for column in zip(*(rates(g) for g in cells))]
        pair.append(p)
        print('rates', label, rows[0].tag[:3], len(rows), fmt(p))
    x, y = pair
    print('difference', label, fmt([x[0]-y[0], x[1]-y[2], x[2]-y[1],
                                    x[3]-y[4], x[4]-y[3], x[5]-y[5],
                                    x[1]-y[6], x[6]-y[1], x[7]-y[8], x[8]-y[7]]))


def summary(day, rows):
    parts = [('all', rows)]
    for k in range(3):
        parts.append(('age'+str(k), [r for r in rows if age(r)==k]))
    for k in (-1, 0, 1):
        parts.append(('pitch'+str(k), [r for r in rows if r.pitch==k]))
    for key, group in parts:
        c = Counter(r.status for r in group)
        print('counts', day, key, len(group), c['early'], c['outside'], c['censored'],
              c['kept'], sum(r.direct==1 and r.status=='kept' for r in group),
              sum(r.including_wait==1 and r.status=='early' for r in group))
    retained = {r.row for r in rows if r.status=='kept'}
    early = {r.row for r in rows if r.status=='early'}
    print('trains', day, len({r.row for r in rows}), len(retained), len(early & retained),
          len({r.row for r in rows if r.status=='kept' and r.direct==1}))
    print('by-A-end', day, sum(r.by_A_end for r in rows))


def fixed_windows(label, groups):
    for field in ('from15', 'from53'):
        bounds = []
        for rows in groups:
            v = [getattr(r, field) for r in rows]
            lo, hi = v.count(1), len(rows)-v.count(0)
            print('fixed-counts', label, field, rows[0].tag[:3], lo, hi, len(rows))
            bounds.append((lo/len(v), hi/len(v)))
        (a,b),(c,d) = bounds
        print('fixed', label, field, fmt([a-d,b-c]))


def run(api, data):
    for shift in (0, -2, 2):
        groups = [warnings(api, data, day, shift) for day in ('182', '186')]
        for rows in groups:
            for r in rows:
                print('case', shift, *r)
        if shift == 0:
            weights = Counter(age(r) for group in groups for r in group)
            print('pooled', *(weights[k] for k in range(3)))
            for day, rows in zip(('182', '186'), groups):
                summary(day, rows)
            for i in range(3):
                contrast('age'+str(i), [[r for r in group if age(r)==i] for group in groups])
            for suffix in ('a', 'b'):
                contrast('B'+suffix, [[r for r in group if r.tag[-1]==suffix] for group in groups])
        selected = []
        for rows in groups:
            earliest = {}
            for r in rows:
                earliest.setdefault((r.tag, r.row), r)
            selected.append(list(earliest.values()))
        for key, sample in [('all', groups), ('first', selected)]:
            contrast(key+str(shift), sample)
            contrast(key+'-age'+str(shift), sample, weights)
            fixed_windows(key+str(shift), sample)


if __name__ == '__main__':
    api = runpy.run_path(sys.argv[2])
    run(api, api['read'](Path(sys.argv[1])))
