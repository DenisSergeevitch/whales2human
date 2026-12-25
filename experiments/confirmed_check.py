"""Recount recognition and score all primary folds with a second solver."""
from math import log1p
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from .confirmed import EARLY, LATE, Q, S, features, recordings


def released(groups, keys, x):
    # Share source decoding, interval keys and recipient history. Rebuild all A fields.
    calls = {(d, rec, i): c for (d, rec), group in groups.items() for c, b, i in group}
    pairs = {}
    seen = {False: [0]*4, True: [0]*4}
    cols = [45, 46, 47, 48, 60, *range(62, 72)]
    rows = []
    for day, rec, b, i, j, k, y, _ in keys:
        key = (day, rec, b)
        if key not in pairs:
            pairs[key] = [(c[0], c[1] + S//10) for c, r, _ in groups[day, rec] if r != b]
        start = calls[day, rec, i][0]
        issue = start + k*Q
        assert issue < calls[day, rec, j][0] and y == (calls[day, rec, j][0] <= issue+Q)
        recent = [(issue-t, issue-r) for t, r in pairs[key] if issue-30*S < t <= issue]
        active = [a for a, delay in recent if delay >= 0]
        actual = [issue-r for t, r in pairs[key] if 0 <= issue-r < 4*S]
        changed = any(age < 4*S and lag < 0 for age, lag in recent)
        track = seen[day in LATE]
        track[0] += 1
        track[1] += changed
        track[2] += y
        track[3] += changed*y

        def bins(ages):
            return [log1p(sum(lo*Q <= a < hi*Q for a in ages))
                    for lo, hi in [(0,1), (1,2), (2,4), (4,8), (8,16)]]

        rows.append([log1p(sum(a < 5*S for a in active)), log1p(len(active)),
                     any(abs(issue-a-start) <= S for a in active),
                     any(27*Q < 2*a <= 35*Q for a in active),
                     log1p(sum(a <= k*Q for a in active)), *bins(active), *bins(actual)])
    np.testing.assert_allclose(x[:, cols], rows, atol=1e-12, rtol=0)
    print('bins, gated, hits, gated hits', seen)


def alternative(m, y):
    def objective(b):
        z = m @ b
        penalty = b.copy()
        penalty[0] = 0
        return (np.logaddexp(0, z).sum()-y@z + (penalty @ b)/2,
                m.T @ (expit(z)-y)+penalty)
    sol = minimize(objective, np.zeros(m.shape[1]), method='L-BFGS-B', jac=True,
                   options={'ftol': 1e-14, 'maxiter': 1000, 'gtol': 1e-8})
    assert sol.success
    return sol.x


groups = recordings(Path(sys.argv[1]), True)
keys, x = features(groups, None)
released(groups, keys, x)
day, _, _, _, _, k, y, _ = map(np.array, zip(*keys))
for panel, expected in [(EARLY, [2.82964007, 2.82514832, 2.83147010]),
                        (LATE, [3.14385127, 3.13595697, 3.13558597])]:
    totals = []
    for m in (x[:, :62], x[:, :67], np.delete(x, np.s_[62:67], axis=1)):
        scores = []
        for hold in (EARLY if panel == EARLY else ['transfer']):
            select = np.isin(day, EARLY) & (day != hold)
            beta = alternative(m[select], y[select])
            for d in (LATE if hold == 'transfer' else [hold]):
                test = day == d
                z = m[test] @ beta
                scores.append((np.logaddexp(0, z).sum()-z@y[test])/sum(k[test] == 0))
        totals.append(np.mean(scores))
    print('verified', panel, *np.round(totals, 7))
    np.testing.assert_allclose(totals, expected, atol=2e-6, rtol=0)
