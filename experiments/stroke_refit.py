"""Audit printed T-495 cases with a separate BFGS fit and direct probability ratios."""
import argparse
from hashlib import sha256
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import minimize
from scipy.special import expit


def cases(output):
    text = output.read_text().split('\npair,A,B,')[1].split('End cases')[0]
    return pd.read_csv(StringIO('pair,A,B,' + text))


def design(d, path, digest, fields):
    assert sha256(path.read_bytes()).hexdigest() == digest
    table = rdata.read_rda(path)['mtab']
    t, z, s, b = [table[c].to_numpy(float, na_value=np.nan) for c in fields.split()]
    b = np.where(np.isfinite(b), (b > 0).astype(float), np.nan)

    def motion(i):
        return [*s[i-5:i], np.max(s[i-3:i]), z[i], z[i-1]-z[i-2], z[i]-z[i-1], z[i]-z[i-5]]

    rows = []
    for r in d.itertuples():
        i = table.index.get_loc(r.br)
        j = table.index.get_loc(r.ar) + 1
        assert r.y == int(np.all(s[i] > s[i-3:i])) and b[j-1] == r.cue
        assert abs(t[i] - t[j] - r.lag) < 1e-5
        rows.append(motion(i) + [b[i-1], np.mean(b[i-5:i])] + motion(j)
                    + [b[j-5], b[j-4], z[j]-z[i], abs(z[j]-z[i]), t[i]-t[j]])
    return np.array(rows)


def fit(x, y, test):
    mu, sd = x.mean(0), x.std(0)
    a = np.c_[np.ones(len(x)), (x-mu)/sd]

    def objective(w):
        p = a @ w
        loss = (np.logaddexp(0, p) - y*p).sum() + 5*w[1:] @ w[1:]
        return loss, a.T @ (expit(p)-y) + 10*np.r_[0, w[1:]]

    result = minimize(objective, np.zeros(a.shape[1]), method='BFGS', jac=True, tol=1e-9)
    assert np.abs(result.jac).max() < 2e-5
    return np.c_[np.ones(len(test)), (test-mu)/sd] @ result.x


def refit(x, train, test, d, compare=True):
    logit = fit(x, train.y.to_numpy(), test)
    q = expit(fit(x, train.cue.to_numpy(), test))
    p = expit(logit)
    f = expit(logit + np.log(1.5)*(d.cue-q))
    gain = np.log(np.where(d.y, f/p, (1-f)/(1-p)))
    if compare:
        delta = np.max(np.abs(np.array([p, f, q, gain]) - d[['p_C', 'p_F', 'q', 'gain']].values.T))
        print('max absolute difference', delta)
        assert delta < 1e-6
    return pd.Series(gain, index=d.index)


def check(args):
    old, new = cases(args.old_scores), cases(args.new_scores)
    x = design(old, args.old, 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
               'datetime depth_first fluken BUZZ_pres')
    test = design(new, args.new, '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb',
                  'Start_UTC depth_first fl_rate nBUZZ')
    assert (len(old), len(new)) == (1494, 1375)
    for omit in (None, '259a'):
        gains = []
        for pair in old.pair.unique():
            keep = old.A != omit
            tr, ev = keep & (old.pair != pair), keep & (old.pair == pair)
            gains.append(refit(x[tr], old[tr], x[ev], old[ev], compare=omit is None))
        score = pd.concat(gains)
        print('2019 omitted', omit, 'equal pair', score.groupby(old.pair).mean().mean(),
              'pooled', score.mean(), 'direction', score.groupby(old.A).mean().to_dict())
    gain = refit(x, old, test, new)
    print('transfer equal group', gain.groupby(new.pair).mean().mean(), 'pooled', gain.mean())
    print('loss derivatives at zero by group')
    print(((new.p_C-new.y)*(new.cue-new.q)).groupby(new.pair).mean())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('old', 'new', 'old_scores', 'new_scores'):
        parser.add_argument(name, type=Path)
    check(parser.parse_args())
