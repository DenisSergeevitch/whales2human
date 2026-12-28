"""python3 after-elsewhere.py    looks after the score of elsewhere.py, no vote"""
import numpy as np

import elsewhere as E

D = E.Data()


def line(name, K, s=None, seed=20261226):
    o = E.interval(*D.sums(D.s if s is None else s, K), np.random.default_rng(seed))
    print(f"  {name:58s} {int(K.sum() // 2):6d} pairs, {o[3]:3d} encounters: {o[0]:+.3f}, widened {o[1]:+.3f} to {o[2]:+.3f}", flush=True)
    return o


if __name__ == "__main__":
    for name, places, how in E.VOTES:
        print(name)
        K = D.pairs(places, how)
        tops = [E.interval(*D.sums(D.s, K), np.random.default_rng(q))[2] for q in range(20)]
        print(f"  upper end with 20 other sets of chance numbers: {min(tops):+.3f} to {max(tops):+.3f}, below {E.LIMIT} in {sum(t < E.LIMIT for t in tops)}")
        m = D.sums(D.s, K)[0].sum(0)
        big = D.unit != m.argmax()
        line("without the heaviest encounter", K & big[:, None] & big[None])
        line("drifts over 5 degrees a minute counted as 5", K, np.clip(D.s, -5, 5))
        line("only the sense, every drift alike", K, np.sign(D.s))
        slow = abs(D.s) < 3 * D.err
        line("only drifts three times as large as their error", K & ~slow[:, None] & ~slow[None])
    print("Cape Hatteras, two deployments at a time, any hour")
    H = D.pairs("H", "any")
    names = sorted(set(D.deployment[D.place == "H"]))
    for a in range(len(names)):
        for b in range(a):
            p, q = D.deployment == names[a], D.deployment == names[b]
            line(f"{names[b]} beside {names[a]}", H & (p[:, None] & q[None] | q[:, None] & p[None]))
    print("Cape Hatteras, the usual drift there, degrees a minute, clockwise, by where the whale is")
    for lo, hi, name in ((45, 135, "east"), (135, 225, "south")):
        i = (D.place == "H") & (D.b % 360 >= lo) & (D.b % 360 < hi)
        u = np.unique(D.unit[i], return_inverse=True)[1]
        a, g = np.bincount(u, D.w[i]), np.bincount(u, D.w[i] * np.clip(D.s[i], -5, 5))
        k = np.random.default_rng(3).integers(len(a), size=(4000, len(a)))
        print(f"  {name}: {g.sum() / a.sum():+.2f} ({np.percentile(g[k].sum(1) / a[k].sum(1), 2.5):+.2f} to {np.percentile(g[k].sum(1) / a[k].sum(1), 97.5):+.2f}), usual size {np.median(abs(D.s[i])):.2f}, {i.sum()} whales")
