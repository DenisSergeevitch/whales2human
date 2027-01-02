"""A second implementation of all 18,000 decisions using bounded integer arithmetic."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import BASE, cap, chance, odds, records

GRID = 10**12


def reject(x, probs):
    # Positive = fall. Under the reference law start with every sign favourable.
    # Each missed weight w costs 2w. Once above budget cannot return to the tail.
    if sum(x) <= 0:
        return False  # Reference stochastically dominates a symmetric distribution.
    size = 1 + sum(-v for v in x if v < 0)
    mass = np.zeros(size, dtype=np.int64)
    mass[0] = GRID
    assert BASE*GRID < 2**63
    for value, p in zip(x, probs, strict=True):
        w = abs(value)
        if w:
            z = mass*p
            if w < size:
                z[w:] += mass[:-w]*(BASE-p)
            mass = z//BASE
    # Each update loses less than one grid unit per retained coefficient.
    lower = int(mass.sum())
    upper = lower + size*len(x)
    if 40*lower > GRID:
        return False
    if 40*upper <= GRID:
        return True
    return 40*chance(x, probs) <= 1


def pass_rest(data, choice, x, probs):
    if sum(v for v, early in zip(x, choice) if not early) <= 0:
        return False
    seasons, weeks = Counter(), Counter()
    prior = []
    for d, early, v in zip(data, choice, x, strict=True):
        seasons[d.year] += v
        weeks[d.week] += v
        prior.append((d.hist[1]-d.hist[2])*(-1 if early else 1))
    return min(seasons.values()) > 0 and max(weeks.values()) < sum(x) and not reject(prior, probs)


def run(data):
    n = sum(len(d.early) for d in data)
    assert n >= 300 and len({d.week for d in data}) >= 12
    trials = []
    for i in range(2000):
        rng = np.random.default_rng(i)
        trials.append((rng.random(len(data)).tolist(), rng.random(n).tolist()))
    probs = [cap(d) for d in data]
    print("tilt chance tail_only full")
    for t in (0, 1, -1):
        orientation = [odds(d, t) for d in data]
        for r in (0, .1, .2):
            hits = full = 0
            for coin, rand in trials:
                u = iter(rand)
                choice = [a < b for a, b in zip(coin, orientation)]
                x = []
                for d, early in zip(data, choice):
                    a, c = (d.early, d.late) if early else (d.late, d.early)
                    x.append(sum(c)-sum(y for y in a if next(u) >= r))
                assert next(u, None) is None
                if reject(x, probs):
                    hits += 1
                    full += pass_rest(data, choice, x, probs)
            print(t, r, hits, full, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    root = sys.argv[1] if len(sys.argv) > 1 else None
    run([*records(2022, root), *records(2024, root)])
