"""After the first scores. Continuous certificates, contrasts and timing."""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ranks import cells, rank_times, solve
from score import P, rates, visible


def lower_counts(times, hazards, cum, end):
    """For an early win, maximize each CDF difference up to 3 and 15 s."""
    w, c = hazards
    elapsed = np.diff(times)
    # On a segment the CDF difference is stationary where the
    # two scaled exponential densities coincide.
    test = (w > 0) & (c > 0) & (w != c)
    offset = ((np.log(w[test]/c[test]) - cum[0, :-1][test] + cum[1, :-1][test])
              / (w[test]-c[test]))
    offset = np.clip(offset, 0., elapsed[test])
    points = np.r_[times, times[:-1][test]+offset]
    f = -np.expm1(-np.c_[cum, cum[:, :-1][:, test]+hazards[:, test]*offset])
    diff = f[0]-f[1]
    short = diff[points <= 3]
    return np.array([short.max(), -short.min(), f[:, np.searchsorted(times, 3)].max(),
                     diff.max(), -diff.min()]) / min(1., sum(end))


def continuous_surface(n, cases, weights, target, sym):
    """Lower bound on a weighted error for any coupling, singular or not."""
    cost = np.zeros((n, n+1))
    constant = -weights @ target
    for group, alpha in zip(cases, weights):
        if not alpha:
            continue
        for times, hz, cum, raw in group:
            w, c = raw
            d = w+c-w*c
            constant += alpha * c*(1-w)/d / len(group)
            if not w*c:
                continue
            # Number of columns certainly (possibly for a negative
            # coefficient) won by C in each equal-width W rank row.
            cut = rank_times(n, times, hz[0], cum[0], w)
            edge = -np.expm1(-np.interp(cut, times, cum[1]))/c
            if alpha > 0:
                k = np.ceil(n * (np.r_[0., edge] - 1e-10)) - 1
            else:
                k = np.floor(n * (np.r_[edge, 1.] + 1e-10)) + 1
            weight = alpha * w*c/d / len(group)
            cost[:, 0] += weight
            cost[np.arange(n), np.clip(k.astype(int), 0, n)] -= weight
    cost = cost[:, :-1].cumsum(axis=1) + constant
    return (cost+cost.T)/2 if sym else cost


def potentials(cost):
    """Return primal and independent feasible dual bounds for an assignment.

    Relax the differences on columns implied by a candidate assignment.
    Taking each row's minimum residual gives a VALID lower bound at every
    iteration, irrespective of optimality or convergence.
    """
    # Subtract coarser column prices to speed up the assignment.
    # Every assignment spends each price exactly once.
    n = len(cost)
    if n > 256:
        _, _, prices = potentials(cost[2::4, 2::4])
        v = np.interp(np.arange(n), np.arange(2, n, 4), prices)
    else:
        v = np.zeros(n)
    rows, cols = linear_sum_assignment(cost-v)
    obj = cost[rows, cols].mean()
    for step in range(128):
        for i in (rows if step % 2 == 0 else rows[::-1]):
            np.minimum(v, cost[i] + (v[cols[i]] - cost[i, cols[i]]), out=v)
        u = np.array([(row-v).min() for row in cost])
        bound = u.mean()+v.mean()
        if obj - bound < 1e-9:
            break
    assert bound <= obj + 1e-10
    return obj, bound - 1e-11, v


def limits(cases, exact, target):
    for sym in (False, True):
        gap, _, _, weights = solve(exact, exact, target, sym)
        assert sum(abs(weights)) < 1+1e-10
        print('symmetric' if sym else 'any', '64-bin fit %.9f weights %.10f %.10f' %
              (gap, *weights))
        for n in (256, 1024, 4096):
            surface = continuous_surface(n, cases, weights, target, sym)
            upper, lower, _ = potentials(surface)
            print('%4d assignment %.9f feasible dual %.9f' % (n, upper, lower))
            del surface


def contrast(exact, target, sizes, sym):
    """Range over doubly stochastic laws and a witness for any interior value."""
    a = (exact + exact.transpose(0, 2, 1))/2 if sym else exact
    cost = a[0]-a[1]
    points = []
    for direction in (1, -1):
        index = linear_sum_assignment(direction * cost)
        points.append(np.array([m[index].mean() for m in a]))
    lo, hi = [p[0]-p[1] for p in points]
    real = target[0]-target[1]
    text = 'unattained'
    if lo <= real <= hi:
        mix = (real-lo)/(hi-lo)
        witness = (1-mix)*points[0]+mix*points[1]
        assert abs(witness[0]-witness[1]-real) < 1e-10
        text = 'high weight %.8f C counts %.6f %.6f' % (mix, *(witness*sizes))
    print('symmetric' if sym else 'any      ', 'range %.8f %.8f' % (lo, hi), text)


def audit(study, omit=None, screen=False, full=False):
    samples = [k for k in study.cases if k.date != omit and (not screen or visible(k))]
    exact = np.zeros((2, 64, 64))
    groups, sizes, target = [], [], []
    for j, cue in enumerate((1, 0)):
        rows = [k for k in samples if k.cue == cue]
        sizes.append(len(rows))
        if not rows:
            return
        target.append(sum(k.y for k in rows)/len(rows))
        group = []
        bounds = np.zeros(5)
        counts = np.zeros(5)
        for k in rows:
            clock = study.clocks(k.date, omit) if omit else study.clocks(k.date)
            times, hz = rates(k, clock)
            exact[j] += cells(64, times, hz)[0]/len(rows)
            cum = np.c_[np.zeros(2), np.cumsum(hz*np.diff(times), axis=1)]
            end = -np.expm1(-cum[:, -1])
            group.append((times, hz, cum, end))
            bounds += lower_counts(*group[-1])
            counts[k.y+3] += 1
            if k.next.t <= k.t + 4:
                counts[k.y] += 1
                counts[2] += 1
        print(' '.join('%d/%.3f' % pair for pair in zip(counts, bounds)))
        groups.append(group)
    target = np.array(target)
    print('C fraction difference %.8f' % (target[0]-target[1]))
    for sym in (False, True):
        contrast(exact, target, sizes, sym)
    if full:
        limits(groups, exact, target)


if __name__ == '__main__':
    codas, _ = P.read_s19a(Path(sys.argv[1]))
    P.mark_disputed(codas)
    first = [c for c in codas if c.tag in P.FIRST]
    study = P.Study(first)
    print('Joined then plain, observed/lower. Early W, C, either. Full W, C.')
    audit(study, full=True)
    for omitted in study.dates:
        print('refit without', omitted)
        audit(study, omit=omitted)
    print('three visible')
    audit(study, screen=True)
    print('one C voice')
    audit(P.Study(first, one_clock=True))
