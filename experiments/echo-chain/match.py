"""Count-balanced diagnostic conditional on both original passes."""
import csv
from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
parent = runpy.run_path(str(HERE.parent/'echo-dependence/simulate.py'))
RADIUS = 250000
LIMIT = 2000000


def retain(x, y):
    # First still feasible shift, moving to the right end of each open interval.
    left = -LIMIT
    for d in sorted(a-b for a in x for b in y if abs(a-b) < LIMIT+RADIUS):
        if left <= d-RADIUS:
            return False
        left = max(left, d+RADIUS)
        if left > LIMIT:
            return True
    return False


def trial(seed, miss, speed):
    cells = [(r, miss, speed) for r in ('exclusive','two')]
    passed = [parent['run'](seed, c)[3] for c in cells]
    if not all(passed):
        return (*passed, 0, 0, 0, 0, 0)
    groups = [parent['scene'](seed, *c)[0][0] for c in cells]
    sizes = [min(len(g[j]) for g in groups) for j in (0, 1)]
    full = [retain(g[0], g[1]) for g in groups]
    thin = [retain(*(Random(10000000 + 2*seed + j).sample(sorted(g[j]), n)
                     for j, n in enumerate(sizes))) for g in groups]
    assert all(not t or f for t, f in zip(thin, full))
    return (*passed, 1, *full, *thin)


def summarize(batch, miss, speed, rows):
    counts = list(map(sum, zip(*rows)))
    out = dict(batch=batch, miss=miss, speed=speed, seeds=128, cells=len(rows),
               pass_exclusive=counts[0], pass_two=counts[1], paired=counts[2],
               full_false=counts[3], full_true=counts[4], thin_false=counts[5], thin_true=counts[6])
    removed = [list(map(sum, zip(*rows[i::128]))) for i in range(128)]
    for label, j, worst in [('false', 5, max), ('true', 6, min)]:
        rates = [(counts[j]-r[j], counts[2]-r[2]) for r in removed]
        num, den = worst(rates, key=lambda p: Fraction(*p))
        out[label+'_worst_calls'] = num
        out[label+'_worst_pairs'] = den
    return out


def run():
    assert not retain([0], range(-2000000,2000001,500000))
    assert retain([0], range(-2000000,2000001,400000))
    for batch, start in [('original', 102000), ('transfer', 102128)]:
        pooled = []
        for miss, speed in product((.05,.35), (0,2)):
            rows = [trial(seed, miss, speed) for seed in range(start, start+128)]
            yield summarize(batch, miss, speed, rows)
            pooled.extend(rows)
        yield summarize(batch, 'all', 'all', pooled)


if __name__ == '__main__':
    rows = list(run())
    assert (rows[4]['pass_exclusive'], rows[4]['pass_two']) == (358,511)
    with HERE.joinpath('match.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
