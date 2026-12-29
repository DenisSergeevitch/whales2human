"""Review sensitivity, conditional on the fitted predictions and screens."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forecast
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
    plan, inventory = forecast.prepare(args.source, args.directory, args.tools,
                                       args.labels, True)
    assert inventory["verified"] == 27
    windows = forecast.build(plan)[0][0]
    g, c, _, _, y, _, gain, _, _, pred = forecast.fit(windows)
    use = c & (y != 2)
    p, q = pred[use, 0, :4], pred[use, 1, :4]
    step = np.log(q/p)
    p = p/p.sum(1)[:, None]
    q = q/q.sum(1)[:, None]
    assert np.allclose(step, np.log(q/p), atol=1e-13, rtol=0)
    assert len(g) == 4852 and sum(use) == 361
    report(g, use, p, q, step, gain[use, 0], 1e-8)


if __name__ == "__main__":
    main(forecast.parse())
