#!/usr/bin/env python3
"""Are there two sets of gaps, or one among rows with any gaps? The rows of gap_sets.py once more, with a broad cloud beside the lines.

  gap_cloud.py    results/gap-cloud.txt, needs no sound

A cloud is a normal curve with a level, a share and a scatter of its own, the scatter 3% or more, and the slope of the lines."""
import numba
import numpy as np

import forecast as f
import gap_sets as g


@numba.njit()
def climb(x, y, a, b, w, s, cloud, own, turns=300):
    """Expectation and maximisation from one start: levels a, slopes b, shares w and scatters s of the lines. With `cloud` the last of them is the cloud, with a scatter of its own of 3% or more. Log likelihood and answer"""
    n, m = len(y), len(a); thin = m - 1 if cloud else m; a, b, w, s = a.copy(), b.copy(), w.copy(), s.copy(); p = np.empty((n, m)); like = 0.0
    for _ in range(turns):
        like = 0.0
        for i in range(n):
            total = 0.0
            for k in range(m): p[i, k] = w[k] * np.exp(-0.5 * ((y[i] - a[k] - x[i] * b[k]) / s[k]) ** 2) / s[k] + 1e-12; total += p[i, k]
            like += np.log(total / np.sqrt(2 * np.pi))
            for k in range(m): p[i, k] /= total
        old_a, old_b = a.copy(), b.copy(); up, down, mx, my = np.zeros(m), np.zeros(m), np.zeros(m), np.zeros(m)
        for k in range(m):
            size = p[:, k].sum(); w[k] = size / n; mx[k], my[k] = (p[:, k] * x).sum() / size, (p[:, k] * y).sum() / size
            up[k], down[k] = (p[:, k] * (x - mx[k]) * (y - my[k])).sum() / s[k] ** 2, (p[:, k] * (x - mx[k]) ** 2).sum() / s[k] ** 2 + 1e-12
        b = up / down if own else np.full(m, up.sum() / down.sum()); a = my - b * mx; left, size = 0.0, 0.0
        for k in range(m):
            v = (p[:, k] * (y - a[k] - x * b[k]) ** 2).sum()
            if k < thin: left += v; size += p[:, k].sum()
            else: s[k] = max(3.0, np.sqrt(v / p[:, k].sum()))
        s[:thin] = max(0.3, np.sqrt(left / size))
        if max(np.abs(a - old_a).max(), np.abs(b - old_b).max()) < 1e-6: break
    return like, a, b, w, s


def again(q, x, y, cloud=False, own=False):
    """The fit once more from the answer q, for other rows or with slopes of their own"""
    v = climb(x, y, *q[1:], cloud, own); k = np.argsort(v[1][:-1] if cloud else v[1]); k = np.r_[k, len(k)] if cloud else k; return v[0], *(z[k] for z in v[1:])


def lines(x, y, k, cloud):
    """The best of 60 starts from the rows. With a cloud every start has it at the middle row with a fifth of the rows"""
    rng = np.random.default_rng(1); best = None
    for i in range(60):
        b = (-4.7, 0.0, -2.5, -7.5)[i % 4]; r = y - b * x; a = np.quantile(r, (np.arange(k) + 0.5) / k) if i < 4 else np.sort(rng.choice(r, k, replace=False)); s = max(1.0, r.std() / k)
        q = again((0, np.r_[a, np.median(r)], np.full(k + 1, b), np.r_[np.full(k, 0.8 / k), 0.2], np.r_[np.full(k, s), max(3.0, r.std())]) if cloud else (0, a, np.full(k, b), np.full(k, 1 / k), np.full(k, s)), x, y, cloud)
        if best is None or q[0] > best[0]: best = q
    return best


def likelihood(q, x, y):
    _, a, b, w, s = q; return np.log((w * np.exp(-0.5 * ((y[:, None] - a - x[:, None] * b) / s) ** 2) / s).sum(1) / np.sqrt(2 * np.pi) + 1e-6).sum()


def by_week(x, y, week, k, cloud):
    """How well the lines from the other weeks foretell each week: its log likelihood, 0.000001 added to that of each row"""
    q = lines(x, y, k, cloud); return q, np.array([likelihood(again(q, x[week != w], y[week != w], cloud), x[week == w], y[week == w]) for w in np.unique(week)])


