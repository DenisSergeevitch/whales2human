"""Independently enumerate T-3133 from integer timestamps and mark triples."""

from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, product
import json
from pathlib import Path
import subprocess


TREE = '8f90e2d502a94403471a2b97830e937c86f29dc1'
DAY = '2017-07-19'
EPOCH = datetime(2017, 7, 19)
NS = 10**9
DELAY_UNITS = 10**6
LEGS = [(2256 * NS, 4080 * NS), (5160 * NS, 7020 * NS)]
FILES = (
    ('hawaii-codas.csv', '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0'),
    ('hawaii-codas-encounters.csv', '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66'),
    ('hawaii-codas-noaa-times.csv', '5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7'),
    ('hawaii-codas-minutes.csv', 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8'),
    ('far-groups-clicks.csv', 'daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39'),
)


def load(file, digest):
    source = subprocess.check_output(
        ['git', 'cat-file', 'blob', f'{TREE}:experiments/{file}'],
        cwd=Path(__file__).resolve().parents[2],
    )
    if sha256(source).hexdigest() != digest:
        raise RuntimeError(f'Unpinned input: {file}')
    return list(csv.DictReader(source.decode().splitlines()))


def integer(text, scale=NS):
    number = Decimal(text) * scale
    if number != int(number):
        raise ValueError(f'Value would need rounding: {text}')
    return int(number)


def elapsed(when):
    delta = when - EPOCH
    return (delta.days * 86400 + delta.seconds) * NS + delta.microseconds * 1000


def filename(name):
    return name.rsplit('/', 1)[-1].removesuffix('.flac')


def echo_compatible(a, b):
    if any(abs(x - y) <= 2_000_000 for x, y in product(a, b)):
        return True
    # Any set of three matches in order is a pair of ordered subsequences.
    for left, right in product(combinations(a, 3), combinations(b, 3)):
        differences = [y - x for x, y in zip(left, right)]
        if max(differences) - min(differences) <= 2_000_000:
            return True
    return False


def covered(lo, hi, files):
    if not any(x <= lo <= hi < y for x, y in LEGS):
        return False
    reached = lo
    for left, right in sorted(files.values()):
        if left <= reached < right:
            reached = right
        if reached > hi:
            return True
    return False


def assess(lines, coda, files, click_rows):
    a, b = (coda[i] for i in lines)
    detail = {
        'lines': list(lines), 'solo': a['solo'] and b['solo'],
        'median_ms': f'{Decimal(abs(a["delay"] - b["delay"])) / DELAY_UNITS:.3f}',
    }
    left = min(a['start'], b['start']) - 50_000
    right = max(a['end'], b['end']) + 50_000
    if not covered(left, right, files):
        return detail | {'status': 'coverage'}
    candidate_lists = []
    for train in (a, b):
        matches = []
        for mark, target in enumerate(train['marks'], 1):
            radius = 50_000 * mark + 500
            matches.append([j for j, hit in enumerate(click_rows) if abs(hit[0] - target) <= radius])
        candidate_lists.append(matches)
    all_matches = candidate_lists[0] + candidate_lists[1]
    missing = sum(not m for m in all_matches)
    ambiguous = sum(len(m) > 1 for m in all_matches)
    if missing or ambiguous:
        return detail | {'status': 'missing' if missing else 'ambiguous',
                         'missing_marks': missing, 'ambiguous_marks': ambiguous}
    chosen = [[m[0] for m in train] for train in candidate_lists]
    if len(set(chosen[0] + chosen[1])) != len(all_matches):
        return detail | {'status': 'conflict'}
    first, second = ([click_rows[j] for j in indices] for indices in chosen)
    if any(a[0] >= b[0] for train in (first, second) for a, b in zip(train, train[1:])):
        return detail | {'status': 'conflict'}
    start = max(first[0][0], second[0][0])
    end = min(first[-1][0], second[-1][0])
    xa = [d for t, d in first if start <= t <= end]
    xb = [d for t, d in second if start <= t <= end]
    detail['inside'] = [len(xa), len(xb)]
    if len(xa) < 2 or len(xb) < 2:
        return detail | {'status': 'sparse'}
    gap = max(min(y) - max(x) for x, y in ((xa, xb), (xb, xa)))
    return detail | {'gap_ms': f'{Decimal(gap) / DELAY_UNITS:.6f}',
                     'status': 'pass' if gap >= DELAY_UNITS else 'below'}


def main():
    rows, fields, intervals, minutes, clicks = (load(*item) for item in FILES)
    field, = (r['field_encounter'] for r in fields if r['encounter'] == DAY)
    if not field:
        raise ValueError('Empty field ID')
    windows = [(elapsed(datetime.fromisoformat(r['start_utc'])),
                elapsed(datetime.fromisoformat(r['end_utc'])), r['species'])
               for r in intervals if r['encounter'] == DAY]
    coda = {}
    for line, row in enumerate(rows, 2):
        if row['encounter'] != DAY or Decimal(row['likely']) < Decimal('0.5'):
            continue
        if any(flag in ('double', 'echo', 'endfire', 'turning', 'loose', 'edge')
               for flag in row['flags'].split()):
            continue
        start = integer(row['start'])
        species = {kind for lo, hi, kind in windows if lo <= start < hi}
        if 'Sperm whale' in species:
            marks = tuple(accumulate(
                (integer(gap, NS // 1000) for gap in row['gaps_ms'].split()), initial=start
            ))
            if len(marks) != int(row['clicks']):
                raise ValueError(f'Invalid coda count: {line}')
            coda[line] = {'start': start, 'end': integer(row['end']), 'marks': marks,
                          'delay': integer(row['delay_ms'], DELAY_UNITS),
                          'solo': len(species) == 1}

    stems = {filename(r['file']) for r in clicks}
    files = {}
    for row in minutes:
        file = filename(row['file'])
        if row['encounter'] != DAY or file not in stems:
            continue
        t = elapsed(datetime.strptime(''.join(file.split('_')[1:3]), '%Y%m%d%H%M%S'))
        if file in files or t != integer(row['start']):
            raise ValueError(f'Invalid file start or duplicate: {file}')
        files[file] = (t, t + integer(row['seconds']))
    observed = []
    for row in clicks:
        file = filename(row['file'])
        if file in files:
            time = integer(row['time'])
            left, right = files[file]
            if left <= time < right and any(lo <= time < hi for lo, hi in LEGS):
                observed.append((time, integer(row['delay_ms'], DELAY_UNITS)))

    span_pairs = median_pairs = 0
    kept = {}
    median_exclusions, veto_exclusions = [], []
    for left, right in combinations(coda, 2):
        a, b = coda[left], coda[right]
        start, end = max(a['start'], b['start']), min(a['end'], b['end'])
        if start >= end:
            continue
        span_pairs += 1
        if abs(a['delay'] - b['delay']) < DELAY_UNITS:
            median_exclusions.append([left, right])
            continue
        median_pairs += 1
        if not echo_compatible(a['marks'], b['marks']):
            kept[left, right] = (start, end)
        else:
            veto_exclusions.append([left, right])

    detail = {pair: assess(pair, coda, files, observed) for pair in kept}
    groups = {pair: {pair} for pair in kept}
    for a, b in combinations(kept, 2):
        start_a, end_a = kept[a]
        start_b, end_b = kept[b]
        if set(a) & set(b) or max(start_a, start_b) < min(end_a, end_b):
            combined = groups[a] | groups[b]
            for pair in combined:
                groups[pair] = combined
    components = sorted({tuple(sorted(group)) for group in groups.values()})
    summary = {
        'field': field, 'strict_rows': len(coda), 'span_pairs': span_pairs,
        'median_pairs': median_pairs, 'pairs': list(detail.values()),
        'median_exclusions': median_exclusions, 'veto_exclusions': veto_exclusions,
        'status': dict(Counter(r['status'] for r in detail.values())),
        'solo_status': dict(Counter(r['status'] for r in detail.values() if r['solo'])),
        'components': [[list(pair) for pair in group] for group in components],
        'without_components': [
            dict(Counter(r['status'] for pair, r in detail.items() if pair not in group))
            for group in components
        ],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
