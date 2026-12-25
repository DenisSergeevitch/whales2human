"""Whose clock do the tables show? Calls that two sites placed both (counts of time differences between SITES; no couple of calls inside a site is touched).
  python3 -I clock.py IN"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bowheads as b

def table(src, s):
    a = np.loadtxt(os.path.join(src, f'site{s}.csv'), delimiter=','); a = a[np.isfinite(a).all(1)]; a = a[np.argsort(a[:, 0])]; a[:, 1:] /= 1e3
    if s == '5':                                      # zone 7 -> zone 6, by a plane fitted to a grid around the site
        la, lo = map(np.ravel, np.meshgrid(np.linspace(69.8, 71, 25), np.linspace(-146, -141, 41))); p, q = np.c_[b.utm(la, lo, -141.)], np.c_[b.utm(la, lo, -147.)]; m = p.mean(0); f = lambda z: np.c_[[(z[:, 0] - m[0]) ** i * (z[:, 1] - m[1]) ** j / 1e2 ** (i + j) for i in range(4) for j in range(4 - i)]].T
        a[:, 1:] = f(a[:, 1:]) @ np.linalg.lstsq(f(p), q, rcond=None)[0]
    return a
def middle(s, y):
    v = np.array(b.PLACES['4e' if s == '4' and y >= 2012 else s].split(), float).reshape(-1, 2); return np.c_[b.utm(v[:, 0], v[:, 1], -147.)]
P = {s: table(sys.argv[1], s) for s in '2345'}
print('Two sites, places within 3 km, times within 60 s. d = travel to the middle of the second site less travel to the first (s).\nSlope 1: the tables show the time at the recorders. Slope 0: the time at the whale.')
for p, q in ('23', '34', '45'):
    A, B = P[p], P[q]; lo, hi = np.searchsorted(B[:, 0], A[:, 0] - 60), np.searchsorted(B[:, 0], A[:, 0] + 60); n = hi - lo; i = np.repeat(np.arange(len(A)), n); j = np.concatenate([np.arange(u, v) for u, v in zip(lo[n > 0], hi[n > 0])]); m = np.hypot(A[i, 1] - B[j, 1], A[i, 2] - B[j, 2]) < 3; i, j = i[m], j[m]; y = b.years(A[i, 0]); xy = (A[i, 1:] + B[j, 1:]) / 2; dt = B[j, 0] - A[i, 0]; T = {}
    for k in ('middle', 'nearest'):
        T[k] = np.zeros(len(i))
        for v in np.unique(y): w = y == v; T[k][w] = b.travel(xy[w], middle(q, v), 'centre' if k == 'middle' else k) - b.travel(xy[w], middle(p, v), 'centre' if k == 'middle' else k)
    d = T['middle']; cells = []
    for u in range(-40, 41, 8):
        w = (d >= u) & (d < u + 8)
        if w.sum() < 300: continue
        h = np.histogram(dt[w], np.arange(-60, 61, 2))[0]; s = np.convolve(h, np.ones(3) / 3, 'same')
        if s.max() > np.median(h) + 4 * np.sqrt(np.median(h)): cells.append((d[w].mean(), -59 + 2 * s.argmax()))
    c = np.array(cells); print(f'sites {p} and {q}: couples {len(d)}; travel difference -> most common time difference:', ' '.join(f'{u:.0f}->{v:.0f}' for u, v in cells), '| slope %.2f' % np.polyfit(c[:, 0], c[:, 1], 1)[0] if len(c) > 2 else '| too few')
    for v in np.unique(y):
        w = y == v
        if w.sum() < 800: continue
        o = []
        for k in T: r = (dt - T[k])[w]; h = np.histogram(r, np.arange(-60, 61, 1))[0]; bg = np.median(h); z = h[45:75] - bg; m = np.arange(-14.5, 15); mid = (z * m).sum() / z.sum(); o.append(f'{k}: shift {mid:+.1f} s, spread {np.sqrt(max((z * (m - mid) ** 2).sum() / z.sum(), 0)):.1f} s')
        print('  ', v, w.sum(), ' | '.join(o))
