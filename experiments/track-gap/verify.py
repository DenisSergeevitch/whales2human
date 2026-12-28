"""Independent read of the T-3784 plan. Only shared dependencies are the two tables and NumPy."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from math import hypot, isfinite, pi, radians, sin, sqrt
from pathlib import Path
import sys

import numpy as np

TEST = set('ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532'.split())
SOURCES = {
    'depth-ahead/whales.csv': '4c17c14a7f835bb3008052a7bd0ced765f260ff8ef76554c88cd5bb428d6ecd2',
    'lander-moved/tables/whales.csv': '00243be18d901d27cc2f64eca07a049083a0fe1d3c68417bc394cd5d17593e64',
}


@dataclass(frozen=True)
class Track:
    dep: str
    stamp: str
    depth: float
    r: float
    az: float
    start: float
    end: float
    day: str
    ordinal: int


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Wrong release')
    rows, invalid, shifted = [], 0, 0
    with path.open(newline='') as f:
        for q in csv.DictReader(f):
            if q['deployment'] not in TEST:
                continue
            try:
                stamp = datetime.strptime(q['file'], '%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc)
                t = stamp.timestamp()
                v = [float(q[k]) for k in ('depth', 'range', 'bearing', 'first', 'last')]
                z, r, az, a, b = v
                if r < 0 or a > b or not all(map(isfinite, v)):
                    raise ValueError
            except (TypeError, ValueError):
                invalid += 1
                continue
            first = datetime.fromtimestamp(t+a, timezone.utc)
            shifted += first.date() != stamp.date()
            date = first if '--first-date' in sys.argv else stamp
            rows.append(Track(q['deployment'], q['file'], z, r, radians(az), t+a, t+b,
                              q['deployment']+date.strftime('%Y%m%d'), date.toordinal()))
    print('Test rows', len(rows), 'rejected', invalid, 'start changes file date', shifted)
    return rows


def distance(a, b):
    return hypot(a.r-b.r, 2*sqrt(a.r*b.r)*sin((a.az-b.az)/2))


def original(rows, groups):
    for ids in groups.values():
        order = sorted(ids, key=lambda i: rows[i].start)
        times = [rows[j].start for j in order]
        for i in ids:
            first, last = (bisect_left(times, rows[i].end+t) for t in (60, 2700))
            for j in order[first:last]:
                gap = rows[j].start-rows[i].end
                d = distance(rows[i], rows[j])
                if d > 2.5*gap + 300:
                    yield i, j, gap, d


def bound(length, radius):
    if length >= radius:
        return 2*length
    # Half-angle identity.
    return length*sqrt(2/(1+sqrt(1-(length/radius)**2)))


def screen(a, b, gap, d, mode):
    v = 5 if mode == 'fast' else 2.5
    u = v if mode == 'no_sound' else 1500*v/(1500-v)
    if mode == 'radial':
        return abs(a.r-b.r) > u*(b.end-a.start+1) + 301
    total = u*(gap+1) + {'exact': 0, 'large': 1000}.get(mode, 300)
    for q in (a, b):
        length = u*(q.end-q.start+1)
        total += 2*length if mode == 'universal' else bound(length, q.r-.5)
        total += .5 + 2*q.r*sin(pi/7200)
    return d > total


def residual(y, design):
    q, r = np.linalg.qr(np.column_stack(design))
    if np.linalg.matrix_rank(r) != len(design):
        raise ValueError('Rank-deficient design')
    return y - q @ (q.T @ y)


def depths(rows, groups):
    plain = np.empty(len(rows))
    adjusted = np.full(len(rows), np.nan)
    for ids in groups.values():
        times = np.array([rows[i].start for i in ids])
        r = np.array([rows[i].r for i in ids])
        t = times % 86400 * (pi/43200)
        a = np.array([rows[i].az for i in ids])
        one = np.ones(len(ids))
        z = residual(np.array([rows[i].depth for i in ids]),
                     [one, r/1000, (r/1000)**2, np.sin(a), np.cos(a)])
        plain[ids] = z / np.std(z)
        rem = residual(plain[ids], [one, np.sin(t), np.cos(t), np.cos(2*t), np.sin(2*t)])
        dates = np.array([rows[i].ordinal for i in ids])
        for j, i in enumerate(ids):
            d2 = (r-r[j])**2 + 4*r*r[j]*np.sin((a-a[j])/2)**2
            near = (d2 < 700**2) & (abs(dates-dates[j]) >= 3)
            if near.sum() >= 3:
                adjusted[i] = rem[j] - np.mean(rem[near])
    return plain, adjusted


def calculate(rows, pairs, z, drop, days, draws):
    former = defaultdict(list)
    for i, j, _, _ in pairs:
        if (not drop or rows[j].day not in {'ble50820180910', 'ble50820180911'}) and isfinite(z[i]+z[j]):
            former[j].append(i)
    daily = np.zeros((len(days), 3))
    for j, partners in former.items():
        x, y = z[partners], z[j]
        daily[days[rows[j].day]] += [np.mean(x)*y, (np.mean(x*x)+y*y)/2, 1]
    num, den, n = daily.sum(axis=0)
    if den == 0:
        print('Missing')
        return
    top, bottom = daily[draws, :2].sum(axis=1).T
    ok = bottom > 0
    boot = top[ok]/bottom[ok]
    lo, hi = np.quantile(boot, [.025, .975], method='linear') if len(boot) else [np.nan, np.nan]
    print(sum(map(len, former.values())), int(n), np.count_nonzero(daily[:, 2]),
          f'{num/den:+.9f} [{lo:+.9f},{hi:+.9f}] undefined {sum(~ok)}')
    if not drop:
        omit = [(num-a)/(den-b) for a, b, w in daily if w and den > b]
        if omit:
            i = daily[:, 2].argmax()
            print('  Top', sorted(days)[i], int(daily[i, 2]), 'omit', round(min(omit), 8), round(max(omit), 8))


def check(rows):
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row.dep].append(i)
    pairs = list(original(rows, groups))
    assert (len(pairs), len({j for i, j, gap, d in pairs})) == (3081, 634)
    days = {day: i for i, day in enumerate(sorted({rows[j].day for i, j, g, d in pairs}))}
    draws = np.random.default_rng(0).integers(0, len(days), (4000, len(days)))
    z, adjusted = depths(rows, groups)
    for mode in ['original', 'primary', 'universal', 'radial', 'fast', 'exact', 'large', 'no_sound']:
        keep = [(i, j, gap, d) for i, j, gap, d in pairs
                if mode == 'original' or screen(rows[i], rows[j], gap, d, mode)]
        print(mode, 'same/other by short/long', [sum((rows[i].stamp == rows[j].stamp) == same
              and (g < 720) == short for i, j, g, _ in keep) for same in (1, 0) for short in (1, 0)])
        calculate(rows, keep, z, False, days, draws)
        calculate(rows, keep, z, True, days, draws)
        calculate(rows, keep, adjusted, False, days, draws)
        if mode in ('original', 'primary'):
            for same in (True, False):
                sub = [q for q in keep if (rows[q[0]].stamp == rows[q[1]].stamp) == same]
                print('Same file', same)
                calculate(rows, sub, z, False, days, draws)
            for short in (True, False):
                sub = [q for q in keep if (q[2] < 720) == short]
                print('Short gap', short)
                calculate(rows, sub, z, False, days, draws)


if __name__ == '__main__':
    folders = [x for x in sys.argv[1:] if x != '--first-date']
    base = Path(folders[0]) if folders else Path(__file__).resolve().parents[1]
    print('Day convention', 'first click (post hoc)' if '--first-date' in sys.argv else 'file')
    a, b = [read(base/k, v) for k, v in SOURCES.items()]
    same = Counter(a) == Counter(b)
    print('Same test multiset', same)
    check(a)
    if not same:
        check(b)
