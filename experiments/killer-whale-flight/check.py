"""Reviewer's own count for T-2592, written from plan.md before flight.py was opened.

python3 -I check.py DIR      (DIR holds supplement files 3 and 6; numpy only)

Part 1 follows the plan. Part 2 holds the reviewer's attacks, all chosen after the score.
"""
import csv, glob, itertools, os, sys
import numpy as np

D = sys.argv[1]
rng = np.random.default_rng(20260724)
N = 200_000


def rows(tag):
    return list(csv.DictReader(open(glob.glob(os.path.join(D, f'*MOESM{tag}_ESM.csv'))[0])))


W = {}
for r in rows(6):
    W.setdefault(r['ID'], []).append(r)
X, PB = {}, {}
for w, g in W.items():
    f = lambda v: float(v) if v not in ('NA', '') else np.nan
    X[w] = np.array([[f(r['x']), f(r['y'])] for r in g]) * 1000.0     # km -> m
    PB[w] = [r['PB'] for r in g]
ids = list(X)


def trials(w, kind):
    p = PB[w]
    return [i for i in range(len(p)) if p[i] == kind and (i == 0 or p[i - 1] != kind)]


def good(w, a, n=3):                      # made good, rows a..a+n
    if a < 0 or a + n >= len(X[w]):
        return np.nan
    return float(np.linalg.norm(X[w][a + n] - X[w][a])) / (300 * n)


def path(w, a, n=3):
    if a < 0 or a + n >= len(X[w]):
        return np.nan
    return float(np.linalg.norm(np.diff(X[w][a:a + n + 1], axis=0), axis=1).sum()) / (300 * n)


def blanked(w):                           # steps in a sound or in the 3 steps after it
    p = PB[w]
    b = np.zeros(len(p), bool)
    for j in range(len(p)):
        b[j] = any(p[k] != 'OFF' for k in range(max(0, j - 3), j + 1))
    return b


def ordinary(w, need=6):
    b = blanked(w)
    return [s for s in range(3, len(X[w]) - (need - 3))
            if not b[s - 3:s - 3 + need].any() and np.isfinite(good(w, s)) and np.isfinite(path(w, s - 3))]


S0 = {w: ordinary(w) for w in ids}
T = {w: np.array([[good(w, s - 3), path(w, s - 3), good(w, s)] for s in S0[w]]) for w in ids}
M = {w: T[w].mean(0) for w in ids}
Z = np.vstack([T[w] - M[w] for w in ids])
B = np.linalg.lstsq(Z[:, :2], Z[:, 2], rcond=None)[0]
B_plan = np.array([0.158, 0.471])


def resid(w, s, b=B_plan):
    return good(w, s) - M[w][2] - b @ (np.array([good(w, s - 3), path(w, s - 3)]) - M[w][:2])


L = {w: T[w][:, 2] - M[w][2] - (T[w][:, :2] - M[w][:2]) @ B_plan for w in ids}
POOL = np.concatenate([L[w] for w in ids])


def src(w):
    return L[w] if len(L[w]) >= 30 else POOL


def pval(null, obs):
    return float((np.abs(null) >= abs(obs)).mean())


def test(vals, ws):
    null = np.mean([rng.choice(src(w), N) for w in ws], axis=0)
    o = float(np.mean(vals))
    return o, pval(null, o), o - np.quantile(null, .975), o - np.quantile(null, .025)


print('PART 1. THE PLAN')
print('ordinary windows:', {w: len(S0[w]) for w in ids}, 'all', len(Z))
print('weights fitted here %.3f %.3f, plan 0.158 0.471' % tuple(B))
P = {w: trials(w, 'PW')[0] for w in ids}
Q = {w: trials(w, 'Noise')[0] for w in ids if trials(w, 'Noise')}
E = {w: resid(w, P[w]) for w in ids}
Eq = {w: resid(w, Q[w]) for w in Q}
print('%-10s %7s %7s %8s %8s' % ('whale', 'before', 'during', 'excess', 'noise'))
for w in ids:
    print('%-10s %7.2f %7.2f %+8.2f %8s' % (w, good(w, P[w] - 3), good(w, P[w]), E[w],
                                          '%+.2f' % Eq[w] if w in Eq else '-'))
o, p, lo, hi = test([E[w] for w in ids], ids)
print('main %+.3f m/s = %.0f m in 15 min, p %.4f, 95%% %+.2f to %+.2f' % (o, o * 900, p, lo, hi))
for w in ids:
    k = [v for v in ids if v != w]
    print('  without %s %+.2f p %.3f' % ((w,) + test([E[v] for v in k], k)[:2]))
k = [v for v in ids if v not in ('oo23_181b', 'oo22_228a')]
print('without both weak records %+.2f p %.4f' % test([E[v] for v in k], k)[:2])
for d, t in ((-1, '5 min earlier'), (1, '5 min later'), (-3, '15 min too early')):
    print('start %s %+.2f p %.3f' % ((t,) + test([resid(w, P[w] + d) for w in ids], ids)[:2]))
