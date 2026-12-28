"""Predict a deficit of close arrivals in a subsequent time window."""
from bisect import bisect_left
import csv
from itertools import product
from pathlib import Path
from random import Random
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
parent = run_path(str(HERE/'rate.py'))
sim = parent['simulate']
WIDTH = 24_000_000
RADIUS = 250_000


def costs(groups, shifts):
    """Sum triangular costs by prefix sums over periodic differences."""
    x, y = groups
    d = sorted((int(t)-int(u)) % WIDTH for t in x for u in y)
    ext = [v-WIDTH for v in d]+d+[v+WIDTH for v in d]
    sums = [0]
    for v in ext:
        sums.append(sums[-1]+v)
    for s in shifts:
        s = int(s) % WIDTH
        a = bisect_left(ext, s-RADIUS)
        b = bisect_left(ext, s)
        c = bisect_left(ext, s+RADIUS)
        yield ((b-a)*(RADIUS-s)+sums[b]-sums[a]
               +(c-b)*(RADIUS+s)-sums[c]+sums[b])


def fit(groups):
    grid = range(-2_000_000, 2_000_001, 10_000)
    values = list(costs(groups, grid))
    best = min(values)
    tied = [s for s, v in zip(grid, values) if v == best]
    return tied[(len(tied)-1)//2]


def warn(groups, shift):
    values = list(costs(groups, range(shift, shift+WIDTH, 240_000)))
    return int(sum(v <= values[0] for v in values) <= 5)


def trial(windows):
    early, late = windows
    if min(map(len, early)) < 6:
        return 0, 0, 0
    shift = fit(early)
    if min(map(len, late)) < 6:
        return 0, 0, 0
    return 1, warn(late, shift), warn(late, 0)


def windows(paths):
    return [tuple(sorted(t-start for t in paths.get(i, {}) if start <= t < start+WIDTH)
                  for i in (0, 1)) for start in (3_000_000, 33_000_000)]


def main():
    rows = []
    for name, draw in [('original', Random), ('wide', parent['Wide'])]:
        with patch.object(sim, 'Random', draw):
            for cell in product(('exclusive','two'), (.05,.35), (0,2)):
                results = [trial(windows(sim.scene(seed,*cell)[0][0]))
                           for seed in range(102256,102384)]
                eligible, flags, zero = map(sum,zip(*results))
                omit = [flags-v for _,v,_ in results]
                rows.append([name,*cell,len(results),eligible,flags,zero,min(omit),max(omit)])
    with (HERE/'deficit.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('spacing regime miss speed minutes eligible flags zero omit_min omit_max'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main()
