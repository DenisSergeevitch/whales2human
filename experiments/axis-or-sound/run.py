"""Replay the published tables. Run with Python 3.11+ from the repository root."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path


def load(name, digest):
    path = Path('experiments') / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Input changed: {name}')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


rows = load('adeon-spacing/planted.csv',
            'ce71a1fd31eb74b79a0187ae3a1d8549072db65d07ad0185fd01cf8d95efcc0a')

limit = D('0.3')
by_day = defaultdict(Counter)
excluded = Counter()
examples = {}
opposite = 0
both = 0
for i, r in enumerate(rows, 1):
    if int(r['one_pulse']):
        excluded['single pulse'] += 1
        continue
    if not r['first_ms'] or not r['second_ms']:
        excluded['missing reader'] += 1
        continue
    a, b = D(r['first_ms']), D(r['second_ms'])
    if abs(a - b) > limit:
        excluded['disagreement'] += 1
        continue
    x = (a + b) / 2 - D(r['whale_ms'])
    y = (a + b) / 2 - D(r['sound_ms'])
    case = (int(abs(x) > limit), int(abs(y) > limit))
    by_day[r['host'].split('.')[1][:8]][case] += 1
    examples.setdefault(case, i)
    opposite += int(case == (1, 1) and x * y < 0)
    axes = [round(D(r[k]) * 10000) for k in ('whale_ms', 'sound_ms')]
    twice = round((a + b) * 10000)
    both += int(all(abs(twice - 2 * z) > 6000 for z in axes))

total = sum(by_day.values(), Counter())
assert sum(total.values()) + sum(excluded.values()) == len(rows)
assert total[1, 1] == both
print('input', len(rows), 'exclusions', dict(excluded))
print('example data row per (axis miss, sound miss)', examples)
print('miss both with opposite signs', opposite)
print('date, neither, axis only, sound only, both, remaining both minus axis-only')
for day, c in sorted(by_day.items()):
    print(day, c[0, 0], c[1, 0], c[0, 1], c[1, 1],
          total[1, 1] - c[1, 1] - total[1, 0] + c[1, 0])
print('total', total[0, 0], total[1, 0], total[0, 1], total[1, 1])
