"""Recompute the comparisons in the adjacent plan from the pinned release."""

from collections import Counter, defaultdict
from csv import DictReader
from itertools import product
from fractions import Fraction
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

# Post-score diagnostic. Check catalogue delays for voice exclusions.
catalogue = Counter()
for dt, enc, i, long, status, *_ in transitions:
    if status == 'missing':
        a, b = calls[enc][i:i+2]
        diff = abs(float(a['delay_ms'])-float(b['delay_ms']))
        catalogue[long, 'close' if diff <= .3 else 'far' if diff >= 1 else 'ambiguous'] += 1
print('voice exclusions using catalogue delays', sorted(catalogue.items()))
dates = sorted({r[0] for r in transitions})


def bound(omit, unknown):
    cells = []
    for long in (False, True):
        c = Counter(r[4] for r in transitions if r[0] != omit and r[3] == long)
        u = sum(c[key] for key in unknown)
        cells.append((c['close'], u, u+c['close']+c['far']))
    (a, u, s), (b, v, t) = cells
    if not s or not t:
        print(omit, 'unsupported')
        return
    low = Fraction(b, t)-Fraction(a+u, s)
    high = Fraction(b+v, t)-Fraction(a, s)
    values = [Fraction(b+y, t)-Fraction(a+x, s)
              for x, y in product(range(u+1), range(v+1))]
    assert (min(values), max(values)) == (low, high)
    need = next((y for y in range(v+1) if (b+y)*s > (a+u)*t), 'impossible')
    print(omit, *cells, round(float(low)*100, 4), round(float(high)*100, 4), need)


for keys in [('ambiguous', 'missing'), ('missing',), ('ambiguous',)]:
    print('unknown', keys, 'short and long (close, unknown, all) min_pp max_pp needed')
    for omit in ['all', *dates]:
        bound(omit, keys)

# Diagnostic after scoring. Keep recorded delays even when the voice key is absent.
print('all catalogue delays, even without voices')
resolved = []
for dt, enc, i, long, status, *times in transitions:
    a, b = calls[enc][i:i+2]
    diff = abs(float(a['delay_ms']) - float(b['delay_ms']))
    label = 'close' if diff <= .3 else 'far' if diff >= 1 else 'ambiguous'
    resolved.append((dt, enc, i, long, label, *times))
transitions = resolved
for omit in ['all', *dates]:
    bound(omit, ['ambiguous'])
