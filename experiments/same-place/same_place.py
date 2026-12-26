"""Is hunting depth set by the place? python same_place.py DIR [--plan]
The score of T-1566 for two dives at one place on different days. --plan never compares the true depths of two visits."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "same-depth-again"))
from same_depth_again import STOP, cases, pick  # noqa: E402,F401
from tags import dives, load  # noqa: E402

NEAR, APART, HOLE, BLOCK = 1.0, 24.0, 2.0, 6.0      # km, hours between visits, longest gap between fixes, hours of one visit
SCALES, SHARES = (.5, 1, 2, 4), (.1, .2, .3, .5)


def places(folder, D):
    """for each dive its position in km (nan without fixes on both sides less than HOLE hours apart)"""
    g = pd.read_csv(folder + "/gps.csv", dtype=str).dropna(subset=["location-lat", "location-long"])
    g["t"] = pd.to_datetime(g["timestamp"]).to_numpy().astype("datetime64[s]").astype("int64")
    out = {}
    for w, v in D.items():
        q = g[g["individual-local-identifier"] == w].sort_values("t")
        p, t = q[["t", "location-lat", "location-long"]].astype(float).to_numpy(), v[:, :2].mean(1)
        if len(p) < 2:
            out[w] = np.full((len(v), 2), np.nan)
            continue
        j = np.clip(np.searchsorted(p[:, 0], t), 1, len(p) - 1)
        ok = (t >= p[0, 0]) & (t <= p[-1, 0]) & (p[j, 0] - p[j - 1, 0] <= HOLE * 3600)
        la, lo = np.interp(t, p[:, 0], p[:, 1]), np.interp(t, p[:, 0], p[:, 2])
        out[w] = np.where(ok[:, None], np.c_[lo * 111.2 * np.cos(np.radians(27)), la * 111.2], np.nan)
    return out


class Pairs:
    """pairs of dives as rows into one long list, with the dives beside each; one weight for each pair of visits"""

    def __init__(self, D, P, chosen=None, near=NEAR, apart=APART, who="all"):
        names = sorted(D)
        n = np.array([len(D[w]) for w in names])
        self.first = dict(zip(names, np.r_[0, np.cumsum(n)[:-1]]))
        self.names, self.n = names, dict(zip(names, n))
        w = np.repeat(np.arange(len(names)), n)
        i = np.concatenate([np.arange(k) for k in n])
        t = np.concatenate([D[k][:, :2].mean(1) for k in names]) / 3600
        xy = np.concatenate([P[k] for k in names])
        last = n[w] - 1
        if chosen is None:
            far = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1))
            with np.errstate(invalid="ignore"):
                a, b = np.where(np.triu((far <= near) & (abs(t[:, None] - t) >= apart)))
            k = (w[a] == w[b]) if who == "same" else (w[a] != w[b]) if who == "other" else np.ones(len(a), bool)
            a, b = a[k], b[k]
            visit = [(w[p], t[p] // BLOCK, w[q], t[q] // BLOCK) for p, q in zip(a, b)]
        else:
            a, b = np.array([(self.first[x] + p, self.first[y] + q) for x, p, y, q in chosen]).T
            visit = list(range(len(a)))
        _, v = np.unique(np.array(visit), axis=0, return_inverse=True)
        self.v, self.a, self.b, self.xy, self.w = v.ravel(), a, b, xy, w
        self.beside = [(a, b - 1, i[b] > 0), (a, b + 1, i[b] < last[b]), (a - 1, b, i[a] > 0), (a + 1, b, i[a] < last[a])]
        self.km = np.hypot(*(xy[a] - xy[b]).T)

    def score(self, z):
        far = sum(np.where(k, abs(z[np.where(k, p, 0)] - z[np.where(k, q, 0)]), 0) for p, q, k in self.beside)
        d = abs(z[self.a] - z[self.b]) - far / sum(k for *_, k in self.beside)
        return (np.bincount(self.v, d) / np.bincount(self.v)).mean()

    def turn(self, z, rng):
        """chance, as in T-1566: every whale's depths move along its own dives by a random number of places"""
        return np.concatenate([np.roll(z[self.first[w]:self.first[w] + self.n[w]], rng.integers(self.n[w])) for w in self.names])

    def test(self, z, rng, n=1999):
        real, null = self.score(z), np.array([self.score(self.turn(z, rng)) for _ in range(n)])
        return real, null, (1 + (null <= real + 1e-12).sum()) / (n + 1)


