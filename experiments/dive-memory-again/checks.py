"""The checks named in plan.md. python checks.py DIR"""
import sys
from concurrent.futures import ProcessPoolExecutor

from dive_memory_again import *


def straight(x):
    k = np.arange(x.shape[1]) - (x.shape[1] - 1) / 2
    return x - (x * k).sum(1, keepdims=True) / (k ** 2).sum() * k


def detrended(data, rng, n=1999):
    """the line is taken out of the real order and of every random order alike"""
    f = lambda r: alike(r - (r * k).sum(-1, keepdims=True) / (k ** 2).sum() * k)
    k = np.arange(RUN) - (RUN - 1) / 2; R = [ranks(x, rng) for x in data]
    real = np.mean([f(r).mean() for r in R])
    null = np.mean([f(rng.permuted(np.broadcast_to(r, (n, *r.shape)).copy(), axis=2)).mean(1) for r in R], 0)
    return real, null.mean(), (1 + (null >= real - 1e-12).sum()) / (n + 1)


def job(a):
    name, data, lag, how = a
    rng = np.random.default_rng(5)
    r, m, p = detrended(data, rng) if how else score(data, rng, 1999, lag)
    return f"  {name:42s} {r:+.3f} against {m:+.3f}, p {p:.4f}"


def main():
    raw = load(sys.argv[1]); J = []
    S = {w: series(*v) for w, v in raw.items()}; S = {w: v for w, v in S.items() if len(v["depth"])}
    for k in TARGETS:
        J += [(f"{k}: only {w}", [v[k]], 1, 0) for w, v in S.items()]
        for run in (6, 20):
            J.append((f"{k}: stretches of {run}", [v[k] for v in (series(*x, run=run) for x in raw.values()) if len(v[k])], 1, 0))
        J.append((f"{k}: dives from 100 m", [v[k] for v in (series(*x, deep=100) for x in raw.values()) if len(v[k])], 1, 0))
        J += [(f"{k}: {g} dives back", [v[k] for v in S.values()], g, 0) for g in (2, 3, 5)]
        J.append((f"{k}: straight line taken out", [v[k] for v in S.values()], 1, 1))
        late = (series(t[86400:], z[86400:]) for t, z in raw.values() if len(t) > 2 * 86400)
        J.append((f"{k}: without the first day", [v[k] for v in late if len(v[k])], 1, 0))
        J += [(f"{k}: stretches of 40, {g} back", [v[k] for v in (series(*x, run=40) for x in raw.values()) if len(v[k])], g, 0) for g in (1, 2, 3, 5, 8, 12, 16, 20)]
    with ProcessPoolExecutor(5) as ex:
        print("\n".join(ex.map(job, J)))


if __name__ == "__main__":
    main()