def ms(level): return f"{np.exp(level / 100):.2f}"


def tell(tag, x, y, week):
    """Weeks left out with 1, 2 and 3 lines, without and with the cloud"""
    got = {(k, c): by_week(x, y, week, k, c) for c in (False, True) for k in (1, 2, 3)}; at = {c: v[1].sum() for c, v in got.items()}; gain = got[2, True][1] - got[1, True][1]
    print(f"{tag}: {len(y)} rows in {len(np.unique(week))} weeks\n  1, 2, 3 lines alone {at[1, False]:.0f} {at[2, False]:.0f} {at[3, False]:.0f}   with a cloud {at[1, True]:.0f} {at[2, True]:.0f} {at[3, True]:.0f}")
    print(f"  with a cloud 2 lines gain {at[2, True] - at[1, True]:+.0f} over 1 ({(at[2, True] - at[1, True]) / len(y):.3f} a row), in {(gain > 0).sum()} of {len(gain)} weeks: {' '.join(f'{v:+.0f}' for v in gain)}. 3 lines over 2 {at[3, True] - at[2, True]:+.0f}. 2 lines alone over 1 line and a cloud {at[2, False] - at[1, True]:+.0f}, 3 lines alone {at[3, False] - at[1, True]:+.0f}")
    _, a, b, w, s = got[2, True][0]; print(f"  2 lines and a cloud: {ms(a[0])} ms with {w[0]:.0%} of the rows, {ms(a[1])} ms with {w[1]:.0%}, {a[1] - a[0]:.1f}% apart, slope {b[0]:.1f}% per degree, scatter {s[0]:.1f}%; the cloud {ms(a[2])} ms with {w[2]:.0%}, scatter {s[2]:.1f}%")
    _, a, b, w, s = got[3, True][0]; print(f"  3 lines and a cloud: " + ", ".join(f"{ms(a[k])} ms with {w[k]:.0%}" for k in range(3)) + f"; the cloud {ms(a[3])} ms with {w[3]:.0%}")
    _, a, b, w, s = got[1, True][0]; print(f"  1 line and a cloud: {ms(a[0])} ms with {w[0]:.0%} of the rows, scatter {s[0]:.1f}%; the cloud {ms(a[1])} ms with {w[1]:.0%}, scatter {s[1]:.1f}%", flush=True)
    return got


def hollow(off, places):
    """Rows for each 1% of gap: within 1% of the shorter and of the longer place, and in the emptiest stretch of 2% between the two"""
    near = lambda m: (abs(off - m) <= 1).sum() / 2; return near(places[0]), near(places[1]), min(near(m) for m in np.arange(places[0] + 1, places[1] - 1 + 1e-9, 0.05))


def show_hollow(tag, off, places, week, rng):
    a, b, low = hollow(off, places); names = np.unique(week); part = []
    for _ in range(1000): k = np.concatenate([np.flatnonzero(week == w) for w in rng.choice(names, len(names))]); v = hollow(off[k], places); part.append(v[2] / max(min(v[:2]), 0.5))
    print(f"  {tag}: {a:.0f} at the shorter place, {b:.0f} at the longer, {low:.0f} in the emptiest 2% between, that is {low / min(a, b):.0%} of the smaller, 95% of draws of whole weeks up to {np.percentile(part, 95):.0%}")


