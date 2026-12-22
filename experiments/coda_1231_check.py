"""T-1231. Enumerate possible grid starts for each end read via the T-1196 GMT parser."""
from math import isfinite
from pathlib import Path
import runpy
import sys

import numpy as np


STEP = 15000
WINDOWS = {'182': (62236000, 108052000), '186': (83338000, 128792000)}


def enumerate_ends(data, day, displacement):
    lo, hi = WINDOWS[day]
    trains = {}
    for name in ('a', 'b'):
        offset = displacement if name == 'b' else 0
        trains[name] = [(t+offset, stop+offset)
                        for t, stop, code, _, depth, pitch in data[day+name]
                        if code == 'RC' and lo <= t+offset < hi
                        and isfinite(depth) and isfinite(pitch)]
    ages, eligible = [], []
    for a, b in (('a', 'b'), ('b', 'a')):
        for start, stop in trains[a]:
            if stop > hi:
                continue
            for begin, finish in trains[b]:
                if begin >= stop:
                    break
                if finish <= stop:
                    continue
                # Test each integer start in [stop-15s, stop) exactly once.
                grid = np.arange(stop-STEP, stop, dtype=np.int64)
                ok = ((grid >= lo) & (grid+STEP <= hi) &
                      (grid-start >= 5000) & (grid-begin >= 5000))
                selected = np.zeros(STEP, dtype=bool)
                selected[grid[ok] % STEP] = True
                ages.append(stop-begin)
                eligible.append(selected)
    order = np.argsort(ages, kind='stable')
    return np.asarray(ages)[order], np.asarray(eligible)[order]


def errors(age, admitted):
    # Compare the two right-continuous CDFs at each distinct age.
    last = np.r_[age[:-1] != age[1:], True]
    target = (np.flatnonzero(last)+1)[:, None]/len(age)
    exposure = admitted.sum(axis=1)
    weights = np.zeros(len(age))
    np.divide(STEP, exposure, where=exposure > 0, out=weights)
    for p in range(0, STEP, 500):
        use = admitted[:, p:p+500]
        number = use.sum(axis=0)
        assert np.all(number > 0)
        loss = []
        for votes in (use, use*weights[:, None]):
            cdf = np.cumsum(votes, axis=0)[last]
            loss.append(np.max(np.abs(cdf/cdf[-1]-target), axis=0))
        for i, (n, unit, inverse) in enumerate(zip(number, *loss)):
            yield p+i, n, unit, inverse


def main(path):
    reader = Path(__file__).with_name('coda_1196_check.py')
    data = runpy.run_path(str(reader))['tracks'](path)
    for day in WINDOWS:
        for offset in (0, -2000, 2000):
            age, allowed = enumerate_ends(data, day, offset)
            for name in ('all', 'supported'):
                if name == 'supported':
                    keep = allowed.any(axis=1)
                    age, allowed = age[keep], allowed[keep]
                for phase, n, unit, inverse in errors(age, allowed):
                    print('cdf', day, offset, name, phase, len(age), n,
                          f'{unit:.6f}', f'{inverse:.6f}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
