"""Three looks after the score, without a vote.

    python3 after.py power     how often the planned test finds a shared way that is only as strong as the pairs turned out
    python3 after.py common    drifts of whole tracks, as in hour.py, beside drifts over the time both whales are heard, as published
    python3 after.py tide      the strangers of the same hour, split by the lunar tide. After a remark of @solucas1 on #3007"""
import sys

import numpy as np

import hour as T

F = T.F


def power():
    d, P = T.load("inside,south")
    t = T.Test(d, P, T.strangers(d, P)).widen(d[5])
    for target in (.17, .23):
        s, rng = T.size_for("hours", target, d, t), np.random.default_rng(3)
        r = [t.score(T.made("hours", s, d, rng), 1000) for _ in range(500)]
        print(f"pairs {np.mean([x[0][0] for x in r]):+.2f}: 'more than the hour' in {np.mean([T.verdict(*x) == 'more than the hour' for x in r]):.0%} of 500 worlds")


def common(group):
    d, P = T.load(group)
    U, D, R, H, B, Z = d
    track = {}
    for name in {n for g in group.split(",") for n in T.GROUPS[g]}:
        for (rec, day), whales in F.read(T.path_of(name))[0].items():
            track.update({(day, rec, round(w[:, 1].mean(), 9)): w for w in whales})
    w = [track[D[k], R[k], round(B[k], 9)] for k in range(len(U))]
    rows = []
    for i, j in P:
        lo, hi = max(w[i][0, 0], w[j][0, 0]), min(w[i][-1, 0], w[j][-1, 0])
        p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (w[i], w[j]))
        rows.append((np.cos(np.radians(B[i] - B[j])) * Z[i] * Z[j], np.cos(np.radians(p[:, 1].mean() - q[:, 1].mean())) * F.drift(p)[0] * F.drift(q)[0]))
    x, g = np.array(rows).T, np.unique(T.aeon.weeks(D[P[:, 0]]), return_inverse=True)[1]
    n = g.max() + 1
    k = np.random.default_rng(0).multinomial(n, np.full(n, 1 / n), size=4000)
    N, M = (np.array([np.bincount(g, f(v), n) for v in x]) for f in (lambda v: v, abs))
    with np.errstate(invalid="ignore", divide="ignore"):
        s = (N @ k.T) / (M @ k.T)
    a, b = N.sum(1) / M.sum(1)
    q = np.nanpercentile(s[1] - s[0], [2.5, 97.5])
    print(f"{group:9s} {len(P):5d} pairs: whole tracks {a:+.2f}, common time {b:+.2f}, more by {b - a:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}, not widened)")


def tide(group):
    d, P = T.load(group)
    Q, moon = T.strangers(d, P), 12.4206                                              # h, the main lunar tide
    late = abs((d[3][Q[:, 2]] - d[3][Q[:, 1]] + moon / 2) % moon - moon / 2)          # h between the two in the course of that tide
    for name, q in (("all, as planned", Q), ("within 1.5 h of the same tide", Q[late <= 1.5]), ("within 1.5 h of the opposite tide", Q[late >= moon / 2 - 1.5])):
        t = T.Test(d, P, q).widen(d[5])
        v, r = t.score(d[5], 10000)
        print(f"{group:13s} {name:34s} " + "   ".join(f"{k} {a:+.2f} ({l:+.2f} to {h:+.2f})" for k, a, (l, h) in zip(("pairs", "strangers", "more by"), v, r)) + f"   {len(t.pairs)} pairs")


def far(group):
    """strangers 15 to 60 days away: at the same hour, and at any hour of the day"""
    d, P = T.load(group)
    top = T.Test(d, P, T.strangers(d, P, near=15, far=60)).widen(d[5])
    weeks = T.aeon.weeks(d[1][P[:, 0]])
    keep = ~np.isin(weeks, top.weeks[np.argsort(-top.sums(d[5])[1])[:2]])
    for name, p, clock in (("same hour", P, T.CLOCK), ("same hour, without the two heaviest weeks", P[keep], T.CLOCK), ("any hour", P, 12)):
        t = T.Test(d, p, T.strangers(d, p, near=15, far=60, clock=clock)).widen(d[5])
        v, r = t.score(d[5], 10000)
        print(f"{group:13s} 15 to 60 days away, {name:42s} " + "   ".join(f"{k} {a:+.2f} ({l:+.2f} to {h:+.2f})" for k, a, (l, h) in zip(("pairs", "strangers", "more by"), v, r)) + f"   {len(t.pairs)} pairs")


if __name__ == "__main__":
    if sys.argv[1] == "power":
        power()
    elif sys.argv[1] == "far":
        for group in ("inside", "inside,south"):
            far(group)
    elif sys.argv[1] == "tide":
        for group in ("entrance", "inside,south"):
            tide(group)
    else:
        for group in ("inside", "south", "entrance"):
            common(group)
