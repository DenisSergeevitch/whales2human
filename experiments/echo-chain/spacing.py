"""A continuous relative-delay search on labelled simulated arrival times."""
from bisect import bisect_left, bisect_right
from itertools import product
from pathlib import Path
import csv
import runpy

HERE = Path(__file__).resolve().parent
SIM = runpy.run_path(str(HERE.parent/'echo-dependence'/'simulate.py'))
LIMIT = 2_000_000
GAP = 250_000


def incompatible(x, y):
    """Cover the closed search range by open forbidden intervals."""
    intervals = []
    for t in x:
        lo = bisect_right(y, t-LIMIT-GAP)
        hi = bisect_left(y, t+LIMIT+GAP)
        intervals.extend((t-u-GAP, t-u+GAP) for u in y[lo:hi])
    candidate = -LIMIT
    for left, right in sorted(intervals):
        if left >= candidate:
            return False
        candidate = max(candidate, right)
        if candidate > LIMIT:
            return True
    return False


def trial(seed, cell):
    if not SIM['run'](seed, cell)[3]:
        return 0, 0, 0, 0
    a = SIM['scene'](seed, *cell)[0][0]
    x, y = sorted(a[0]), sorted(a[1])
    n = len(x)+len(y)
    return 1, int(n > 241), int(n > 168), int(incompatible(x, y))


def main():
    rows = []
    for start, regime, miss, speed in product((102000,102128), ('exclusive','two'), (.05,.35), (0,2)):
        trials = [trial(i, (regime,miss,speed)) for i in range(start,start+128)]
        totals = list(map(sum, zip(*trials)))
        loo = [totals[-1]-t[-1] for t in trials]
        rows.append([start,regime,miss,speed,len(trials),*totals,min(loo),max(loo)])
    assert [sum(r[5] for r in rows if r[:2]==[102000,g]) for g in ('exclusive','two')] == [358,511]
    with (HERE/'spacing.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('start regime miss speed minutes parent over241 over168 kept omit_min omit_max'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main()
