"""Post-review paired station-day bootstrap, conditional on observed pools."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import random

HERE = Path(__file__).parent
REPS = 20_000
METHODS = ('gate', 'gate_joint', 'gate_cep', 'gate_uniform')


def primary(name):
    with (HERE / f'id-collisionaudit-{name}.csv').open() as f:
        for r in csv.DictReader(f):
            if r['rule'] == 'near' and r['panel'] == 'nondev':
                yield r


def retained(ranked, n):
    """Missing count among n closest, averaging ties at the cutoff."""
    if not n:
        return 0
    boundary = ranked[n - 1][0]
    below = [missing for gap, missing in ranked if gap < boundary]
    tied = [missing for gap, missing in ranked if gap == boundary]
    return sum(below) + (n - len(below)) * sum(tied) / len(tied)


def count(groups):
    totals = [0.] * 4
    for group in groups:
        n = sum(row[0] for row in group)
        if not n:
            continue
        totals[0] += sum(row[0] and row[1] for row in group)
        for k in (2, 3):
            ranked = sorted((row[k], row[1]) for row in group if row[k] is not None)
            assert n <= len(ranked)
            totals[k - 1] += retained(ranked, n)
            if k == 2:
                totals[3] += n * sum(m for _, m in ranked) / len(ranked)
    return totals


groups = defaultdict(list)
for row in primary('decisions'):
    key = row['site'], row['season'], row['amar']
    groups[key].append((bool(row['gate']), row['present'] == '0',
                        *[Decimal(row[col]) if row[col] else None
                          for col in ('joint_gap', 'cep_gap')]))
keys = sorted(groups)
assert sum(map(len, groups.values())) == 107
summary = {(r['split'], r['method']): float(r['false']) for r in primary('summary')}
omissions = sorted({k for key in keys for k in key[:2]})
print('omitted agreement joint_distance cep_distance uniform_joint')
for omit in [''] + omissions:
    split = 'drop' + omit if omit else 'all'
    observed = count(groups[k] for k in keys if omit not in k[:2])
    for method, value in zip(METHODS, observed):
        assert abs(summary[split, method] - value) < 1e-10
    print(omit or 'none', *(f'{x:.3f}' for x in observed))

rng = random.Random(2237)
strata = [groups[k] for k in keys]
draws = []
for _ in range(REPS):
    values = count([g[rng.randrange(len(g))] for _ in g] for g in strata)
    draws.append([values[0] - x for x in values[1:]])

print('comparison missing_difference p025 p975')
for method, column in zip(METHODS[1:], zip(*draws)):
    ordered = sorted(column)
    delta = summary['all', 'gate'] - summary['all', method]
    print(method, *(f'{v:.3f}' for v in
                    (delta, ordered[499], ordered[19499])))
