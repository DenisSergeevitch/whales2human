"""Is the common way at Blake Escarpment a habit of the place at that hour? Whales of other encounters and other years, on one compass.

  python3 years.py table WINDOWS.csv.gz     ways.csv: one row for each whale and recording, velocity east and north, from the windows of T-3166
  python3 years.py count                    how many recordings can be compared, nothing of their ways
  python3 years.py worlds 200               made whales with and without a habit
  python3 years.py score                    the planned score"""
import collections, csv, datetime, gzip, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# our bearing b (degrees, against the clock) to compass: TURN - b. TURN = bearing in the tables of #2986 plus ours, for the same whales, less the north of #3158
TURN = {"ble501": 76.0 - 8.6, "ble508": 135.6 - 57.2, "ble384": 121.1 + 132.8, "ble705": 56.9 - 111.6}
UNTIL = {"ble384": 20191003}                                           # it fell over on this day, its north is not known after
OWN, NOISE, GROUP = 0.40, 0.10, 0.25                                   # m2/s2 per axis, as in T-3166: a whale's difference from the group, its change between windows, the group
HOUR = 1.0                                                             # "same hour": at most so many hours apart round the clock
DRAWS = 4000
VOTE = "same hour, other years"


def table(path):
    W = collections.defaultdict(list)
    for x in csv.DictReader(gzip.open(path, "rt")):
        d = x["deployment"]
        if d in TURN and int(x["day"]) < UNTIL.get(d, 99999999) and abs(float(x["across"])) <= 4:
            W[d, x["day"], float(x["hour"]), int(x["whale"])].append(x)
    with open(HERE / "ways.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("deployment day hour whale windows east north var_east cov var_north compass apart".split())
        for (d, day, h, i), L in sorted(W.items()):
            A, b, apart = np.zeros((2, 2)), np.zeros(2), set()
            for x in L:
                t, r = np.radians(TURN[d] - float(x["bearing"])), float(x["range"]) / 1000
                u = np.array([[np.sin(t), np.cos(t)], [-np.cos(t), np.sin(t)]])                             # away from the recorder; across it, the way our bearing grows
                v, e = np.array([float(x["along"]), float(x["across"])]), np.hypot([float(x["error_along"]), float(x["error_across"])], [0.05 + 0.1 * r, 0.05])
                if abs(v[0]) > 4:
                    v[0], e[0] = 0, 9                                   # no whale: the distance jumped
                w = 1 / (e**2 + NOISE)
                A, b, apart = A + (u.T * w) @ u, b + (u.T * w) @ v, apart | set(x["apart"].split())
            C = np.linalg.inv(A)
            o.writerow([d, day, f"{h:.4f}", i, len(L), *np.round(C @ b, 3), *np.round([C[0, 0], C[0, 1], C[1, 1]], 4), round(np.degrees(t) % 360), " ".join(sorted(apart, key=int))])


def load():
    """recording -> whale -> (velocity, covariance, whales surely another one)"""
    F = collections.defaultdict(dict)
    for x in csv.DictReader(open(HERE / "ways.csv")):
        C = np.array([[float(x["var_east"]), float(x["cov"])], [float(x["cov"]), float(x["var_north"])]])
        F[x["deployment"], x["day"], float(x["hour"])][int(x["whale"])] = (np.array([float(x["east"]), float(x["north"])]), C, {int(q) for q in x["apart"].split()})
    return F


def encounters(F):
    """runs of dates at most two apart"""
    E, last = {}, None
    for r in sorted(F, key=lambda r: r[2]):
        t = datetime.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:]))
        E[r] = 0 if last is None else E[last[1]] + ((t - last[0]).days > 2)
        last = t, r
    return E


