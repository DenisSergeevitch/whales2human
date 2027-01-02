"""Made-up whales, for which the truth is known, and checks of follow.py and learner.py. No recording is read.   python3 world.py"""
import numpy as np

import follow as W

NAMES = "rec day week share y other own speed deep".split()


def whales(rng, share, n=600):
    """Pairs in a layer. Each wanders with a smooth speed and is drawn back to its own depth. The second one also closes part of the gap to
    the first in every minute, if share is not 0. True depths, speeds measured with an error of 0.05 m/s"""
    rate, rows = W.per_minute(share), []
    for p in range(n):
        layer = rng.normal(0, 120)
        z, v, home = layer + rng.normal(0, 90, 2), np.zeros(2), layer + rng.normal(0, 60, 2)
        D, S = np.zeros((2, 32)), np.zeros((2, 32))
        for m in range(32):
            D[:, m] = z
            pull = np.array([0.0, rate * (z[0] - z[1])])
            v = .6 * v + rng.normal(0, 9, 2)
            step = v + .03 * (home - z) + pull
            S[:, m] = step / 60 + rng.normal(0, .05, 2)
            z = z + step
        for m in range(8, 28, 4):
            rows.append((f"r{p}", f"d{p // 6}", f"w{p // 40}", 1.0, D[1, m + 1:m + 3].mean(), D[0, m - 2:m].mean(), D[1, m - 2:m].mean(), S[1, m - 2:m].mean(), 400 + D[1, m - 2:m].mean()))
    return dict(zip(NAMES, map(np.array, zip(*rows))))


if __name__ == "__main__":
    # a companion that stays put is approached by exactly the share within the span
    for share in (.1, .2, .4):
        u = W.follow(np.zeros(30), np.full(30, 100.0), W.per_minute(share))
        assert abs(u[3] / 100 - share) < 1e-12 and abs((100 - u[13]) / (100 - u[10]) - (1 - share)) < 1e-12
    # no pull where one of the two is not heard, and nothing before they meet
    x, t = np.zeros(30), np.full(30, 100.0)
    t[:5], t[12:] = np.nan, np.nan
    u = W.follow(x, t, .1)
    assert (u[:6] == 0).all() and (np.diff(u[5:13]) > 0).all() and np.ptp(u[12:]) == 0
    # two that follow each other keep their middle
    a, b = W.both_follow(np.zeros(30), np.full(30, 100.0), .1)
    assert np.allclose(a + b, 0) and a[-1] > 49
    # gaps are bridged, the ends are not
    assert np.array_equal(W.fill(np.array([np.nan, 1, np.nan, 3, np.nan])), [np.nan, 1, 2, 3, np.nan], equal_nan=True)
    print("checks passed")
    rng = np.random.default_rng(7)
    for share in (0, .1, .2, .4):
        c = whales(rng, share)
        v = W.adds(c, W.weeks_out(c))
        d, g = W.speed_weeks_out(c)
        s = W.adds(d, g)
        print(f"made-up whales that close {share:4.0%} of the gap in 3 minutes, always: the companion adds {v[0]:+.2f}% ({v[1]:+.2f} to {v[2]:+.2f}) beside the own depth, "
              f"{s[0]:+.2f}% ({s[1]:+.2f} to {s[2]:+.2f}) beside own depth and speed")
