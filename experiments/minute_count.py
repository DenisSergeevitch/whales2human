"""Lower bounds on shared feeding-buzz starts from two one-minute grids."""
from collections import Counter, defaultdict, namedtuple
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

SHA = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
Bin = namedtuple('Bin', 'time tag row flag')
Solution = namedtuple('Solution', 'starts cells forced')


def load(root):
    path = root / 'S160W/Supplementary_data.Rdata'
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Input version')
    m = rdata.read_rda(path)['mtab']
    tracks = {}
    for tag in ('250a', '250b', '248a', '248b'):
        rows = np.flatnonzero(m.ind == 'sw19_' + tag)
        table = m.iloc[rows]
        times, flags = table[['datetime', 'BUZZ_pres']].to_numpy(float, na_value=np.nan).T
        ticks = np.rint(times * 10).astype(int)
        if max(abs(times * 10 - ticks)) > .0001 or np.any(np.diff(sorted(ticks)) != 600):
            raise ValueError('Irregular clock')
        if not np.isin(flags[np.isfinite(flags)], [0, 1]).all():
            raise ValueError('Unknown flag encoding')
        tracks[tag] = [Bin(int(t), tag[-1], int(r+1), int(v)) for t, r, v
                       in zip(ticks, rows, flags) if np.isfinite(v)]
        print(tag, 'total known positive', len(rows), len(tracks[tag]), int(np.nansum(flags)))
    return tracks


def closed_paths(bins):
    # Keep all known zeros as boundaries that prohibit starts.
    starts = defaultdict(list)
    for b in bins:
        starts[b.time].append(b)
        starts[b.time+600]
    positive = {b for b in bins if b.flag}
    free, covered = set(), set()
    paths = []
    active = []
    for t in sorted(starts):
        active = [v for v in active if v.time+600 > t] + starts[t]
        if len(active) == 1 and active[0].flag:
            free.add(active[0])
        if len(active) == 2 and all(v.flag for v in active):
            # At distinct clock phases consecutive occupied cells
            # can share only the later-starting bin of the first.
            u, v = sorted(active)
            covered.update(active)
            if paths and paths[-1][-1] == u:
                paths[-1].append(v)
            else:
                paths.append([u, v])
    conflict = positive - (covered | free)
    closed = [p for p in paths if free.isdisjoint(p)]
    omitted = positive - {v for p in closed for v in p} - conflict
    return closed, omitted, conflict


def bounds(path):
    # For each possible incoming cell state, keep one minimum
    # and the intersection of forced bins over ALL feasible prefixes.
    state = {0: Solution(0, (), frozenset())}
    for i, v in enumerate(path):
        new = {}
        for left, old in state.items():
            for right in ((0,) if i == len(path)-1 else (0, 1)):
                if left + right == 0:
                    continue
                forced = old.forced | {v} if left and right else old.forced
                cells = old.cells + (right,) if i < len(path)-1 else old.cells
                best = (old.starts + right, cells)
                if right in new:
                    other = new[right]
                    best = min(best, (other.starts, other.cells))
                    forced = forced & other.forced
                new[right] = Solution(*best, forced)
        state = new
    return state[0]


def counts(bins):
    freq = Counter(v.tag for v in bins)
    return [freq['a'], freq['b']]


def totals(paths, solutions):
    a, b = counts(v for p in paths for v in p)
    n = sum(s.starts for s in solutions)
    forced = sorted(v for s in solutions for v in s.forced)
    # One start covers exactly one A and one B. An offset minute
    # meets at most two cells, so all minima are attained together.
    return [len(paths), a, b, n, n-a, n-b, *counts(forced)]


def synthetic():
    def chain(n, side=0):
        return [Bin(i * 300, 'ab'[(i+side) % 2], i+1, 1) for i in range(n)]

    for n, starts, obligatory in ((2, 1, 0), (3, 2, 1), (5, 3, 0)):
        p = chain(n)
        s = bounds(p)
        assert s.starts == starts and len(s.forced) == obligatory
    opposite = [chain(3), chain(3, 1)]
    assert totals(opposite, [bounds(p) for p in opposite]) == [2, 3, 3, 4, 1, 1, 1, 1]
    print('synthetic 2, 3, 5 and opposite 3+3 passed')


def label(v):
    return v.tag + str(v.row)


def report(paths, details):
    sol = [bounds(p) for p in paths]
    print('all', *totals(paths, sol))
    if not paths:
        print('inconclusive')
        return
    print('trim', *totals(paths[1:-1], sol[1:-1]))
    for n in sorted(set(map(len, paths))):
        rows = [p for p in paths if len(p) == n]
        fits = [s for p, s in zip(paths, sol) if len(p) == n]
        print('size', n, *totals(rows, fits))
    forced = sorted(v for s in sol for v in s.forced)
    failing = [i for i, (p, s) in enumerate(zip(paths, sol)) if s.starts*2 > len(p)]
    print('failing components', len(failing), 'earliest forced', label(forced[0]) if forced else '-')
    show = set()
    if failing:
        show.add(min(failing, key=lambda i: (len(paths[i]), paths[i][0])))
    if forced:
        show.add(next(i for i, p in enumerate(paths) if forced[0] in p))
    for i, (p, s) in enumerate(zip(paths, sol)):
        if details or i in show:
            print('component', i+1, ','.join(map(label, p)), ''.join(map(str, s.cells)),
                  ','.join(map(label, sorted(s.forced))) or '-')


if __name__ == '__main__':
    synthetic()
    data = load(Path(sys.argv[1]))
    print('columns: components A B min_starts min_double_A min_double_B forced_A forced_B')
    for name in ('250', '248'):
        for shift in ([0, -10, 10, 248] if name == '250' else [0, -10, 10]):
            bins = data[name+'a'] + [b._replace(time=b.time+shift) for b in data[name+'b']]
            closed, omitted, conflict = closed_paths(bins)
            print('grid', name, shift, 'omitted', *counts(omitted), 'conflicts', *counts(conflict))
            if conflict:
                print('impossible', label(min(conflict)))
                continue
            report(closed, '--details' in sys.argv)
