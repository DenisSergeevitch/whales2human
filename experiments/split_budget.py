"""T-795. Bounds on regular-click time before and after one annotated buzz."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile

import numpy as np
import rdata

ZIP = '2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5'
RDA = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
SEC = 10**9
MIN = 60*SEC


class Trial(NamedTuple):
    tag: str
    row: int
    margin_ns: int
    reason: str
    minus: bool
    plus: bool


def verify(path, sha):
    if sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f'Check original {path.name}')


def ms(value):
    return int(round(Decimal(str(value))*1000))*10**6


def read(archive, minutes):
    verify(archive, ZIP)
    verify(minutes, RDA)
    out = defaultdict(list)
    with ZipFile(archive) as z, z.open('IsojunnoMiller_2018_btab.csv') as f:
        for row in csv.DictReader(TextIOWrapper(f, newline='')):
            tag = row['ind']
            if tag not in ('', 'NA'):
                t, w = ms(row['sfromtot']), ms(row['duration'])
                assert w > 0
                out[tag].append((t, t+w))
    table = rdata.read_rda(minutes)['mtab']
    table['row'] = np.arange(1, len(table)+1)
    assert set(out) <= set(table.Tag_ID)
    print('listed starts / tags', sum(map(len, out.values())), len(out))
    for tag, events in sorted(out.items()):
        bins = {}
        selected = table[table.Tag_ID == tag]
        cols = ['sfromtot', 'nBUZZ', 'BUZZ_prop', 'RC_prop', 'row']
        for t, n, b, c, row in selected[cols].to_numpy(float, na_value=np.nan):
            edge = ms(t)
            assert edge not in bins
            if np.isfinite([n, b, c]).all():
                assert n == int(n)
                bins[edge] = (int(n), round(b*SEC), round(c*SEC), int(row))
        yield tag, sorted(events), bins


def allocation(bins, events):
    """Index all overlapping annotated intervals. Merge only for occupied time."""
    edges = min(bins)
    overlaps = defaultdict(list)
    for start, end in events:
        first = edges+((start-edges)//MIN)*MIN
        for t in range(first, end, MIN):
            overlaps[t].append((start-t, end-t))
    actual = {}
    for t in bins:
        n, occupied, right = 0, 0, 0
        for a, b in overlaps.get(t, []):
            n += a >= 0
            stop = min(b, MIN)
            occupied += max(0, stop-max(a, right))
            right = max(right, stop)
        actual[t] = n, occupied
    return overlaps, actual


def strict(edge, bins, actual, overlaps, shift):
    # Shift S101B relative to the fixed S148M clock, retaining the same test row.
    source = edge-shift
    for k in range(-5, 6):
        t = edge+k*MIN
        if t not in bins or t-shift not in actual:
            return 'missing'
        n, b, c, _ = bins[t]
        if min(n, b, c) < 0 or b+c > MIN:
            return 'invalid budget'
    if any(bins[edge+k*MIN][0] != actual[source+k*MIN][0] for k in range(-5, 6)):
        return 'onset count'
    if any(abs(bins[edge+k*MIN][1]-actual[source+k*MIN][1]) > SEC//4 for k in range(-5, 6)):
        return 'duration'
    current = overlaps.get(source, [])
    if len(current) != 1:
        return 'multiplicity'
    a, b = current[0]
    if a < 0 or b > MIN or bins[edge][2] > a+MIN-b:
        return 'infeasible'
    return 'kept'


def trials(archive, minutes):
    screen = Counter()
    cases = []
    for tag, events, bins in read(archive, minutes):
        overlaps, actual = allocation(bins, events)
        for edge, (n, duration, c, number) in sorted(bins.items()):
            if n != 1 or min(duration, c) <= 0:
                continue
            values = overlaps.get(edge, [])
            if len(values) != 1:
                screen['not isolated'] += 1
                continue
            a, b = values[0]
            if a < 0 or b > MIN:
                screen['crossing'] += 1
                continue
            if abs(duration-(b-a)) > SEC or duration+c > 61*SEC:
                screen['duration'] += 1
                continue
            screen['kept'] += 1
            reason, minus, plus = [strict(edge, bins, actual, overlaps, shift)
                                   for shift in (0, -MIN, MIN)]
            cases.append(Trial(tag, number, c-max(a, MIN-b), reason,
                               minus == 'kept', plus == 'kept'))
    print('single-start mixed minutes', sum(screen.values()), dict(screen))
    print('strict attrition', dict(Counter(x.reason for x in cases)))
    print('shift -60, +60 passed', sum(x.minus for x in cases), sum(x.plus for x in cases))
    return cases


def stats(label, cases):
    groups = defaultdict(list)
    for x in cases:
        groups[x.tag].append(x.margin_ns)
    print(label, 'minutes / tags', len(cases), len(groups))
    if not cases:
        return
    for seconds in (1, 2):
        counts = [sum(v > seconds*SEC for v in z) for z in groups.values()]
        equal = np.mean([n/len(z) for n, z in zip(counts, groups.values())])
        print(seconds, 's count / pooled / equal tags', sum(counts),
              round(sum(counts)/len(cases), 8), round(float(equal), 8))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('zip', type=Path)
    p.add_argument('minutes', type=Path)
    p.add_argument('--details', type=Path)
    args = p.parse_args()
    base = trials(args.zip, args.minutes)
    keep = [r for r in base if r.reason == 'kept']
    stats('screen', base)
    stats('strict', keep)
    years = sorted({r.tag[2:4] for r in keep})
    for year in years:
        stats('omit 20'+year, [x for x in keep if x.tag[2:4] != year])
    # Give a passing and a failing example nearest the strict 1 s boundary.
    for yes in (True, False):
        subset = [x for x in keep if (x.margin_ns > SEC) == yes]
        if subset:
            print('example', min(subset, key=lambda x: abs(x.margin_ns-SEC)))
    if args.details:
        with args.details.open('w', newline='') as f:
            writer = csv.writer(f, delimiter='\t')
            writer.writerow(Trial._fields)
            writer.writerows(base)


if __name__ == '__main__':
    main()
