"""Recompute the comparisons in the adjacent plan from the pinned release."""

from itertools import product
from collections import defaultdict
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('clip-index/result.txt',
            '2f1114243e08b07719e3dc45af43f6cc5ada468006a3bfd3e3c1f67206074489')


table = defaultdict(dict)
for row in rows:
    f = row.split()
    if f[0] == 'order' and (f[2].startswith('kind=') or f[2] == 'all'):
        n, win, length, lose, amb, unmapped, malformed, target, control = map(int, f[3:12])
        assert not length and target-win == control-lose >= 0
        table[f[2]][int(f[1])] = (n, target, control, target-win)


def solve(key):
    # i,j index first complete target and first complete decoy, 3 for never.
    cells = list(product(range(4), repeat=2))
    constraints, margins, wins = [], [], []
    for k, ms in enumerate([2, 5, 10]):
        n, a, b, both = table[key][ms]
        wins.append(a-both)
        margins.extend([n, a, b, both])
        constraints.extend([[1]*16, [i <= k for i, j in cells],
                            [j <= k for i, j in cells],
                            [i <= k and j <= k for i, j in cells]])
    x = np.array(constraints, dtype=int)
    y = np.array(margins)
    # One cell wins throughout. Optimize over integer tables.
    score = np.array([int(i == 0 and j == 3) for i, j in cells])
    bounds = []
    for sign in [1, -1]:
        r = milp(sign*score, integrality=1, bounds=Bounds(0, n),
                 constraints=LinearConstraint(x, y, y))
        assert r.success, key
        z = np.rint(r.x).astype(int)
        assert (z >= 0).all() and np.array_equal(x @ z, y)
        assert abs(r.fun - sign*z[3]) < 1e-6
        # Of the earliest hits, remove all that ever admit a control.
        assert z[3] == table[key][2][1] - sum(z[:3])
        bounds.append(z[3])
    early = max(0, table[key][2][1] - table[key][5][3])
    late = max(0, table[key][5][1] - table[key][10][3])
    simple = max(0, early+late-wins[1])
    assert simple == max(0, table[key][2][1]-table[key][10][3])
    assert simple <= bounds[0] <= bounds[1] <= min(wins)
    return [n, *wins, simple, *bounds]


print('kind n wins_at_2_5_10 elementary_lower exact_min exact_max')
answers = {k: solve(k) for k in table}
total = answers.pop('all')
print('all', *total)
for k in sorted(answers):
    print(k, *answers[k])
pooled = list(map(sum, zip(*answers.values())))
assert pooled[:4] == total[:4]
print('partitioned', *pooled)
large = max((k for k in answers if k != 'kind=-'), key=lambda k: answers[k][0])
print('omit', large, *[x-y for x, y in zip(pooled, answers[large])])

# Added after the type analysis. Date margins constrain the same release.
dates = defaultdict(dict)
for row in rows:
    f = row.split()
    if f[0] == 'order' and f[2].startswith('date='):
        a, b, win, lose = (int(f[i]) for i in (10, 11, 4, 6))
        assert a-win == b-lose
        dates[f[2]][int(f[1])] = (a, a-win, win)
assert [sum(g[k][2] for g in dates.values()) for k in (2, 5, 10)] == total[1:4]
print('date lower bound', sum(max(0, g[2][0]-g[10][1]) for g in dates.values()))
