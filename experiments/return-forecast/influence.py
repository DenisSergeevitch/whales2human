"""Post-review sensitivity checks on the original S19A folds. No tuning."""
from collections import Counter
from itertools import combinations_with_replacement, product
from math import factorial
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study as st
import verify


def refit(train, test, extra, robust):
    def design(rows):
        return np.array([c.x + ((st.sign(c.a),) if extra else ()) for c in rows])

    n = Counter(c.block for c in train)
    w = np.array([1 / n[c.block] for c in train])
    y = np.array([c.y for c in train])
    x = design(train)
    center = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - center)**2, axis=0, weights=w))
    sd[np.ptp(x, axis=0) == 0] = 1
    z = (x - center) / sd
    if robust:
        # Dual of sum(w * abs(residual)) + ||slope||^2, intercept free.
        def objective(u):
            return (np.linalg.norm(z.T @ u)**2 / 4 - y @ u) / 100, (z @ (z.T @ u) / 2 - y) / 100
        result = minimize(objective, np.zeros(len(y)), jac=True, method='SLSQP',
                          bounds=list(zip(-w, w)), constraints=dict(
                              type='eq', fun=np.sum, jac=np.ones_like),
                          options={'ftol': 1e-13, 'maxiter': 1000})
        u = result.x
        slope = z.T @ u / 2
        residual = y - z @ slope
        order = np.argsort(residual)
        intercept = residual[order[np.searchsorted(np.cumsum(w[order]), w.sum()/2 - 1e-12)]]
        gap = w @ np.abs(residual - intercept) + slope @ slope + 100 * result.fun
        assert np.all(np.abs(u) <= w + 1e-12)
        assert abs(u.sum()) < 1e-8 and abs(gap) < 1e-5, (gap, result.message)
    else:
        m = np.column_stack((np.ones(len(y)), z))
        penalty = np.eye(m.shape[1])[1:]
        root = np.sqrt(w)
        coef = np.linalg.lstsq(np.vstack((root[:, None]*m, penalty)),
                               np.r_[root*y, np.zeros(z.shape[1])], rcond=None)[0]
        intercept, slope = coef[0], coef[1:]
    return intercept + (design(test)-center)/sd @ slope


def evaluate(rows, past=False, robust=False, check=None):
    losses = []
    for block in sorted({c.block for c in rows}):
        train = [c for c in rows if c.block != block and (not past or c.block < block)]
        if len({c.block for c in train}) < 2:
            continue
        test = [c for c in rows if c.block == block]
        y = np.array([c.y for c in test])
        preds = [np.zeros(len(test))] + [refit(train, test, flag, robust) for flag in (False, True)]
        losses.append(np.abs(y - np.array(preds)).mean(axis=1))
    repeat, base, sign = np.array(losses).T
    print('blocks, repeat, baseline, sign, gain, repeat wins vs sign, baseline wins vs repeat')
    print(len(losses), *(f'{x.mean():.3f}' for x in (repeat, base, sign, base-sign)),
          sum(repeat < sign), sum(base < repeat))
    if check is not None:
        folds, _ = verify.evaluate(check, chronological=past)
        total, _ = folds.pop('all')
        expected = [v[[0, 2, 3]] for n, v in folds.values()]
        np.testing.assert_allclose(losses, expected, rtol=0, atol=1e-7)
        assert total == (127 if past else len(rows))
    return base-sign


def uncertainty(d):
    # All n^n ordered bootstrap draws, grouped by the multiplicity of each block.
    n = len(d)
    draws = []
    for sample in combinations_with_replacement(range(n), n):
        count = factorial(n)
        for k in Counter(sample).values():
            count //= factorial(k)
        draws.append((sum(d[i] for i in sample) / n, count))
    values, weights = zip(*sorted(draws))
    assert sum(weights) == n**n
    lo, hi = np.array(values)[np.searchsorted(np.cumsum(weights), [n**n//40, 39*n**n//40])]
    right = sum(np.dot(s, d) >= d.sum()-1e-10 for s in product((-1, 1), repeat=n))
    print(f'Fixed-fold bootstrap {lo:.3f} to {hi:.3f} ms, sign flips {right}/{2**n}')


def main(root):
    raw = list(st.table(st.files(root)[0]))
    index = st.Index(st.read(raw))
    cases = [c for c in st.collect(index).values() if c.y is not None]
    largest = max(cases, key=lambda c: abs(c.y))
    reduced = [c for c in cases if c is not largest]
    assert len(cases) == 136 and largest.block == '20140429'
    def label(a, key='Whale'):
        return raw[a.i-2][key]
    big = [c for c in cases if abs(c.y) > 100]
    switches = sum(label(c.target, 'guy_coda_type') != label(c.prior, 'guy_coda_type') for c in big)
    overlap = [a for a in index.by[largest.a.tag] if a.role == 0 and
               a.t < largest.prior.t < a.t + a.duration]
    print('Largest change, median absolute change (ms)', round(largest.y, 4),
          round(np.median([abs(c.y) for c in cases]), 4))
    print('Prior overlaps, changes over 100 ms, type switches', len(overlap), len(big), switches)
    previous = {}
    for events in index.by.values():
        cues = sorted(filter(st.cue, events), key=lambda a: (a.third, a.i))
        for i, a in enumerate(cues):
            previous[a] = cues[i-1]
    def labels(c):
        return {label(a) for a in index.by[c.a.tag] if a.role == 0 and
                c.a.third-10*st.S < a.t <= c.a.third}
    print('Label counts per window', sorted(Counter(len(labels(c)) for c in cases).items()))
    print('Previous cue changed label', sum(label(previous[c.a]) != label(c.a) for c in cases))
    print('sw061b windows', sum(c.a.tag == 'sw061b' for c in cases))
    print('B histories or returns outside the cue bounds',
          sum(any(min(b.a, b.b) < 25000 or max(b.a, b.b) > 500000
                  for b in (c.prior, c.target)) for c in cases))
    # Cross-check the selected omission with the independent event scanner.
    independent, _ = verify.extract(raw, False)
    omitted = max(independent, key=lambda r: abs(r.y))
    assert abs(omitted.y - largest.y) < 1e-8 and omitted.block == largest.block
    reduced_check = [r for r in independent if r is not omitted]
    print('Original')
    uncertainty(evaluate(cases, check=independent))
    print('Drop largest change from training and scoring')
    evaluate(reduced, check=reduced_check)
    print('Earlier training only, full then reduced')
    evaluate(cases, past=True, check=independent)
    evaluate(reduced, past=True, check=reduced_check)
    print('Absolute loss plus squared slope penalty, original cases')
    evaluate(cases, robust=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
