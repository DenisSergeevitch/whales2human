"""python3 after-years.py    looks after the score of years.py, no vote"""
import datetime
import sys

import numpy as np

import years as Y

F = Y.load()
D = Y.Data(F)
V = {(r, i): q[0] for r in D.R for i, q in F[r].items()}
h = np.array([r[2] for r in D.R])
year = np.array([{"ble501": 0, "ble508": 0, "ble384": 1, "ble705": 2}[r[0]] for r in D.R])
clock = abs((h[:, None] - h[None] + 12) % 24 - 12)
apart = abs(h[:, None] - h[None])


def say(name, W, g, w):
    """mean product of the ways of two recordings. Whole encounters drawn, as in the score"""
    W = np.outer(w, w) * W
    n = D.e.max() + 1
    one = np.eye(n)[D.e]
    A, T = one.T @ W @ one, one.T @ (W * (g @ g.T) / 2) @ one
    if A.sum() == 0:
        return print(f"  {name}: none")
    m = A.sum(0)
    use = np.flatnonzero(m > 0)
    rng = np.random.default_rng(20261226)
    k = np.stack([np.bincount(q, minlength=n) for q in use[rng.integers(len(use), size=(Y.DRAWS, len(use)))]]).astype(float)
    if np.allclose(A, np.diag(np.diag(A))):                             # pairs inside encounters: each encounter is drawn once and not squared
        x = (k @ np.diag(T)) / np.maximum(k @ np.diag(A), 1e-9)
    else:
        x = np.einsum("ni,ij,nj->n", k, T, k) / np.maximum(np.einsum("ni,ij,nj->n", k, A, k), 1e-9)
    v, (lo, hi), f = T.sum() / A.sum(), np.percentile(x, [2.5, 97.5]), Y.widening(m[m > 0])
    print(f"  {name:62s} {int((W > 0).sum() // 2):6d} pairs of recordings, {len(use):2d} encounters: {v:+.3f}, widened {v - f * (v - lo):+.3f} to {v + f * (hi - v):+.3f}", flush=True)
    return v


if __name__ == "__main__":
    g, w = D.ways(V)
    same, vote = D.e[:, None] == D.e[None], D.kinds[Y.VOTE]
    print("Does the measure see a common way where there is one? Recordings of one encounter")
    for lo, hi in ((0.1, 0.5), (0.5, 1.5), (1.5, 4), (4, 12), (12, 36), (36, 72)):
        say(f"{lo:g} to {hi:g} hours apart", same & (apart > lo) & (apart <= hi), g, w)
    print("Another width of the same hour, other years")
    for q in (0.5, 2, 3):
        say(f"within {q:g} hours round the clock", (year[:, None] != year[None]) & (clock <= q), g, w)
    print("The same phase of a tide instead of the hour, within 1 hour, other years")
    for name, T in (("half a day, moon, 12.4206 h", 12.4206), ("half a day, sun, 12 h", 12), ("a day, 23.9345 h", 23.9345), ("a day, moon, 25.8193 h", 25.8193), ("spring and neap, 14.765 days, within 1 day", 354.36)):
        say(name, (year[:, None] != year[None]) & (abs((h[:, None] - h[None] + T / 2) % T - T / 2) <= (24 if T > 100 else 1)), g, w)
    print("Two years at a time, same hour")
    for a, b in ((0, 1), (0, 2), (1, 2)):
        say(f"{2017 + a}-{2018 + a} beside {2017 + b}-{2018 + b}", vote & ((year[:, None] == a) & (year[None] == b) | (year[:, None] == b) & (year[None] == a)), g, w)
    print("The same score with other whales or weights")
    n = np.linalg.norm(g, axis=1)
    say("direction only, every way as long as the usual one", vote, g / np.maximum(n, 1e-9)[:, None] * np.sqrt((w * n**2).sum() / w.sum()), w)
    more = np.array([len(F[r]) >= 2 for r in D.R])
    say("recordings with two whales or more", vote & more[:, None] & more[None], g, w)
    month = np.array([datetime.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])).timetuple().tm_yday for r in D.R])
    date = abs((month[:, None] - month[None] + 182) % 365 - 182)
    say("dates within 45 days round the year", vote & (date <= 45), g, w)
    big = np.bincount(D.e, w).argmax()
    say("without the heaviest encounter", vote & (D.e[:, None] != big) & (D.e[None] != big), g, w)
    print("If north were wrong: the best of all norths, each recorder turned by itself, 10 degrees a step, the arrays also taken as mirror images")
    W, z = np.outer(w, w) * vote, g[:, 0] + 1j * g[:, 1]
    k = np.array([("ble501", "ble508", "ble384", "ble705").index(r[0]) for r in D.R])
    B = lambda q: np.array([[(W[np.ix_(k == a, k == b)] * np.outer(np.conj(q[k == a]), q[k == b])).sum() for b in range(4)] for a in range(4)]) / 2 / W.sum()
    t = np.exp(1j * np.radians(np.arange(0, 360, 10)))
    best = []
    for mirror in range(8):
        q = z.copy()
        for a in range(3):
            if mirror >> a & 1:
                q[k == a] = np.conj(q[k == a])
        M = B(q)
        u = np.stack(np.meshgrid(t, t, t, [1], indexing="ij"), -1).reshape(-1, 4)
        x = np.einsum("na,ab,nb->n", np.conj(u), M, u).real
        best.append(x.max())
    print(f"  as measured {best[0]:+.3f}, with mirror images {max(best):+.3f}")
    print("The usual way of each year, m/s, and how far it leads (east, north), widened")
    for a in range(3):
        m = year == a
        K, inv = np.unique(D.e[m], return_inverse=True)
        s = np.bincount(inv, w[m])
        c = np.array([np.bincount(inv, w[m] * g[m, x]) for x in (0, 1)])
        r = np.random.default_rng(3).integers(len(K), size=(4000, len(K)))
        out = []
        for x in (0, 1):
            v, (lo, hi), f = c[x].sum() / s.sum(), np.percentile(c[x][r].sum(1) / s[r].sum(1), [2.5, 97.5]), Y.widening(s)
            out.append(f"{v:+.2f} ({v - f * (v - lo):+.2f} to {v + f * (hi - v):+.2f})")
        print(f"  {2017 + a}-{2018 + a}: east {out[0]}, north {out[1]}, {len(K)} encounters")
