"""Small checks with analytic answers. No field inputs."""

from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ranks import cells, solve
from extra import lower_counts, potentials


def integration():
    n = 8
    t = np.array([0., 3., 15.])
    for rate in (.015, .3, 2.):
        hz = np.full((2, 2), rate)
        p = 1 - np.exp(-15*rate)
        expected = (np.tri(n, k=-1) + .5*np.eye(n))*p/(2-p) + (1-p)/(2-p)
        np.testing.assert_allclose(cells(n, t, hz)[0], expected, atol=1e-12)
    for side in (0, 1):
        hz = np.array([[.1, .6], [.7, .15]])
        hz[side] = 0.
        np.testing.assert_allclose(cells(n, t, hz)[0], float(side == 0))
    rng = np.random.default_rng(3462)
    t = np.array([0., .1, .19, 3., 8., 15.])
    for _ in range(25):
        hz = rng.uniform(.05, 1., (2, len(t)-1))
        hz[np.arange(2), rng.integers(0, len(t)-1, 2)] = 0.
        a = cells(n, t, hz)[0]
        b = cells(n, t, hz[::-1])[0]
        np.testing.assert_allclose(a+b.T, 1., atol=1e-11)
        fine = cells(2*n, t, hz)[0]
        np.testing.assert_allclose(a, fine.reshape(n, 2, n, 2).mean((1, 3)), atol=1e-11)
    # F_C - F_W for rates 2 and 1 reaches 1/4 at log(2) seconds.
    hz = np.array([[1., 1.], [2., 2.]])
    cum = hz[:, :1]*np.array([0., 3., 15.])
    np.testing.assert_allclose(lower_counts(t[[0, 3, 5]], hz, cum, np.ones(2)),
                               [0., .25, 1-np.exp(-6), 0., .25], atol=1e-12)
    print('analytic races, zero rates, swapped sides, subdivision, timing bound passed')


def optimization():
    # In the first arm every diagonal cell wins, in the second they lose.
    a = np.array([np.eye(4), 1-np.eye(4)])
    target = np.array([.5, .5])
    cap, _, _, _ = solve(a, a, target, cap=True)
    assert abs(cap-2) < 1e-10
    gap, _, _, _ = solve(a, a, np.array([.2, .4]), symmetric=True)
    assert abs(gap-.2) < 1e-10
    rng = np.random.default_rng(2720)
    for n in range(2, 8):
        cost = rng.normal(size=(n, n))
        a, b, _ = potentials(cost)
        best = min(cost[np.arange(n), list(q)].mean() for q in permutations(range(n)))
        assert abs(a-best) < 1e-9 and abs(b-best) < 1e-9
    x = rng.uniform(size=(256, 256))
    y = np.repeat(np.repeat(x, 4, axis=0), 4, axis=1)
    a, b, _ = potentials(y)
    best = x[linear_sum_assignment(x)].mean()
    assert abs(a-best) < 1e-8 and abs(b-best) < 1e-8
    print('density cap, minimax, assignments and dual bounds passed')


if __name__ == '__main__':
    integration()
    optimization()
