"""From the kept clicks to the minutes of single whales.

minutes(FILE) -> one dict for each minute of each line of surface echoes: middle (min), delay ms and way of the echo, the clicks that have this echo, their likeness c (clicks x delay), and how many of them are truly the whale's.
chains(minutes) -> the minutes joined to whales by their surface echo alone.
"""
import os, sys
import numpy as np
import region

GULF = 197368 / 2; F0 = 11000.                          # samples of the likeness in a second; middle of the clicks, Hz
WRONG = (-47, -39, -31, -23, -17, 17, 23, 31, 39, 47, 55, 63)      # ms beside the echo, where nothing should be
PURE, OWN, FEW = .5, 8, 5                               # least share of own clicks, least number of them, least minutes of a whale


class Minute(dict):
    """The clicks are only unpacked when asked for, or a meeting would fill the memory."""
    def __getitem__(self, k):
        if k != "c": return dict.__getitem__(self, k)
        a, b, i = dict.__getitem__(self, "raw"); return (a[i].astype("f4") + 1j * b[i].astype("f4")) / 125.


def echo_of(E, FB, t, mid, ms, way):
    """Is the surface echo of the line there after each click? Energy at its place over that just before it."""
    b = np.rint((t + (ms + way * (t - mid)) / 1e3) * FB).astype(int); n = len(E); X = lambda lo, hi: np.arange(int(lo * FB / 1e3), int(hi * FB / 1e3) + 1)
    ok = (b + X(-13, 0)[0] >= 0) & (b + X(0, 6)[-1] < n); e = np.zeros(len(t)); g = np.ones(len(t)); e[ok] = E[b[ok][:, None] + X(-1, 4)].mean(1); g[ok] = E[b[ok][:, None] + X(-13, -3)].mean(1); return e / g


def lines(l, af, A, N):
    """Minutes of echo lines, the best first, nothing twice: as pieces() of ../echo-and-waves/smear.py."""
    B, W = af.best(A, N, af.WAYS); k, d = np.nonzero(B >= af.LEAST); used, out = np.zeros(B.shape, bool), []
    for i in np.argsort(-B[k, d], kind="stable"):
        a, b = k[i], d[i]
        if not used[a, b]: out.append((a * l.COLUMN + 30., b * l.BIN, float(W[a, b]), float(B[a, b]))); used[max(0, a - 5):a + 6, max(0, b - af.NEXT):b + af.NEXT + 1] = True
    return out


def minutes(f, near=25.):
    pac = region.pacific(f); region.use(pac); import leaving as l, after as af, whale as w
    z = np.load(f); out = []
    if pac: rate = w.FS / 2; Q = [(float(z[f"t0{i}"]), z[f"t{i}"], z[f"s{i}"], z[f"re{i}"], z[f"im{i}"], dict(L=z[f"L{i}"], t=z[f"lt{i}"], s=z[f"ls{i}"])) for i in range(int(z["n"]))]
    else: rate = GULF; y = np.load(region.LEVELS / f"{z['dep']}_{float(z['clock']):.3f}_4080.npz"); Q = [(0., z["t"], z["s"], z["re"], z["im"], {k: y[k] for k in "Lts"})]
    for t0, t, s, re, im, q in Q:
        if len(t) < OWN: continue
        o = np.argsort(t); t = t[o]; A, N = l.table(q, len(q["L"]) / l.FB if pac else 8400.); E = 10 ** (q["L"].astype("f8") / 40)
        for mid, ms, way, score in sorted(lines(l, af, A, N)):
            if ms < near: continue
            a, b = np.searchsorted(t, [mid - 30, mid + 30]); y = np.nonzero(echo_of(E, l.FB, t[a:b], mid, ms, way) >= 2.)[0] + a
            if len(y) < OWN: continue
            chance = np.mean([np.mean(echo_of(E, l.FB, t[a:b], mid, ms + d, way) >= 2.) for d in WRONG if ms + d >= 14]); true = (len(y) - chance * (b - a)) / max(1 - chance, .1)
            out.append(Minute(mid=(mid + t0) / 60, ms=ms, way=way, score=score, n=len(y), pure=max(true, 0) / len(y), u=(t[y] - mid) / 60, at=t[y] + t0, raw=(re, im, o[y]), loud=float(np.median(s[o[y]]))))
    return [x for x in out if x["pure"] >= PURE and x["n"] * x["pure"] >= OWN], rate


def chains(X, far=2.6, echo=5., least=FEW):
    M, D, V = (np.array([x[k] for x in X]) for k in ("mid", "ms", "way")); o = np.argsort(M, kind="stable"); used = np.zeros(len(M), bool); out = []
    for a in o:
        if used[a]: continue
        c = [a]; used[a] = True
        while True:
            j = c[-1]; k = [i for i in o if not used[i] and .45 <= M[i] - M[j] <= far]
            if not k: break
            e = np.array([abs(D[i] - D[j] - (V[i] + V[j]) / 2 * 60 * (M[i] - M[j])) / (1 + M[i] - M[j]) + .5 * (M[i] - M[j]) for i in k]); q = int(np.argmin(e))
            if e[q] > echo: break
            c.append(k[q]); used[k[q]] = True
        if len(c) >= least: out.append(c)
    return out
