"""Audit the scored overlap edges using the delay measurements of linked clicks."""

from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path, PurePosixPath
import subprocess


BASE = '8f90e2d502a94403471a2b97830e937c86f29dc1'
DATE = '2017-07-19'
ZERO = datetime.fromisoformat(DATE)
LEGS = ((D(2256), D(4080)), (D(5160), D(7020)))
PAD = D('0.000050')
COPY = D('0.002')
FLAGS = {'double', 'echo', 'endfire', 'turning', 'loose', 'edge'}
HASHES = {
    'hawaii-codas.csv': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-encounters.csv': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'hawaii-codas-noaa-times.csv': '5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7',
    'hawaii-codas-minutes.csv': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'far-groups-clicks.csv': 'daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39',
}
ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Train:
    line: int
    start: D
    end: D
    delay: D
    marks: tuple
    solo: bool


def read_tables():
    tables = {}
    for file, expected in HASHES.items():
        content = subprocess.check_output(['git', 'show', f'{BASE}:experiments/{file}'], cwd=ROOT)
        if sha256(content).hexdigest() != expected:
            raise ValueError(f'Unexpected input digest: {file}')
        tables[file] = list(csv.DictReader(StringIO(content.decode('utf-8'), newline='')))
    return tables


def prepare_trains(codas, notices):
    notices = [
        (D((datetime.fromisoformat(r['start_utc']) - ZERO).total_seconds()),
         D((datetime.fromisoformat(r['end_utc']) - ZERO).total_seconds()), r['species'])
        for r in notices if r['encounter'] == DATE
    ]
    for line, row in enumerate(codas, 2):
        if row['encounter'] != DATE or D(row['likely']) < D('0.50'):
            continue
        if FLAGS.intersection(row['flags'].split()):
            continue
        start = D(row['start'])
        species = {name for low, high, name in notices if low <= start < high}
        if 'Sperm whale' not in species:
            continue
        marks = [start]
        for gap in row['gaps_ms'].split():
            marks.append(marks[-1] + D(gap) / 1000)
        if len(marks) != int(row['clicks']):
            raise ValueError(f'Click count mismatch at catalogue line {line}')
        yield Train(line, start, D(row['end']), D(row['delay_ms']), tuple(marks),
                    species == {'Sperm whale'})


def copy_or_shared(left, right):
    offsets = {b - a for a in left for b in right}
    if any(abs(value) <= COPY for value in offsets):
        return True
    for lag in offsets:
        pointer = count = 0
        for first in left:
            pointer = bisect_left(right, first + lag, lo=pointer)
            if pointer < len(right) and right[pointer] <= first + lag + COPY:
                pointer += 1
                count += 1
                if count == 3:
                    return True
    return False


def stem(name):
    return PurePosixPath(name).name.removesuffix('.flac')


def prepare_clicks(minutes, clicks):
    seen = {stem(row['file']) for row in clicks}
    coverage = {}
    for row in minutes:
        if row['encounter'] != DATE or stem(row['file']) not in seen:
            continue
        name = stem(row['file'])
        _, day, clock, _ = name.split('_')
        when = datetime.strptime(day + clock, '%Y%m%d%H%M%S')
        start = D(row['start'])
        if start != (when - ZERO).total_seconds() or name in coverage:
            raise ValueError(f'Invalid minute metadata for {name}')
        coverage[name] = (start, start + D(row['seconds']))
    union = []
    for start, end in sorted(coverage.values()):
        if union and union[-1][1] >= start:
            union[-1] = (union[-1][0], max(union[-1][1], end))
        else:
            union.append((start, end))
    indexed = []
    for line, row in enumerate(clicks, 2):
        name = stem(row['file'])
        time = D(row['time'])
        if name in coverage:
            start, end = coverage[name]
            if start <= time < end and any(lo <= time < hi for lo, hi in LEGS):
                indexed.append((time, line, D(row['delay_ms'])))
    return union, sorted(indexed)


