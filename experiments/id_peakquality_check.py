"""Independent Newton fit for #1622 from peak caches and saved mark times."""
from pathlib import Path
import numpy as np
from scipy.special import expit

import sys
base = Path(sys.argv[2])


def read():
    files = sorted((base / 'quality1622').glob('*.npz'))
    assert len(files) == 53
    rows = []
    for path in files:
        with np.load(path) as data:
            t, x = data['times'], data['x']
            assert x.shape == (len(t), 17) and np.all(np.diff(t) > 0) and np.isfinite(x).all()
            is_ble = path.name.startswith(('AMAR384.', 'AMAR705.'))
            assert ('y' in data) == (not is_ble)
            if is_ble:
                continue
            y = data['y']
        date = path.name.split('.')[1]
        day = '-'.join([date[:4],date[4:6],date[6:8]])
        with np.load(base/'adeonline-data'/(day+'.npz')) as ref:
            assert str(ref['site']) == 'SAV'
            marks = np.sort(ref['times'])
        left = marks.searchsorted(t-.001-1e-10)
        right = marks.searchsorted(t+.001+1e-10,side='right')
        np.testing.assert_array_equal(y,right>left)
        print(day, len(t), y.sum())
        rows.append((x, y))
    assert len(rows)==13
    return (np.concatenate(a) for a in zip(*rows))


def solve(x, y):
    X = np.column_stack([np.ones(len(y)), x])
    w = np.where(y, .5/y.mean(), .5/(1-y.mean()))
    signs = np.where(y, -1., 1.)
    reg = np.ones(X.shape[1])
    reg[0] = 0.
    def objective(b):
        return w @ np.logaddexp(0., signs*(X@b)) + .5*b[1:]@b[1:]
    b = np.zeros(X.shape[1])
    for step in range(60):
        prob = expit(X@b)
        g = X.T@(w*(prob-y)) + b*reg
        H = X.T@((w*prob*(1-prob))[:,None]*X) + np.diag(reg)
        delta = np.linalg.solve(H, g)
        if max(abs(g)) < 1e-6:
            print(len(b), 'parameters', step, 'steps', objective(b), 'loss', max(abs(g)), 'gradient')
            return b
        scale=1.
        old = objective(b)
        while objective(b-scale*delta) > old + 1e-8:
            scale*=.5
            assert scale > 1e-10
        b -= scale*delta
    raise ArithmeticError('Newton did not converge')



if __name__ == '__main__':
    source = Path(sys.argv[1])
    sys.path[:0] = [str(Path(__file__).resolve().parent), str(source.resolve())]
    import id_peakquality as main
    import adeon_listener
    main.listener = adeon_listener
    x, y = read()
    mu, sd = x.mean(axis=0), x.std(axis=0)
    z = (x-mu)/sd
    full, level = solve(z,y), solve(z[:,:1],y)
    ref_mu, ref_sd, ref_full, ref_level = main.train(source, base)
    totals = np.zeros(3, dtype=int)
    for path in sorted((base/'quality1622').glob('*.npz')):
        with np.load(path) as data:
            if 'y' in data:
                continue
            v = data['x']
        a = (v-mu)/sd
        b = (v-ref_mu)/ref_sd
        first = (a@full[1:]+full[0]>=0) != (b@ref_full[1:]+ref_full[0]>=0)
        second = (a[:,0]*level[1]+level[0]>=0) != (b[:,0]*ref_level[1]+ref_level[0]>=0)
        totals += [len(v), first.sum(), second.sum()]
    print('BLE peaks, full disagreements, level disagreements', *totals)
    assert not totals[1:].any()