class Data:
    def __init__(self, F):
        self.F, self.R, E = F, sorted(F, key=lambda r: r[2]), encounters(F)
        self.e = np.array([E[r] for r in self.R])
        h = np.array([r[2] for r in self.R])                            # hours UTC since 1 January 2018
        clock = abs((h[:, None] - h[None] + 12) % 24 - 12)
        other = self.e[:, None] != self.e[None]
        season = np.array([{"ble501": 0, "ble508": 0, "ble384": 1, "ble705": 2}[r[0]] for r in self.R])
        year = season[:, None] != season[None]
        date = abs((h[:, None] - h[None] + 182.6 * 24) % (365.25 * 24) - 182.6 * 24) / 24
        tide = abs((h[:, None] - h[None] + 6.2103) % 12.4206 - 6.2103)
        self.kinds = {"same hour, other encounters": other & (clock <= HOUR), "same hour, other years": year & (clock <= HOUR),
                      "same hour, same year, 3 to 30 days away": other & ~year & (clock <= HOUR) & (date <= 30),
                      "same hour, date within 30 days, any year": other & (clock <= HOUR) & (date <= 30), "any hour, other encounters": other, "any hour, other years": year,
                      "same phase of the main tide, other years": year & (tide <= HOUR)}

    def ways(self, V):
        """velocity of the group in each recording, and what it is worth"""
        g, w = np.zeros((len(self.R), 2)), np.zeros(len(self.R))
        for k, r in enumerate(self.R):
            A, b = np.zeros((2, 2)), np.zeros(2)
            for i, (_, C, _) in self.F[r].items():
                P = np.linalg.inv(C + OWN * np.eye(2))
                A, b = A + P, b + P @ V[r, i]
            C = np.linalg.inv(A)
            g[k], w[k] = C @ b, 1 / (np.trace(C) / 2 + GROUP)
        return g, w

    def company(self, V):
        """products of whales in the same recording, surely two: weight and weighted product by encounter"""
        a, s = np.zeros(self.e.max() + 1), np.zeros(self.e.max() + 1)
        for k, r in enumerate(self.R):
            Q = self.F[r]
            P = [(i, j) for i in Q for j in Q if j < i and j in Q[i][2]]
            for i, j in P:
                w = 1 / ((np.trace(Q[i][1]) / 2 + OWN + GROUP) * (np.trace(Q[j][1]) / 2 + OWN + GROUP)) / np.sqrt(len(P))
                a[self.e[k]] += w
                s[self.e[k]] += w * (V[r, i] @ V[r, j]) / 2
        return a, s

    def strangers(self, V, kind):
        """the same for recordings of one kind: weight and weighted product for each two encounters"""
        g, w = self.ways(V)
        W, n = np.outer(w, w) * self.kinds[kind], self.e.max() + 1
        one = np.eye(n)[self.e]
        return one.T @ W @ one, one.T @ (W * (g @ g.T) / 2) @ one


def widening(w):
    """by how much intervals from drawn days are too short for days of such weights: rule of #2716 and #2969"""
    rng, n = np.random.default_rng(5), len(w)
    k = np.random.default_rng(6).multinomial(n, np.full(n, 1 / n), size=1000) * w
    k, light, best = k / k.sum(1, keepdims=True), np.minimum(w.mean() / w, 100), 1.0
    for skew in (False, True):
        for own in (1, 0.5, 0):
            e = rng.normal(size=(2000, n))
            if skew:
                e = (e * (0.4 * e + np.sqrt(0.84) * rng.normal(size=e.shape)) - 0.4) / np.sqrt(1.16)
            v = e * np.sqrt(own + (1 - own) * light / light.mean())
            m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ k.T, [2.5, 97.5], axis=1)
            best = max(best, np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), 0.95))
    return best


def score(D, V, kind, rng, draws=DRAWS, wide=None):
    """company, strangers, difference: value and widened interval, whole encounters drawn"""
    a, s = D.company(V)
    A, T = D.strangers(V, kind)
    use = np.flatnonzero(a + A.sum(0) > 0)
    k = np.stack([np.bincount(q, minlength=len(a)) for q in use[rng.integers(len(use), size=(draws, len(use)))]]).astype(float)
    c, t = (k @ s) / np.maximum(k @ a, 1e-9), np.einsum("ni,ij,nj->n", k, T, k) / np.maximum(np.einsum("ni,ij,nj->n", k, A, k), 1e-9)
    f = wide or (widening(a[a > 0]), widening(A.sum(0)[A.sum(0) > 0]))
    out = []
    for v, x, q in ((s.sum() / a.sum(), c, f[0]), (T.sum() / A.sum(), t, f[1]), (s.sum() / a.sum() - T.sum() / A.sum(), c - t, max(f))):
        lo, hi = np.percentile(x, [2.5, 97.5])
        out.append((v, v - q * (v - lo), v + q * (hi - v)))
    return out


def verdict(o):
    if o[1][1] > 0:
        return "HABIT"
    return "NOT THE MAIN CAUSE" if o[1][2] < o[0][0] / 2 and o[2][1] > 0 else "UNDECIDED"


