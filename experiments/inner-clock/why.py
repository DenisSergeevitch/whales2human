"""Which story explains why neighboring gaps are alike? See why-plan.md.

Usage: python3 -I experiments/inner-clock/why.py S02.csv S782M.csv S01.csv S19A.csv --simulate | --real
"""
import collections
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.optimize

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
SHARE = np.linspace(0, .97, 40)
START = {"Tempo": [], "Drift": [-1., .5], "Tilt": [-1.], "Sections": [-1.], "Clock": [-1.]}


class Group:
    def __init__(self, key, x):
        self.key, self.n, self.m = key, len(x), x.shape[1]
        self.c = np.corrcoef(x.T)
        mean = x.mean(0)
        self.even = mean.max() / mean.min() < 1.3
        long = mean > np.sqrt(mean.max() * mean.min())
        self.same = (long[:, None] == long).astype(float)
        self.train = key[0] == "Pacific" and int(hashlib.sha256("|".join(key[1:]).encode()).hexdigest(), 16) % 2 == 0


def extra(name, p, g):
    """Covariance beyond shared tempo and independent noise, relative to the noise."""
    i = np.arange(g.m)
    gap = np.abs(i[:, None] - i)
    if name == "Tempo":
        return np.zeros((g.m, g.m))
    size = np.exp(np.clip(p[0], -8, 5))
    if name == "Drift":
        return size * (1 / (1 + np.exp(-p[1]))) ** gap
    if name == "Tilt":
        u = (i - i.mean()) / i.std()
        return size * np.outer(u, u)
    if name == "Sections":
        return size * g.same
    return size * (2. * (gap == 0) - (gap == 1))


def matrices(name, p, g):
    """Correlation matrices for every share of tempo."""
    base = np.eye(g.m) + extra(name, p, g)
    base = base / np.mean(np.diag(base))
    v = (1 - SHARE)[:, None, None] * base + SHARE[:, None, None]
    sd = np.sqrt(np.einsum("kii->ki", v))
    return v / sd[:, :, None] / sd[:, None, :]


def fit(name, p, g):
    """Best log likelihood per call over the share of tempo."""
    r = matrices(name, p, g)
    return -.5 * (np.linalg.slogdet(r)[1] + np.einsum("kij,ji->k", np.linalg.inv(r), g.c)).min()


def learn(name, groups):
    if not START[name]:
        return []
    loss = lambda p: -sum(g.n * fit(name, p, g) for g in groups) / sum(g.n for g in groups)
    return scipy.optimize.minimize(loss, START[name], method="Nelder-Mead", options=dict(xatol=.02, fatol=1e-5, maxiter=120)).x


def scores(params, groups):
    """Date scores by model."""
    out = {}
    size = collections.Counter()
    for g in groups:
        size[g.key] += g.n
    for name, p in params.items():
        top = collections.Counter()
        for g in groups:
            top[g.key] += g.n * fit(name, p, g)
        out[name] = np.array([top[k] / size[k] for k in size])
    return out


def simulate(rng, name, p, groups):
    """Groups with the real sizes, drawn from one model at the share of tempo that fits each real group."""
    out = []
    for g in groups:
        r = matrices(name, p, g)
        k = np.argmin(np.linalg.slogdet(r)[1] + np.einsum("kij,ji->k", np.linalg.inv(r), g.c))
        fake = Group.__new__(Group)
        fake.__dict__.update(g.__dict__)
        fake.c = np.corrcoef(rng.multivariate_normal(np.zeros(g.m), r[k], g.n, method="cholesky").T)
        out.append(fake)
    return out


def main():
    rng = np.random.default_rng(6)
    every = [Group(k, x) for k, x in s.read(sys.argv[1:5])]
    for even in (True, False):
        use = [g for g in every if g.even == even]
        names = [n for n in START if not (even and n == "Sections")]
        train, test = [g for g in use if g.train], [g for g in use if g.key[0] == "Pacific" and not g.train]
        params = {n: learn(n, train) for n in names}
        print("EVEN" if even else "UNEVEN", {n: np.round(p, 2).tolist() for n, p in params.items()},
              f"training groups {len(train)}, held-out groups {len(test)} on {len({g.key for g in test})} dates", flush=True)
        if "--simulate" in sys.argv:
            for true in names:
                wins = collections.Counter()
                for _ in range(40):
                    fake = scores(params, simulate(rng, true, params[true], test))
                    wins[max(names, key=lambda n: fake[n].mean())] += 1
                print(f"  true {true:9} winners", dict(wins))
            continue
        for sea, part in (("Pacific held out", test), ("Dominica", [g for g in use if g.key[0] == "Dominica"]),
                          ("Mediterranean", [g for g in use if g.key[0] == "Mediterranean"])):
            if len({g.key for g in part}) < 5:
                print(f"  {sea}: too few dates")
                continue
            v = scores(params, part)
            rank = sorted(names, key=lambda n: -v[n].mean())
            print(f"  {sea}: dates {len(v['Tempo'])}  gain per call over Tempo", {n: f"{(v[n] - v['Tempo']).mean():+.4f} (p {s.flip(v[n] - v['Tempo'], rng):.4f})" for n in rank if n != "Tempo"})
            print(f"    best {rank[0]} over second {rank[1]}: {(v[rank[0]] - v[rank[1]]).mean():+.4f}  p {s.flip(v[rank[0]] - v[rank[1]], rng):.4f}", flush=True)


if __name__ == "__main__":
    main()
