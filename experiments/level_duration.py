"""T-542. Conditional duration forecast on the original S04 local role labels."""

import argparse
import csv
import hashlib
from collections import Counter
from decimal import Decimal
from itertools import pairwise
from math import log2
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd


class Call(NamedTuple):
    row: int
    role: object
    volts: Decimal
    marks: tuple

    @property
    def span(self):
        return self.marks[-1] - self.marks[0]


def inputs(folder):
    pins, main = {}, set()
    for manifest in ('inputs.sha256', 'may-audio.sha256', 'sensor-shape.sha256'):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            digest, name = line.split()
            if not name.startswith(('S04/sw', 'sw1')) or not name.endswith(('.xls', '.flac')):
                continue
            path = folder / Path(name).name
            if pins.setdefault(path, digest) != digest:
                raise ValueError(f'Conflicting pins for {path.name}')
            if manifest == 'inputs.sha256':
                main.add(path)
    for path, digest in pins.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Check {path.name}')
    tables = sorted(p for p in pins if p.suffix == '.xls')
    if len(main) != 27 or len(tables) != 30 or set(pins) != set(tables + [
            p.with_suffix('.flac') for p in tables]):
        raise ValueError('Check S04 manifests')
    for table in tables:
        yield table, table in main


def read(table):
    sheet = xlrd.open_workbook(str(table)).sheet_by_index(0)
    calls = []
    for j in range(1, sheet.nrows):
        n, role, volts, _, *times = sheet.row_values(j)
        marks = tuple(Decimal(str(t)) for t in times if t != '')
        if len(marks) != n or not marks or any(a >= b for a, b in pairwise(marks)):
            raise ValueError((table.name, j + 1))
        calls.append(Call(j + 1, role, Decimal(str(volts or 0)), marks))
    if len(set(c.marks[0] for c in calls)) != len(calls):
        raise ValueError(f'Ambiguous starts in {table.name}')
    return sorted(calls, key=lambda c: c.marks[0])


def proxy(audio, c, start):
    windows = []
    for mark in c.marks:
        i = round(60000 * mark)
        if i < 120 or i + 120 >= min(len(audio), 60000 * start):
            raise ValueError('Missing or late window')
        windows.append(audio[i-120:i+121])
    level = np.ptp(windows, axis=1).mean()
    if not level > 0:
        raise ValueError('Invalid range')
    return level, int(np.max(np.abs(windows)) >= 0.999)


def ratio(new, old):
    return max(-2., min(2., log2(new / old)))


def disputed_credits(sheets):
    # Compare wearer labels across recorders on the same date before scoring.
    credits, excluded = {}, set()
    for path, core, calls in sheets:
        for c in calls:
            if c.role != 1:
                continue
            gaps = [b-a for a, b in pairwise(c.marks)]
            bucket = credits.setdefault((path.name[:5], len(gaps)), [])
            for other, row, prior_core, prior in bucket:
                if other.name[:6] == path.name[:6]:
                    continue
                if all(abs(a-b) <= Decimal('.002') for a, b in zip(gaps, prior)):
                    print('disputed credit', other.stem, row, path.stem, c.row)
                    if core and prior_core:
                        raise ValueError('Disputed primary credits')
                    excluded.update(((path, c.row), (other, row)))
            bucket.append((path, c.row, core, gaps))
    return excluded


def cases(table, primary, calls, counts, excluded):
    day = {'sw140': 20, 'sw143': 23}[table.name[:5]]
    counts['marks'] += sum(len(c.marks) for c in calls)
    if primary:
        audio, rate = sf.read(table.with_suffix('.flac'))
        if rate != 60000 or audio.ndim != 1:
            raise ValueError(table.name)
    for j, b in enumerate(calls):
        counts['rows'] += 1
        if b.role != 1:
            counts['outside' if b.role == 0 else 'missing'] += 1
            continue
        t = b.marks[0]
        if not j or calls[j-1].role != 0:
            counts['no switch'] += 1
            continue
        if t - calls[j-1].marks[0] > 8:
            counts['late'] += 1
            continue
        past = [c for c in calls[:j] if t - c.marks[0] <= 30]
        outside = [c for c in past if c.role == 0]
        own = [c for c in past if c.role == 1]
        if len(outside) < 2 or not own:
            counts['short history'] += 1
            continue
        old, new = outside[-2:]
        picked = sorted((old, new, own[-1]), key=lambda c: c.marks[0])
        cutoff = t - Decimal('0.5')
        if (any(c.role not in (0, 1) or c.marks[-1] >= t for c in past)
                or any(c.marks[-1] > cutoff or c.span <= 0 for c in picked)):
            counts['unavailable history'] += 1
            continue
        if not all(c.volts.is_finite() and c.volts > 0 for c in (old, new)):
            counts['bad voltage'] += 1
            continue
        if (table, b.row) in excluded or (table, own[-1].row) in excluded:
            raise ValueError('Disputed target or most recent wearer')
        own_log = [log2(c.span) for c in own
                   if c.marks[-1] <= cutoff and (table, c.row) not in excluded][-3:]
        last = own_log[-1]
        x = ratio(new.volts, old.volts)
        d = ratio(new.span, old.span)
        disjoint = all(p.marks[-1] < q.marks[0] for p, q in pairwise(picked))
        clip = wave = None
        if primary:
            a, ca = proxy(audio, old, t)
            z, cz = proxy(audio, new, t)
            wave, clip = ratio(z, a), ca | cz
        if b.span <= 0:
            counts['unmeasurable'] += 1
            continue
        counts['scored'] += 1
        yield dict(file=table.stem, day=day, primary=int(primary), anchor=b.row,
                   older=old.row, outside=new.row, wearer=own[-1].row, marks=len(b.marks),
                   disjoint=int(disjoint), clipped=clip, x=x, wave=wave, y=log2(b.span),
                   repeat=last, signed=last+.1*x, median=median(own_log), duration=last+.1*d,
                   reverse=last-.1*x, absolute=last+.1*abs(x),
                   audio=None if wave is None else last+.1*wave)


