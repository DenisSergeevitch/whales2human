"""Chosen after the score, to break it. after_score.py clall.txt PART, with PART windows, clocks, ends or lead"""
import sys

import numpy as np

import company_below as m

cs, part = m.cs, sys.argv[2]
clicks, rng = cs.read(sys.argv[1]), np.random.default_rng({"windows": 11, "clocks": 12, "ends": 13, "lead": 14}[part])
ALL = m.GROUPS | cs.NOMINAL
days = [m.Date(d, g, clicks) for d, g in ALL.items()]


def ends(use, lengths, low, high):
    """Hunts that ended between two moments around the companion's start, and the number expected from the whale's own hunts"""
    out = np.zeros(2)
    for day, L in zip(use, lengths):
        for t, d, age, _ in day.case:
            a, b, x = max(age + low, m.YOUNG), age + high, L[t]
            if b <= a or x[d] <= a:
                continue
            out[0] += x[d] <= b
            at = x[(x > a) & (x <= min(b, x[d]))]
            out[1] += sum(1 / (x >= v).sum() for v in at)
    return out


def windows(name, use, n=1999):
    print(name + ": hunts that ended, against the whale's own hunts still going at that age")
    W = [(-20, -10), (-10, 0), (0, 10), (10, 20), (20, 40)]
    f = lambda L: np.array([ends(use, L, 60 * a, 60 * b) for a, b in W])
    real, null = f([d.length for d in use]), np.array([f([d.dealt(rng) for d in use]) for _ in range(n)])
    gain, chance = real[:, 0] - real[:, 1], null[:, :, 0] - null[:, :, 1]
    for w, r, g, c in zip(W, real, gain, chance.T):
        print(f"   {w[0]:+d} to {w[1]:+d} min: {r[0]:3.0f} against {r[1]:5.1f}, p fewer {(1 + (c <= g + 1e-9).sum()) / (n + 1):.3f}")
    d, c = gain[2] - gain[1], chance[:, 2] - chance[:, 1]
    print(f"   10 min after less 10 min before: {d:+.1f}, p fewer after {(1 + (c <= d + 1e-9).sum()) / (n + 1):.3f}")


if part == "windows":
    windows("all dates", days)
    windows("without 2002", days[1:])
    each = [d.extra(d.length) for d in days]
    v = np.array([s / n for s, n in each])
    signs = np.array(np.meshgrid(*[[-1, 1]] * len(v))).reshape(len(v), -1)
    print(f"each date the same: {v.mean():+.2f} min, longer on {(v > 0).sum()} of {len(v)}, p by turning the sign of whole dates {(signs.T @ v >= v.sum() - 1e-9).mean():.3f}")
    print("hunts of listeners among the cases:", len({(i, t, d) for i, x in enumerate(days) for t, d, age, _ in x.case if x.length[t][d] > age + 10 and (x.length[t] > age + 10).sum() > 1}))

if part == "clocks":
    # T-1229's chance: the companion's clock moved by 10 to 120 min. The order of every whale's own hunts stays.
    real = m.mean(days, [d.length for d in days])
    begins = []
    for d, g in ALL.items():
        for n, group in enumerate(g):
            begins.append((d, n, group))
    null = []
    for _ in range(1500):
        s = k = 0
        for x, (d, g) in zip(days, ALL.items()):
            kept, x.case = x.case, []
            for n, group in enumerate(g):
                move = dict(zip(group, cs.shifts(len(group), 1, rng)[0]))
                for a in group:
                    for b in group:
                        if a == b:
                            continue
                        lo, hi = cs.SPAN.get((d, n, b), (0, np.inf))
                        la, ha = cs.SPAN.get((d, n, a), (0, np.inf))
                        st = x.start[b][(x.start[b] >= lo) & (x.start[b] <= hi)] + group[b] - group[a] + move[b] - move[a]
                        for q in st:
                            i = np.searchsorted(x.start[a], q, "right") - 1
                            if i >= 0 and la <= q <= ha and q - x.start[a][i] >= m.YOUNG:
                                x.case.append((a, i, q - x.start[a][i], b))
            e = x.extra(x.length)
            x.case = kept
            s, k = s + e[0], k + e[1]
        null.append(s / max(k, 1))
    null = np.array(null)
    print(f"companion's clock moved by 10 to 120 min: true {real:+.2f}, moved {null.mean():+.2f} ({np.percentile(null, 5):+.2f} to {np.percentile(null, 95):+.2f}), p {(1 + (null >= real).sum()) / (len(null) + 1):.3f}")

if part == "ends":
    # Could the companion's clicks on the listener's tag make its hunt look longer? Cut each hunt at its last click below a depth.
    def cut(depth):
        out = []
        for x in days:
            L = {}
            for t in x.length:
                w = cs.Whale(*clicks[t])
                tt, z = clicks[t]
                L[t] = np.array([max([v for v in tt[(tt >= s) & (tt <= s + n) & (z >= depth)][-1:] - s], default=n) for s, n in zip(x.start[t], x.length[t])])
            out.append(L)
        return out
    for depth in (200, 300):
        L, keep = cut(depth), [d.length for d in days]
        for d, l in zip(days, L):
            d.length = l
        m.tell(f"hunt ends at the last click below {depth} m", days, rng, 1999)
        m.tell("   the same, start moved -10 min", days, rng, 1999, move=-600)
        for d, l in zip(days, keep):
            d.length = l
    print("  depth of the last click, median: after a companion's start, other hunts")
    a, b = [], []
    for x in days:
        met = {(t, d) for t, d, age, _ in x.case if x.length[t][d] > age + 10}
        for t in x.length:
            tt, z = clicks[t]
            for i, (s, n) in enumerate(zip(x.start[t], x.length[t])):
                (a if (t, i) in met else b).append(z[np.searchsorted(tt, s + n)])
    print(f"   {np.nanmedian(a):.0f} m ({len(a)}), {np.nanmedian(b):.0f} m ({len(b)})")

if part == "lead":
    # The lead itself: fewer hunts end just after the companion's start than just before it.
    def contrast(name, use, minutes=10, keep=lambda age: True, n=999):
        old = [d.case for d in use]
        for d in use:
            d.case = [c for c in d.case if keep(c[2] / 60)]
        f = lambda L: np.array([ends(use, L, -60 * minutes, 0), ends(use, L, 0, 60 * minutes)])
        real, null = f([d.length for d in use]), np.array([f([d.dealt(rng) for d in use]) for _ in range(n)])
        g, c = real[:, 0] - real[:, 1], null[:, :, 0] - null[:, :, 1]
        print(f"   {name:36s} before {real[0, 0]:3.0f} against {real[0, 1]:5.1f}, after {real[1, 0]:3.0f} against {real[1, 1]:5.1f}, p fewer after {(1 + (c[:, 1] <= g[1] + 1e-9).sum()) / (n + 1):.3f}, after less before {(1 + (c[:, 1] - c[:, 0] <= g[1] - g[0] + 1e-9).sum()) / (n + 1):.3f}")
        for d, o in zip(use, old):
            d.case = o

    print("hunts that ended before and after the companion's start")
    for k in (5, 10, 15, 20):
        contrast(f"window of {k} min", days, k)
    contrast("measured clocks", days[:-2])
    contrast("Azores 2010, clocks to the minute", days[-2:])
    contrast("companion began 5 to 20 min in", days, keep=lambda a: a < 20)
    contrast("companion began over 20 min in", days, keep=lambda a: a >= 20)
    for i, d in enumerate(ALL):
        contrast("without " + d, days[:i] + days[i + 1:])
