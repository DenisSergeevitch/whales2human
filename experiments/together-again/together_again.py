"""Do companions leave the surface together in a second place? python together_again.py DIR [--plan]
The rule is that of T-1546. --plan compares no departure with a companion's."""
import sys
from itertools import combinations

import numpy as np

from tags import dives, load

GROUP = ["4400837", "4405841", "4405843", "4405963"]      # tagged 27 March 2007, last record begins 18:50 UTC
TAGGED, STOP = 1175021400.0, 1175212800.0                 # 27 March 18:50, 30 March 00:00 UTC
HOUR, TOGETHER, SHIFT = 3600.0, 60.0, 2400.0


def joint(go, lo, hi, move=None, near=TOGETHER):
    """departures with a companion's within `near` seconds, summed over pairs; lo to hi in seconds UTC"""
    n = 0
    for x, y in combinations(sorted(go), 2):
        a = go[x][(go[x] >= lo) & (go[x] < hi)]
        b = go[y] + (move[y] - move[x] if move else 0)
        if len(a) and len(b):
            n += (abs(a[:, None] - b[None, :]).min(1) <= near).sum()
    return n


def test(go, lo, hi, rng, n=9999, near=TOGETHER, shift=SHIFT):
    """chance: each whale's whole record slides by its own amount"""
    real = joint(go, lo, hi, None, near)
    null = np.array([joint(go, lo, hi, {t: rng.uniform(-shift, shift) for t in go}, near) for _ in range(n)])
    return real, null, (1 + (null >= real).sum()) / (n + 1)


def main():
    d = load(sys.argv[1])
    go = {w: dives(*d[w])[:, 0] for w in GROUP}
    lo, rng = TAGGED + 3 * HOUR, np.random.default_rng(20261222)
    print("departures from hour 3 on:", {w: int(((g >= lo) & (g < STOP)).sum()) for w, g in go.items()})
    if "--plan" in sys.argv:
        for q in (0, .1, .15, .3):
            hit = []
            for _ in range(150):
                new = {k: v + rng.uniform(-SHIFT, SHIFT) for k, v in go.items()}
                for x, y in combinations(GROUP, 2):          # a companion due within 15 minutes joins with chance q
                    for k, a in enumerate(new[y]):
                        j = abs(new[x] - a).argmin()
                        if abs(new[x][j] - a) < 900 and rng.random() < q:
                            new[y][k] = new[x][j] + rng.uniform(0, 30)
                hit.append(test(new, lo, STOP, rng, 199)[2] <= .05)
            print(f"  if a companion due within 15 min joins in {q:.0%} of cases: found in {np.mean(hit):.0%}")
        return
    r, null, p = test(go, lo, STOP, rng)
    print(f"from hour 3 on: {r} joint departures, by chance {null.mean():.1f} ({np.percentile(null, 2.5):.0f} to {np.percentile(null, 97.5):.0f}), p {p:.4f} -> {'repeated' if p <= .05 else 'not repeated'}")


if __name__ == "__main__":
    main()
