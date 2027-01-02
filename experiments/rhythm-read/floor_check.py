"""Cross-check floor.py. Adapted from steer_check.py, sharing timing.build."""
from pathlib import Path
from multiprocessing import Pool
import math
import sys
import numpy as np
from scipy.special import rel_entr
from scipy.optimize import brentq
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing

if not __debug__:
    raise RuntimeError("Enable assertions")
timing.CAL, timing.TEST, timing.SHIFTS = 29127901, 29127902, 29127903
D = np.cumsum([[35,45,55], [65,55,45], [42,48,52], [58,52,48]], axis=1)*16
w = math.pi*17/40
u = np.arange(-7,8)
p = np.cos(w*u+.012*u*u)*np.exp(-u*u/24.5)
a, b = [np.add.outer(rows.ravel(), np.arange(584,907)).ravel() for rows in [D[::2],D[1::2]]]
edges = coo_matrix((np.ones(len(a)), (a,b)), shape=(4080,4080))
_, idx = connected_components(edges, directed=False)
counts = np.bincount(idx)
order = np.argsort(idx)
begins = np.cumsum(counts)-counts
den = np.sqrt(np.convolve(1/counts[idx], p[::-1]**2, 'valid'))
slopes = np.array([0.,-.15,.15,-.30,.30])[:,None]
rot = np.exp(1j*w*slopes*(np.arange(4)-1.5))
coeff = np.column_stack((rot.real, rot.imag))
grid = np.arange(-20,21)


def scores(raw):
    """Apply five real phase rotations by a matrix on analytic components."""
    periods = []
    for k in range(4):
        channel = np.pad(raw[:,k].astype(float), ((0,0), (1,0)))
        periods.append(np.lib.stride_tricks.sliding_window_view(channel[:,k:k+4082], 3, axis=1))
    v = np.stack(periods,axis=1)
    parts = np.concatenate((v[...,1], (v[...,2]-v[...,0])/(2*math.sin(w))),axis=1)
    # Calculate endpoints independently on every row (including hybrids).
    prefix = (coeff @ parts[:,:,:512])/2
    rms = np.linalg.norm(prefix, axis=2)/math.sqrt(512)
    first_last = parts[:,:,613:858]+parts[:,:,3813:4058]
    endpoints = (coeff @ (np.lib.stride_tricks.sliding_window_view(first_last,15,axis=2) @ p))/2
    # shape needed: for each slope, add the channel template responses
    best = (endpoints.max(axis=2)/rms).argmax(axis=1)
    row = np.arange(len(raw))
    slope = best
    x = np.einsum("nk,nki->ni",coeff[slope],parts)/2
    e = endpoints[row,slope]
    t = np.sort(np.argsort(-e,kind='stable')[:,:3],axis=1)
    rel = t[:,:,None,None,None]+613+D[:,:,None]+grid
    r = rms[row,slope]
    folded = np.add.reduceat(x[:,order],begins,axis=1)[:,idx]/counts[idx]
    def scan(z):
        return np.lib.stride_tricks.sliding_window_view(z,15,axis=1) @ p
    freq = scan(folded)/den
    batch = row[:,None,None,None,None]
    gate = freq[batch,rel[:,:,::2]].max(-1).sum(-1).max((1,2))/r
    raw_peaks = scan(x)[batch,rel].max(-1)
    winners = raw_peaks.max(axis=2)
    origin = np.argmax(e[row[:,None],t]+winners.sum(axis=2),axis=1)
    votes = raw_peaks[row,origin].argmax(axis=1)
    label = np.where(np.ptp(votes,axis=1)==0,votes[:,0],-1)
    scale = np.linalg.norm(p)*r
    return np.array([gate,label,winners[row,origin].min(axis=1)/scale,
                     winners.max(axis=(1,2))/scale, e.max(axis=1)/(4*scale)]).T


def task(job):
    mode, i, seed = job
    x = timing.build(mode,i,seed)[:30]
    return scores(x)


def boundary(p, n, lower):
    """Solve the one-sided binary entropy equation with a bracket."""
    end = int(not lower)
    if p == end:
        return p

    def residual(q):
        return n*(rel_entr(p, q) + rel_entr(1-p, 1-q)) - math.log(380)
    return brentq(residual, min(p,end), max(p,end), xtol=1.e-14)


