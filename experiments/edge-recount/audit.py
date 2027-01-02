"""Audit five related calculations and bound the longest-gap excess.

Usage: python -I audit.py PACIFIC MEDITERRANEAN DOMINICA RETAGGED PAIRS
All arguments are local paths. No downloads or exports of individual records.
"""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, product
from math import log
from pathlib import Path
from statistics import fmean
from typing import NamedTuple
import csv
import hashlib
import sys
from importlib.util import module_from_spec,spec_from_file_location


spec = spec_from_file_location('screens',Path(__file__).with_name('screens.py'))
quality = module_from_spec(spec)
spec.loader.exec_module(quality)

import numpy as np


DIGESTS = {
    'S02': '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M': '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
    'S01': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'pairs': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
}


class Call(NamedTuple):
    day: str
    group: str
    kind: str
    gaps: tuple[Decimal, ...]
    alt: str = ''


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, raw in enumerate(csv.DictReader(stream), 2):
            yield i, {k: v.strip() for k, v in raw.items()}


def label(record):
    a, b, y = map(int, record['Date'].replace('-', '/').split('/'))
    return date(y, b, a).isoformat()


def vector(record, count):
    size = int(float(record[count])) - 1
    if size < 2:
        return ()
    raw = [record.get(f'ICI{j}', '') for j in range(1, size + 1)]
    if any(v in ('', 'NA', '#N/A') for v in raw):
        return ()
    x = tuple(map(Decimal, raw))
    return x if all(t.is_finite() and t > 0 for t in x) else ()


def excluded(day, source, r, gaps, copied):
    if len(day) != 10 or ('year' in r and int(day[:4]) != int(r['year'])):
        return 'date'
    if min(gaps) < Decimal('0.015'):
        return 'tiny'
    if copied:
        return 'copy'
    if source == 'S01' and day == quality.excluded:
        return 'missing-marks-day'
    if source == 'S02' and quality.first_month <= day[:7] <= quality.last_month:
        if all(abs((v*1000).remainder_near(5)) < Decimal('0.051') for v in gaps):
            return 'coarse'
    return ''


def real_tables(paths):
    """Build the replay and screened samples separately. Never join oceans."""
    replay, screened = defaultdict(list), defaultdict(list)
    dates = {}
    copies = {int(r['click_twice']) if r['click_twice'] else
              max(int(r['line']), int(r['other_line']))
              for _, r in rows(paths['pairs']) if r['table'] == 'DominicaCodas'}
    med_map, wrong_days = {}, set()
    for source in ('S02', 'S782M', 'S01'):
        counts = Counter()
        for i, r in rows(paths[source]):
            counts['raw'] += 1
            if source == 'S02':
                day = old = r['date']
                group, kind = r['clan_name'], r['coda_type']
                if group in ('', 'NA', '#N/A'):
                    group = r['loc'] or 'UNK'
                copied = False
            elif source == 'S782M':
                if r['codacontam'].lower() != 'clean':
                    counts['other-than-clean'] += 1
                    continue
                month, d, year = map(int, r['date'].split('/'))
                assert (year, month, d) == tuple(int(r[k]) for k in ('year', 'month', 'day'))
                day = date(year, month, d).isoformat()
                old = f'{year:04d}-{d:02d}-{month:02d}'
                med_map[day] = old
                if d > 12:
                    counts['invalid-replay-label'] += 1
                    wrong_days.add(day)
                group, kind = r['loc'] or 'MED', r['codatype']
                copied = int(r['codanum']) in quality.repeats
            else:
                day = old = label(r)
                if r['codaNUM2018']:
                    dates[r['codaNUM2018']] = day
                group, kind = r['Unit'] or 'DOM', r['CodaType']
                copied = i in copies
            gaps = vector(r, 'nClicks' if source == 'S01' else 'nclicks')
            if not gaps:
                counts['gaps'] += 1
                continue
            row = Call(day, group, kind, gaps, r.get('grpvar', group))
            if old and kind:
                replay[source].append(row._replace(day=old))
            reason = excluded(day, source, r, gaps, copied)
            if reason:
                counts[reason] += 1
            else:
                screened[source].append(row)
        counts['screened'] = len(screened[source])
        counts['replay'] = len(replay[source])
        print(source, dict(counts))
    assert len(set(med_map.values())) == len(med_map)
    print('Mediterranean clean dates, invalid labels, distinct replay keys',
          len(med_map), len(wrong_days), len(set(med_map.values())))
    replay['S19A'] = overlapping(paths['S19A'], dates)
    return replay, screened


