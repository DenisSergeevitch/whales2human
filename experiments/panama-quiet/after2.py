"""More checks chosen AFTER the score: attempts to break the reading.   python3 -I after2.py FOLDER"""
import glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panama as P
import sound as S

folder = sys.argv[1]
sta, tr = S.recorders(folder), P.tracks(P.places(folder))
DAY = P.DAY - 43200
sec = lambda s: DAY + sum(int(a) * m for a, m in zip(s.split(":"), (3600, 60, 1)))
STRONG = [(1, "15:36:02"), (0, "15:59:15"), (1, "16:20:12"), (1, "16:45:01"), (0, "17:18:15"), (1, "17:22:50"), (0, "17:34:52"), (2, "18:22:38"), (0, "18:59:53")]   # 25 dB or more
WEAK = [(1, "16:24:26"), (0, "17:10:11"), (2, "18:50:26"), (0, "19:15:59"), (0, "20:26:02")]                                                                     # 17 to 22 dB
at = lambda i, t: np.array([np.interp(t, tr[i][0], tr[i][1]), np.interp(t, tr[i][0], tr[i][2])])


def back(F):
    return [tuple(np.array(sorted([*zip(*tr[i])] + [(sec(s), *at(i, sec(s))) for k, s in F if k == i])).T) for i in range(3)]


print("a. T-2751's measure and our frozen rule on the list with found calls put back")
for name, F in (("the list alone", []), ("strong finds only (9)", STRONG), ("all finds (14)", STRONG + WEAK)):
    m = back(F)
    v = P.verdict(m, np.random.default_rng(21))
    q = v["q"]
    print(f"   {name}: 10 to 30 s after {q[:, 0].sum():.0f} of {q[:, 1].sum():.1f}, p = {v['p']:.4f}; neither has heard {q[:, 4].sum():.0f} of {q[:, 5].sum():.1f}; "
          f"first 10 s {q[:, 7].sum():.0f} of {q[:, 8].sum():.1f}; 30 to 45 s after {P.rows(m, win=(30, 45))[:, 0].sum():.0f} of {P.rows(m, win=(30, 45))[:, 1].sum():.1f}; the frozen rule would say: {v['word']}")

print("b. do strong finds fill holes in the whale's own rhythm?")
for name, F in (("strong", STRONG), ("weak", WEAK)):
    inside, p = 0, 1.
    for i, s in F:
        t = tr[i][0]
        g = np.diff(t)
        u = np.array([np.median(np.r_[g[max(k - 3, 0):k], g[k + 1:k + 4]]) for k in range(len(g))])
        long = g > 1.5 * u
        k = np.searchsorted(t, sec(s)) - 1
        inside += long[k]
        p *= g[long].sum() / g.sum()
    print(f"   {name}: {inside} of {len(F)} lie in a gap longer than 1.5 usual gaps; chance that all would: {p:.4f}")

print("c. the same listening at wrong places: the listener's place turned about the caller by 50 to 180 degrees, so the caller is as far away, at least 6 km from every whale")
seen, sc, n17, n25 = set(), np.zeros(4), np.zeros(4, int), np.zeros(4, int)
for f in sorted(glob.glob(folder + "/clips/2015_01_29_*.mat")):
    c = S.clip(f, sta)
    t, R = S.span(c), None
    a = min(q[0] for q in c.values())
    for j in range(3):
        for u in tr[j][0][(tr[j][0] > a - 3) & (tr[j][0] < a + 12)]:
            for i in range(3):
                if i == j or not tr[i][0][0] < u < tr[i][0][-1]:
                    continue
                A, B = at(j, u), at(i, u)
                for w in np.radians((50, -50, 90, -90, 130, -130, 180)):
                    d = B - A
                    X = A + np.array([d[0] * np.cos(w) - d[1] * np.sin(w), d[0] * np.sin(w) + d[1] * np.cos(w)])
                    if abs(X[0]) > 13 or abs(X[1] - 1.5) > 13 or min(np.hypot(*(X - at(k, u))) for k in range(3) if tr[k][0][0] < u < tr[k][0][-1]) < 6:
                        continue
                    R = R or S.ready(c)
                    s = S.listen(R, sta, lambda q: (np.full(len(q), X[0]), np.full(len(q), X[1])), t)
                    lag = t - u - np.hypot(*d) / P.C
                    cls = np.where(t < u, -1, np.where(lag < 0, 0, np.where(lag < 5, 1, np.where(lag < 30, 2, -1))))
                    for q in range(3):
                        sc[q] += (np.isfinite(s) & (cls == q)).sum() * S.STEP
                    for p, v in S.peaks(t, s):
                        q = cls[np.argmin(np.abs(t - p))]
                        if q >= 0:
                            n17[q] += 1
                            n25[q] += v >= 25
for q, name in enumerate(("on its way", "0 to 5 s after", "5 to 30 s after")):
    print(f"   {name}: {sc[q]:.0f} s at wrong places, sounds of 17 dB {n17[q]} ({1000 * n17[q] / sc[q]:.1f} in 1,000 s), of 25 dB {n25[q]} ({1000 * n25[q] / sc[q]:.1f} in 1,000 s)")

print("d. calls planted at the listener's place, by time since the neighbour's call arrived there")
files = sorted(glob.glob(folder + "/clips/2015_01_29_*.mat"))
C = [S.clip(f, sta) for f in files]
a = np.array([min(q[0] for q in c.values()) for c in C])
home = {i: [(u, int(np.flatnonzero((a > u - 12) & (a < u))[-1])) for u in tr[i][0] if ((a > u - 12) & (a < u)).any()] for i in range(3)}
rng, hit = np.random.default_rng(6), []
for i in range(3):
    U = np.array([u for u, _ in home[i]])
    for j in range(3):
        for u, k in home[j] if j != i else ():
            if not tr[i][0][0] < u < tr[i][0][-1]:
                continue
            u1, k1 = home[i][int(np.argmin(np.abs(U - u)))]
            if k1 == k:
                continue
            X = at(i, u1)
            trip = np.hypot(*(at(j, u) - X)) / P.C
            for lag in rng.uniform([-6, 0, 5, 8, 12], [0, 5, 8, 12, 16]):
                new, mix = u + trip + lag, {}
                for n, (t0, dt, d) in C[k].items():
                    if n in C[k1] and abs(C[k1][n][1] - dt) < 1e-6:
                        s0, _, e = C[k1][n]
                        b = u1 + np.sqrt((X[0] - sta[n][0]) ** 2 + (X[1] - sta[n][1]) ** 2 + sta[n][2] ** 2) / P.C
                        p, r = int((b - .4 - s0) / dt), int((b - .4 + new - u1 - t0) / dt)
                        m = min(int(4.5 / dt), len(e) - p, len(d) - r)
                        if p >= 0 and r >= 0 and m > 0:
                            d = d.copy()
                            d[r:r + m] += (e[p:p + m] - np.median(e)) * np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) * dt / .1)
                        mix[n] = (t0, dt, d)
                s = S.listen(S.ready(mix), sta, lambda q: (np.full(len(q), X[0]), np.full(len(q), X[1])), new + np.arange(-1, 1.05, S.STEP))
                if np.isfinite(s).all():
                    hit.append((lag, s.max(), u))
hit = np.array(hit)
for lo, hi in ((-6, 0), (0, 5), (5, 8), (8, 12), (12, 16)):
    k = (hit[:, 0] >= lo) & (hit[:, 0] < hi)
    print(f"   {lo} to {hi} s: heard {(hit[k, 1] >= S.HEARD).sum()} of {k.sum()}")
