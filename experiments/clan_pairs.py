"""Keep or swap clan labels between years with type, count and area controlled."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

SOURCE = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


class Call(NamedTuple):
    line: int
    day: date
    group: str
    shape: tuple
    repeat: bool


class Test(NamedTuple):
    batch: tuple
    clans: tuple
    label: tuple
    cells: tuple
    kept: D
    swapped: D
    midpoint: D


def load(path, coarse=False):
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('Use S02 version 2, original bytes')
    cells, counts, seen, years = defaultdict(list), Counter(), set(), {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            counts['rows'] += 1
            if len(r['date']) != 10 or r['date'][:4] != r['year']:
                counts['date'] += 1
                continue
            day = date.fromisoformat(r['date'])
            year, clan, n = day.year, r['clan_name'], int(r['nclicks'])
            if clan in ('', '#N/A') or (not coarse and r['coda_type'] in ('', '#N/A')):
                counts['unclassified'] += 1
                continue
            if n < 4:
                counts['short'] += 1
                continue
            gaps = tuple(D(r[f'ICI{k}'] or '0') for k in range(1, n))
            if any(not x.is_finite() or x <= 0 for x in gaps):
                counts['gaps'] += 1
                continue
            if coarse:
                if gaps.count(max(gaps)) > 1:
                    counts['tied peak'] += 1
                    continue
                label = str(1 + gaps.index(max(gaps)))
            else:
                label = r['coda_type']
            group = r['grpvar']
            if years.setdefault(group, year) != year:
                raise ValueError('A repertoire crosses years')
            repeat = (day, gaps) in seen
            seen.add((day, gaps))
            counts['repeat' if repeat else 'retained'] += 1
            key = (r['loc'], year, clan, label, n)
            total = sum(gaps)
            cells[key].append(Call(i, day, group, tuple(x/total for x in gaps), repeat))
    print(dict(counts), 'areas', len({k[0] for k in cells}), 'cells', len(cells))
    return cells


def center(vectors):
    return tuple(mean(v) for v in zip(*vectors))


def loss(a, b):
    return sum((u-v)**2 for u, v in zip(a, b))


def tests(cells, mode):
    pool, profiles, sources = defaultdict(dict), {}, {}
    for key, calls in cells.items():
        area, year, clan, kind, n = key
        rows = [r for r in calls if mode == 'all' or not r.repeat]
        dates = defaultdict(list)
        for r in rows:
            dates[r.day].append(r.shape)
        if len(rows) < 2 or (mode in ('two-days', 'different-days') and len(dates) < 2):
            continue
        sources[key] = rows
        profiles[key] = center([center(v) for v in dates.values()])
        pool[area, year, kind, n][clan] = key
    by_pair = defaultdict(list)
    for (area, year, kind, n), roster in pool.items():
        for a, b in combinations(sorted(roster), 2):
            by_pair[a, b, kind, n].append((year, area, roster[a], roster[b]))
    out = []
    for (a, b, kind, n), entries in sorted(by_pair.items()):
        for (u, site, i, j), (v, other, k, m) in combinations(sorted(entries), 2):
            if u == v or (site != other) != mode.startswith('different'):
                continue
            x, y, p, q = (profiles[h] for h in (i, j, k, m))
            kept = (loss(x, p) + loss(y, q))/2
            swapped = (loss(x, q) + loss(y, p))/2
            mid = center([x, y])
            pooled = (loss(mid, p) + loss(mid, q))/2
            out.append(Test((u, v, site, other), (a, b), (kind, n), (i, j, k, m),
                            kept, swapped, pooled))
    return out, sources


def average(group):
    # The caller pools one area/year pair at a time before the final mean.
    by_clans = defaultdict(list)
    for t in group:
        by_clans[t.clans].append((t.kept, t.swapped, t.midpoint))
    return center([center(values) for values in by_clans.values()])


def aggregate(tests, show=False):
    blocks = defaultdict(list)
    for t in tests:
        blocks[t.batch].append(t)
    values = []
    for key, group in sorted(blocks.items()):
        a, b, c = average(group)
        values.append((a, b, c))
        if show:
            print('block', *key, 'tests', len(group), 'clan pairs', len({t.clans for t in group}),
                  'kept/swapped/midpoint', float(a), float(b), float(c))
    if values:
        a, b, c = center(values)
        print('tests', len(tests), 'blocks', len(values), 'won', sum(x < y for x, y, _ in values),
              'kept/swapped/midpoint', float(a), float(b), float(c),
              'gains %', *[float(100*(z-a)/z) if z else None for z in (b, c)])
    else:
        print('no comparisons')


def run(cells, mode, details):
    tests_run, sources = tests(cells, mode)
    used = {k for t in tests_run for k in t.cells}
    rows = [r for k in used for r in sources[k]]
    print(mode, 'eligible cells', len(sources), 'used', len(used), 'rows', len(rows),
          'clicks', sum(len(r.shape)+1 for r in rows), 'days', len({r.day for r in rows}),
          'groups', len({r.group for r in rows}), 'types', len({t.label for t in tests_run}),
          'clan pairs', len({t.clans for t in tests_run}), 'wins ties losses',
          sum(t.kept < t.swapped for t in tests_run), sum(t.kept == t.swapped for t in tests_run),
          sum(t.kept > t.swapped for t in tests_run))
    if details:
        for t in tests_run:
            print('test', mode, *t.batch, *t.clans, *t.label,
                  float(t.kept), float(t.swapped), float(t.midpoint),
                  *[','.join(str(c.line) for c in sources[k]) for k in t.cells])
    aggregate(tests_run, True)
    if mode == 'different':
        print('outside GAL', end=' ')
        aggregate([t for t in tests_run if 'GAL' not in t.batch[2:]])
    if mode in ('primary', 'different'):
        for year in sorted({y for t in tests_run for y in t.batch[:2]}):
            print('without', year, end=' ')
            aggregate([t for t in tests_run if year not in t.batch[:2]])
    if mode == 'primary':
        blocks = sorted({t.batch[:2] for t in tests_run})
        disjoint = [g for size in range(1, len(blocks)+1) for g in combinations(blocks, size)
                    if len({year for pair in g for year in pair}) == 2*size]
        print('max disjoint', max(disjoint, key=len))
        for clan in sorted({c for t in tests_run for c in t.clans}):
            print('without', clan, end=' ')
            aggregate([t for t in tests_run if clan not in t.clans])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pacific', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    cells = load(args.pacific)
    for mode in ('primary', 'two-days', 'all', 'different', 'different-days'):
        run(cells, mode, args.details)
    run(load(args.pacific, coarse=True), 'coarse', args.details)
