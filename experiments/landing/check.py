"""Cross-check via T-629's independent grid join, then BFGS, not run.py."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from layer_pass_check import read


def labels(d):
    offset = np.where(d.d0_a > d.d0_b, d.later - d.d0_a, d.d0_a - d.later)
    return np.searchsorted([-10, 10], offset, side='right')


def compare(fit, x, u, linked):
    # Independent column order from layer_pass_check: sign, depth, lag,
    # gap, projected miss, two B and two A moves, B marks, A marks.
    y = labels(fit)
    shared = list(range(14))
    own = [0, 1, 3, 4, 5, 6, 9, 10, 11]

    def predict(cols, target, use=y >= 0):
        g = fit.loc[use, 'group']
        b = fit.loc[use, 'name_b']
        w = 1 / (g.nunique() * b.groupby(g).transform('nunique') * b.groupby(b).transform('size'))
        w = w.to_numpy()
        v = x[use][:, cols]
        center = np.average(v, weights=w, axis=0)
        sd = np.sqrt(np.average((v - center)**2, weights=w, axis=0))
        sd[np.ptp(v, axis=0) == 0] = 1
        design = np.column_stack(((v - center) / sd, np.ones(len(v))))

        def objective(beta):
            logits = design @ beta
            nll = w @ (np.logaddexp(0, logits) - target[use] * logits)
            penalty = np.r_[beta[:-1], 0.]
            grad = design.T @ (w * (expit(logits) - target[use]))
            return nll + .05 * (penalty @ penalty), grad + .1 * penalty

        result = minimize(objective, np.zeros(len(cols) + 1), method='BFGS',
                          jac=True, options={'gtol': 1e-10})
        assert max(abs(result.jac)) < 1e-8
        return expit((u[:, cols] - center) / sd @ result.x[:-1] + result.x[-1])

    q = predict(shared, x[:, -1])
    expected = [q]
    for cols in (own, shared):
        past = predict(cols, y == 2)
        near = predict(cols, y == 1, y != 2)
        expected.extend([(1 - near) * (1 - past), near * (1 - past), past])
    for multiplier in (2.**(u[:, -1] - q), np.sqrt(2.)):
        odds = multiplier * near / (1 - near)
        short = (1 - past) / (1 + odds)
        expected.extend([short, short * odds, past])
    matrix = np.column_stack(expected)
    actual = linked.loc[:, 'q':'K_past'].to_numpy()
    np.testing.assert_allclose(matrix, actual, atol=1e-6, rtol=0)
    print(f'BFGS max probability discrepancy {np.abs(matrix - actual).max():.3g}')
    for i, model in enumerate('HCFK'):
        value = matrix[np.arange(len(matrix)), 1 + 3 * i + linked.y.to_numpy()]
        bits = linked.assign(loss=-np.log2(value)).groupby(['group', 'b']).loss.mean()
        print(model, f'{bits.groupby(level=0).mean().mean():.7f}')


def main(root, path):
    fit, x, _ = read(root, False)
    test, u, past = read(root, True)
    source = test[['group', 'name_b', 'recipient_b', 'row_a']].copy()
    keys = ['group', 'b', 'b_row', 'a_row']
    source.columns = keys
    source['a_row'] = source.a_row.astype(int)
    source['mark'] = test.f1_a
    source['y'] = labels(test)
    np.testing.assert_array_equal(source.y == 2, past)
    data = pd.read_csv(path, dtype={'group': str})
    assert len(data) == len(source) == 241 and len(fit) == 171
    linked = source.merge(data, on=keys, validate='one_to_one', suffixes=('_ref', ''))
    assert len(linked) == len(source)
    assert linked.mark_ref.eq(linked.mark).all() and linked.y_ref.eq(linked.y).all()
    print('matched source keys, flags, endpoints:', len(linked))
    print(pd.crosstab(linked.mark, linked.y).to_string())
    compare(fit, x, u, linked)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