def pair_result(a, b, union, clicks, times):
    report = {'lines': [a.line, b.line], 'solo': a.solo and b.solo,
              'median_ms': str(abs(a.delay - b.delay))}
    lo = min(a.start, b.start) - PAD
    hi = max(a.end, b.end) + PAD
    if not any(x <= lo and hi < y for x, y in LEGS) or not any(
        x <= lo and hi < y for x, y in union
    ):
        return report | {'status': 'coverage'}
    matches = []
    sizes = []
    for train in (a, b):
        linked = []
        for k, time in enumerate(train.marks):
            radius = PAD * (1 + k) + D('0.0000005')
            first = bisect_left(times, time - radius)
            past = bisect_right(times, time + radius)
            sizes.append(past - first)
            if past == first + 1:
                linked.append(clicks[first])
        matches.append(linked)
    empty = sizes.count(0)
    multiple = sum(n > 1 for n in sizes)
    if empty or multiple:
        return report | {'status': 'missing' if empty else 'ambiguous',
                         'missing_marks': empty, 'ambiguous_marks': multiple}
    if (
        len({item[1] for train in matches for item in train}) != len(sizes)
        or any(x[0] >= y[0] for train in matches for x, y in zip(train, train[1:]))
    ):
        return report | {'status': 'conflict'}
    lo = max(train[0][0] for train in matches)
    hi = min(train[-1][0] for train in matches)
    inside = [[delay for time, _, delay in train if lo <= time <= hi] for train in matches]
    report['inside'] = list(map(len, inside))
    if min(report['inside']) < 2:
        return report | {'status': 'sparse'}
    low_a, high_a = min(inside[0]), max(inside[0])
    low_b, high_b = min(inside[1]), max(inside[1])
    gap = max(low_b - high_a, low_a - high_b)
    return report | {'status': 'pass' if gap >= 1 else 'below',
                     'gap_ms': f'{gap:.6f}'}


def components(pairs):
    remaining = set(range(len(pairs)))
    result = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        group, pending = [seed], [seed]
        while pending:
            i = pending.pop()
            a, b = pairs[i]
            begin, end = max(a.start, b.start), min(a.end, b.end)
            for j in sorted(remaining):
                c, d = pairs[j]
                if {a.line, b.line} & {c.line, d.line} or (
                    max(begin, c.start, d.start) < min(end, c.end, d.end)
                ):
                    remaining.remove(j)
                    group.append(j)
                    pending.append(j)
        result.append(sorted(group))
    return result


def main():
    t = read_tables()
    labels = [r['field_encounter'] for r in t['hawaii-codas-encounters.csv'] if r['encounter'] == DATE]
    if len(labels) != 1 or not labels[0]:
        raise ValueError('19 July must have one nonempty field ID')
    trains = list(prepare_trains(t['hawaii-codas.csv'], t['hawaii-codas-noaa-times.csv']))
    overlap = [(a, b) for a, b in combinations(trains, 2)
               if max(a.start, b.start) < min(a.end, b.end)]
    median = [(a, b) for a, b in overlap if abs(a.delay - b.delay) >= 1]
    survivors = [(a, b) for a, b in median if not copy_or_shared(a.marks, b.marks)]
    coverage, clicks = prepare_clicks(t['hawaii-codas-minutes.csv'], t['far-groups-clicks.csv'])
    times = [time for time, _, _ in clicks]
    detail = [pair_result(a, b, coverage, clicks, times) for a, b in survivors]
    groups = components(survivors)
    result = {
        'field': labels[0], 'strict_rows': len(trains),
        'span_pairs': len(overlap), 'median_pairs': len(median),
        'median_exclusions': [[a.line, b.line] for a, b in overlap if (a, b) not in median],
        'veto_exclusions': [[a.line, b.line] for a, b in median if (a, b) not in survivors],
        'pairs': detail, 'status': dict(Counter(r['status'] for r in detail)),
        'solo_status': dict(Counter(r['status'] for r in detail if r['solo'])),
        'components': [[detail[i]['lines'] for i in group] for group in groups],
        'without_components': [
            dict(Counter(r['status'] for i, r in enumerate(detail) if i not in group))
            for group in groups
        ],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