def overlapping(path, dates):
    """Repeat the old duplicate heuristic for the overlapping table only."""
    pool, modal = [], defaultdict(Counter)
    count = Counter()
    for _, r in rows(path):
        count['raw'] += 1
        tag, kind = r['Tag'], r['guy_coda_type']
        if r['Focal'] not in ('1', '1.0') or not tag or not kind:
            continue
        x = vector(r, 'nClicks')
        if x:
            day = dates.get(r['codaNUM2018'], '')
            pool.append(Call(day, tag, kind, x))
            if day:
                modal[tag][day] += 1
    count['eligible'] = len(pool)
    by_day, matched = defaultdict(list), []
    for call in pool:
        if not call.day and not modal[call.group]:
            count['unknown'] += 1
            continue
        if not call.day:
            count['fallback'] += 1
            call = call._replace(day=max(modal[call.group], key=modal[call.group].get))
        by_day[call.day, len(call.gaps)].append(len(matched))
        matched.append(call)
    remove = set()
    for ids in by_day.values():
        for i, j in combinations(ids, 2):
            a, b = matched[i], matched[j]
            if a.group != b.group and all(abs(float(x)-float(y)) <= .002
                                          for x, y in zip(a.gaps, b.gaps)):
                remove.update((i, j))
    count['copies'] = len(remove)
    count['replay'] = len(matched)-len(remove)
    print('S19A', dict(count))
    return [call for i, call in enumerate(matched) if i not in remove]


def typed(row):
    t = row.kind.lower()
    return t not in ('', 'na', '#n/a', 'noise', 'i') and not t.endswith('-noise')


def cell_value(study, rows, guard):
    m = len(rows[0])
    if study == 4084:
        if len(rows) < (30 if guard == 'G2' else 20):
            return None
        a, b, c, e, f, g = np.quantile([log(sum(x)) for x in rows],
                                       [.125, .25, .375, .625, .75, .875])
        return (g-e+c-a)/(f-b)-1.2331 if f-b > 1e-12 else None
    if m < (3 if study == 4081 else 4) or len(rows) < 10:
        return None
    means = np.mean(rows, axis=0)
    if max(means) / min(means) > (1.3 if guard == 'G2' else 1.5):
        return None
    if study == 4080:
        return fmean(x.index(max(x)) in (0, m-1) for x in rows) - 2/m
    if study == 4081:
        return fmean(log(x[0]/x[1]) for x in rows)
    if study == 4082:
        return fmean(log(x[-1]/x[-2]) for x in rows)
    return fmean(log(x[-2]/x[1]) for x in rows)/(m-3)


def inference(y, seed):
    n = len(y)
    if n <= 16:
        signs = np.array(list(product((-1, 1), repeat=n)), dtype=float)
    else:
        signs = np.random.default_rng(seed).choice([-1., 1.], size=(10000, n))
    hits = np.sum(abs((signs*y).mean(axis=1)) >= abs(y.mean()) - 1e-15)
    p = (hits+(n > 16)) / (len(signs)+(n > 16))
    samples = np.random.default_rng(seed).integers(n, size=(5000, n))
    a, b = np.quantile(y[samples].mean(axis=1), [.025, .975])
    return p, a, b


def gates(tables, scenario):
    print('scenario PR source spec cells days rows mean p positive lower upper exact-floor')
    signs, outcomes = defaultdict(list), {}
    for si, (src, records) in enumerate(tables.items()):
        selected = [r for r in records if scenario == 'A' or typed(r)]
        if scenario != 'A':
            print('type exclusions', scenario, src, len(records)-len(selected),
                  'blank alt', sum(not r.alt for r in selected))
        for gi, guard in enumerate(('P1', 'G1', 'G2')):
            cells = defaultdict(list)
            for r in selected:
                if guard == 'G1' and min(r.gaps) <= Decimal('0.050'):
                    continue
                group = r.alt if scenario == 'B-alt' else r.group
                if group:
                    cells[r.day, group, r.kind, len(r.gaps)].append(list(map(float, r.gaps)))
            for study in range(4080, 4085):
                daily = defaultdict(list)
                used = 0
                for (day, *_), rows_in_cell in cells.items():
                    val = cell_value(study, rows_in_cell, guard)
                    if val is not None:
                        daily[day].append(val)
                        used += len(rows_in_cell)
                prefix = (scenario, study, src, guard, sum(map(len, daily.values())), len(daily), used)
                if not daily:
                    print(*prefix, 'NA')
                    if src != 'S19A':
                        signs[study].append(0)
                    continue
                y = np.array([fmean(daily[d]) for d in sorted(daily)])
                p, lo, hi = inference(y, 202612286 + study-4080 + 100*si + 10*gi)
                floor = 2 ** (1-len(y))
                print(*prefix, f'{y.mean():+.9f}', f'{p:.9f}', sum(y > 0),
                      f'{lo:+.6f}', f'{hi:+.6f}', f'{floor:.4g}')
                outcomes[study, src, guard] = (len(daily), used, y.mean(), p)
                if src != 'S19A':
                    signs[study].append(int(np.sign(y.mean())) if p < .01 else 0)
    for study, entries in signs.items():
        assert len(entries) == 9
        print('gate', scenario, study, 'passes' if abs(sum(entries)) == 9 else 'fails')
    return outcomes

