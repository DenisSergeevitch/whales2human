"""Return toward a typical pace and out-of-date estimates of pace. See plan.md."""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import groupby, pairwise
from pathlib import Path
from statistics import fmean, median

import xlrd

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE/'onset-order'), str(BASE)]
from score import DEV, MS, read
from individual_repeat import UNITS, select
from hellenic_substitute import SHA, COMPOSITE

SEC = 1000 * MS


def may(root):
    data = {}
    manifest = Path(__file__).parents[1] / 'inputs.sha256'
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith('S04/'):
            continue
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (not set(sheet.col_values(1)[1:]) <= {0, 1}
                or path.stem in {'sw140b_Coda_27', 'sw143a_Coda_8'}):
            print('omit', path.stem, sheet.nrows-1)
            continue
        data[path.stem] = {}
        for k in range(1, sheet.nrows):
            row = sheet.row_values(k)
            t = tuple(round(x*SEC) for x in row[4:] if x != '')
            assert len(t) == row[0] and list(t) == sorted(set(t))
            data[path.stem][k+1] = int(row[1]), t
    return data


def means(rows):
    return tuple(map(fmean, zip(*rows)))


def show(label, values):
    print(label, *(round(v, 6) for v in values))


def sequences(data, focal=False):
    runs, periods, audit = [], defaultdict(list), Counter()
    for rec, rows in data.items():
        day = rec[2:5]
        for role in sorted({r for r, _ in rows.values()}):
            if focal and role != 1:
                continue
            track = sorted((xs[0], xs[-1], i) for i, (r, xs) in rows.items() if role == r)
            counts = Counter(t for t, _, _ in track)
            steps = []
            for k, ((s, end, i), (t, _, j)) in enumerate(pairwise(track)):
                if (end >= t or counts[s]+counts[t] > 2 or
                        any(v >= s for _, v, _ in track[:k])):
                    audit['ambiguous'] += 1
                elif not 1500*MS <= t-s <= 8*SEC:
                    audit['out of range'] += 1
                else:
                    steps.append((k, i, j, (t-s)/MS))
                    periods[day].append((t-s)/MS)
                    audit['valid'] += 1
            for _, group in groupby(enumerate(steps), lambda item: item[1][0]-item[0]):
                series = [step[1:] for _, step in group]
                if len(series) >= 3:
                    runs.append((day, rec, role, series))
                else:
                    audit['short run links'] += len(series)
    print('links', audit, 'runs', len(runs))
    return runs, {d: median(p) for d, p in periods.items()}


def returns(runs, centers, ref=None, omit=(), details=False, outward=False):
    result, excluded = defaultdict(list), Counter()
    for d, rec, role, steps in runs:
        if d in omit:
            continue
        c = median(ref.values()) if ref else median(
            v for day, v in centers.items() if day != d and day not in omit)
        for k, ((i, j, x), (_, h, y)) in enumerate(pairwise(steps)):
            if abs(x-c)*5 < c:
                continue
            if outward and (not k or abs(steps[k-1][2]-c) >= abs(x-c)):
                excluded['no earlier' if not k else 'not outward'] += 1
                continue
            alt = [z for l, (_, _, z) in enumerate(steps) if l != k and not (outward and l == k-1)]

            def closer(z):
                return int(abs(z-c) < abs(x-c))
            def gain(z):
                return abs(x-z)-abs((x+c)/2-z)
            scores = (closer(y), fmean(map(closer, alt)), abs(y-x), abs(y-c),
                      abs(y-(x+c)/2), gain(y), fmean(map(gain, alt)))
            result[d, 'fast' if x < c else 'slow'].append(scores)
            if details:
                print('change' if outward else 'next', rec, role, i, j, h, x, y, c, *scores)
    if outward:
        print('outward', omit, excluded)
    for part in (['all'] if omit and not outward else ['all', 'fast', 'slow']):
        days = defaultdict(list)
        for (d, side), rows in result.items():
            if side == part or part == 'all':
                days[d].extend(rows)
        if days:
            if not omit and part == 'all':
                for d, rows in sorted(days.items()):
                    show(f'day {d} {len(rows)}', means(rows))
            n = sum(map(len, days.values()))
            hits = sum(r[0] for rows in days.values() for r in rows)
            show(f'{part} {omit} {len(days)}d {hits}/{n}', means(map(means, days.values())))


