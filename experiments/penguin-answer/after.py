"""Checks chosen AFTER the score.  python3 -I after.py TABLE penguin.py"""
import importlib.util, sys
import numpy as np
sp = importlib.util.spec_from_file_location('penguin', sys.argv[2]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
rows = m.load(sys.argv[1]); d = m.Data(rows); a = m.risk(d.ans, d.come); ev, R, X = a; I = np.isfinite; h, c = I(d.ans), I(d.come); n = d.n
std = m.Data.std; show = m.show


def joint(XX, Z=d.Z, prior=1.):
    """link of several time-varying signs at once; no limit on them. Returns links, their errors."""
    K = len(XX); g = np.zeros(K + Z.shape[1]); F = np.stack([np.concatenate([np.stack([x[e] for x in XX], 1), Z], 1) for e in range(len(ev))]); D = np.diag([0.] * K + [prior] * Z.shape[1])
    for _ in range(30):
        W = R * np.exp(np.einsum('eij,j->ei', F, g)); W /= W.sum(1, keepdims=True); M = np.einsum('ei,eij->ej', W, F)
        H = np.einsum('ei,eij,eik->jk', W, F, F) - M.T @ M + D; s = sum(F[e, ev[e]] - M[e] for e in range(len(ev))) - D @ g; g += np.clip(np.linalg.solve(H, s), -1, 1)
    return g[:K], np.sqrt(np.diag(np.linalg.inv(H)))[:K]


print('1. head lifted BY THEN and answered BY THEN, together')
Hd = m.risk(d.head, d.come)[2]; g, s = joint([X, Hd]); print(f'   answer {g[0]:+.2f} (error {s[0]:.2f}), head {g[1]:+.2f} (error {s[1]:.2f})'); g, s = joint([X]); print(f'   answer alone {g[0]:+.2f} (error {s[0]:.2f})')
for nm, k in (('head lifted at some time', I(d.head)), ('head not lifted', ~I(d.head))):
    print(f'   {nm}: answered {(k&h).sum()}, came {(k&h&c).sum()} | silent {(k&~h).sum()}, came {(k&~h&c).sum()}')

print('2. seconds from answer to approach, groups that did both:', np.sort(np.round((d.come - d.ans)[h & c], 1)).tolist())
lag = np.array([np.where(np.isfinite(d.ans), d.come[i] - d.ans, np.inf) for i in ev])
g, s = joint([((lag >= 1) & (lag < 5)).astype(float), ((lag >= 5) & (lag < 1e9)).astype(float)]); print(f'   answered 1 to 5 s ago {g[0]:+.2f} (error {s[0]:.2f}), 5 s or longer ago {g[1]:+.2f} (error {s[1]:.2f})')
for lo, hi in ((1, 5), (5, 10), (10, 20), (20, 60)):
    on = np.clip(np.minimum(np.minimum(d.come, 60), d.ans + hi) - (d.ans + lo), 0, None)[h].sum(); k = ((d.come - d.ans >= lo) & (d.come - d.ans < hi))[h & c].sum(); print(f'   {lo}-{hi} s after the answer: {k} approaches in {on:.0f} group-seconds, {100*k/on:.2f} per 100')
for lo, hi in ((0, 5), (5, 10), (10, 20), (20, 60)):
    end = np.minimum(np.minimum(d.come, 60), d.ans + 1); on = np.clip(np.minimum(end, hi) - lo, 0, None).sum(); k = sum(lo <= d.come[i] < hi and not X[e, i] for e, i in enumerate(ev)); print(f'   not (yet) answered, second {lo}-{hi} of the trial: {k} approaches in {on:.0f} group-seconds, {100*k/on:.2f} per 100')

print('3. the forecast: groups that had not come at t seconds')
for t in (3., 5., 8.):
    k = d.come > t; x = d.ans <= t; g1 = m.gain(d, d.ans, d.come, t); Z0 = d.Z; d.Z = np.zeros((n, 1)); g0 = m.gain(d, d.ans, d.come, t); d.Z = Z0
    print(f'   {t:.0f} s: answered by then {(k&x).sum()}, came later {(k&x&c).sum()} | silent so far {(k&~x).sum()}, came later {(k&~x&c).sum()} | error taken off {g1:+.1%}, with nothing else in the forecast {g0:+.1%}')
def any_time(Z):
    e = np.zeros(2)
    for q in range(d.nd):
        te = d.date == q
        for j, M in enumerate((Z, np.c_[Z, h])): w = np.linalg.lstsq(M[~te], c[~te].astype(float), rcond=None)[0]; e[j] += np.sum((np.clip(M[te] @ w, 0, 1) - c[te]) ** 2)
    return 1 - e[1] / e[0]
print(f'   as scored for the geese (answered at any time): {any_time(np.c_[np.ones(n), d.Z]):+.1%}, nothing else in the forecast {any_time(np.ones((n,1))):+.1%}')
rng = np.random.default_rng(9)
for b in (1.6, 3.): q = [m.gain(d, *m.made_up(rng, d, link=b)) for _ in range(1000)]; print(f'   made-up groups with a true link of {b}: forecast better in {np.mean(np.array(q)>0):.0%}, at or below ours in {np.mean(np.array(q)<=m.gain(d,d.ans,d.come)):.0%}')

print('4. other ways to hold things equal')
near = np.exp(d.dist)
for nm, k in (('up to 60 m', near <= 60), ('beyond 60 m', near > 60)): S = m.Data([r for r, z in zip(d.rows, k) if z]); print(f'   {nm}: answered {I(S.ans).sum()}, came {(I(S.ans)&I(S.come)).sum()} | silent {(~I(S.ans)).sum()}, came {(~I(S.ans)&I(S.come)).sum()}'); show('   ' + nm, S, m.risk(S.ans, S.come))
b = lambda v, q: np.searchsorted(np.quantile(v, q), v)
step = np.c_[tuple(b(d.dist, [.25, .5, .75]) == i for i in range(1, 4)) + tuple(b(d.size, [.25, .5, .75]) == i for i in range(1, 4))]
show('   distance and size in four steps each', d, a, std(np.c_[d.Z[:, :4], d.before, step].astype(float)))
con = m.Data(rows, 'control'); o = {r['expID']: i for i, r in enumerate(con.rows)}; o = np.array([o[r['expID']] for r in d.rows]); any_c = (I(con.ans) | I(con.head))[o]
show('   same group reacted to the control, held equal', d, a, np.c_[d.Z, std(any_c[:, None].astype(float))]); k = ~any_c; S = m.Data([r for r, z in zip(d.rows, k) if z]); show('   only groups that ignored the control', S, m.risk(S.ans, S.come))
T0 = m.at(0, *a, d.Z, d.date)[0]; rng = np.random.default_rng(6)
for nm, key in (('activity and kind of call', [x + y for x, y in zip(d.ctx, d.call)]), ('date and activity', [f'{x}{y}' for x, y in zip(d.date, d.ctx)]), ('played track', [r['PlaybackTrack'] for r in d.rows])):
    key = np.unique(key, return_inverse=True)[1]; i = np.argsort(key, kind='stable'); s = []
    for _ in range(2000): x = np.empty(n); x[i] = d.ans[np.lexsort((rng.random(n), key))]; s.append(m.at(0, *m.risk(x, d.come), d.Z, d.date)[0])
    print(f'   answers shuffled within the same {nm}: p {(1+np.sum(np.array(s)>=T0-1e-9))/2001:.4f}, one-sided')

print('5. how much hidden alertness, and no link, would give what we saw (17 or more of 23, 1,000 tries)')
ee = X[np.arange(len(ev)), ev].sum(); due = T0
for al in (0, .5, 1, 1.5, 2):
    s = [m.at(0, *m.risk(*m.made_up(rng, d, alert=al)), d.Z, d.date)[0] for _ in range(1000)]; print(f'   alertness {al}: excess as large as ours (+{due:.1f} groups) in {np.mean(np.array(s)>=due):.0%}, median {np.median(s):+.1f}')
print('6. dates needed: dates drawn with putting back, one-vote rule')
for k in (6, 8, 12):
    w = 0
    for _ in range(400):
        q = rng.integers(0, d.nd, k); idx = np.concatenate([np.flatnonzero(d.date == z) for z in q]); dt = np.concatenate([np.full((d.date == z).sum(), j) for j, z in enumerate(q)])
        A = m.risk(d.ans[idx], d.come[idx]); 
        if len(A[0]) > 1: T, p = m.at(0, *A, d.Z[idx], dt); w += T > 0 and p < .05
    print(f'   {k} dates: yes in {w/400:.0%}')