df = np.array([E[w] - Eq[w] for w in Q])
null = np.mean([rng.choice(src(w), N) - rng.choice(src(w), N) for w in Q], axis=0)
t = df.mean() / (df.std(ddof=1) / np.sqrt(len(df)))
print('pilot minus noise %+.2f p %.3f, 95%% %+.2f to %+.2f, t %.2f' % (
    df.mean(), pval(null, df.mean()), df.mean() - np.quantile(null, .975), df.mean() - np.quantile(null, .025), t))
e = np.array([E[w] for w in ids])
h = 2.365 * e.std(ddof=1) / np.sqrt(8)
print('range from differences between whales %+.2f to %+.2f' % (e.mean() - h, e.mean() + h))


def blocks(tr):
    for n in range(6):                    # own fit for each block, before = the same two speeds
        A, Y, R, own = {}, {}, {}, {}
        for w in ids:
            b = blanked(w)
            s_ = [s for s in range(3, len(X[w]) - n - 1) if not b[s - 3:s + n + 1].any()
                  and np.isfinite(good(w, s + n, 1)) and np.isfinite(path(w, s - 3))]
            A[w] = np.array([[good(w, s - 3), path(w, s - 3), good(w, s + n, 1)] for s in s_]) if s_ else np.zeros((0, 3))
        m = {w: A[w].mean(0) if len(A[w]) else M[w] for w in ids}
        z = np.vstack([A[w] - m[w] for w in ids if len(A[w])])
        c = np.linalg.lstsq(z[:, :2], z[:, 2], rcond=None)[0]
        r = {w: (A[w] - m[w])[:, 2] - (A[w] - m[w])[:, :2] @ c for w in ids}
        pool = np.concatenate(list(r.values()))
        v, nn = [], []
        for w, s in tr.items():
            y = good(w, s + n, 1)
            if np.isnan(y):
                continue
            v.append(y - m[w][2] - c @ (np.array([good(w, s - 3), path(w, s - 3)]) - m[w][:2]))
            nn.append(rng.choice(r[w] if len(r[w]) >= 30 else pool, N))
        print('  %2d-%2d min %+.2f p %.3f (%d whales)' % (5 * n, 5 * n + 5, np.mean(v), pval(np.mean(nn, axis=0), np.mean(v)), len(v)))


print('blocks after the start, pilot whale sound'); blocks(P)
print('blocks after the start, noise'); blocks(Q)

print('\nDirection score, supplement file 3')
G = [r for r in rows(3)]
S = [(r['ID'], r['Stimuli'], r['Order'], float(r['MovRS'])) for r in G]
U = [r for r in S if r[1] != 'Upsweep']
y = np.array([r[3] for r in U])
A = np.array([[1, r[1] == 'PW', r[2] == '#2'] for r in U], float)
who = [r[0] for r in U]


def gee(A, y, who):
    H = np.linalg.inv(A.T @ A)
    b = H @ A.T @ y
    r = y - A @ b
    m = np.zeros((A.shape[1],) * 2)
    for w in set(who):
        i = [j for j, v in enumerate(who) if v == w]
        g = A[i].T @ r[i]
        m += np.outer(g, g)
    return b, np.sqrt(np.diag(H @ m @ H))


b, se = gee(A, y, who)
print('means pilot %.1f noise %.1f; stimulus %.1f +/- %.1f, order %.1f +/- %.1f' % (
    y[A[:, 1] == 1].mean(), y[A[:, 1] == 0].mean(), b[1], se[1], b[2], se[2]))
hit = 0
for _ in range(20000):
    b_, s_ = gee(A, rng.normal(size=len(y)), who)
    hit += abs(b_[1] / s_[1]) > 1.96
print('false yes of that test on pure noise %.1f%%' % (hit / 200))
pairs = {w: {r[1]: r for r in U if r[0] == w} for w in Q}
d = np.array([pairs[w]['PW'][3] - pairs[w]['Noise'][3] for w in Q])
sw = [abs(np.mean(d * s)) >= abs(d.mean()) - 1e-9 for s in itertools.product((1, -1), repeat=5)]
print('swap within whales: mean %.1f, two-sided p %.3f' % (d.mean(), np.mean(sw)))

print('\nPART 2. ATTACKS, AFTER THE SCORE')
print('A. Direction score, a swap test that DOES allow for order: change from first to second sound,')
print('   compared between whales that had the pilot sound second and those that had it first')
ch = {w: (d[i] if pairs[w]['PW'][2] == '#2' else -d[i]) for i, w in enumerate(Q)}
sec = [w for w in Q if pairs[w]['PW'][2] == '#2']
stat = lambda g: (np.mean([ch[w] for w in g]) - np.mean([ch[w] for w in Q if w not in g])) / 2
al = [stat(g) for g in itertools.combinations(Q, len(sec))]
ob = stat(sec)
print('   pilot effect %.1f; %d of %d orders as low or lower (one-sided p %.2f), two-sided p %.2f, smallest possible one-sided %.2f' % (
    ob, sum(a <= ob + 1e-9 for a in al), len(al), np.mean([a <= ob + 1e-9 for a in al]),
    np.mean([abs(a) >= abs(ob) - 1e-9 for a in al]), 1 / len(al)))
