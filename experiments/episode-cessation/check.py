"""Independent prefix-based replay against score.py --details output."""
import csv
from bisect import bisect_right
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]


def prefix_state(prior):
    """Take only bins completed at the decision; find the last deep reset or double gap."""
    for k in range(len(prior) - 1, -1, -1):
        if prior[k] in ('?', 'S'):
            return 0, 0
        if k > 0 and prior[k - 1:k + 1] == '00':
            return len(prior) - k - 1, prior[k + 1:].count('1')
    return 0, 0


def follow(observed):
    gaps = 0
    for mark in observed.ljust(3, '?'):
        if mark in ('?', 'S'):
            return {'?': 'censored', 'S': 'shallow'}[mark]
        gaps = gaps + 1 if mark == '0' else 0
        if gaps == 2:
            return 'end'
    return 'continue'


def produce(data, delay):
    for g, pair in enumerate(PAIRS):
        records = []
        for tag in pair:
            frame = data.loc[data.ind == 'sw19_' + tag]
            depth, mark, stroke = frame[['depth_first', 'BUZZ_pres', 'fluken']].to_numpy(float, na_value=np.nan).T
            valid = frame['use'].to_numpy(bool)
            bins = ''.join(
                ('S' if min(depth[k:k + 2]) < 100 else str(int(mark[k])))
                if valid[k:k + 2].all() and np.isfinite(depth[k:k + 2]).all() and mark[k] in (0, 1)
                else '?' for k in range(len(frame) - 1))
            records.append((tag, frame.index.tolist(), frame.datetime.tolist(),
                            depth, mark, stroke, bins))
        for (tag, labels, t, z, f, s, bins), (_, other_rows, u, w, m, v, other) in (
                records, records[::-1]):
            for i, clock in enumerate(t):
                j = bisect_right(u, clock - delay) - 1
                if i < 5 or j < 7 or not clock - u[j] < delay + 60:
                    continue
                p, q = bins[:i], other[:j]
                b_age, b_count = prefix_state(p)
                a_age, a_count = prefix_state(q[:-2])
                if (min(a_count, b_count) < 2 or p[-1] != '1' or q[-3] != '1'
                        or set(q[-2:]) - {'0', '1'} or '?' in p[-5:]
                        or '?' in q[-7:-2] or '?' in q[-7:-5]
                        or not np.isfinite(s[i - 5:i]).all()
                        or not np.isfinite(v[j - 7:j - 2]).all()):
                    continue
                result = follow(bins[i:i + 3])
                stale = q[-8:-5] == '100' and prefix_state(q[:-7])[1] >= 2
                features = []
                for k, age, count, dep, flags, strokes in (
                        (i, b_age, b_count, z, f, s), (j - 2, a_age, a_count, w, m, v)):
                    features += [log1p(age), log1p(count), dep[k], dep[k] - dep[k - 1],
                                 dep[k] - dep[k - 5], strokes[k - 1],
                                 sum(strokes[k - 5:k]) / 5, sum(flags[k - 5:k])]
                yield ((delay, g, tag, labels[i - b_age], labels[i], other_rows[j],
                        clock - u[j], result, int(q.endswith('00')), int(stale)),
                       features + [abs(z[i] - w[j - 2])])


def probabilities(x, y, x_test):
    center = np.average(x, axis=0)
    scale = np.sqrt(np.average((x - center)**2, axis=0))
    scale[scale == 0] = 1
    a = np.column_stack((np.ones(len(x)), (x - center) / scale))

    def objective(coef):
        eta = a @ coef
        penalized = coef.copy()
        penalized[0] = 0
        return (sum(np.logaddexp(0, eta) - y * eta) + np.dot(penalized, penalized) / 2,
                a.T @ (expit(eta) - y) + penalized)

    coef = minimize(objective, np.zeros(a.shape[1]), jac=True, method='BFGS',
                    options={'gtol': 1e-9}).x
    assert np.linalg.norm(objective(coef)[1], np.inf) < 1e-5
    return expit(coef[0] + (x_test - center) / scale @ coef[1:])


source = Path(sys.argv[1]) / 'Supplementary_data.Rdata'
assert sha256(source.read_bytes()).hexdigest() == (
    'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
archive = rdata.read_rda(source)
data = archive['mtab'].assign(use=archive['fitBool_baseline'])
with open(sys.argv[2], encoding='utf-8-sig') as file:
    wanted = [r for r in csv.reader(file) if len(r) == 16 and r[0] in ('60', '120')]

for delay in (60, 120):
    reference = [r for r in wanted if int(r[0]) == delay]
    reconstructed = list(produce(data, delay))
    assert len(reference) == len(reconstructed)
    valid = []
    for row, (candidate, values) in zip(reference, reconstructed):
        assert tuple(row[:6]) == tuple(map(str, candidate[:6])), (row, candidate)
        assert float(row[6]) == candidate[6] and tuple(row[7:10]) == tuple(map(str, candidate[7:]))
        if row[7] != 'censored':
            valid.append((candidate, values, np.array(row[10:13], dtype=float)))
    group = np.array([row[1] for row, *_ in valid])
    y = np.array([row[7] == 'end' for row, *_ in valid]).astype(int)
    x = np.array([values for _, values, _ in valid])
    expected = np.array([p for _, _, p in valid])
    got = np.zeros_like(expected)
    for col, design in enumerate((x, *(
            np.column_stack((x, [row[k] for row, *_ in valid])) for k in (8, 9)))):
        for g in range(4):
            hold = group == g
            got[hold, col] = probabilities(design[~hold], y[~hold], design[hold])
    max_diff = np.max(np.abs(got - expected))
    assert max_diff < 1e-6
    errors = (got - y[:, None])**2
    print(delay, 'issued', len(reference), 'scored', len(y), 'positives', y.sum(),
          'max probability difference', max_diff)
    print('pair-equal losses:', np.mean([errors[group == g].mean(axis=0) for g in range(4)], axis=0))
