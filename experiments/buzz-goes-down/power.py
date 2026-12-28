"""Corrected power: true odds, every rest lived through once, minute by minute, until the whale leaves. python power.py clall.txt [dropped share]

The simulation in the plan multiplied the chance of leaving, not the odds, let a whale leave several times in one rest,
and drew a rest shared with two companions twice."""
import copy
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import buzz_goes_down as m

WORLDS, DRAWS = 200, 99


def world(job):
    path, odds, both, lost, seed = job
    global TAGS
    if "TAGS" not in globals():
        TAGS = m.load(path)
    rng = np.random.default_rng(seed)
    T = m.table(TAGS)
    X, y = m.own(T), np.concatenate([p["y"] for p in T])
    w = m.logistic(X, y)[0]
    who = sorted({p["who"] for p in T})
    slide = {k: int(rng.integers(m.LEAST, len(b.buzz) - m.LEAST)) for g in TAGS.values() for k, b in g.items()}
    new = {}
    for d, g in TAGS.items():
        new[d] = {k: copy.copy(b) for k, b in g.items()}
        for k, b in g.items():
            if k not in who:
                continue
            others = [o for o in g if o != k]
            drive = others if both else [others[rng.integers(len(others))]]
            rests = []
            for up, down in b.rests:
                q = up
                while q - up < m.CAP:
                    c = sum(g[o].buzz[(q - g[o].m0 + slide[o] - s) % len(g[o].buzz)] for o in drive for s in range(1, m.WINDOW + 1))
                    v = w[who.index(k)] + w[-2] * np.log1p(q - up) + w[-1] * (q - up) / 10 + np.log(odds) * (c - .9 * len(drive))
                    if rng.random() < 1 / (1 + np.exp(-v)):
                        break
                    q += 1
                rests.append((up, q))
            new[d][k].rests = rests
    if lost:                                                # buzz minutes that the click list misses
        for g in new.values():
            for b in g.values():
                b.buzz = b.buzz * (rng.random(len(b.buzz)) >= lost)
    T = m.table(new)
    X, y = m.own(T), np.concatenate([p["y"] for p in T])
    s0 = [slide[p["by"]] for p in T]
    b, z, _ = m.slope(T, X, y, s0)
    null = [m.slope(T, X, y, [a + c for a, c in zip(s0, m.slides(T, rng))])[1] for _ in range(DRAWS)]
    return (1 + sum(v >= z for v in null)) / (DRAWS + 1) <= .05, b


def main():
    lost = float(sys.argv[2]) if sys.argv[2:] else 0
    with ProcessPoolExecutor(5) as pool:
        for both in (True, False):
            for odds in (1, 1.2, 1.4, 1.74, 2.5):
                r = list(pool.map(world, [(sys.argv[1], odds, both, lost, k) for k in range(WORLDS)], chunksize=10))
                print(f"  odds x{odds} for each buzz minute of {'every companion' if both else 'one companion'}{f', {lost:.0%} of them missed' if lost else ''}: found in {np.mean([a for a, _ in r]):.0%}, fitted x{np.exp(np.median([b for _, b in r])):.2f}", flush=True)


if __name__ == "__main__":
    main()
