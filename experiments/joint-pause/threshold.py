"""Review sensitivity, conditional on the fitted predictions and screens."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import numpy as np



def bracket(weighted, p, unit, target=0.001):
    """Discretise the gains, never the probabilities, and keep both error limits."""
    v = np.array([1.0])
    lo = hi = 0.
    total = (weighted*p).sum(1)
    mean = total.sum()
    var = (((weighted-total[:,None])**2)*p).sum()
    assert np.allclose(p.sum(1), 1, atol=1e-14, rtol=0)
    for i in np.ptp(weighted, axis=1).argsort():
        a = weighted[i]
        step = np.rint((a-a.min())/unit).astype(int)
        err = a - unit*step
        lo += err.min()
        hi += err.max()
        out = np.zeros(len(v)+step.max())
        for j, prob in zip(step,p[i],strict=True):
            out[j:j+len(v)] += v*prob
        v = out
    assert abs(v.sum()-1)<1e-12
    lattice = np.arange(len(v))*unit
    assert lo-1e-12 < mean - v@lattice < hi+1e-12
    low = v[lattice+lo > target+1e-12].sum()
    high = v[lattice+hi >= target-1e-12].sum()
    print(f'Expected {mean:+.9f}, SD {np.sqrt(var):.9f}, tail {low:.8f} to {high:.8f}')


def report(g, keep, p, q, gains, observed, unit):
    _, idx, n = np.unique(g,return_inverse=True,return_counts=True)
    w = 1/n[idx[keep]]/len(n)
    print('Groups, windows, deciding',len(n),len(g),len(w))
    print(f'Changing mass {w.sum():.8f}, observed {observed@w:+.9f}')
    for law in (p,q):
        bracket(gains*w[:,None],law,unit)

def main(args):
    data = score.sample(score.build(args))[0]
    y, g, c, s = score.predict(data)
    assert len(g) == 2047 and c.sum() == 55 and y[c].sum() == 9
    p = s[c]
    q = 1.5*p/(1+.5*p)
    gains = 2*(np.array([0, 1])-(p+q)[:, None]/2)*(q-p)[:, None]
    observed = (p-y[c])**2 - (q-y[c])**2
    print(f'Unweighted mean on affected windows under update {((q-p)**2).mean():.9f}')
    report(g, c, np.column_stack((1-p, p)), np.column_stack((1-q, q)),
           gains, observed, 1e-9)


if __name__ == "__main__":
    main(score.parse())
