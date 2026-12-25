"""Chosen AFTER the score. Is the excess 10 to 30 s after arrival larger along one bearing from the recorders, where places are worst?
Also: how many calls does the question concern at all?  python3 -I bearing.py IN WORK"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bowheads as b
rng = np.random.default_rng(4); G = ('under 15 degrees', '15 to 45', 'over 45'); rows = []; near = tot = met = 0
for s in '345':
    a, _ = b.load(sys.argv[1], s); r = dict(np.load(os.path.join(sys.argv[2], f'{s}_centre.npz'))); w = dict(zip(r['day'], b.weights(r))); t = a[:, 0]; xy = np.zeros((len(a), 2))
    for v in np.unique(a[:, 3]): m = a[:, 3] == v; xy[m] = a[m, 1:3] - b.recorders(s, int(v)).mean(0)
    q = np.hypot(*xy.T); st = t - q / b.C; th = np.degrees(np.arctan2(xy[:, 1], xy[:, 0])); D = (t // 86400).astype(int); W = np.array([w[k] for k in D]); wk = (D + 3) // 7; o = {k: np.zeros((3, 10, 2)) for k in np.unique(wk)}; hit = np.zeros(len(a), bool); g = 1
    while g < len(a):
        i = np.flatnonzero(t[g:] - t[:-g] < 348)
        if not len(i): break
        i = i[(t[i + g] - t[i] >= 1) & (D[i] == D[i + g])]; j = i + g; d = np.hypot(*(xy[j] - xy[i]).T); m = (d >= 5) & (d < 15); i, j, d = i[m], j[m], d[m]; u = np.abs(st[j] - st[i]); L = u - d / b.C; now = (L >= 10) & (L < 30); us = (u >= 120) & (u < 300); hit[np.where(st[j] > st[i], j, i)[now]] = True
        m = (q[i] > 8) & (q[j] > 8) & (now | us); i, j, now, d = i[m], j[m], now[m], d[m]; e = np.abs((th[i] - th[j] + 180) % 360 - 180); c = np.digitize(e, (15, 45))
        for k in np.unique(wk[i]): z = wk[i] == k; o[k] += np.bincount(c[z] * 20 + (d[z] - 5).astype(int) * 2 + ~now[z], W[i][z], minlength=60).reshape(3, 10, 2)
        g += 1
    ok = W > 0; tot += ok.sum(); met += (hit & ok).sum(); rows.append(o)
K = sorted(set().union(*rows)); A = np.array([sum((o.get(k, np.zeros((3, 10, 2))) for o in rows), np.zeros((3, 10, 2))) for k in K]); B = rng.multinomial(len(K), np.ones(len(K)) / len(K), 2000); Z = np.einsum('ij,jklm->iklm', np.vstack([np.ones(len(K)), B]), A)
def ratio(z, km, even):
    """draws x angle; even: every angle gets the same mix of distances (1 km steps, mix of all couples)"""
    n, u = z[:, :, km, 0] / 20, z[:, :, km, 1] / 180
    if not even: return n.sum(2) / u.sum(2)
    m = u.sum(1, keepdims=True); return (n / np.maximum(u, 1e-9) * m).sum(2) / m.sum(2)
print('couples 2 to 5 minutes apart, by angle and km (5, 6, .. 14)', np.round(Z[0, :, :, 1]).astype(int).tolist())
print('Both calls over 8 km from the middle, 5 to 15 km apart. Seen / usual, 10 to 30 s after arrival, by the angle between the two as seen from the middle')
for nm, km, even in (('as they are', slice(0, 10), False), ('7 to 11 km only, where all three angles occur, same mix of distances', slice(2, 6), True)):
    v = ratio(Z, km, even); print(' ', nm)
    for k in range(3): print(f'    {G[k]:18s} seen {Z[0, k, km, 0].sum():6.0f}  {v[0, k]:.3f} ({np.percentile(v[1:, k], 2.5):.3f} to {np.percentile(v[1:, k], 97.5):.3f})')
print(f'Calls used {tot}; of these {met} ({met / tot:.0%}) fall 10 to 30 s after the arrival of at least one call from 5 to 15 km')
