"""Straight-array minimax range fits and cable-shape counterexample."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arrivals

RANGES = [50, 100, 200, 500, 1000, 2500, 5000, 10000, 20000, np.inf]
ERRORS = [2, 10, 25, 50, 100, 250]
L = 40.5


def path(s, r, u):
    """Distance minus range to phone 5, in metres. u is signed axial slope."""
    if np.isinf(r):
        return u*s
    a = s*(2*r*u+s)
    return a/(np.sqrt(r*r+a)+r)


def fit(s, t, r, c=1500):
    """Return max error (us), direction and epoch. s in ascending order."""
    assert r > L
    i, j = np.triu_indices(len(t), 1)
    lo, hi = -1., 1.
    for _ in range(55):
        u = (lo+hi)/2
        residual = path(s, r, u)*(1e6/c)-t
        diff = residual[j]-residual[i]
        if diff.max() > -diff.min():
            hi = u
        else:
            lo = u
    return np.ptp(residual)/2, u, -(residual.max()+residual.min())/2


def profile(s, t):
    for c in (1450, 1500, 1600):
        scores = [fit(s, t, r, c)[0] for r in RANGES]
        print('speed', c, 'errors us', np.round(scores, 5))
        if c == 1500:
            print('passing grid counts by tolerance', [int((np.array(scores) <= e).sum()) for e in ERRORS])
            for r in (200, 10000):
                print('witness (m, us, slope, epoch us)', r, np.round(fit(s, t, r), 9))
    # Half of the largest violation of convexity is a floor at any range.
    bad = max(t[j]-t[i]-(t[k]-t[i])*(s[j]-s[i])/(s[k]-s[i])
              for i, j, k in combinations(range(6), 3))
    print('convexity error floor us', round(max(0., bad)/2, 6))
    m = s*(L-s)
    sag = (t[0]+(t[-1]-t[0])*s/L-t)*1e-6
    print('chord departure us', np.round(sag*1e6, 4))
    plane = fit(s, t, np.inf)[0]
    for e in ERRORS:
        vmax = 1600*(t[-1]-t[0]+2*e)*1e-6/L
        assert 0 < vmax < 1 and t[-1]-t[0] > 2*e
        h = 1600*(sag+2*e*1e-6)
        floor = max((1-vmax**2)*m/(2*h)-vmax*s) if min(h) > 0 else np.inf
        cap = L+m.max()*1e6/(4*1450*(plane-e)) if plane > e else np.inf
        print('tolerance', e, 'necessary floor / cap m', round(floor, 4), round(cap, 4))
    for k in range(6):
        keep = np.arange(6) != 5-k
        print('omit', k, 'errors us', np.round([fit(s[keep], t[keep], r)[0] for r in RANGES], 4))


def bend(s, times):
    m = s*(L-s)
    print('5 km bound us, actual / with midpoint', np.array([m.max(), L**2/4])*1e6/(4*1450*(5000-L)))
    for r0 in (1000, 2500, 5000):
        y = -m/(2*r0)
        x = np.r_[0., np.cumsum(np.sqrt(np.diff(s)**2-np.diff(y)**2))]
        assert np.allclose(np.hypot(np.diff(x), np.diff(y)), np.diff(s), atol=1e-12, rtol=0)
        bound = (L-x[-1]+m.max()*L/(2*r0*(r0-L)))*1e6/1450
        print('R0', r0, 'offset mm, angle bound deg, loss mm, bound us',
              np.round([max(abs(y))*1000, np.degrees(np.arcsin(L/(2*r0))),
                        (L-x[-1])*1000, bound], 7))
        worst = witness = 0.
        for r in r0*np.array([1., 1.5, 2., 4., 8., 80.]):
            fitted = [path(L, r, fit(s, t, r)[1])/L for t in times]
            v = np.r_[np.linspace(-1, 1, 10001), fitted][:, None]
            q = (1-v*v)*r0/r
            assert np.max(v*v+q*q) <= 1+1e-12
            u = v-(1-v*v)*L/(2*r)
            diff = abs(path(s, r, u)-(v*x+q*y))*1e6/1450
            worst = max(worst, diff[:10001].max())
            witness = max(witness, diff[10001:].max())
        assert max(worst, witness) <= bound+1e-7
        print('synthetic / fitted maximum change us', round(worst, 7), round(witness, 7))


def controls(s):
    for u in (-1., 0., 1.):
        t = path(s, 200, u)*1e6/1500+123
        error, slope, epoch = fit(s, t, 200)
        assert error < 1e-8 and abs(slope-u) < 1e-9 and abs(epoch-123) < 1e-8
        plane = fit(s, t, np.inf)[0]
        print('ideal 200 m sphere u', u, 'plane error us', round(plane, 6))
        assert plane < 1e-8 if abs(u) == 1 else plane > 50


def subchord(s, t):
    """For an increasing chord, normalized sag cannot increase to the right."""
    bounds = []
    for a, i, j, b in combinations(range(6), 4):
        w = (s[[i, j]]-s[a])/(s[b]-s[a])
        h = (1-w)*t[a]+w*t[b]-t[[i, j]]
        m = w*(1-w)
        r = m[1]/m[0]
        norm = abs((1-w[1])-r*(1-w[0]))+abs(w[1]-r*w[0])+1+r
        # If either sign can reverse, this proof stops at that error.
        floor = min((t[b]-t[a])/2, (t[j]-t[i])/2, (h[1]-r*h[0])/norm)
        bounds.append((max(0., floor), (5-a, 5-i, 5-j, 5-b)))
    e, phones = max(bounds)
    print('subchord floor us', round(e, 7), 'phones', phones)


def continuous(s, primary, sets):
    """Bounds at all speeds from 1450 through 1600, all ranges above r."""
    for rows, r in [(primary, 110), (sets.reshape(-1, 6), 500), (sets.reshape(-1, 6), 2000)]:
        planes = [fit(s, t, np.inf) for t in rows]
        # All unconstrained minima are feasible even at the largest speed.
        assert max(abs(u) for _, u, _ in planes)*1600/1500 < 1
        worst = max(e for e, _, _ in planes)
        change = max(s*(L-s))*1e6/(4*1450*(r-L))
        print('rows', len(rows), 'R >=', r, 'worst plane / upper error us',
              round(worst, 7), round(worst+change, 7))


def bottom(rows):
    """Repeat the two primary #4218 comparisons. Reuse its depth bounds."""
    times = (2*arrivals.SAMPLES[:, 5, None]+rows[:, ::-1])*1e-6
    h, k, length, e = 3448.81, 2569.4153, 43., .00025
    for i, j in combinations(range(3), 2):
        gap = times[j]-times[i]
        total = times[i]+times[j]
        delay = total[:3, None]-total[None, 3:]-4*e
        assert np.all(1450*delay > 10*(gap[:3, None]+gap[None, 3:]+4*e))
        low = 1440*(gap[:3, None]-2*e)
        high = 1460*(gap[None, 3:]+2*e)
        p = 1610*(gap[5]+2*e)
        limit = length/np.sqrt(2*k)*np.sqrt(1-(k-p/2-length)/(5000+length))
        q = low/high
        roots = np.sqrt(low)-np.sqrt(high)
        print('bottom', i+1, j+1, 'max ratio / failures', round(q.max(), 8),
              (q > 1+1.16/h).sum(), 'max root / failures', round(roots.max(), 7),
              (roots > limit).sum())


def main(folder):
    folder.mkdir(parents=True, exist_ok=True)
    s = arrivals.geometry(folder)
    primary, sets = arrivals.measure(folder)
    controls(s)
    print('ranges m', RANGES, 'tolerances us', ERRORS)
    for k, (t, refs) in enumerate(zip(primary, sets), 1):
        for tag, row in [('inherited', t), ('phone 5', refs[5])]:
            print('mark', k, tag, 'times us 5 to 0', row)
            profile(s, row)
            subchord(s, row)
        spread = np.ptp(refs[:, :, None]-refs[:, None, :], axis=0).max()
        print('mark', k, 'reference spread us', spread)
        for ref, row in enumerate(refs):
            print('ref', ref, 'errors 200 m / 10 km / plane',
                  np.round([fit(s, row, r)[0] for r in (200, 10000, np.inf)], 6))
    continuous(s, primary, sets)
    print('inherited then phone 5')
    bottom(primary)
    bottom(sets[:, 5])
    bend(s, np.vstack([primary, sets[:, 5]]))


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
