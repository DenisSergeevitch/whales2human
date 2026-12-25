"""Chosen after the score. Who left first when two whales left within two minutes, and could clocks explain it? python after.py DIR"""
import sys

from together_again import *


def main():
    d = load(sys.argv[1]); lo = TAGGED + 3 * HOUR
    V = {w: dives(*d[w]) for w in GROUP}; rng = np.random.default_rng(6)
    edges = np.arange(-300, 301, 60)
    for k, name in ((0, "departures"), (1, "arrivals")):
        print(f"{name}: later minus earlier-listed whale, counts per minute from -5 to +5")
        for x, y in combinations(GROUP, 2):
            a = V[x][:, k]; a = a[(a >= lo) & (a < STOP)]; g = V[y][:, k][None, :] - a[:, None]
            print(f"   {x[-3:]}-{y[-3:]}", np.histogram(g, edges)[0].tolist())
    for a, b in ((0, 60), (60, 120), (120, 180), (180, 240)):
        f = lambda m: joint(go, lo, STOP, m, b) - joint(go, lo, STOP, m, a) if a else joint(go, lo, STOP, m, b)
        for k, name in ((0, "departures"), (1, "arrivals")):
            go = {w: v[:, k] for w, v in V.items()}
            r = f(None); null = np.array([f({t: rng.uniform(-SHIFT, SHIFT) for t in go}) for _ in range(1999)])
            print(f"nearest {name} {a} to {b} s apart: {r}, by chance {null.mean():.1f}, p {(1 + (null >= r).sum()) / 2000:.4f}")
    # one fixed clock error per whale up to two minutes: how many joint departures could the best set of clocks give, against the same search on slid records?
    go = {w: v[:, 0] for w, v in V.items()}; grid = np.arange(-120, 121, 30)

    def best(base):
        return max(joint(go, lo, STOP, {GROUP[0]: base[0], GROUP[1]: base[1] + p, GROUP[2]: base[2] + q, GROUP[3]: base[3] + r}, TOGETHER) for p in grid for q in grid for r in grid)
    real = best([0, 0, 0, 0]); null = [best(rng.uniform(-SHIFT, SHIFT, 4)) for _ in range(199)]
    print(f"best clocks within 2 min: {real} joint departures, the same search on slid records {np.mean(null):.1f}, p {(1 + sum(n >= real for n in null)) / 200:.3f}")


if __name__ == "__main__":
    main()