def report(label, rows, full=False):
    methods = ['repeat', 'signed', 'median', 'duration', 'reverse', 'absolute']
    if all(r['audio'] is not None for r in rows):
        methods.append('audio')
    daily = []
    for day in (20, 23):
        group = [r for r in rows if r['day'] == day]
        losses = [[abs(r['y'] - r[k]) for k in methods] for r in group]
        avg = np.mean(losses, axis=0)
        daily.append(avg)
        if full:
            signs = Counter(int(np.sign(r['x'])) for r in group)
            print(label, day, len(group), 'signs', dict(signs), avg, 'gain', avg[0]-avg[1])
            worst = max(group, key=lambda r: abs(r['signed'] - r['y']))
            print('worst', worst['file'], worst['anchor'], abs(worst['signed'] - worst['y']))
    avg = np.mean(daily, axis=0)
    print(label, len(rows), 'equal date', avg, 'gain', avg[0]-avg[1],
          'audio gain', avg[0]-avg[-1] if 'audio' in methods else 'n/a')
    return avg[0]-avg[1]


def rotations(rows, observed):
    sizes = Counter(r['day'] for r in rows)
    gains = np.zeros(1)
    for name in sorted(set(r['file'] for r in rows)):
        # rows already in onset order, identity at offset zero
        group = [r for r in rows if r['file'] == name]
        y = np.array([r['y'] - r['repeat'] for r in group])
        x = np.array([r['x'] for r in group])
        deltas = [(abs(y) - abs(y - .1*np.roll(x, k))).sum() for k in range(len(x))]
        parts = np.array(deltas) / (2*sizes[group[0]['day']])
        gains = np.add.outer(gains, parts).ravel()
    if abs(gains[0] - observed) > 1e-12:
        raise ValueError('Rotation identity mismatch')
    print('at least observed', np.count_nonzero(gains >= observed-1e-12), 'of', len(gains),
          'tied', np.count_nonzero(abs(gains-observed) <= 1e-12))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s04', type=Path)
    parser.add_argument('--details', type=Path)
    args = parser.parse_args()
    np.set_printoptions(precision=9, linewidth=120)
    counts = {True: Counter(), False: Counter()}
    sheets = [(p, core, read(p)) for p, core in inputs(args.s04)]
    excluded = disputed_credits(sheets)
    rows = [r for p, core, calls in sheets for r in cases(p, core, calls, counts[core], excluded)]
    if args.details:
        with args.details.open('x', newline='') as out:
            writer = csv.DictWriter(out, fieldnames=rows[0], delimiter='\t')
            writer.writeheader()
            writer.writerows(rows)
    base = [r for r in rows if r['primary']]
    print('coverage', counts, 'target marks', sum(r['marks'] for r in base))
    print('MAE log2 seconds: repeat signed median duration reverse absolute [audio]')
    observed = report('main', base, True)
    rotations(base, observed)
    files = Counter(r['file'] for r in base)
    print('file sizes', dict(files))
    for name in files:
        report('omit '+name, [r for r in base if r['file'] != name], files[name] == max(files.values()))
    report('disjoint', [r for r in base if r['disjoint']], True)
    report('all views', rows, True)
    report('below limit', [r for r in base if not r['clipped']], True)
    # Additional descriptive omission, after the primary plan.
    disputed = {'sw140b_Coda_27', 'sw143a_Coda_8'}
    report('omit disputed', [r for r in base if r['file'] not in disputed], True)
    lookup = {(p.stem, c.row): c for p, core, calls in sheets if core for c in calls}
    used = Counter((r['file'], r[k]) for r in base for k in ('older', 'outside'))
    print('outside reuse', Counter(used.values()), 'marks', sum(len(lookup[k].marks) for k in used))
    print('outcomes reused', len({(r['file'], r['anchor']) for r in base}
                                 & {(r['file'], r['wearer']) for r in base}))
    print('loss change signs', Counter(int(np.sign(abs(r['y']-r['signed']) -
                                                  abs(r['y']-r['repeat']))) for r in base))
    print('wrong direction', sum(r['x'] * (r['y']-r['repeat']) < 0 for r in base))
    for file, row in used:
        for (f, j), other in lookup.items():
            if f != file or row == j:
                continue
            distance = min(abs(round(a*60000) - round(b*60000))
                           for a in lookup[file, row].marks for b in other.marks)
            if distance <= 240:
                print('window overlap', file, row, j, distance)
    for r in base:
        if r['clipped'] or np.sign(r['wave']) != np.sign(r['x']):
            print('check', r['file'], r['anchor'], r['x'], r['wave'], r['clipped'])


if __name__ == '__main__':
    main()
