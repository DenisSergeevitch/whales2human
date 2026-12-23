"""Does one whale's feeding tell that another feeds within three minutes, and more so when they are near?

feed_near.py DIR clall.txt --plan   support and power; the true alignment is never scored
feed_near.py DIR clall.txt          the score

Rules: plan-3.md. Counts and rates only.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import later as e  # noqa: E402

c = e.c
LIMIT = (8, 9, 8)                   # seconds of pause in a minute that count as feeding (checks_2.py)
NEXT = 3                            # minutes looked ahead
GRID = np.arange(np.ceil((c.mc.TIMES[0] + e.SHIFT) / 60) * 60, e.END, 60).astype(int)


def feeding(clicks, grid=GRID, limit=LIMIT):
    s, _ = e.pauses(clicks, grid)
    return (s >= np.array(limit)[:, None]).astype(float)


def rows(z, flat, j, fed, ahead=NEXT, lead=0):
    """Minute, feeding whale, companion: share of the next minutes in which the companion feeds. lead < 0 looks back instead."""
    down = c.at(z, j) >= c.DEEP
    since = np.zeros(down.shape)
    for m in range(1, down.shape[1]):
        since[:, m] = np.where(down[:, m], since[:, m - 1] + 1, 0)
    out = []
    for p, pair in enumerate(c.PAIRS):
        h = c.at(flat[p], j)
        for s, l in (pair, pair[::-1]):
            for m in range(8, len(j) - 8):
                w = np.arange(m + 1, m + 1 + ahead) + lead
                if np.isfinite(h[m]) and h[m] > 0 and down[s, m] and down[l, min(m - 3, w[0]):max(m, w[-1]) + 1].all():
                    k = min(m, w[0] - 1)                        # own feeding known before the window
                    out.append((p, s, l, m, fed[l, w].mean(), fed[l, k - 2:k + 1].mean(), np.log2(h[m] / 1000), since[l, m], since[l, m] ** 2 / 20))
    return np.array(out, float)


def design(r):
    who = np.array([[(a, b) == (s, l) for a, b in ((0, 1), (1, 0), (1, 2), (2, 1), (0, 2), (2, 0))] for s, l in r[:, 1:3]], float)
    return np.c_[who, r[:, 5:9]]


def fit(r, x):
    """Two effects for each alignment in x: feeding of the other at 1 km, and its change for each halving of distance."""
    base = design(r)
    q, _ = np.linalg.qr(base)
    off = lambda v: v - (v @ q) @ q.T
    y = off(r[:, 4])
    x = np.atleast_2d(x)
    u, v = off(x), off(-x * r[:, 6])
    uu, vv, uv, uy, vy = (u * u).sum(1), (v * v).sum(1), (u * v).sum(1), u @ y, v @ y
    d = uu * vv - uv ** 2
    return uy / uu, (uu * vy - uv * uy) / d


def p_up(got, by):
    return (1 + (by >= got).sum()) / (1 + len(by)), (1 + (abs(by) >= abs(got)).sum()) / (1 + len(by))


def line(name, r, fed, null):
    a, b = fit(r, c.cues(r, fed))
    na, nb = fit(r, c.cues(r, null))
    print(f"{name}: {len(r)} rows, {int(c.cues(r, fed).sum())} beside feeding; feeding of the other {a[0]:+.3f} (turned {na.mean():+.3f}, sd {na.std():.3f}), "
          f"p more {p_up(a[0], na)[0]:.4f}, either way {p_up(a[0], na)[1]:.4f}; each halving of distance {b[0]:+.3f} (sd {nb.std():.3f}), "
          f"p more {p_up(b[0], nb)[0]:.4f}, either way {p_up(b[0], nb)[1]:.4f}")


def main():
    z, flat, _, _ = c.load(Path(sys.argv[1]))
    clicks = e.cs.read(Path(sys.argv[2]))
    rng = np.random.default_rng(c.SEED)
    j = e.index(GRID)
    fed = feeding(clicks)
    r = rows(z, flat, j, fed)
    if sys.argv[3:] == ["--plan"]:
        print(f"rows {len(r)}, companion feeds in {r[:, 4].mean():.0%} of the next minutes, distance quartiles "
              f"{np.quantile(1000 * 2 ** r[:, 6], [.25, .5, .75]).round()} m")
        null = c.cues(r, c.turned(fed, z, j, rng, 1500))
        for name, scale in (("feeding of the other", np.ones(len(r))), ("each halving of distance", -r[:, 6])):
            k, out = int(name.startswith("each")), []
            for effect in (0, .03, .06, .1, .15):
                hit = 0
                for i in range(200):
                    rr = r.copy()
                    rr[:, 4] += effect * null[i] * scale
                    by = fit(rr, null)[k]
                    hit += np.mean(np.delete(by, i) >= by[i]) <= .025
                out.append(f"{effect:.2f} {hit / 200:.0%}")
            print(name + ", found at p .025 if planted:", ", ".join(out))
        return
    null = c.turned(fed, z, j, rng, 9999)
    line("planned", r, fed, null)
    print("no decision")
    line("  placebo, the three minutes before", rows(z, flat, j, fed, lead=-NEXT - 1), fed, null)
    same = r.copy()
    for k in range(3):
        same[r[:, 0] == k, 6] -= r[r[:, 0] == k, 6].mean()
    line("  distance against the pair's own usual", same, fed, null)
    line("  next minute", rows(z, flat, j, fed, 1), fed, null)
    line("  next 6 min", rows(z, flat, j, fed, 6), fed, null)
    for name, k in (("guns, until 14:20", GRID[r[:, 3].astype(int)] < 14 * 3600 + 1200), ("after 15:20", GRID[r[:, 3].astype(int)] >= 15 * 3600 + 1200)):
        line("  " + name, r[k], fed, null)
    for w in range(3):
        line(f"  without whale {'ABC'[w]}", r[(r[:, 1] != w) & (r[:, 2] != w)], fed, null)


if __name__ == "__main__":
    main()