def direct(root):
    # Focal = 1 represents a supplied assignment. Exclude complete conflict dates.
    tags = ['106a', '114b', '061b', '078a', '085a']
    data = read(root/'roles.csv', tags, retagged=True, collapse_zeros=True)
    for rec in ('sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'):
        print('omit', rec, len(data.pop(rec)))
    people = defaultdict(set)
    with (root/'roles.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            if row['REC'] in data and row['Whale'] == '1':
                assert row['Focal'] == '1.0' and row['IDN'] not in ('0', '9999')
                people[row['REC'][2:5]].add((row['IDN'], row['Unit']))
    assert all(len(p) == 1 for p in people.values())
    _, times = sequences(data, True)
    print('focal', people, times)
    for d, refs in [('078', '085'), ('085', '078'), ('061', '106'), ('106', '061')]:
        unit = next(iter(people[d]))[1]
        outside = median(t for day, t in times.items() if next(iter(people[day]))[1] != unit)
        show(f'focal {d} from {refs}', (times[d], times[refs], outside,
                                         abs(times[d]-times[refs]), abs(times[d]-outside)))


def catalogues(root):
    cells = select(root/'DominicaCodas.csv')
    dom = {(day, UNITS[who], who, typ): [fmean(g)*1000 for g in gaps]
           for (who, typ, day), gaps in cells.items()}
    path = root/'med.csv'
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(path)
    greek, counts = defaultdict(list), Counter()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            u = r['socunit']
            if r['loc'] != 'HEL' or not u or u in COMPOSITE:
                counts['region or label'] += 1
                continue
            n = int(r['nclicks'])
            xs = [float(r[f'ICI{i}']) for i in range(1, n)]
            if min(xs) <= 0 or r['codatype'] in ('', 'NA'):
                counts['invalid'] += 1
                continue
            day = '-'.join(r[k].zfill(2) for k in ('year', 'month', 'day'))
            greek[day, u, None, (r['codatype'], n)].append(fmean(xs)*1000)
            counts['kept'] += 1
    print('HEL', counts)
    return dom, greek


def compare(cells, test, mode='primary', drop=None, details=False):
    rows = defaultdict(list)
    for (d, u, w, typ), values in cells.items():
        if (drop and drop in (d, u, w)) or (mode in ('1+1+3', '5R1') and typ != mode):
            continue
        rows[d, u, w, '*' if mode == 'pool' else typ].extend(values)
    pace = {k: median(v) for k, v in rows.items()}
    days, targets, units = defaultdict(list), set(), set()
    for (d, u, w, typ), actual in sorted(pace.items()):
        donors = defaultdict(list)
        for (date, group, other, kind), value in pace.items():
            if date == d or kind != typ:
                continue
            if mode == 'past' and date >= d or mode == 'years' and date[:4] == d[:4]:
                continue
            if test == 'personal' and group != u or test == 'unit' and w and other == w:
                continue
            donors[group, other].append(value)
        home, away = [], defaultdict(list)
        for (group, other), values in donors.items():
            match = (w == other) if test == 'personal' else (group == u)
            if match:
                home.append(median(values))
            else:
                away[group].append(median(values))
        if not home or not away:
            continue
        base, pred = median(map(median, away.values())), median(home)
        days[d].append((abs(actual-base), abs(actual-pred), abs(actual-base)-abs(actual-pred)))
        targets.add(w or u)
        units.add(u)
        if details:
            print('cell', test, d, u, w, typ, actual, base, pred, len(home), len(away))
    scores = {d: means(v) for d, v in days.items()}
    if not scores:
        print('empty', test, mode, drop)
        return targets, units
    n = sum(map(len, days.values()))
    show(f'{test} {mode} {drop} {n}cells {len(days)}d {len(targets)}ids {len(units)}units',
         means(scores.values()))
    if mode == 'primary' and not drop:
        for date, score in scores.items():
            show(f'error {date} {len(days[date])}', score)
        for d in scores:
            compare(cells, test, 'delete-date', d)
    return targets, units


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    root = args.root
    runs, centers = sequences(read(root/'dialogues.csv', DEV))
    returns(runs, centers, details=args.details)
    for omit in [(key,) for key in sorted(centers)]+[('078', '085')]:
        returns(runs, centers, omit=omit)
    for omit in [()]+[(key,) for key in sorted(centers)]:
        returns(runs, centers, omit=omit, outward=True, details=args.details and not omit)
    for name, data in [('103a', read(root/'roles.csv', ['103a'])), ('May', may(root))]:
        print(name)
        later = sequences(data)
        returns(*later, ref=centers, details=args.details)
        returns(*later, ref=centers, details=args.details, outward=True)
    direct(root)
    dom, greek = catalogues(root)
    for src, test in [(dom, 'personal'), (dom, 'unit'), (greek, 'unit')]:
        print('Dominica' if src is dom else 'Hellenic', test, len(src))
        targets, units = compare(src, test, details=args.details)
        for name in sorted(targets | units):
            compare(src, test, drop=name)
        for mode in (['past', 'years', '1+1+3', '5R1', 'pool'] if src is dom else ['years']):
            compare(src, test, mode)
