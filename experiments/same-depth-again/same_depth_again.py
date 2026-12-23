"""Do close companions hunt at one depth in the same dive? python same_depth_again.py DIR [--plan]
Cases and score are those of T-1528. --plan compares no depth of two whales."""
import sys
from itertools import combinations

import numpy as np

from tags import dives, load

GROUP = ["4400837", "4405841", "4405843", "4405963"]      # tagged 27 March 2007
START, STOP, SHARE = 1175021400.0 + 3 * 3600, 1175212800.0, .5   # hour 3 after the last tagging, to 30 March 00:00 UTC


def cases(D, share=SHARE):
    """dives of two whales that overlap for at least `share` of the shorter one, each the other's best"""
    out = []
    for x, y in combinations(sorted(D), 2):
        u, v = D[x], D[y]
        both = np.minimum(u[:, 1][:, None], v[:, 1]) - np.maximum(u[:, 0][:, None], v[:, 0])
        both = both / np.minimum((u[:, 1] - u[:, 0])[:, None], v[:, 1] - v[:, 0])
        for i in range(len(u)):
            j = both[i].argmax()
            if both[i, j] >= share and both[:, j].argmax() == i:
                out.append((x, i, y, j))
    return out


def score(c, z):
    """mean over cases: distance now less the mean distance to the dives beside, log units; below zero means nearer now"""
    d = []
    for x, i, y, j in c:
        far = [abs(z[x][i + a] - z[y][j + b]) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)) if 0 <= i + a < len(z[x]) and 0 <= j + b < len(z[y])]
        d.append(abs(z[x][i] - z[y][j]) - np.mean(far) if far else np.nan)
    return np.nanmean(d)


def turn(z, rng):
    """chance: each whale's depths move along its own dives by a random number of places, order kept"""
    return {w: np.roll(v, rng.integers(len(v))) for w, v in z.items()}


def test(c, z, rng, n=9999):
    real = score(c, z)
    null = np.array([score(c, turn(z, rng)) for _ in range(n)])
    return real, null, (1 + (null <= real + 1e-12).sum()) / (n + 1)


def pick(d, deep=200.0, bottom=.8, lo=START, hi=STOP, group=GROUP):
    D = {w: dives(*d[w], deep=deep, bottom=bottom) for w in group}
    return {w: v[(v[:, 0] >= lo) & (v[:, 1] <= hi)] for w, v in D.items()}


def main():
    D = pick(load(sys.argv[1]))
    c, z, rng = cases(D), {w: np.log(v[:, 2]) for w, v in D.items()}, np.random.default_rng(20261222)
    print("dives", {w: len(v) for w, v in D.items()}, "cases", len(c))
    if "--plan" in sys.argv:
        for pull in (0, .15, .25, .5):
            hit = []
            for _ in range(150):
                new = turn(z, rng)
                for x, i, y, j in c:
                    new[y][j] += pull * (new[x][i] - new[y][j])
                hit.append(test(c, new, rng, 199)[2] <= .05)
            print(f"  if one closes {pull:.0%} of the distance: found in {np.mean(hit):.0%}")
        return
    r, null, p = test(c, z, rng)
    print(f"score {r:+.3f} log units, chance {null.mean():+.3f} ({np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}), one-sided p {p:.4f} -> {'they hunt at one depth' if p <= .05 else 'not shown'}")


if __name__ == "__main__":
    main()