def main():
    a, _ = g.table(g.read(g.SUMMER), f.NEW, f.summer_water(), ("07", "09")); night, x, y, week = a[:, 0], a[:, 1], a[:, 2], g.weeks(a[:, 0]); first = night - night.min()
    got = tell("July and August 2018", x, y, week); few = (first >= 20) & (first <= 23)
    for tag, k in (("without 21 to 24 July", ~few), ("July", first < 31), ("August", first >= 31)): tell(tag, x[k], y[k], week[k])
    two = got[2, True][1].sum(); print("more lines beside the cloud, all of July and August, over 2: " + ", ".join(f"{k} lines {by_week(x, y, week, k, True)[1].sum() - two:+.0f}" for k in (3, 4, 5)))
    print("the 2 lines beside the cloud, each with a slope of its own"); q = again(got[2, True][0], x, y, True, True); print("  " + ", ".join(f"{ms(m)} ms {b:+.1f}% per degree" for m, b in zip(q[1][:2], q[2])) + f", the cloud {q[2][2]:+.1f}")
    places, off = got[2, True][0][1][:2], y - got[2, True][0][2][0] * x; print(f"is there a hollow between {ms(places[0])} and {ms(places[1])} ms? Rows for each 1% of gap, carried to 11 degrees with {got[2, True][0][2][0]:.1f}% per degree"); rng = np.random.default_rng(4)
    for tag, k in (("July and August", first >= 0), ("without 21 to 24 July", ~few), ("July", first < 31), ("August", first >= 31)): show_hollow(tag, off[k], places, week[k], rng)
    for i in (0, 1):
        got_low = []
        for _ in range(400): z = np.where(rng.random(572) < rng.choice([0.25, 0.5]), places.mean() + rng.uniform(-6.5, 6.5, 572), places[i] + rng.normal(0, 1, 572)); v = hollow(z, places); got_low.append(v[2] / max(min(v[:2]), 0.5))
        print(f"  made-up rows of one set at {ms(places[i])} ms, 25 or 50% of them any gap within 6.5% of the middle, 572 rows, 400 tries: in the middle {np.median(got_low):.0%} of the smaller, at least {min(got_low):.0%}")
    water = g.after.water(f.OUT)
    for tag, n in g.SPRINGS.items(): s, _ = g.table(g.read(g.SPRING), n, water[n], ("03", "07")); tell(tag, s[:, 1], s[:, 2], g.weeks(s[:, 0]))
    print("one set made up at the longer or the shorter place, scatter 1%, among rows with any gap within 6.5% of the middle, 20 tries each: gain of 2 lines over 1, alone and with a cloud, 5, 50, 95%"); rng = np.random.default_rng(3)
    for place in (4.25, 4.60):
        for share in (0.25, 0.5):
            old, new = [], []
            for _ in range(20):
                z = np.where(rng.random(len(x)) < share, 100 * np.log(4.42) + rng.uniform(-6.5, 6.5, len(x)), 100 * np.log(place) + rng.normal(0, 1, len(x))) - 5 * x; v = {(k, c): by_week(x, z, week, k, c)[1].sum() for k in (1, 2) for c in (False, True)}; old.append(v[2, False] - v[1, False]); new.append(v[2, True] - v[1, True])
            print(f"  {place:.2f} ms, {share:.0%} any gap: alone {' '.join(f'{q:+.0f}' for q in np.percentile(old, (5, 50, 95)))}   with a cloud {' '.join(f'{q:+.0f}' for q in np.percentile(new, (5, 50, 95)))}", flush=True)
    print("why the gaps of the autumn alone would not settle it")
    old, few = [], []
    for _ in range(20): z = y + rng.normal(0, 1.5, len(y)); v = {k: by_week(x, z, week, k, True)[1].sum() for k in (1, 2)}; old.append((v[2] - v[1]) / len(y))
    print(f"  the summer with 1.5% more scatter for each row, 20 tries: with a cloud 2 lines gain {np.median(old):.3f} a row over 1 ({min(old):.3f} to {max(old):.3f}), as heard {(two - got[1, True][1].sum()) / len(y):.3f}")
    q = got[2, False][0]; off = y - q[2][0] * x; side = (np.log(q[3]) - 0.5 * ((off[:, None] - q[1]) / q[4]) ** 2).argmax(1); last = first >= 56; print("  26 to 31 August against all other nights, rows shared out between 2 lines: " + ", ".join(f"the {n} set {np.median(off[last & (side == i)]) - np.median(off[~last & (side == i)]):+.1f}% ({(last & (side == i)).sum()} rows)" for i, n in enumerate(("shorter", "longer"))))
    hit = lambda n, near: 1 - 2 * (1 - 2 * near / 13) ** n + (1 - 4 * near / 13) ** n; print("  animals with a gap at random within 6.5% of the middle: chance that both places, 4.25 and 4.60 ms, are hit by one or more, within 2% and within 0.75%: " + ", ".join(f"{n} animals {hit(n, 2.0):.0%} and {hit(n, 0.75):.0%}" for n in (3, 5, 10)))


if __name__ == "__main__": main()
