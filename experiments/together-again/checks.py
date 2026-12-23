"""The checks named in plan.md. python checks.py DIR"""
import sys
from concurrent.futures import ProcessPoolExecutor

from together_again import *

FAR = ["4400829", "4405883", "4405910", "4405922"]


def job(a):
    name, go, lo, hi, near, shift = a
    r, null, p = test(go, lo, hi, np.random.default_rng(3), 1999, near, shift)
    return f"  {name:38s} {r:3d} joint, by chance {null.mean():5.1f} ({np.percentile(null, 2.5):.0f} to {np.percentile(null, 97.5):.0f}), p {p:.4f}"


def main():
    d = load(sys.argv[1]); lo = TAGGED + 3 * HOUR
    g = lambda ws=GROUP, k=0, **o: {w: dives(*d[w], **o)[:, k] for w in ws}
    go = g(); J = [("as planned", go, lo, STOP, TOGETHER, SHIFT), ("first 3 hours", go, TAGGED, lo, TOGETHER, SHIFT)]
    J += [(f"from hour {h}", go, TAGGED + h * HOUR, STOP, TOGETHER, SHIFT) for h in (6, 12)]
    J += [(f"within {n} s", go, lo, STOP, n, SHIFT) for n in (10, 30, 120)]
    J += [("dives from 100 m", g(deep=100), lo, STOP, TOGETHER, SHIFT)] + [(f"surface at {s} m", g(surface=s), lo, STOP, TOGETHER, SHIFT) for s in (5, 20)]
    J += [(f"slides up to {m} min", go, lo, STOP, TOGETHER, 60 * m) for m in (20, 60)]
    J += [(f"only {x} and {y}", {x: go[x], y: go[y]}, lo, STOP, TOGETHER, SHIFT) for x, y in combinations(GROUP, 2)]
    J += [(f"without {w}", {k: v for k, v in go.items() if k != w}, lo, STOP, TOGETHER, SHIFT) for w in GROUP]
    J += [("arrivals instead of departures", g(k=1), lo, STOP, TOGETHER, SHIFT)]
    for w in FAR:
        t0, t1 = max(d[w][0][0], d["4405963"][0][0]) + 3 * HOUR, min(d[w][0][-1], d["4405963"][0][-1])
        J.append((f"control, 4405963 and {w}, far apart", g(["4405963", w]), t0, t1, TOGETHER, SHIFT))
    with ProcessPoolExecutor(5) as ex:
        print("\n".join(ex.map(job, J)))
    gap = np.concatenate([abs(go[x][(go[x] >= lo) & (go[x] < STOP)][:, None] - go[y][None, :]).min(1) for x, y in combinations(GROUP, 2) if y != "4405843" and x != "4405843"])
    print("three whales of the paper, time to the companion's nearest departure, count by minute 0-1, 1-2, ... 9-10:", np.histogram(gap / 60, np.arange(11))[0].tolist())


if __name__ == "__main__":
    main()
