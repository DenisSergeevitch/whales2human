"""Recompute the equal-date envelope with either end of the pair list."""
import runpy
import sys
from collections import defaultdict
from pathlib import Path


def audit(label, scenes, check):
    days = defaultdict(list)
    for d, n, scores in scenes:
        days[d].append((n, scores))
    means = []
    for d, rows in sorted(days.items()):
        n = sum(size for size, _ in rows)
        bounds = [sum(f(v) for _, v in rows) / n for f in (min, lambda v: v[0], max)]
        print(label, d, n, *(f'{x:.12f}' for x in bounds))
        means.append(bounds)
    print(label, 'all', sum(n for _, n, _ in scenes),
          *(f'{sum(column)/len(days):.12f}' for column in zip(*means)))
    check['report'](label, [(d, n, check['fronts'](v)) for d, n, v in scenes])


def helper(i, name):
    return runpy.run_path(sys.argv[i] if i < len(sys.argv) else str(Path(__file__).with_name(name)))


load = helper(2, 'maps.py')['load']
check = helper(3, 'check.py')
print('cap day targets lower recorded upper')
print('cap dates targets pairs action zero budget previous reached')
for label in ('first', 'last'):
    audit(label, load(Path(sys.argv[1]), last=label == 'last'), check)
