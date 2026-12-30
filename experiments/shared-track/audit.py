"""Alternating T-4504 synthetic tracks. No recordings or labels are used."""
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plane import ALL, FOUR, T, constraints, contrasts, solve

NEAR, WIDE = contrasts(FOUR), contrasts(ALL)
V = np.array([v for v in product((-4,-2,-1,0,1,2,4),(-4,-2,-1,0,1,2,4),
                                 (-1,-0.5,0,0.5,1)) if any(v)])
N = len(V)
JITTER = np.random.default_rng(4194).normal(size=(N,2,6,3))
JITTER /= np.linalg.norm(JITTER, axis=-1, keepdims=True)
JITTER = JITTER[:, np.arange(6) % 2, np.arange(6)]
PRIMARY = np.array([5.,5.,50.,5.,5.,50.])


def positions(kind, radii, curved=False):
    x = [500.,800.,350.] + V[:,None] * T[:,None]
    if curved:
        x[:,:,1] += 0.025 * T**2
    key = slice(1,6,2)
    if kind == 'side':
        x[:,key,0] = -800 - x[:,key,0]
    elif kind == 'surface':
        x[:,key,2] = 1736 - x[:,key,2]
    elif kind == 'parallel':
        x[:,key,0] -= 1800
    elif kind == 'separate':
        x[:,key] = [-1300.,800.,350.] + T[key,None] * [1,3,-1]
    else:
        raise ValueError(kind)
    return x + JITTER * radii[:,None]


def decide(pairs, radius, acceleration, which):
    results = []
    for path in pairs:
        fails, a, b, err = constraints(which, path, radius, acceleration)
        results.append('reject' if fails else solve(a, b, err))
    return np.array(results)


def compare(kind, pairs, bounds, acc, control=False):
    old, new = (decide(pairs, bounds, acc, test) for test in (NEAR,WIDE))
    no, reject = old=='reject', new=='reject'
    extra = (old=='pass') & reject
    lost = no & (new=='pass')
    remain = new=='pass'
    unknown = (old=='unknown') | (new=='unknown')
    print(f'{kind:20} {acc:.2f}', *map(np.sum, (no, reject, extra, lost, unknown, remain)))
    if control:
        assert not np.any(no | reject)
    return old, new


def main():
    print('panel                A    four all extra lost unknown passes-all')
    for panel,radius in [('primary',PRIMARY),('reverse',PRIMARY[::-1]),('equal',25*np.ones(6))]:
        separate = positions('separate', radius)
        base, result = compare(panel, separate, radius, 0)
        assert not np.any((base=='reject') & (result=='pass'))
        if panel == 'primary':
            passed = ((base=='reject').sum()==221 and (base=='pass').sum()==23 and
                      ((base=='pass') & (result=='reject')).sum()>=10 and
                      not np.any(result=='unknown'))
            print('primary threshold met:', passed)
            initial = result=='reject'
            for a in (0.01,0.02,0.05,0.10,0.20,0.50,1.00):
                _, now = compare(panel,separate,radius,a)
                print('A=0 exclusions now passing', int(np.sum(initial & (now=='pass'))))
        for kind in ('side','surface','parallel'):
            pairs = positions(kind,radius)
            if kind == 'parallel':
                pairs = pairs[V[:,0]==0]
            compare(panel+'-'+kind,pairs,radius,0,True)
    curved = positions('side',PRIMARY,True)
    compare('curve-understated',curved,PRIMARY,0)
    compare('curve-accounted',curved,PRIMARY,0.05,True)
    wrong = positions('side',PRIMARY)
    wrong[:,3,1] += 10
    enlarged = PRIMARY.copy()
    enlarged[3] += 10
    compare('shift-understated',wrong,PRIMARY,0)
    compare('shift-accounted',wrong,enlarged,0,True)


if __name__ == '__main__':
    main()
