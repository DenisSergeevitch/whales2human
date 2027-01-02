"""Two forecasts of where a whale goes in the next hour, with and without a companion. company.py course|way gps.csv [--plan]

course  does the companion's own course of the last hour help beyond the whale's own past?
way     does the direction to the companion help beyond both courses?"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tracks import load, rows

BLOCK, NEAR, CAP, DRAWS = 21600, 5.0, 5.0, 1999
LIMIT = {"course": .05, "way": .01}                                  # .01 gives about 5% false alarms on strangers, .05 gave 14%


def table(R, what, near=(0, NEAR)):
    """arrays over rows with a companion: X base (n, k, 2), the cue (n, 2), next (n, 2), encounter, block; the nearest companion is used"""
    X, C, Y, E, B, W = [], [], [], [], [], []
    for r in R:
        q = [(n["d"], a, n) for a, n in r["near"].items() if near[0] <= n["d"] < near[1] and (what == "course" or n["way"] is not None)]
        if not q or r["enc"] is None:
            continue
        n = min(q, key=lambda x: x[0])[2]
        way = np.zeros(2) if n["way"] is None else n["way"] * min(1, CAP / max(np.hypot(*n["way"]), 1e-9))
        X.append([r["own1"], r["own3"]] + ([r["own6"], r["own12"], n["v"]] if what == "way" else []))
        C.append(n["v"] if what == "course" else way)
        Y.append(r["next"]); E.append(r["enc"]); B.append(int(r["t"] // BLOCK)); W.append((r["b"], r["t"]))
    return np.array(X), np.array(C), np.array(Y), np.array(E), np.array(B), W


def turn(C, g, rng, flip):
    """one random turn (or sign) for each six-hour block of g"""
    u, k = np.unique(g, return_inverse=True)
    if flip:
        return C * rng.choice([-1., 1.], len(u))[k][:, None]
    a = rng.uniform(0, 2 * np.pi, len(u))[k]
    return np.c_[C[:, 0] * np.cos(a) - C[:, 1] * np.sin(a), C[:, 0] * np.sin(a) + C[:, 1] * np.cos(a)]


def gain(X, C, Y, E, by=False):
    """share of the squared error that the cue removes on encounters not fitted to; weights are plain numbers, the same for east and north"""
    F = np.concatenate([X, C[:, None]], 1)
    e0, e1, u = 0., 0., {}
    names = np.unique(E)
    G = {e: (np.einsum("nkx,njx->kj", F[E == e], F[E == e]), np.einsum("nkx,nx->k", F[E == e], Y[E == e])) for e in names}
    for e in names:
        A, b = sum(G[o][0] for o in names if o != e), sum(G[o][1] for o in names if o != e)
        k, w0, w1 = E == e, np.linalg.solve(A[:-1, :-1], b[:-1]), np.linalg.solve(A, b)
        a0, a1 = ((Y[k] - np.einsum("nkx,k->nx", F[k][:, :-1], w0)) ** 2).sum(), ((Y[k] - np.einsum("nkx,k->nx", F[k], w1)) ** 2).sum()
        e0, e1, u[e] = e0 + a0, e1 + a1, (round(float(1 - a1 / a0), 3), int(k.sum()))
    A, b = sum(g[0] for g in G.values()), sum(g[1] for g in G.values())
    return (1 - e1 / e0, u, np.linalg.solve(A, b)) if by else 1 - e1 / e0


def test(D, rng, flip, n=DRAWS):
    X, C, Y, E, B, _ = D
    real = gain(X, C, Y, E)
    null = np.array([gain(X, turn(C, B, rng, flip), Y, E) for _ in range(n)])
    return real, null, (1 + (null >= real).sum()) / (n + 1)


def planted(a):
    """answer hidden: what is left of the next move after the own past is turned at random by block, then an effect of known size is added"""
    path, what, size, seed = a
    rng = np.random.default_rng(seed)
    X, C, Y, E, B, W = table(rows(load(path)), what)
    w = np.linalg.lstsq(X.transpose(0, 2, 1).reshape(-1, X.shape[1]), Y.reshape(-1), rcond=None)[0]
    own = np.einsum("nkx,k->nx", X, w)
    hit = [test((X, C, own + turn(Y - own, B, rng, False) + size * C, E, B, W), rng, what == "way", 199)[2] <= LIMIT[what] for _ in range(20)]
    return what, size, np.mean(hit)


def strangers(a):
    """no link by construction: the companion is a whale of another encounter, set down beside B at the start of each block"""
    path, what, seed = a
    rng, T = np.random.default_rng(seed), load(path)
    R0 = [r for r in rows(T) if r["enc"]]
    enc = {}
    for r in R0:
        enc.setdefault(r["b"], r["enc"])
    fake = []
    for b in sorted({r["b"] for r in R0 if any(n["d"] < NEAR for n in r["near"].values())}):   # sorted on 24 December: a bare set draws differently at every start
        v = T[b]
        for q in np.unique(v[:, 0] // BLOCK):
            k = np.flatnonzero(v[:, 0] // BLOCK == q)
            far = [a for a in T if a != b and enc.get(a) != enc[b] and T[a][-1, 0] - T[a][0, 0] > 10 * 3600]
            u = T[far[rng.integers(len(far))]]
            s = rng.uniform(u[0, 0] + 7200, max(u[-1, 0] - BLOCK, u[0, 0] + 7201))
            u = u.copy()
            j = np.searchsorted(u[:, 0], s)
            if j >= len(u):
                continue
            here, z = u[j, 1:].copy(), rng.uniform(0, 2 * np.pi)
            u[:, 0] += v[k[0], 0] - u[j, 0]
            M = np.array([[np.cos(z), -np.sin(z)], [np.sin(z), np.cos(z)]])
            u[:, 1:] = (u[:, 1:] - here) @ M.T + v[k[0], 1:] + rng.normal(0, 1, 2)
            fake += [r for r in rows({b: v[max(0, k[0] - 40):k[-1] + 6], "x": u}) if r["b"] == b and v[k[0], 0] < r["t"] <= v[k[-1], 0]]
    for r in fake:
        r["enc"] = enc[r["b"]]
    D = table(fake, what)
    return test(D, rng, what == "way", 199)[2], len(D[1])


def main():
    what, path = sys.argv[1:3]
    D = table(rows(load(path)), what)
    X, C, Y, E, B, W = D
    print(f"{what}: {len(Y)} moments with a companion within {NEAR:.0f} km, {len({w[0] for w in W})} whales, {len(np.unique(B))} blocks of six hours,", {str(e): int((E == e).sum()) for e in np.unique(E)})
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            f = list(ex.map(strangers, [(path, what, s) for s in range(1000, 1120)]))
            print(f"  strangers set beside each other: p <= {LIMIT[what]} in {np.mean([p <= LIMIT[what] for p, _ in f]):.0%} of 120 seas (p <= .05 in {np.mean([p <= .05 for p, _ in f]):.0%}), about {np.mean([n for _, n in f]):.0f} moments each")
            size = (0, .05, .1, .2, .3) if what == "course" else (0, .05, .1, .2)
            r = list(ex.map(planted, [(path, what, z, 10 * i + j) for i, z in enumerate(size) for j in range(5)]))
        for z in size:
            print(f"  planted weight {z}: found in {np.mean([h for _, s, h in r if s == z]):.0%} of 100 seas")
        return
    rng = np.random.default_rng(20261223)
    real, null, p = test(D, rng, what == "way")
    _, by, w = gain(X, C, Y, E, True)
    print(f"  the cue removes {real:+.1%} of the squared error on encounters not fitted to; by chance {null.mean():+.1%} (to {np.percentile(null, 95):+.1%}), p {p:.4f} -> {'helps' if p <= LIMIT[what] and real > 0 and w[-1] > 0 else 'not shown'}")
    print("  by encounter (gain, moments):", by, " weights", w.round(3).tolist())


if __name__ == "__main__":
    main()