def world(D, rng, habit, common=0.29):
    """habit: the share of the common variance that comes from the place and the hour, the same in all years. The rest belongs to the encounter (half) and to the recording (half)"""
    c = rng.normal(size=(2, 5)) * np.sqrt([0.4, 0.2, 0.2, 0.1, 0.1])   # a fixed way, and once and twice a day
    G, V = rng.normal(size=(D.e.max() + 1, 2)), {}
    for k, r in enumerate(D.R):
        t = 2 * np.pi * r[2] / 24
        h = c @ np.array([1, np.sqrt(2) * np.cos(t), np.sqrt(2) * np.sin(t), np.sqrt(2) * np.cos(2 * t), np.sqrt(2) * np.sin(2 * t)])
        g = np.sqrt(common) * (np.sqrt(habit) * h + np.sqrt((1 - habit) / 2) * (G[D.e[k]] + rng.normal(size=2)))
        for i, (_, C, _) in D.F[r].items():
            V[r, i] = g + rng.multivariate_normal([0, 0], C + OWN * np.eye(2))
    return V


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2])
        sys.exit()
    D = Data(load())
    V = {(r, i): q[0] for r in D.R for i, q in D.F[r].items()}
    if sys.argv[1] == "count":
        nul = {k: np.zeros(2) for k in V}
        a, _ = D.company(nul)
        print(len(D.R), "recordings with", len(V), "whales on", len({r[1] for r in D.R}), "days in", D.e.max() + 1, "encounters")
        print("  by deployment:", dict(collections.Counter(r[0] for r in D.R)))
        print(f"  company: {(a > 0).sum()} encounters, heaviest {a.max() / a.sum():.0%}, worth {a.sum()**2 / (a**2).sum():.1f}, widening {widening(a[a > 0]):.2f}")
        for kind, K in D.kinds.items():
            A, _ = D.strangers(nul, kind)
            m = A.sum(0)
            print(f"  {kind}: {K.sum() // 2} pairs of recordings, {(m > 0).sum()} encounters, heaviest {m.max() / m.sum():.0%}, worth {m.sum()**2 / (m**2).sum():.1f}, widening {widening(m[m > 0]):.2f}")
    elif sys.argv[1] == "worlds":
        rng = np.random.default_rng(20261226)
        first = score(D, {k: rng.normal(size=2) for k in V}, VOTE, rng, 50)
        a, A = D.company(V)[0], D.strangers(V, VOTE)[0].sum(0)
        f = widening(a[a > 0]), widening(A[A > 0])
        for habit in (0, 0.25, 0.5, 0.75, 1):
            n, m = collections.Counter(), []
            for _ in range(int(sys.argv[2])):
                o = score(D, world(D, rng, habit), VOTE, rng, 1000, f)
                n[verdict(o)] += 1
                m.append((o[0][0], o[1][0]))
            m = np.array(m)
            print(f"habit {habit:4.0%} of the common way: " + ", ".join(f"{k} {n[k] / int(sys.argv[2]):.0%}" for k in ("HABIT", "NOT THE MAIN CAUSE", "UNDECIDED")) + f"; company {m[:, 0].mean():+.2f} +- {m[:, 0].std():.2f}, strangers {m[:, 1].mean():+.2f} +- {m[:, 1].std():.2f}", flush=True)
    elif sys.argv[1] == "score":
        for n, kind in enumerate([VOTE] + [k for k in D.kinds if k != VOTE]):
            o = score(D, V, kind, np.random.default_rng(20261226))
            print(("THE TEST: " if not n else "no vote: ") + kind)
            for name, (x, lo, hi) in zip(("whales of one recording", "these strangers", "difference"), o):
                print(f"    {name:26s} {x:+.3f}, widened {lo:+.3f} to {hi:+.3f}")
            if not n:
                print("    BY THE RULE:", verdict(o))
        rng, A = np.random.default_rng(7), []
        g, w = D.ways(V)
        W = np.outer(w, w) * D.kinds[VOTE]
        season = [("ble501", "ble508", "ble384", "ble705").index(r[0]) for r in D.R]
        for turn in [np.zeros(4)] + list(rng.uniform(0, 2 * np.pi, (999, 4))):
            t = turn[season]
            q = np.c_[g[:, 0] * np.cos(t) - g[:, 1] * np.sin(t), g[:, 0] * np.sin(t) + g[:, 1] * np.cos(t)]
            A.append((W * (q @ q.T)).sum() / 2 / W.sum())
        print(f"no vote: with a random north for each recorder {np.mean(A[1:]):+.3f} +- {np.std(A[1:]):.3f}, as high as with the true ones in {np.mean(np.array(A[1:]) >= A[0]):.1%}")
        a, b = D.company(V)
        o = a.argmax()
        print(f"no vote: company without the heaviest encounter {(b.sum() - b[o]) / (a.sum() - a[o]):+.3f}")
