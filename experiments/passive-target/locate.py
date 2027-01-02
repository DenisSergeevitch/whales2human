"""Finite two-leg propagation experiment. All distances in metres."""

import math
from itertools import product
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.distance import cdist

GRID = (
    np.array(list(product(np.arange(20, 47), np.arange(-12, 13), np.arange(-10, 11))))
    / 2
)
POINTS = GRID.tolist()
STEP = 1500 / 96000


def solve(a, b, obs):
    residual = cdist(GRID, a) + cdist(GRID, b) - np.linalg.norm(a - b, axis=1) - obs
    rms = np.sqrt(np.mean(residual**2, axis=1))
    candidates = []
    for sign in (-1, 1):
        ids = np.flatnonzero(GRID[:, 2] * sign >= 0)
        i = ids[rms[ids].argmin()]
        candidates.append((rms[i], int(i)))
    return candidates


def audit(a, b, obs):
    views = [
        (p, q, math.dist(p, q) + delay)
        for p, q, delay in zip(a.tolist(), b.tolist(), obs.tolist())
    ]
    scores = [
        math.sqrt(
            sum((math.dist(t, p) + math.dist(t, q) - d) ** 2 for p, q, d in views) / 16
        )
        for t in POINTS
    ]
    return [
        min((v, i) for i, v in enumerate(scores) if POINTS[i][2] * s >= 0)
        for s in (-1, 1)
    ]


def classify(pair, target):
    if abs(pair[0][0] - pair[1][0]) <= 0.01:
        return "abstain"
    point = POINTS[min(pair)[1]]
    if point[2] * target[2] <= 0:
        return "wrong"
    return "hit" if math.dist(point, target) <= 0.5 else "far"


def main():
    base = np.array(list(product([12, 15, 18, 21], range(-4, 5, 2), [-4, -2, 2, 4])))
    targets = np.vstack([base, base + [0.17, 0.19, 0] + np.sign(base) * [0, 0, 0.21]])
    noise = np.random.default_rng(142).normal(0, 0.05, (160, 16, 3))
    u = np.linspace(-1, 1, 16)
    a = np.column_stack((-8 + 2 * u, 3 * np.cos(np.pi * u), 0 * u))
    print(
        "depth pose grid/off: hit abstain wrong far | hits dropping x=12,15,18,21 (of 120)"
    )
    for h, mode in product([0, 0.25, 1.7], ["exact", "noise", "reverse"]):
        b = np.column_stack((u, 5 * u, h * np.sin(np.pi * u)))
        direct = np.linalg.norm(a - b, axis=1)
        paths = cdist(targets, a) + cdist(targets, b)
        if h == 0:
            mirror = targets * [1, 1, -1]
            np.testing.assert_array_equal(paths, cdist(mirror, a) + cdist(mirror, b))
        delays = STEP * (np.rint(paths / STEP) - np.rint(direct / STEP))
        outcomes = []
        refined = []
        for i, obs in enumerate(delays):
            poses = {"exact": b, "noise": b + noise[i], "reverse": b[::-1]}[mode]
            pair = solve(a, poses, obs)
            result = classify(pair, targets[i])
            if i % 10 == 0:
                other = audit(a, poses, obs)
                np.testing.assert_allclose(pair, other, atol=1e-10, rtol=0)
                assert result == classify(other, targets[i])
            outcomes.append(result)
            # Exploratory only. Start at the selected grid point. No target in fit.
            if h == 1.7 and mode != "reverse" and i >= 80 and result != "abstain":
                fit = least_squares(
                    lambda x, a=a, b=poses, d=obs: (
                        np.linalg.norm(a - x, axis=1)
                        + np.linalg.norm(b - x, axis=1)
                        - np.linalg.norm(a - b, axis=1)
                        - d
                    ),
                    POINTS[min(pair)[1]],
                    bounds=([10, -6, -5], [23, 6, 5]),
                )
                assert fit.success
                refined.append(math.dist(fit.x, targets[i]))
        if refined:
            print(
                "exploratory",
                mode,
                len(refined),
                sum(d <= 0.5 for d in refined),
                round(float(np.median(refined)), 4),
            )
        counts = [
            [part.count(key) for key in ("hit", "abstain", "wrong", "far")]
            for part in (outcomes[:80], outcomes[80:])
        ]
        drop = [
            sum(r == "hit" and base[i % 80, 0] != x for i, r in enumerate(outcomes))
            for x in (12, 15, 18, 21)
        ]
        print(h, mode, *counts, list(map(int, drop)), flush=True)
        if mode == "exact" and h in (0, 1.7):
            print(
                "prediction", all(c[1] == 80 if h == 0 else c[0] >= 60 for c in counts)
            )


if __name__ == "__main__":
    main()
