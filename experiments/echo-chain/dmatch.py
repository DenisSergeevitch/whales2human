"""Equal arrival counts for the two regimes in each path and window."""
from itertools import product
from pathlib import Path
from random import Random
from unittest.mock import patch
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
rate = runpy.run_path(str(HERE/'rate.py'))
sim = rate['simulate']


def windows(seed, regime, miss, speed):
    paths = sim.scene(seed, regime, miss, speed)[0][0]
    return [tuple(sorted(t-lo for t in paths.get(j, {}) if lo <= t < lo + 24_000_000)
                  for j in (0, 1)) for lo in (3_000_000, 33_000_000)]


def thin(w, sizes, seed):
    return [tuple(sorted(Random(10000000 + 4*seed + 2*k + j).sample(times, sizes[k][j]))
                  for j, times in enumerate(pair)) for k, pair in enumerate(w)]


def paired(trial, seed, miss, speed):
    raw = [windows(seed, regime, miss, speed) for regime in ('exclusive','two')]
    sizes = [tuple(min(len(x[k][j]) for x in raw) for j in range(2)) for k in range(2)]
    eligible = min(map(min, sizes)) >= 6
    matched = [thin(w, sizes, seed) for w in raw]
    assert all([tuple(map(len, p)) for p in w] == sizes for w in matched)
    out = {'eligible': int(eligible)}
    for label, w, m in zip(('exclusive','two'), raw, matched):
        ready, flag, zero = trial(m)
        assert bool(ready) == eligible
        original = bool(eligible and trial(w)[1])
        out[label] = int(ready and flag)
        out[label+'_zero'] = int(ready and zero)
        out[label+'_full'] = int(original)
        out[label+'_gained'] = int(ready and flag and not original)
        out[label+'_lost'] = int(original and not flag)
    out['both'] = out['exclusive'] * out['two']
    return out


def evaluate(trial):
    for name, cls in [('original', Random), ('wide', rate['Wide'])]:
        with patch.object(sim, 'Random', cls):
            for miss, speed in product((.05,.35), (0,2)):
                rows = [paired(trial, seed, miss, speed) for seed in range(102256,102384)]
                counts = {k: sum(row[k] for row in rows) for k in rows[0]}
                yield dict(intervals=name, miss=miss, speed=speed, minutes=len(rows), **counts,
                           omit_n=len(rows)-1,
                           exclusive_min=min(counts['exclusive']-r['exclusive'] for r in rows),
                           two_max=max(counts['two']-r['two'] for r in rows))


if __name__ == '__main__':
    driver = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'deficit.py'
    sys.path.insert(0, str(driver.parent))
    rows = list(evaluate(runpy.run_path(str(driver))['trial']))
    with (HERE/'dmatch.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
