"""The checks named in plan.md. python checks.py DIR"""
import sys
from concurrent.futures import ProcessPoolExecutor

from same_depth_again import *


def job(a):
    name, D, share, f, soon = a
    c = cases(D, share)
    if soon:
        c = [k for k in c if abs(D[k[0]][k[1], 0] - D[k[2]][k[3], 0]) <= soon]
    if len(c) < 5:
        return f"  {name:34s} {len(c)} cases, too few"
    r, null, p = test(c, {w: f(v[:, 2]) for w, v in D.items()}, np.random.default_rng(3), 1999)
    return f"  {name:34s} {len(c):3d} cases, {r:+8.3f}, chance {null.mean():+.3f} ({np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}), p nearer {p:.4f}, p further {(1 + (null >= r).sum()) / 2000:.4f}"


def main():
    d = load(sys.argv[1]); D = pick(d); L = np.log
    J = [("as planned", D, SHARE, L, 0), ("greatest depth", pick(d, bottom=.999), SHARE, L, 0), ("metres", D, SHARE, np.asarray, 0)]
    J += [(f"overlap of {s:.0%}", D, s, L, 0) for s in (.3, .7)] + [("dives from 100 m", pick(d, deep=100), SHARE, L, 0)]
    J += [(f"only {x} and {y}", {x: D[x], y: D[y]}, SHARE, L, 0) for x, y in combinations(GROUP, 2)]
    J += [(f"without {w}", {k: v for k, v in D.items() if k != w}, SHARE, L, 0) for w in GROUP]
    J += [("from hour 6", pick(d, lo=START + 3 * 3600), SHARE, L, 0), ("begun within 2 minutes", D, SHARE, L, 120)]
    with ProcessPoolExecutor(5) as ex:
        print("\n".join(ex.map(job, J)))
    c = cases(D); m = np.array([abs(D[x][i, 2] - D[y][j, 2]) for x, i, y, j in c])
    print(f"depths of two whales in one dive differ by a median of {np.median(m):.0f} m; hunting depths, median by whale:", {w: int(np.median(v[:, 2])) for w, v in D.items()})


if __name__ == "__main__":
    main()
