"""When both trains pause, test a fixed update to the chance of restarting."""
import argparse
from collections import Counter
import os
from pathlib import Path
import sys

for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from marks import Train, T, build, common, sample


def regress(x, y, train):
    observed = y[train].astype(int)
    if not len(observed) or not np.ptp(observed):
        return np.full(len(x), (1+observed.sum())/(2+len(observed)))
    xx = x[train]
    mu, sd = xx.mean(0), xx.std(0)
    sd[np.ptp(xx, axis=0)==0] = np.inf
    design = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    u = design[train]

    def obj(w):
        z = u @ w
        loss = np.sum(np.logaddexp(0.,z)-observed*z) + 2*(w[1:] @ w[1:])
        grad = u.T @ (expit(z)-observed)
        grad[1:] += 4*w[1:]
        return loss, grad

    res = minimize(obj, np.zeros(design.shape[1]), method='L-BFGS-B', jac=True,
                   options=dict(gtol=1e-8, ftol=1e-14, maxiter=500))
    if not res.success and np.max(np.abs(res.jac)) > 1e-5:
        raise ArithmeticError(res.message)
    return expit(design @ res.x)


def predict(grid, target='y'):
    x = np.array([a.features for a in grid])
    y = np.array([getattr(a, target) for a in grid]).astype(int)
    group = np.array([a.group for a in grid])
    c = np.array([a.exposure for a in grid])
    p = np.empty(len(y))
    for day in np.unique(group):
        hold = group == day
        p[hold] = regress(x, y, ~hold)[hold]
    return y, group, c, p.clip(.01, .99)


def update(p, odds):
    return odds*p/(1-p + odds*p)


def groups(g, z):
    return np.array([z[g==d].mean(0) for d in np.unique(g)])


def upper_bound(p, y, g, c):
    """Monotonicity of each event's loss bounds every factor on [1, infinity)."""
    weight = np.array([1/(g == k).sum() for k in g])/len(np.unique(g))
    v = np.linspace(.5, 1, 2049)
    x = v[:,None]*p[c]
    q = x/(x + (1-v[:,None])*(1-p[c]))
    gain = (y[c]-p[c])**2 - (y[c]-q)**2
    best = gain @ weight[c]
    bound = np.where(y[c], gain[1:], gain[:-1]) @ weight[c]
    i = best.argmax()
    print('  factor search v, gain, upper', f'{v[i]:.8f}', f'{best[i]:+.8f}',
          f'{bound.max():+.8f}')


def evaluate(label, data, target='y', details=False):
    if len(set(a.group for a in data)) < 2:
        print(label, 'insufficient groups')
        return
    y, g, c, p = predict(data, target)
    up = update(p, 1.5)
    loss = (y-p)**2
    delta = loss - (y-up)**2
    gain = c*delta
    d = groups(g,gain)
    print(label, 'groups n joint hits-joint hits-other gain',
          len(d), len(data), c.sum(), sum(y[c]), sum(y[~c]), f'{d.mean():+.8f}')
    if not details:
        return d.mean()
    print('  joint vs other scoreable groups',
          sum(0 < c[g==k].sum() < (g==k).sum() for k in np.unique(g)))
    print('  losses', f'{groups(g,loss).mean():.8f}', f'{groups(g,loss-gain).mean():.8f}')
    print('  joint gain', f'{groups(g[c],delta[c]).mean():+.8f}')
    print('  chance sums expected updated seen')
    for mask in (c, ~c):
        print('  ', f'{sum(p[mask]):.3f}', f'{np.where(c,up,p)[mask].sum():.3f}', sum(y[mask]))
    print('  capped waits joint other',
          *[f'{np.mean([a.wait/T for a in data if a.exposure == z]):.5f}' for z in (True,False)])
    print('  first in joint gaps', dict(Counter(a.first for a in data if a.exposure)))
    print('  gain contributions hits misses',
          *[f'{groups(g, gain*(y==b)).mean():+.8f}' for b in (1,0)])
    rev = c*(loss - (y-update(p, 2/3))**2)
    print('  opposite', f'{groups(g,rev).mean():+.8f}')
    for attr in ('lead','stale'):
        mask = np.array([getattr(a, attr) for a in data])
        print(' ',attr,mask.sum(), f'{groups(g, mask*delta).mean():+.8f}')
    # A full cyclic orbit assigns each position the stratum's flag frequency.
    keys = np.array([2*a.day+a.direction for a in data])
    rotated = np.zeros(len(y))
    for k in np.unique(keys):
        rotated[keys==k] = c[keys==k].mean()
    can_move = (rotated>0) & (rotated<1)
    print('  rotations movable flags/positions gain', sum(can_move & c), sum(can_move),
          f'{groups(g,rotated*delta).mean():+.8f}')
    print('  group n joint joint-Y1 unexposed-Y1 group-gain omission')
    for j,k in enumerate(np.unique(g)):
        mask = g==k
        print(' ',j+1, mask.sum(), c[mask].sum(), y[mask & c].sum(), y[mask & ~c].sum(),
              f'{d[j]:+.8f}', f'{(d.sum()-d[j])/(len(d)-1):+.8f}')
    draws = np.random.default_rng(4093).choice(d,(10000,len(d))).mean(1)
    print('  bootstrap', *[f'{n:+.8f}' for n in np.quantile(draws,[.025,.975])])
    upper_bound(p, y, g, c)


def pilot():
    # Expected squared-error gains when the reference predicts .5.
    for rate in (.5,.6):
        expect = rate*(.25-(1-update(.5,1.5))**2)+(1-rate)*(.25-update(.5,1.5)**2)
        assert (expect > 0) == (rate > .5)
        print('synthetic', rate, f'{expect:+.3f}')
    x = Train({n:100 for n in (0,250000,750000,1000001,2000000)})
    assert x.at.tolist() == [750000,1000001,2000000]
    v = np.arange(6)*T
    assert len(common(v, v+200_000)) > 0
    assert not len(common(v, v+np.arange(6)*2_000))
    # Two distinct regular trains end together. Eligibility must not
    # depend on later returns, except for the declared extent screen.
    def at(*extra, stop=103):
        x = Train({t:200 for t in (*range(0,81*T,T), *extra, stop*T)})
        y = Train({t:180 for t in (*range(0,80*T+1,800000), stop*T)})
        shared = common(x.at, y.at)
        assert not len(shared)
        pair = x,y,np.array([],dtype=int),np.array([],dtype=int)
        return sample({1:(1,pair)})[0]

    issue = 83_250_000
    none, returned = at()[0], at(issue+1)[0]
    assert none.direction == returned.direction == 0 and none.t == returned.t == issue
    assert none.features == returned.features and none.exposure == returned.exposure
    assert not none.y and returned.y
    assert not at(issue+1,issue+250_001)[0].y
    assert at(issue)[0].direction == 1
    assert not at(stop=91)
    print('cutoff, coverage, simultaneous and rapid-mark checks passed')


def parse():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--clock', type=Path, default=HERE.parent/'next_click.py')
    return parser.parse_args()


def main(args):
    pilot()
    pool = build(args)
    data, stats = sample(pool)
    print('selection in order', dict(stats))
    evaluate('primary', data, details=True)
    evaluate('any raw', data, target='any_raw')
    evaluate('confirmed train', data, target='train')
    for label, kwargs in [('zero delay', {'lag':0}),('delay 1.4',{'lag':1_400_000}),
                          ('strict',{'strict':True}), ('long spacing',{'spacing':75}),
                          ('without 2019',{'drop':True})]:
        current, stats = sample(pool, **kwargs)
        evaluate(label, current)


if __name__ == '__main__':
    main(parse())