def verify(c, x):
    lines = (HERE/'floor.txt').read_text().splitlines()
    g, h, l = [np.partition(c[:, :, j].max(1), k)[k]
               for j,k in [(0,3919),(3,3799),(3,799)]]
    np.testing.assert_allclose([g,h,l], list(map(float, lines[0].split()[3:])),
                               atol=5.1e-10, rtol=0)
    assert np.isfinite(c).all() and np.isfinite(x).all()
    # Endpoint rule is the median of L, E/2, H.
    adaptive = np.sort(np.stack([np.full_like(x[..., 4], b) for b in (h,l)]
                                + [x[..., 4]]), axis=0)[1]
    passed = x[...,0] > g
    code = np.full((len(x),30,3), -1)
    for j,floor in enumerate((h,l,adaptive)):
        keep = (x[...,2] > floor) & passed
        code[...,j][keep] = x[...,1][keep].astype(int)
    has = code >= 0
    assert np.all(has[...,0] <= has[...,2]) and np.all(has[...,2] <= has[...,1])
    controls = np.any(passed[:,:2], axis=1)
    row = [*passed[:,:2].sum(0), controls.sum(), *has[:,:2].any(1).sum(0)]
    assert row == list(map(int, lines[2].split()[1:]))
    checks = {'control': (int(controls.sum()), 1, 16000, False, .05)}
    consistent = True
    for f, name in enumerate(('W2', 'P5')):
        pos = next(i for i,s in enumerate(lines) if s.startswith(name+' subset'))
        modes = np.repeat(np.arange(4),4000)
        left,right = 2+2*f, 3+2*f
        switches = passed[:,left] != passed[:,right]
        consistent &= not switches.any()
        for key in ['all','difficult','quiet','loud','0','1','2','3',
                    'omit0','omit1','omit2','omit3']:
            if key=='all':
                subset = modes >= 0
            elif key in ('difficult','quiet','loud'):
                subset = np.isin(modes,[1,2])
                if key != 'difficult':
                    subset &= np.tile([True,False],8000) == (key=='quiet')
            else:
                subset = (modes==int(key[-1])) ^ key.startswith('omit')
            n = int(subset.sum())
            row = [n, switches[subset].sum()]
            hits, omitted = [], []
            for j in range(3):
                z = code[subset,:,j]
                a, b = z[:,left], z[:,right]
                hits.append(((a==left-2) & (b==right-2)).sum())
                wrong = (((a>=0)&(a!=left-2)) | ((b>=0)&(b!=right-2))).sum()
                mix, omit = [(z[:,i:i+6] >= 0).sum() for i in [6+6*f,18+6*f]]
                omitted.append(omit)
                row.extend([hits[-1], ((a>=0)&(b<0)).sum(), ((a<0)&(b>=0)).sum(),
                            ((a<0)&(b<0)).sum(), wrong, mix, omit])
            expected = next(s for s in lines[pos+1:] if s.startswith(key+' '))
            assert row == list(map(int, expected.split()[1:])), (name, key)
            def add(tag, count, lower=False, goal=.01, div=1):
                checks[name+'_'+tag] = (int(count), div, n, lower, goal)
            if key == 'all':
                add('both',hits[2],True,.50)
                add('one',((a<0)!=(b<0)).sum(),False,.05)
                add('wrong',wrong,False,.05)
                add('mixed',mix,False,.05,6)
                add('omitted',omit,False,.02,6)
                add('removed',omitted[1]-omitted[2],True,.01,6)
            elif key == 'difficult':
                add('gain',hits[2]-hits[0],True)
                add('lost',hits[1]-hits[2])
            elif key == 'quiet':
                add('quiet',hits[2]-hits[0],True)
    assert len(checks)==19
    success = 0
    for label, (count, div, n, lower, target) in checks.items():
        p = count/(div*n)
        value = boundary(p, n, lower)
        good = value >= target if lower else value <= target
        success += int(good)
        cells = next(s.split() for s in lines if s.startswith(label+' ')
                     and len(s.split()) == 7)
        assert [cells[i] for i in (1,3,5,6)] == [str(n), 'lower' if lower else 'upper',
                                               f"{target:.2f}", str(good)]
        np.testing.assert_allclose([p, value], [float(cells[2]),float(cells[4])],
                                   atol=5.01e-8,rtol=0)
    assert lines[-2] == f"bounds passed {success} of 19"
    overall = consistent and success==19
    assert lines[-1] == f"zero switches {consistent} all conditions {overall}"
    print("PASS: 3 cutoffs, 24 subsets, 19 bounds, decision", overall)


if __name__ == '__main__':
    with Pool(2) as pool:
        def replay(seed,n):
            return np.array(pool.map(task, [(m,i,seed) for m in range(4) for i in range(n)], 10))
        verify(replay(timing.CAL,1000), replay(timing.TEST,4000))
