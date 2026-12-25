"""Chosen after the score. Can a slow common drift, the hour or one stretch of time explain it? python after.py DIR"""
import sys

from same_depth_again import *


def residual(v):
    """a dive's depth less the mean of the dive before and the dive after: a steady drift cancels"""
    r = np.full(len(v), np.nan); r[1:-1] = v[1:-1] - (v[:-2] + v[2:]) / 2
    return r


def together(c, z):
    R = {w: residual(v) for w, v in z.items()}
    a = np.array([(R[x][i], R[y][j]) for x, i, y, j in c]); a = a[~np.isnan(a).any(1)]
    a = np.clip(a, -1, 1)
    return (a[:, 0] * a[:, 1]).mean() / np.sqrt((a[:, 0] ** 2).mean() * (a[:, 1] ** 2).mean())


def main():
    D = pick(load(sys.argv[1])); c = cases(D); z = {w: np.log(v[:, 2]) for w, v in D.items()}; rng = np.random.default_rng(8)
    r = together(c, z); null = np.array([together(c, turn(z, rng)) for _ in range(4999)])
    print(f"steady drift taken out, link of the leftovers in one dive: {r:+.3f}, chance {null.mean():+.3f} ({np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}), one-sided p {(1 + (null >= r).sum()) / 5000:.4f}")
    for k in (-2, -1, 1, 2):
        m = [(x, i, y, j + k) for x, i, y, j in c if 0 <= j + k < len(z[y])]
        print(f"  the same with the companion's dive {k:+d}: {together(m, z):+.3f}")
    print("score by six hours:")
    for a in np.arange(START, STOP, 6 * 3600):
        m = [k for k in c if a <= D[k[0]][k[1], 0] < a + 6 * 3600]
        if m: print("  ", str(np.datetime64(int(a), "s"))[5:16], len(m), "cases", f"{score(m, z):+.3f}")
    d = np.array([score([k], z) for k in c])
    print(f"nearer now than beside in {(d < 0).sum()} of {(~np.isnan(d)).sum()} cases; without the 10 strongest cases {np.nanmean(np.sort(d)[10:]):+.3f}")
    # who goes with whom in time: the companion that began the dive first, or second
    lead = [(x, i, y, j) if D[x][i, 0] < D[y][j, 0] else (y, j, x, i) for x, i, y, j in c]
    for name, side in (("later whale against the earlier whale's dive before", 0), ("earlier whale against the later whale's dive before", 1)):
        v = [abs(z[a][i - 1] - z[b][j]) - abs(z[a][i] - z[b][j]) if side == 0 else abs(z[b][j - 1] - z[a][i]) - abs(z[a][i] - z[b][j]) for a, i, b, j in lead if i > 0 and j > 0]
        print(f"  {name}: this dive nearer by {np.mean(v):+.3f}")


if __name__ == "__main__":
    main()
