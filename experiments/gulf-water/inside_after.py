"""After the score of plan-inside-north.md, exploratory: does the hour fit too, how much hangs on a few weeks, and how often would whales without any tide pass?

    python3 inside_after.py NORTH:SENSE"""
import sys

import numpy as np

import inside_north as I

N, T = I.N, I.T
M2 = T.HOURS["M2"]


def left(X, z, w):
    r = np.sqrt(w)[:, None]
    return (w * (z - X @ np.linalg.lstsq(X * r, z * r[:, 0], rcond=None)[0]) ** 2).sum()


if __name__ == "__main__":
    ships, sense_way = (float(x) for x in sys.argv[1].split(":"))
    h, b, z, one = I.whales()
    fr, t = I.frame(one), I.tide()
    sense = next(s for s in (1, -1) if I.way(s, fr) == int(sense_way))
    late = np.arange(0, M2, .1)
    X0 = T.columns(h, b)[:, :5]
    flow = [T.across(b, *T.flow(t, list(T.HOURS), h - k, sense)) for k in late]          # the water late by k hours

    def scan(z, w):
        """for each delay of the model how much it explains, and how far the north of whales that go with it lies from that of the ships"""
        none = left(X0, z, w)
        gain, apart = [], []
        for f in flow:
            X = np.column_stack([X0, f])
            k = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ z)[5:]
            gain.append(none - (w * (z - X0 @ np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ z)[:5] - f @ k) ** 2).sum())
            apart.append(float(N.turned(ships - I.north(np.degrees(np.arctan2(-k[1], k[0])), sense, fr))))
        return np.array(gain), np.array(apart)

    w1 = np.ones(len(h))
    g, a = scan(z, w1)
    print("model late by, hours | squared error taken away | north by ships minus that of the whales")
    for k in range(0, len(late), 10):
        print(f"    {late[k]:4.1f}  {g[k]:6.1f}  {a[k]:+5.0f}")
    print(f"most at {late[g.argmax()]:.1f} hours late, {g.max():.1f}, against {g[0]:.1f} on time")
    # hour and direction are tied: with the direction of the ships given, what delay do the whales choose
    rng, week = np.random.default_rng(7), np.unique(h // 168, return_inverse=True)[1]
    n = week.max() + 1

    def given(z, w):
        """one free number, how much of the current they take on, with north as the ships have it: its size for every delay"""
        turn = next(x for x in np.arange(-180, 180, .5) if abs(N.turned(I.north(x, sense, fr) - ships)) <= .25)
        c, s = np.cos(np.radians(turn)), -np.sin(np.radians(turn))
        out = []
        for f in flow:
            X = np.column_stack([X0, f @ [c, s]])
            out.append(np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ z)[5])
        return np.array(out)

    real = given(z, w1)
    draws = np.array([given(z, N.drawn(h, rng)) for _ in range(1000)])
    lo, hi = np.percentile(draws[:, 0], [2.5, 97.5])
    print(f"north from the ships, model on time: whales take on {real[0]:+.2f} ({lo:+.2f} to {hi:+.2f}) in units of drift for each m/s, above 0 in {np.mean(draws[:, 0] > 0):.1%} of draws of weeks")
    best = late[draws.argmax(1)]
    d = (best + M2 / 2) % M2 - M2 / 2
    print(f"    the most at {late[real.argmax()]:.1f} hours late; draws of weeks: middle {np.median(d):+.1f}, 95% {np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f}")
    # whales without a tide: every week moved by its own random number of hours
    hits, size = [], []
    for _ in range(1000):
        k = rng.uniform(0, M2, n)[week]
        f = T.across(b, *T.flow(t, list(T.HOURS), h + k, sense))
        X = np.column_stack([X0, f])
        c = np.linalg.solve(X.T @ X, X.T @ z)[5:]
        hits.append(abs(float(N.turned(ships - I.north(np.degrees(np.arctan2(-c[1], c[0])), sense, fr)))) <= I.WITH)
        turn = next(x for x in np.arange(-180, 180, .5) if abs(N.turned(I.north(x, sense, fr) - ships)) <= .25)
        X = np.column_stack([X0, f @ [np.cos(np.radians(turn)), -np.sin(np.radians(turn))]])
        size.append(np.linalg.solve(X.T @ X, X.T @ z)[5])
    print(f"hours of every week moved at random: WITH in {np.mean(hits):.0%}, as much taken on in the direction of the ships in {np.mean(np.array(size) >= real[0]):.1%}")
    w = np.bincount(week)
    print("without one week, apart:", " ".join(f"{float(N.turned(ships - I.north(N.fit(h[week != k], b[week != k], z[week != k], t, sense)[0], sense, fr))):+.0f}" for k in np.argsort(-w)[:8]), "| whales in these weeks", np.sort(w)[::-1][:8])
