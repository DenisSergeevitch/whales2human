"""Written AFTER the review of @siriusfreak: what if the moment of arrival is off by some seconds, for all calls alike? Counts by review_check.py.
  python3 -I later_shift.py IN    later_shift.txt, about 10 min. +3: every window begins 3 s later than the sound's travel says, and "still on its way" ends 3 s later"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, review_check as r
OLD = dict(r.WIN)
def windows(z):
    """shift all windows by z seconds; the first row of the operator runs from 0 to arrival + z"""
    r.WIN = {k: (None if lo is None else lo + z, up + z) for k, (lo, up) in OLD.items()}; A = r.operator(); e = r.ST; A[0] = 0
    for i, d in enumerate(r.DK):
        q = d / r.V + z
        for sg in (1, -1):
            for b in range(r.NB):
                for s0, s1 in ((e[b], e[b + 1]), (-e[b + 1], -e[b])): A[0, i, :, b] += .5 * np.clip(np.minimum(q + sg * r.DL, s1) - np.maximum(sg * r.DL, s0), 0, None)
    return A
if __name__ == '__main__':
    for z in (0, -3, -2, -1, 1, 2, 3):
        A = windows(z); R = {s: r.site(sys.argv[1], s, A)[0] for s in '345'}; wk = sorted(set().union(*R.values())); B = np.vstack([np.ones(len(wk)), np.random.default_rng(11).multinomial(len(wk), np.ones(len(wk)) / len(wk), 2000)]); W = {}
        for s in '345': n = next(iter(R[s].values())); W[s] = [np.tensordot(B, np.array([R[s][k][i] if k in R[s] else np.zeros_like(n[i]) for k in wk]), 1) for i in range(4)]
        q, p, x = r.solve([W[s] for s in '345'], 0); f = lambda v: f'{v[0]:.3f} ({np.percentile(v[1:], 2.5):.3f} to {np.percentile(v[1:], 97.5):.3f})'
        print(f'windows {z:+d} s: seen/due {f(q[:, 2])}  shape {p[0, 2]:.3f}  X {f(x[:, 2])}  by site', [round(float(r.solve([W[s]], 0)[2][0, 2]), 3) for s in '345'], flush=True)