# A score interval with an optional presence indicator.
class Range(NamedTuple):
    required: bool
    lo: Fraction
    hi: Fraction


def envelope(blocks):
    """Mean over all mandatory items and any subset of the others."""
    must = [x for x in blocks if x.required]

    def extreme(upper):
        get = (lambda x: x.hi) if upper else (lambda x: x.lo)
        total = sum(map(get, must), Fraction(0))
        n = len(must)
        options = [total/n] if n else []
        for v in sorted((get(x) for x in blocks if not x.required), reverse=upper):
            n += 1
            total += v
            options.append(total/n)
        return (max if upper else min)(options)

    return Range(bool(must), extreme(False), extreme(True))


def wins(x):
    first = x.index(max(x))
    ties = x.count(max(x))
    edge = (x[0] == max(x)) + (x[-1] == max(x))
    base = Fraction(2, len(x))
    return ((first in (0, len(x)-1)) - base, Fraction(edge, ties)-base,
            (edge == ties)-base, (edge > 0)-base)


def uncertain(x):
    """Change membership and the winning position before averaging."""
    cutoff, ratio = Decimal('.050'), Decimal('1.5')
    delta = Decimal('.0005')
    lo, hi = min(x), max(x)
    if lo+delta <= cutoff or hi-delta > ratio*(lo+delta):
        return None
    required = lo-delta > cutoff and hi+delta <= ratio*(lo-delta)
    margin = max(x[0], x[-1])-max(x[1:-1])
    base = Fraction(2, len(x))
    return Range(required, (margin > 2*delta)-base, (margin >= -2*delta)-base)


def mean(values):
    return sum(values, Fraction(0))/len(values)


def summarize(daily):
    return tuple(map(mean, zip(*(tuple(map(mean, zip(*rows))) for rows in daily.values()))))


def display(values):
    return ' '.join(f'{float(v):+.8f}' for v in values)


def edge(src, rows):
    daily, by_m, bounds = defaultdict(list), defaultdict(lambda: defaultdict(list)), defaultdict(list)
    counts = Counter()
    for r in rows:
        day, x = r.day, r.gaps
        if not 4 <= len(x) <= 9:
            counts['length-excluded'] += 1
            continue
        block = uncertain(x)
        if block:
            bounds[day].append(block)
            counts['mandatory' if block.required else 'optional'] += 1
        else:
            counts['impossible'] += 1
        if min(x) <= Decimal('.050') or max(x) > Decimal('1.5')*min(x):
            continue
        scores = wins(x)
        daily[day].append(scores)
        by_m[len(x)][day].append(scores)
        counts['eligible'] += 1
        counts['ties'] += x.count(max(x)) > 1
        counts['edge-interior ties'] += scores[2] != scores[3]

    print('C', src, 'dates', len(daily), 'years', len({d[:4] for d in daily}), dict(counts))
    if not daily:
        print('inconclusive, no rows')
        return
    print('first fractional least greatest', display(summarize(daily)))
    for m, cells in sorted(by_m.items()):
        print('gaps', m, 'days', len(cells), 'rows', sum(map(len, cells.values())),
              display(summarize(cells)))
    ok = summarize(daily)[2] > 0
    for width in (10, 4):
        groups = {d[:width] for d in daily}
        if len(groups) <= 1:
            print('empty deletion', width)
            ok = False
            continue
        trials = [summarize({d:v for d,v in daily.items() if not d.startswith(label)})
                  for label in sorted(groups)]
        print('drop', 'day' if width == 10 else 'year',
              'min', display(map(min, zip(*trials))), 'max', display(map(max, zip(*trials))))
        ok &= all(row[2] > 0 for row in trials)
    print('direction guaranteed', ok)
    days = [envelope(items) for items in bounds.values()]
    full = envelope(days)
    print('measurement day count', sum(x.required for x in days), len(days),
          'outer limits', display((full.lo, full.hi)), 'possible empty', not full.required)


def main():
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    paths = dict(zip(DIGESTS, map(Path, sys.argv[1:])))
    for k, path in paths.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != DIGESTS[k]:
            raise SystemExit('wrong digest for ' + k)
    replay, screened = real_tables(paths)
    original = gates(replay, 'A')
    direct = gates(screened, 'B')
    alt = gates(screened, 'B-alt')
    for src, data in screened.items():
        edge(src, data)
        for label, results in [('A-to-B', original), ('B-alt-to-B', alt)]:
            keys = {k for k in set(results) | set(direct) if k[1] == src}
            available = {k for k in keys if k in direct and k in results}
            print(src, label, 'missing, rows changed, reversals',
                  len(keys)-len(available),
                  sum(direct[k][1] != results[k][1] for k in available),
                  sum(direct[k][2]*results[k][2] < 0 for k in available))


if __name__ == '__main__':
    main()
