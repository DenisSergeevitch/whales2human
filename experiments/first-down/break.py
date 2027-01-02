"""After the score: attempts to break it. break.py GOC"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import first_down as d

folder = sys.argv[1]
G = d.tracks.load(folder + "/gps.csv")
Z = {k: v for k, v in d.load(folder).items() if k in G}
D = {k: v for k, v in ((k, d.whole(*v)) for k, v in Z.items()) if len(v) >= 8}
R = d.rows(D, Z, G)
say = lambda name, t: f"  {name}: goes {t[0]:+.0%} of the way, partial r {t[1]:+.3f}, chance {t[3]:+.3f} (to {t[4]:+.3f}), p {t[2]:.4f}"


def reach(n):
    d.REACH = n
    T = d.table(D, Z, R)
    return say(f"only A's {n} dives before and after as chance, {len(T[0])} dives", d.test(T, np.random.default_rng(n), 1999)) if len(T[0]) else ""


def extra(what):
    """more known things in B's own forecast"""
    d.REACH = 6
    keep, more = [], []
    for q in R:
        b, j, a, i, s = q
        c = [d.sofar(D, Z, a, k, s) for k in range(max(0, i - 6), min(len(D[a]), i + 7))]
        if np.isnan(d.sofar(D, Z, a, i, s)) or sum(x == x for x in c) < 4:
            continue
        T = D[b][j, 0]
        if what == "A's last finished dive":
            m = [np.log(D[a][i - 1, 3])] if i else [np.nan]
        elif what == "hour of the day":
            h = 2 * np.pi * (T % 86400) / 86400
            m = [np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h)]
        elif what == "B's rest before the dive":
            m = [np.log(max(T - D[b][j - 1, 1], 30))]
        elif what == "a mean for each six hours of B's group":
            m = [T // 21600 + 1e6 * (b in ("4400837", "4405841", "4405843", "4405963"))]
        keep.append(q); more.append(m)
    T = d.table(D, Z, keep)
    M = np.array(more, float)
    if what.startswith("a mean"):
        u, g = np.unique(M[:, 0], return_inverse=True)
        M = np.eye(len(u))[g]
    ok = ~np.isnan(M).any(1)
    y, X, C, W = T[0][ok], np.c_[T[1], M][ok], [c for c, o in zip(T[2], ok) if o], [w for w, o in zip(T[3], ok) if o]
    return say(f"B's forecast also knows {what}, {len(y)} dives", d.test((y, X, C, W), np.random.default_rng(3), 1999))


def other(what):
    d.REACH = 6
    T = d.table(D, Z, R)
    y, X, C, W = T
    if what == "blocks":                                               # is it one stretch of time? leave out each half day in turn
        t = []
        for b, j, a, i, s in R:
            c = [d.sofar(D, Z, a, k, s) for k in range(max(0, i - 6), min(len(D[a]), i + 7))]
            if not np.isnan(d.sofar(D, Z, a, i, s)) and sum(x == x for x in c) >= 4:
                t.append(D[b][j, 0] // 43200)
        t, out = np.array(t), []
        for k in np.unique(t):
            o = t != k
            r = d.pull(y[o], np.array([c[0] for c, q in zip(C, o) if q]), d.base(X[o], [w for w, q in zip(W, o) if q]))
            out.append((round(float(r[1]), 3), int((~o).sum())))
        return f"  each half day left out: partial r {min(out)[0]:+.3f} to {max(out)[0]:+.3f}, {len(out)} half days; lowest five " + str(sorted(out)[:5])
    c = np.array([x[0] for x in C])
    Q = d.base(X, W)
    if what == "ranks":
        from scipy.stats import rankdata
        a, b = rankdata(y - Q @ (Q.T @ y)), rankdata(c - Q @ (Q.T @ c))
        real = np.corrcoef(a, b)[0, 1]
        rng = np.random.default_rng(4)
        null = []
        for _ in range(1999):
            q = np.array([x[rng.integers(len(x))] for x in C])
            null.append(np.corrcoef(a, rankdata(q - Q @ (Q.T @ q)))[0, 1])
        return f"  by ranks: {real:+.3f}, chance {np.mean(null):+.3f} (to {np.percentile(null, 95):+.3f}), p {(1 + (np.array(null) >= real).sum()) / 2000:.4f}"
    # metres in plain words
    e = np.exp(y) - np.exp(Q @ (Q.T @ y))
    A, m = np.exp(c), np.exp(X[:, 0])
    return f"  in metres: B's last dive {np.median(m):.0f} m, A now {np.median(A):.0f} m, middle distance between them {np.median(abs(A - m)):.0f} m; when A is over 100 m deeper than B's last dive B goes {np.median((np.exp(y) - m)[A - m > 100]):+.0f} m ({(A - m > 100).sum()}), when over 100 m higher {np.median((np.exp(y) - m)[A - m < -100]):+.0f} m ({(A - m < -100).sum()}), else {np.median((np.exp(y) - m)[abs(A - m) <= 100]):+.0f} m"


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        J = [ex.submit(reach, n) for n in (2, 3, 10)] + [ex.submit(extra, w) for w in ("A's last finished dive", "hour of the day", "B's rest before the dive", "a mean for each six hours of B's group")] + [ex.submit(other, w) for w in ("blocks", "ranks", "metres")]
        for j in J:
            print(j.result())
