"""Recount capped waits from decimal times, enumerate disjoint sets by conflict component."""
import csv, sys, itertools
from pathlib import Path
from decimal import Decimal
from statistics import mean
here = Path(sys.argv[2])


def read(p):
    with p.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
raw = read(Path(sys.argv[1]) / 'S01/sperm-whale-dialogues.csv')
rows = read(here / 'pairs.csv')


def span(s, late):
    a, b, c, z = [raw[int(i) - 2] for i in s.split()]
    assert all((r['REC'] == a['REC'] for r in [b, c, z]))
    assert [int(r['Whale']) == 1 for r in (a, b, c, z)] == [True, True, False, True]
    t, u, v, w = [Decimal(r['TsTo']) for r in (a, b, c, z)]
    assert (3 * (v - u) > 2 * (u - t)) == late
    return (min(Decimal(2), w - 2 * u + t) * 1000, {i for i, r in enumerate(raw, 2) if r['REC'] == a['REC'] and t <= Decimal(r['TsTo']) <= w})
blocks = {}
diff = {}
for i, r in enumerate(rows):
    x, a = span(r['late'], True)
    y, b = span(r['early'], False)
    assert a | b == set(map(int, r['all_rows'].split()))
    diff[i] = float(x - y)
    assert abs(diff[i] - float(r['delta_ms'])) < 1e-06
    if not a & b:
        blocks[i] = a | b


def count(selected):
    todo = set(selected) & set(blocks)
    result = [()]
    while todo:
        comp = {todo.pop()}
        while True:
            adjacent = {j for j in todo if any((blocks[j] & blocks[i] for i in comp))}
            if not adjacent:
                break
            comp.update(adjacent)
            todo -= adjacent
        for n in range(len(comp), 0, -1):
            good = [sub for sub in itertools.combinations(comp, n) if all((not blocks[i] & blocks[j] for i, j in itertools.combinations(sub, 2)))]
            if good:
                break
        result = [r + g for r in result for g in good]
    values = [mean((diff[i] for i in keys)) for keys in result]
    return (len(result[0]), len(result), min(values), max(values))
for day in ['', '061', '078', '085', '090']:
    test = 'omit ' + day if day else 'original'
    ref = next((r for r in read(here / 'sensitivity.csv') if r['test'] == test))
    ans = count([i for i, r in enumerate(rows) if r['day'] != day])
    assert all((abs(v - float(ref[k])) < 1e-06 for v, k in zip(ans, ['max_pairs', 'solutions', 'min_ms', 'max_ms'])))
    print(test, ans)
