"""Check a necessary condition for T-300 directly on the April pressure trace."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy.io import loadmat

from . import buzz_arrival as source

LO, HI = 10, 16803  # Covered seconds on calf A, from the plot alignment.


def april_inputs(folder):
    def checked(name):
        path = folder/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != source.SHA[name]:
            raise ValueError(name)
        return path

    data = loadmat(checked('sw16_115aprh10.mat'), variable_names=['p', 'fs'])
    assert data['fs'].item() == 10
    p = data['p'].ravel()
    assert len(p) > HI*10 and np.isfinite(p[LO*10:HI*10+1]).all()
    other = loadmat(checked('sw16_115bprh10.mat'), variable_names=['p', 'fs'])
    with pymupdf.open(checked('calves.pdf')) as pdf:
        marks, ends = source.april(pdf[3].get_drawings(), pdf[5].get_drawings(), LO,
                                   other['p'].size/other['fs'].item(), spans=True)
    assert LO <= min(marks) and np.all(ends >= marks) and max(ends) < HI
    return p, marks, ends


def decisions(p, stride):
    """Rebuild the 10 Hz selection without the forecast or travel routines."""
    first = (LO+240)*10
    for i in range(first+(-first) % stride, (HI-60)*10+1, stride):
        if p[i] < 100:
            continue
        direction = 1 if p[i] > p[i-600] else -1
        if any(direction*(p[j]-p[j-600]) < 20 for j in (i, i-600, i-1800)):
            continue

        def moving(j):
            tail = direction*(p[j-150:j+1]-p[j])
            return tail[0] <= -3 and max(tail) <= 2

        if moving(i) and moving(i-1800):
            back = direction*(p[i:i+601]-p[i+600])
            yield i, int(max(back) >= 10 and back[-151] >= 3)


def check(folder, lines):
    p, marks, ends = april_inputs(folder)
    y = {i//10: v for i, v in decisions(p, 30)}
    observed = {t: int(any(t-180 <= x < t-120 for x in marks)) for t in y}
    cases, tails = {}, {}
    for line in lines:
        if line.startswith('case '):
            _, n, day, who, t, label, _, _, flag, *_ = line.split()
            if day == 'April':
                key = int(n), int(t)
                assert who == day and key not in cases
                cases[key] = int(label), int(flag)
        elif line.startswith('pass '):
            run = json.loads(line[5:])
            a, = [r for r in run['dates'] if r['day'] == 'April']
            assert run['n'] not in tails and run['phase'] == 3*((run['n']-1)//3)
            tails[run['n']] = a['tail']
    assert cases == {(t % 300+j, t): (y[t], observed[t]) for t in y for j in (1, 2, 3)}
    assert set(tails) == set(range(1, 301))
    # Forward displacement of a cluster. Include the open endpoint for the bound.
    gap, t, x = min((max(0, t-180-x, x-(t-120)), t, x)
                    for t in y if y[t] for x in marks)
    print('eligible, turns, marked, marked turns', len(y), sum(y.values()),
          sum(observed.values()), sum(y[t]*observed[t] for t in y))
    print('nearest gap, decision, mark', round(gap, 3), t, round(x, 3))

    # Move marks forward on the circle, independently of the scorer's backward queries.
    width = HI-LO
    shifts = range(60, width, 60)
    rotated = LO+(marks[:, None]-LO+np.array(shifts)) % width
    sizes, blanks = [], []
    for h in range(0, 300, 3):
        cut = [t for t in y if t % 300 == h]
        sizes.append(len(cut))
        hit = np.zeros(len(shifts), dtype=bool)
        for t in cut:
            hit |= ((rotated >= t-180) & (rotated < t-120)).any(axis=0)
        empty = len(shifts)-int(hit.sum())
        blanks.append(empty)
        if not any(y[t]*observed[t] for t in cut):
            for j in (1, 2, 3):
                tied_or_better, valid, total = tails[h+j]
                assert empty <= tied_or_better <= valid == total == len(shifts)

    # Each mark visits a fixed half-open minute at most once across nonzero
    # shifts. Their positions on the circle are separated by at least 60 s.
    assert width-(shifts[-1]-shifts[0]) >= 60
    floor = len(shifts)-len(marks)*max(sizes)
    assert min(blanks) >= floor
    print('per cut, decisions and empty rotations', min(sizes), max(sizes),
          min(blanks), max(blanks), 'of', len(shifts))
    closest = [3*i for i, n in enumerate(blanks) if n == min(blanks)]
    print('guaranteed empty', floor, 'closest cuts', closest)
    assert min(sizes) > 0 and gap > 20 and 20*floor >= len(shifts)

    # Does sampling only every 30th pressure tick miss a short opportunity?
    native = dict(decisions(p, 1))
    assert {i//10: v for i, v in native.items() if i % 30 == 0} == y
    sizes = np.bincount(np.array(list(native)) % 3000, minlength=3000)
    turning = np.array([i for i, hit in native.items() if hit])
    runs = np.split(turning, np.where(np.diff(turning) > 1)[0]+1)
    print('turning decision runs (s)', [(int(r[0])/10, int(r[-1])/10) for r in runs])
    distance, tick, a, b = min(
        (max(0, i/10-180-b, a-(i/10-120)), i, a, b)
        for i in turning for a, b in zip(marks, ends, strict=True))
    bound = len(shifts)-len(marks)*max(sizes)
    print('native decisions, turns, cut range, guaranteed empty',
          len(native), sum(native.values()), min(sizes), max(sizes), bound)
    print('nearest span gap, decision, first, last',
          round(distance, 3), tick/10, round(a, 3), round(b, 3))
    assert min(sizes) > 0 and distance > 20 and 20*bound >= len(shifts)


if __name__ == '__main__':
    check(Path(sys.argv[1]), sys.stdin)
