"""The question of first-down on other whales: click times with depths (S429C). again.py clall.txt [--plan|--extra]

A whale B begins a hunt while a companion A of the same clock is hunting for six minutes or more (it clicks from early in the descent).
Does B's hunting depth lie nearer to A's present depth than to the depth of A's other hunts at the same time since their start?"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

for up in (Path(__file__).resolve().parents[1] / "companion-stop",):
    sys.path.insert(0, str(up))
import companion_stop as cs  # noqa: E402

SINCE, REACH = 360, 6
GROUPS = {**cs.SHARED_CLICKS, **cs.DEPTH, **cs.NOMINAL}


def hunts(t, z, lo=-np.inf, hi=np.inf):
    """start, end, log hunting depth (median of clicks deeper than 80% of the deepest) of each hunt; and the clicks"""
    w, out = cs.Whale(t, z), []
    for a, b, h in zip(w.start, w.end, w.hunt):
        if h and lo <= a <= hi:
            q = z[(t >= a) & (t <= b)]
            q = q[~np.isnan(q)]
            out.append((a, b, np.log(np.median(q[q >= .8 * q.max()]))))
    return np.array(out)


def sofar(t, z, h, s):
    """log of the median depth of clicks over the five minutes that end s seconds after the hunt h began"""
    T = h[0] + s
    if T > h[1]:
        return np.nan
    a, b = np.searchsorted(t, (max(T - 300, h[0] + 240), T))
    return np.log(np.nanmedian(z[a:b])) if b - a >= 10 and np.isfinite(z[a:b]).sum() >= 10 else np.nan


def rows(C, groups=GROUPS, since=SINCE, most=np.inf):
    y, X, P, W = [], [], [], []
    for date, gs in groups.items():
        for n, g in enumerate(gs):
            H = {k: hunts(*C[k], *cs.SPAN.get((date, n, k), (-np.inf, np.inf))) for k in g}
            for b in g:
                for j in range(1, len(H[b])):
                    T, best = H[b][j, 0] + g[b], None
                    for a in g:
                        if a == b or len(H[a]) < 4:
                            continue
                        i = np.searchsorted(H[a][:, 0] + g[a], T, "right") - 1
                        if i < 0 or H[a][i, 1] + g[a] < T:
                            continue
                        s = T - g[a] - H[a][i, 0]
                        if since <= s < most and (best is None or s < best[0]):
                            best = (s, a, i)
                    if best is None:
                        continue
                    s, a, i = best
                    c = [sofar(*C[a], H[a][k], s) for k in [i] + [k for k in range(max(0, i - REACH), min(len(H[a]), i + REACH + 1)) if k != i]]
                    if np.isnan(c[0]) or sum(x == x for x in c) < 4:
                        continue
                    h = H[b][:, 2]
                    y.append(h[j]); X.append((h[j - 1], h[max(0, j - 3):j].mean())); P.append(np.array([x for x in c if x == x])); W.append((b, a))
    return np.array(y), np.array(X), P, W


def base(X, W):
    """B's last hunts, and a level for each pair in each direction"""
    names = sorted(set(W))
    X = X.copy()
    for n in names:
        m = np.array([w == n for w in W])
        X[m] -= X[m].mean(0)
    L = np.array([[float(w == n) for n in names] for w in W])
    q, r = np.linalg.qr(np.c_[L, X])
    return q


def partial(y, c, Q):
    y, c = y - Q @ (Q.T @ y), c - Q @ (Q.T @ c)
    return c @ y / np.sqrt((c @ c) * (y @ y)), c @ y / (c @ c)


def test(T, rng, n=1999, true=None):
    y, X, P, W = T
    Q = base(X, W)
    r, w = partial(y, np.array([c[0] for c in P]) if true is None else true, Q)
    null = np.array([partial(y, np.array([c[rng.integers(len(c))] for c in P]), Q)[0] for _ in range(n)])
    return w, r, (1 + (null >= r).sum()) / (n + 1), null.mean(), np.percentile(null, 95)


def planted(a):
    T, share, seed = a
    y, X, P, W = T
    rng, hit = np.random.default_rng(seed), []
    for _ in range(20):
        c = np.array([x[rng.integers(1, len(x))] for x in P])
        hit.append(test((y + share * (c - y), X, P, W), rng, 299, c)[2] <= .05)
    return share, np.mean(hit)


def main():
    C = cs.read(sys.argv[1])
    T = rows(C)
    y, X, P, W = T
    Q = base(X, W)
    e = y - Q @ (Q.T @ y)
    by = {}
    for b, a in W:
        by[b[:8]] = by.get(b[:8], 0) + 1
    print(f"{len(y)} hunts begun while a companion was hunting, {len(set(W))} directed pairs, dates {by}; spread of B's depth beyond its own past {np.exp(e.std() * np.sqrt(len(y) / (len(y) - Q.shape[1]))) - 1:.0%}")
    if "--plan" in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            f = list(ex.map(planted, [(T, s, 100 * i + j) for i, s in enumerate((0, .14, .3, .54)) for j in range(18)]))
        for s in (0, .14, .3, .54):
            print(f"  B goes {s:.0%} of the way: found in {np.mean([h for q, h in f if q == s]):.0%} of 360 seas")
        return
    rng = np.random.default_rng(20270106)

    def line(name, T, n=1999):
        if len(T[0]) < 25:
            print(f"  {name}: {len(T[0])} hunts, too few")
            return 1.
        w, r, p, mean, hi = test(T, rng, n)
        print(f"  {name}: goes {w:+.0%} of the way, partial r {r:+.3f}, with A's other hunts {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {len(T[0])} hunts", flush=True)
        return p

    p = line("B's depth and the depth at which A is hunting", T, 9999)
    print("  ->", "repeated" if p <= .05 else "not repeated")
    if "--extra" not in sys.argv:
        return
    line("A hunting for 6 to 15 min", rows(C, most=900))
    line("A hunting for more than 15 min", rows(C, since=900))
    line("only clocks measured from shared clicks or depth", rows(C, {**cs.SHARED_CLICKS, **cs.DEPTH}))
    for d in GROUPS:
        line(f"without {d}", rows(C, {k: v for k, v in GROUPS.items() if k != d}))


if __name__ == "__main__":
    main()