allp = {}
for r in S:
    allp.setdefault(r[0], {})[r[2]] = (r[1], r[3])
two = {w: v for w, v in allp.items() if len(v) == 2}
print('B. Second sound lower than first, all whales with two scores: %d of %d; not lower: %s' % (
    sum(v['#2'][1] < v['#1'][1] for v in two.values()), len(two),
    [(w, v['#1'][0], 'then', v['#2'][0], '%+.0f' % (v['#2'][1] - v['#1'][1])) for w, v in two.items() if v['#2'][1] >= v['#1'][1]]))
sg = [abs(np.mean(e * s)) >= abs(e.mean()) - 1e-9 for s in itertools.product((1, -1), repeat=8)]
print('C. Excess of the 8 whales, exact sign swap (whales as the unit): two-sided p %.3f' % np.mean(sg))
print('D. Rank of each excess among the whale\'s own ordinary leftovers (share as high or higher)')
print('   ', {w: round(float((src(w) >= E[w]).mean()), 3) for w in ids})
ws = list(Q)
print('E. Noise alone, five whales %+.2f p %.3f; pilot in the same five %+.2f p %.4f' % (
    test([Eq[w] for w in ws], ws)[:2] + test([E[w] for w in ws], ws)[:2]))
for hours in (1, 2, 3):
    v, nn = [], []
    for w in ids:
        near = [i for i, s in enumerate(S0[w]) if min(abs(s - t) for t in [j for j, q in enumerate(PB[w]) if q != 'OFF']) <= 12 * hours]
        if len(near) < 8:
            near = list(range(len(S0[w])))
        z = T[w][near]; mm = z.mean(0)
        x = np.array([good(w, P[w] - 3), path(w, P[w] - 3)])
        v.append(good(w, P[w]) - mm[2] - B_plan @ (x - mm[:2]))
        lf = z[:, 2] - mm[2] - (z[:, :2] - mm[:2]) @ B_plan
        nn.append(rng.choice(lf if len(lf) >= 8 and w != 'oo22_228a' else POOL, N))
    print('F. Ordinary windows within %d h of a sound: %+.2f p %.4f' % (hours, np.mean(v), pval(np.mean(nn, axis=0), np.mean(v))))
print('G. By pilot recording:', end=' ')
ver = {r['ID']: r['Version'] for r in G if r['Stimuli'] == 'PW'}
for q in sorted(set(ver.values())):
    print(q, [(w, round(float(E[w]), 2)) for w in ids if ver[w] == q], end='; ')
print('\nH. By place: pilot first', round(np.mean([E[w] for w in ids if [r for r in G if r['ID'] == w and r['Stimuli'] == 'PW'][0]['Order'] == '#1']), 2),
      'pilot second', round(np.mean([E[w] for w in ids if [r for r in G if r['ID'] == w and r['Stimuli'] == 'PW'][0]['Order'] == '#2']), 2))
print('I. Noise alone, one whale left out:', {w: '%+.2f p %.3f' % test([Eq[v] for v in ws if v != w], [v for v in ws if v != w])[:2] for w in ws})
print('J. Pilot minus noise, one whale left out:', {w: round(float(np.mean([E[v] - Eq[v] for v in ws if v != w])), 2) for w in ws})
KN = 15
v, nn = [], []
f3 = lambda w, s: np.array([good(w, s - 3), good(w, s - 3, 1), good(w, s - 2, 1), good(w, s - 1, 1)])
for w in ids:                              # no weights: the 15 ordinary moments of the same whale most alike in the three last steps
    F = np.array([f3(w, s) for s in S0[w]])
    dd = np.abs(F - f3(w, P[w])).sum(1)
    near = np.argsort(dd)[:KN]
    y1 = T[w][near, 2]
    v.append(good(w, P[w]) - y1.mean())
    lf = y1 - y1.mean()
    nn.append(rng.choice(lf, N) * np.sqrt(len(lf) / (len(lf) - 1)))
print('K. Against the 15 most alike ordinary moments of the same whale: %+.2f p %.4f' % (np.mean(v), pval(np.mean(nn, axis=0), np.mean(v))),
      {w: round(float(a), 2) for w, a in zip(ids, v)})
print('L. A planted dip only: every whale made 0.29 m/s slower in the last step before the sound moves the expected value by %.2f m/s'
      % (-(B_plan[0] + B_plan[1]) * 0.29 / 3))
