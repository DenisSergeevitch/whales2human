"""Chosen after the score. When were the whales up together, and does it outlast the tagging? python after.py DIR"""
import sys
from concurrent.futures import ProcessPoolExecutor
from dive_in_turns import *

H = 3600


def job(a):
    name, B, t0, t1 = a
    if sum(len(b) > 0 for b in B) < 2:
        return f"{name:46s} too few bouts"
    s, null, lo, hi = test(B, np.random.default_rng(9), 1999, t0, t1)
    return f"{name:46s} {s:+6.2f}  chance {np.nanmean(null):+5.2f} ({np.nanpercentile(null, 2.5):+.2f} to {np.nanpercentile(null, 97.5):+.2f})  p two-sided {min(1, 2 * min(lo, hi)):.4f}"


def main():
    d = load(sys.argv[1]); iso = lambda x: str(np.datetime64(int(x), "s"))[5:16]
    D = {w: dives(*d[w]) for w in GROUP + FAR}
    g = lambda ws, t0, t1: [bouts(D[w], t0, t1) for w in ws]
    n = int((T1 - T0) / STEP); X = [paint(b, [0] * len(b), T0, n) for b in g(GROUP, T0, T1)]
    print("where the excess comes from: 6-hour parts of the planned score")
    six = int(6 * H / STEP)
    for k in range(0, n, six):
        Y = [x[k:k + six] for x in X]
        print("  ", iso(T0 + k * STEP), f"score {score(Y):+.2f}", "joint pair hours", round(sum(((Y[i] > 0) & (Y[j] > 0)).sum() for i in range(4) for j in range(i + 1, 4)) * STEP / H, 1))
    three = np.all([X[i] == 2 for i in (0, 1, 3)], 0); e = np.flatnonzero(np.diff(np.r_[0, three.astype(int), 0]))
    print("all three up:", ", ".join(f"{iso(T0 + a * STEP)} {(b - a) * STEP / 60:.1f} min" for a, b in zip(e[::2], e[1::2])))
    J = [(f"27 March group from hour {h}", g(GROUP, T0 + h * H, T1), T0 + h * H, T1) for h in (0, 3, 6, 9, 12, 24)]
    J += [(f"27 March group, first {h} hours", g(GROUP, T0, T0 + h * H), T0, T0 + h * H) for h in (6, 12)]
    a = 1175554800.0                                       # 2 April 23:00
    J += [("2 April, all four, km apart, to 3 April 15:00", g(FAR, a, a + 16 * H), a, a + 16 * H),
          ("2 April, 829 and 910, about 1-2 km apart", g(["4400829", "4405910"], a, a + 16 * H), a, a + 16 * H),
          ("2 April, 883 and 910, 4-15 km, first 48 hours", g(["4405883", "4405910"], a, a + 48 * H), a, a + 48 * H)]
    pair = ["4405963", "4405841"]; J.append(("963 and 841 to the end of 841, from hour 6", g(pair, T0 + 6 * H, D["4405841"][-1, 1] + 1), T0 + 6 * H, D["4405841"][-1, 1] + 1))
    with ProcessPoolExecutor(6) as x:
        for r in x.map(job, J):
            print(r)
    # how far off chance would a later link have to be to be seen: the planned simulation without the first six hours
    with ProcessPoolExecutor(3) as x:
        B = g(GROUP, T0 + 6 * H, T1)
        for (k, q), r in zip((("turns", .3), ("turns", .5), ("together", .5)), x.map(late, [(B, "turns", .3), (B, "turns", .5), (B, "together", .5)])):
            print(f"from hour 6, planted {k} {q}: called turns {r[0]:.0%}, together {r[1]:.0%}")


def late(a):
    B, k, q = a; rng = np.random.default_rng([3, int(10 * q)]); r = []
    for _ in range(100):
        _, _, lo, hi = test(simulate(B, rng, q, k), rng, 199, T0 + 6 * H, T1); r.append((lo <= .025, hi <= .025))
    return np.mean(r, 0)


if __name__ == "__main__":
    main()
