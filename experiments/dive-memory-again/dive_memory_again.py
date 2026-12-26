"""Does the next dive resemble the last one, on new whales? python dive_memory_again.py DIR [--plan]
The score is that of T-1376, on stretches of ten dives. --plan never uses the true order of dives."""
import sys

import numpy as np

from tags import dives, load

RUN, TARGETS = 10, ("pause", "depth", "length")


def series(t, z, run=RUN, deep=200.0):
    """stretches of `run` dives in order, first dive of the record left out: pause before, hunting depth, length"""
    v = dives(t, z, deep=deep)
    x = {"pause": v[1:, 0] - v[:-1, 1], "depth": v[1:, 2], "length": v[1:, 1] - v[1:, 0]}
    n = len(v[1:]) // run
    return {k: a[:n * run].reshape(n, run) for k, a in x.items()}


def ranks(x, rng):
    """ranks within a stretch, ties broken at random because depth comes in whole metres"""
    r = np.argsort(np.argsort(x + rng.uniform(0, 1e-6, x.shape), -1), -1).astype(float)
    r -= r.mean(-1, keepdims=True)
    return r / r.std(-1, keepdims=True)


def alike(r, lag=1):
    return (r[..., lag:] * r[..., :-lag]).mean(-1)


def score(data, rng, n=4999, lag=1):
    """mean over stretches, then over whales; chance deals out the dives of each stretch in random order"""
    R = [ranks(x, rng) for x in data]
    real = np.mean([alike(r, lag).mean() for r in R])
    null = np.mean([alike(rng.permuted(np.broadcast_to(r, (n, *r.shape)).copy(), axis=2), lag).mean(1) for r in R], 0)
    return real, null.mean(), (1 + (null >= real - 1e-12).sum()) / (n + 1)


def main():
    S = {w: series(*v) for w, v in load(sys.argv[1]).items()}
    S = {w: v for w, v in S.items() if len(v["depth"])}
    rng = np.random.default_rng(20261222)
    print("stretches of ten dives:", {w: len(v["depth"]) for w, v in S.items()})
    if "--plan" in sys.argv:
        for rho in (0, .05, .1, .2):
            hit = []
            for _ in range(200):
                made = []
                for v in S.values():
                    e = rng.standard_normal(v["depth"].shape)
                    for k in range(1, RUN):
                        e[:, k] = rho * e[:, k - 1] + np.sqrt(1 - rho ** 2) * e[:, k]
                    made.append(e)
                hit.append(score(made, rng, 199)[2] <= .025)
            print(f"  true likeness {rho}: found in {np.mean(hit):.0%} of made-up sets")
        return
    for k in TARGETS:
        real, null, p = score([v[k] for v in S.values()], rng)
        print(f"  {k:7s} neighbours {real:+.3f}, random order {null:+.3f}, p {p:.4f}" + (f" -> {'repeated' if p <= .025 else 'not repeated'}" if k != "length" else "    (not predicted)"))


if __name__ == "__main__":
    main()
