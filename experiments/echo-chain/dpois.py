"""Poisson splitting versus independent half-rate inputs to deficit.py."""
import csv
from pathlib import Path
from random import Random
import runpy
import sys

HERE = Path(__file__).resolve().parent


def windows(seed, miss, arm):
    rng = Random(30000000 + 2*seed + arm)
    rate = (1-miss)/.65

    def arrivals(r):
        t = rng.expovariate(r)
        while t < 24:
            yield int(t*1000000)
            t += rng.expovariate(r)

    result = []
    for _ in range(2):
        if arm == 0:
            x, y = [], []
            for mark in arrivals(rate):
                (x, y)[rng.randrange(2)].append(mark)
        else:
            x, y = list(arrivals(rate/2)), list(arrivals(rate/2))
        result.append((x, y))
    return result


def summarize(trial, miss, arm):
    n = eligible = flags = zero = total = 0
    for seed in range(102256, 102384):
        pair = windows(seed, miss, arm)
        counts = [len(g) for w in pair for g in w]
        ok, flag, base = trial(pair)
        assert bool(ok) == (min(counts) >= 6)
        assert ok or not (flag or base)
        n += 1
        eligible += int(ok)
        flags += bool(flag)
        zero += bool(base)
        total += sum(counts)

    def ratio(k, den):
        return f'{k/den:.6f}' if den else ''

    def worst(k):
        return ratio(min(k, n-1) if arm else max(0, k-1), n-1)

    return dict(control=('split', 'independent')[arm], miss=miss, minutes=n,
                expected_per_group_window=f'{12*(1-miss)/.65:.4f}',
                observed_per_group_window=f'{total/(4*n):.4f}', eligible=eligible,
                eligible_rate=ratio(eligible, n), flags=flags, zero=zero,
                flag_rate=ratio(flags, n), zero_rate=ratio(zero, n),
                flag_eligible=ratio(flags, eligible), zero_eligible=ratio(zero, eligible),
                worst_flag=worst(flags), worst_zero=worst(zero))


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    trial = runpy.run_path(str(folder/'deficit.py'))['trial']
    rows = [summarize(trial, miss, arm) for miss in (.05, .35) for arm in (0, 1)]
    with (HERE/'dpois.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
