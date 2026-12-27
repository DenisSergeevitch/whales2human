"""Finer unrestricted checkerboards via mixtures of assignments."""

import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment, linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extra import continuous_surface, potentials
from ranks import strips
from score import P, rates


def mean_surface(n, group):
    # A row difference array aggregates strips in O(n) work per forecast.
    delta = np.zeros((n, n+1))
    for times, hz, cum, raw in group:
        w, c = raw
        d = w+c-w*c
        delta[:, 0] += c*(1-w)/d
        if w*c:
            _, i, j, du, integral = strips(n, times, hz, cum, raw)
            whole = n*du*w*c/d
            part = n*n*(integral-j*du/n)*w*c/d
            np.add.at(delta[:, 0], i, whole)
            np.add.at(delta, (i, j), part-whole)
            np.add.at(delta, (i, j+1), -part)
    surface = delta[:, :-1].cumsum(axis=1)/len(group)
    assert -1e-9 < surface.min() and surface.max() < 1+1e-9
    return surface


def fit(a, b, target):
    n = len(a)
    rows = np.arange(n)
    # A uniform draw from all permutations gives independence.
    points = [np.array([a.mean(), b.mean()])-target]
    laws = [None]

    def add(direction):
        cost = direction[0]*a+direction[1]*b
        if n > 256:
            step = n//256
            pick = rows[step//2::step]
            _, _, price = potentials(cost[np.ix_(pick, pick)])
            cost -= np.interp(rows, pick, price)
        _, cols = linear_sum_assignment(cost)
        laws.append(cols)
        points.append(np.array([z[rows, cols].mean() for z in (a, b)])-target)
        return direction @ points[-1]

    for v in np.vstack([np.eye(2), -np.eye(2)]):
        add(v)
    bottom = 0.
    for iteration in range(1, 65):
        pts = np.array(points).T
        ub = np.column_stack([np.vstack([pts, -pts]), -np.ones(4)])
        sol = linprog(np.r_[np.zeros(len(points)), 1.], ub, np.zeros(4),
                      np.array([np.r_[np.ones(len(points)), 0.]]), [1.],
                      options={'primal_feasibility_tolerance': 1e-10,
                               'dual_feasibility_tolerance': 1e-10})
        assert sol.success
        mass = np.maximum(sol.x[:-1], 0.)
        mass /= mass.sum()
        residual = pts @ mass
        top = max(abs(residual))
        dual = -sol.ineqlin.marginals
        direction = dual[:2]-dual[2:]
        assert sum(abs(direction)) < 1+1e-9
        if top <= 1e-6:
            break
        bottom = max(bottom, add(direction))
        if top-bottom <= 1e-7:
            break
    assert bottom <= top+1e-8
    chosen = [(float(x), None if q is None else q.tolist())
              for x, q in zip(mass, laws) if x > 0]
    print('%4d iterations %2d lower %.10f upper %.10f terms %d' %
          (n, iteration, bottom, top, len(chosen)), flush=True)
    return top, direction, dict(n=n, mixture=chosen)


def main():
    codas, _ = P.read_s19a(Path(sys.argv[1]))
    P.mark_disputed(codas)
    study = P.Study([c for c in codas if c.tag in P.FIRST])
    groups = [[], []]
    for k in study.cases:
        t, h = rates(k, study.clocks(k.date))
        cum = np.c_[np.zeros(2), np.cumsum(h*np.diff(t), axis=1)]
        groups[1-k.cue].append((t, h, cum, -np.expm1(-cum[:, -1])))
    target = np.array([98/262, 323/544])
    assert list(map(len, groups)) == [262, 544]
    for n in (128, 256, 512, 1024, 2048, 4096):
        a, b = [mean_surface(n, g) for g in groups]
        gap, direction, best = fit(a, b, target)
        del a, b
        if gap <= 1e-6:
            break
    else:
        cost = continuous_surface(n, groups, direction, target, False)
        print('last direction', *direction, 'assignment and dual', *potentials(cost)[:2])
    Path(sys.argv[2]).write_text(json.dumps(best)+'\n')


if __name__ == '__main__':
    main()
