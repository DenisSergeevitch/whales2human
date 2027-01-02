"""Recompute the comparisons in the adjacent plan from the pinned release."""

from collections import Counter, defaultdict
from csv import DictReader
from itertools import product
from statistics import mean
from bisect import bisect_left, bisect_right
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('hawaii-codas.csv',
            '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
rows1 = read('hawaii-codas-encounters.csv',
            '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')
rows2 = read('who-calls-next/known-voices.csv',
            'c813b0819ce8e0b4a70fe7096f97b0cede0182a3317c925a1ffe9594ed0c10d8')


calls = defaultdict(list)
for r in DictReader(rows):
    if 'double' not in r['flags'].split() and float(r['likely'] or 0) >= .5:
        calls[r['encounter']].append(r)
voices = {(r['encounter'], r['start']) for r in DictReader(rows2)}
graph = defaultdict(set)
for r in DictReader(rows1):
    day, field = r['encounter'][:10], r['field_encounter']
    graph[day].add(field)
    graph[field].add(day)


def linked(day):
    seen = set()
    todo = {day}
    while todo:
        item = todo.pop()
        seen.add(item)
        todo.update(graph[item]-seen)
    return min(s for s in seen if s.startswith('2017-'))


transitions = []
for enc, seq in sorted(calls.items()):
    seq.sort(key=lambda r: float(r['start']))
    for i, (a, b) in enumerate(zip(seq, seq[1:])):
        gap = float(b['start'])-float(a['end'])
        if not .6 <= gap < 10:
            continue
        delta = abs(float(b['delay_ms'])-float(a['delay_ms']))
        status = 'close' if delta <= .3 else 'far' if delta >= 1 else 'ambiguous'
        if any((enc, r['start']) not in voices for r in (a, b)):
            status = 'missing'
        duration = float(a['end'])-float(a['start'])
        onset = float(b['start'])-float(a['start'])
        transitions.append((linked(enc[:10]), enc, i, gap >= 2.5, status, gap, onset, duration))
tally = Counter((r[3], r[4]) for r in transitions)
assert [tally[long, k] for long in [False, True] for k in ['close', 'far']] == [25, 37, 182, 42]
print('screen', sorted(tally.items()))
dates = sorted({r[0] for r in transitions})


def credit(a, b):
    return ((a > b) - (a < b) + 1)/2


def rank(a, b):
    other = sorted(b)
    hits = sum(bisect_left(other, x)+bisect_right(other, x) for x in a)
    return hits/(2*len(a)*len(b))


assert credit(2-.4, 2.2-.4) == credit(2, 2.2) != credit(2-.4, 2.2-1.)
by = defaultdict(list)
for dt, enc, i, long, status, gap, onset, duration in transitions:
    if status in ('close', 'far'):
        by[dt, enc].append((i, status == 'close', gap, onset, duration))


def compare(items, disjoint):
    pairs = [(i, j) for i, a in enumerate(items) for j, b in enumerate(items)
             if a[1] and not b[1] and (not disjoint or abs(a[0]-b[0]) > 1)]
    if not pairs:
        return None

    def measure(times):
        value = mean(credit(times[i], times[j]) for i, j in pairs)
        if not disjoint:
            c, f = [[t for t, x in zip(times, items) if x[1] == k] for k in [True, False]]
            assert abs(rank(c, f)-value) < 1e-10
        return value

    gaps, starts, lengths = [[r[k] for r in items] for k in [2, 3, 4]]
    null = [measure([t-lengths[(i+offset) % len(items)] for i, t in enumerate(starts)])
            for offset in range(1, len(items))]
    diffs = [(credit(gaps[i], gaps[j])-credit(starts[i], starts[j]), i, j) for i, j in pairs]
    worse = [(items[i][0], items[j][0]) for d, i, j in diffs if d < 0]
    return (measure(gaps), measure(starts), mean(null)), (len(pairs),
            sum(d != 0 for d, i, j in diffs), sum(d for d, i, j in diffs)), worse[:1]


for disjoint in (False, True):
    print('distinct calls required', disjoint, 'end start rotation | N changes net | loss witness')
    groups = defaultdict(list)
    totals = []
    for (d, enc), seq in sorted(by.items()):
        ans = compare(seq, disjoint)
        if ans:
            scores, count, witness = ans
            print(enc, *[round(x, 6) for x in scores], count, witness)
            groups[d].append(scores)
            totals.append(count)
        else:
            print(enc, 'unsupported', len(seq))
    print('N changed net', *map(sum, zip(*totals)))
    daily = {d: list(map(mean, zip(*vs))) for d, vs in groups.items()}
    for omit in ['all', *dates]:
        keep = [v for d, v in daily.items() if d != omit]
        print('pool' if omit == 'all' else 'omit-'+omit, len(keep),
              *[round(mean(z), 6) for z in zip(*keep)])
