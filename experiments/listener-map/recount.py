"""A second program for the 27 minute cells. Shares no code with listener_map.py. recount.py S06 clall.txt retag.csv

Differences on purpose: plain regression of the listener's next minute on its own past, the caller's movement and one cue at a time, per date,
averaged over dates by rows; the error comes from turning the caller's whole record round in a circle by 10 minutes or more.
"""
import csv
import sys

import numpy as np
from scipy.io import loadmat

CLOCK = {"119a": 0, "119b": 1870.17, "061b": 0, "061c": 3833.84, "078a": 0, "078b": 1224.22, "078c": 2466.84, "090a": 0, "090b": 1449.72, "091a": 0, "091b": 2011.47, "133a": 0, "133b": 109.28}
YEAR = {"119": "14", "133": "16"}
NAMES = ["clicking", "began 1", "began 5", "stopped 1", "stopped 5", "pause", "faster", "own coda", "other coda"]


def shift(k, t):
    return t + CLOCK[k] + (11.23 if k == "091a" else 0) * (t > 6432)


def main(folder, clicks, codas):
    full = {f"sw{YEAR.get(k[:3], '15')}_{k}": k for k in CLOCK}
    C = {k: [] for k in CLOCK}
    for line in open(clicks):
        p = line.split('"')
        if len(p) > 3 and p[3] in full:
            C[full[p[3]]].append(float(p[2]))
    C = {k: np.unique(shift(k, np.array(v))) for k, v in C.items()}
    A = {k: ([], []) for k in CLOCK}
    for r in csv.DictReader(open(codas, encoding="utf-8-sig")):
        k = r["Tag"][2:]
        if k in CLOCK and r["Focal"][:1] in "01" and r["Focal"] and not (k == "078c" and float(r["TsTo"]) > 16346):
            A[k][r["Focal"][:1] == "0"].append(float(shift(k, np.array(float(r["TsTo"])))))
    G = {}
    for tag, k in full.items():
        m = loadmat(f"{folder}/{tag}prh{13 if k == '133b' else 10}.mat", variable_names=["p", "fs"])
        p, fs = m["p"].ravel(), m["fs"].item()
        t = shift(k, np.arange(len(p)) / fs)
        if k == "078c":
            p, t = p[t < 16346 + CLOCK[k]], t[t < 16346 + CLOCK[k]]
        g = np.arange(np.ceil(t[0] / 10) * 10, t[-1], 10)
        G[k] = g, np.interp(g, t, p)
    bad = {k: [] for k in CLOCK}
    for a in CLOCK:                                                    # five clicks in the same rhythm on both lists
        for b in CLOCK:
            if a != b and a[:3] == b[:3] and len(C[a]) and len(C[b]):
                x, y = C[a], C[b]
                for j in range(5, len(x), 1):
                    w = x[j - 5:j]
                    if np.diff(w).min() > .2:
                        for s in range(np.searchsorted(y, w[0] - 3), min(np.searchsorted(y, w[0] + 3), len(y) - 4)):
                            if np.abs(np.diff(y[s:s + 5]) - np.diff(w)).max() < .002:
                                bad[a].append(w[0])
                                break
    X, ok = {}, {}
    for k, (g, z) in G.items():
        c = C[k]
        if not len(c):
            continue
        n = lambda t: np.searchsorted(c, t, "right")
        since = lambda e: np.array([g_ - e[i - 1] if i else np.inf for g_, i in zip(g, np.searchsorted(e, g, "right"))]) if len(e) else np.full(len(g), np.inf)
        q = since(c)
        first = np.array([c[0]] + [v for u, v in zip(c, c[1:]) if v - u >= 120])
        lastc = np.where(np.isfinite(q), g - q, g)
        steady = n(lastc) - n(lastc - 300) >= 100
        r1, r5 = (n(g) - n(g - 60)) / 60, (n(g - 60) - n(g - 300)) / 240
        X[k] = np.c_[q <= 10, since(first) <= 60, since(first) <= 300, steady & (q > 30) & (q <= 90), steady & (q > 30) & (q <= 330), steady & (q > 5) & (q <= 30),
                     (r1 > 1.25 * r5) & (r5 > .5) & (q <= 10), since(np.sort(A[k][0])) <= 60, since(np.sort(A[k][1])) <= 60].astype(float)
        ok[k] = since(np.array(sorted(bad[k]))) > 330
    lag = lambda z, n: np.r_[np.full(n, np.nan), z[:-n]]
    P = []
    for a in CLOCK:
        for b in CLOCK:
            if a == b or a[:3] != b[:3] or b not in X:
                continue
            ga, za = G[a]
            gb, zb = G[b]
            i = np.round((ga - gb[0]) / 10).astype(int)
            nxt = np.r_[za[6:], np.full(6, np.nan)]
            soon = np.r_[za[12:], np.full(12, np.nan)]
            deepfor = lag(za, 18) > 50
            use = (za >= 200) & (soon > 10) & deepfor & (i >= 33) & (i < len(gb))
            own = np.c_[np.ones(len(za)), *[(za - lag(za, n)) / n for n in (1, 3, 6, 18)], *[abs(za - lag(za, n)) / n for n in (1, 3, 6, 18)], za / 500, (za / 500) ** 2, X[a][:, :6] if a in X else np.zeros((len(za), 6))]
            use &= ~np.isnan(own).any(1)
            P.append((a[:3], use, own, nxt - za, za, i, b, zb))
    rng = np.random.default_rng(9)

    def fit(turn):
        num, den = np.zeros((3, 9)), np.zeros((3, 9))
        for day in sorted({p[0] for p in P}):
            Y, Q, W, S = [], [], [], []
            for _, use, own, dz, za, i, b, zb in (p for p in P if p[0] == day):
                n = len(zb)
                j = np.clip(i, 0, n - 1)
                j = (j + turn[b] * n).astype(int) % n if turn else j
                k = use & ok[b][j] & (j >= 33)
                v = (zb - lag(zb, 1)) / 10
                up = np.arange(n) - np.maximum.accumulate(np.where(zb < 10, np.arange(n), -10**6))
                D = np.c_[zb / 500, np.nan_to_num(v), zb < 10, (zb >= 10) & (up <= 12) & (np.nan_to_num(v) > .3), zb >= 200]
                Y.append(dz[k]), Q.append(np.c_[own[k], D[j[k]]]), W.append(X[b][j[k]]), S.append(np.where(zb[j[k]] >= 200, np.sign(zb[j[k]] - za[k]), 0))
            y, Q, W, s = np.concatenate(Y), np.concatenate(Q), np.concatenate(W), np.concatenate(S)
            for m_, (yy, sel) in enumerate(((y, s < 9), (abs(y), s < 9), (y * s, s != 0))):
                N, w_ = Q[sel], W[sel]
                if m_ == 2:
                    o = N @ np.linalg.lstsq(Q, y, rcond=None)[0]
                    yy = (y[sel] - o) * s[sel]
                else:
                    yy = yy[sel]
                H = np.linalg.solve(N.T @ N + 1e-6 * np.eye(N.shape[1]), N.T @ np.c_[yy, w_])
                e = np.c_[yy, w_] - N @ H
                num[m_] += e[:, 1:].T @ e[:, 0]
                den[m_] += (e[:, 1:] ** 2).sum(0)
        return num / np.maximum(den, 1e-9)
    print("codas read", sum(len(v) for a in A.values() for v in a))
    real = fit(None)
    null = np.array([fit({b: rng.uniform(.1, .9) for b in CLOCK}) for _ in range(400)])
    z = (real - null.mean(0)) / null.std(0)
    zn = (null - null.mean(0)) / null.std(0)
    for m_, name in enumerate(("deeper", "moves more", "towards the caller")):
        print(name + ": " + "; ".join(f"{NAMES[c]} {real[m_, c] - null[:, m_, c].mean():+.1f} m (z {z[m_, c]:+.1f}, 95% within {abs(real[m_, c] - null[:, m_, c].mean()) + 1.96 * null[:, m_, c].std():.0f})" for c in range(9)))
    top = np.abs(zn).reshape(400, -1).max(1)
    print(f"largest |z| of 27: {np.abs(z).max():.2f}, needed {np.quantile(top, .95):.2f}, p {(1 + (top >= np.abs(z).max()).sum()) / 401:.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