def field(xy, scale, rng, waves=400):
    """a random landscape: mean 0, variance 1, likeness exp(-d^2 / 2 scale^2)"""
    k = rng.normal(0, 1 / scale, (waves, 2))
    return np.sqrt(2 / waves) * np.cos(np.nan_to_num(xy) @ k.T + rng.uniform(0, 2 * np.pi, waves)).sum(1)


def landscape(z, Q, share, scale, rng):
    """depths of whales that ignore each other, with `share` of their variance set by the place"""
    own, out = Q.turn(z, rng), np.empty(len(z))
    f = field(Q.xy, scale, rng)
    for w in Q.names:
        s = slice(Q.first[w], Q.first[w] + Q.n[w])
        out[s] = own[s].mean() + (own[s] - own[s].mean()) * np.sqrt(1 - share) + own[s].std() * np.sqrt(share) * f[s]
    return out


def main():
    d, rng = load(sys.argv[1]), np.random.default_rng(20261223)
    D = {w: dives(*v) for w, v in d.items()}
    D = {w: v for w, v in D.items() if len(v) >= 20}
    P = places(sys.argv[1], D)
    z = np.log(np.concatenate([D[w][:, 2] for w in sorted(D)]))
    Q = Pairs(D, P)
    print(f"{len(D)} whales, {len(z)} dives, {int(np.isfinite(Q.xy[:, 0]).sum())} with a position; {len(Q.a)} pairs of dives within {NEAR} km and at least {APART:.0f} h apart, {Q.v.max() + 1} pairs of visits, {len(set(Q.a) | set(Q.b))} dives")
    if "--plan" in sys.argv:
        G = pick(d)                                          # the 201 cases of T-1566, here only for their positions
        shift = {w: int(np.flatnonzero(D[w][:, 0] == G[w][0, 0])[0]) for w in G}
        C = Pairs(D, P, [(x, i + shift[x], y, j + shift[y]) for x, i, y, j in cases(G)])
        k = np.isfinite(C.km)
        print(f"companions of T-1566: {len(C.a)} cases, {k.sum()} with both positions, apart {np.percentile(C.km[k], [25, 50, 75]).round(1)} km")
        both = [(x, i + shift[x], y, j + shift[y]) for (x, i, y, j), ok in zip(cases(G), k) if ok]
        C = Pairs(D, P, both)
        for scale in SCALES:
            for share in SHARES:
                mine, theirs, hit = [], [], []
                for r in range(200):
                    new = landscape(z, Q, share, scale, rng)
                    mine.append(Q.score(new)); theirs.append(C.score(new))
                    if r < 100:
                        hit.append((1 + sum(Q.score(Q.turn(new, rng)) <= mine[-1] for _ in range(99))) / 100 <= .05)
                print(f"  place makes {share:.0%} of the variance, landscape of {scale} km: companions {np.mean(theirs):+.3f}, visits {np.mean(mine):+.3f} (sd {np.std(mine):.3f}), found in {np.mean(hit):.0%}", flush=True)
        hit = [Q.test(Q.turn(z, rng), rng, 99)[2] <= .05 for _ in range(300)]
        print(f"  no place effect: passes in {np.mean(hit):.0%}")
        return
    real, null, p = Q.test(z, rng, 9999)
    print(f"score {real:+.4f} log units, chance {null.mean():+.4f} ({np.percentile(null, 2.5):+.4f} to {np.percentile(null, 97.5):+.4f}), one-sided p {p:.4f}")


if __name__ == "__main__":
    main()
