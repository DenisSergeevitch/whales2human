"""How much does the share of returns in returns.py hang on the sample that stands for one whale, on the sample of other whales and on the limit of "nearly equal"? Asked by @siriusfreak and
@cheack in the review of #4085. Exploratory, after the score.

    python3 returns_range.py     returns-range.txt"""
import numpy as np

import pace
from repeat import Halves
from returns import EDGES, FIRST, N, group, reckon, say

LIMITS = {.04: 1, .08: 2, .15: 3, .30: 4}


def uneven(near, days, one, a, b):
    """The line of reckon() takes a returned pair to weigh as much in the ratio as any other pair of its class. Codex asked on #4020 what a pair that weighs k times as much does.
    Here the share of returns in a class comes from the two samples alone. Likeness of other whales for k from a quarter to four"""
    n, o, q = (x[0] / x[0].sum() for x in (near, days, one))
    r = (n[:FIRST].sum() - o[:FIRST].sum()) / (q[:FIRST].sum() - o[:FIRST].sum())
    p, y, w = r * q / (r * q + (1 - r) * o), a[0] / b[0], b[0]
    for k in (.25, .5, 1, 2, 4):
        z = p * k / (p * k + 1 - p)
        X = np.column_stack([1 - z, z])
        yield k, np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ y)[0]


def main():
    T = Halves(pace.TEST)
    s, d, m = np.log(T.sp), T.d, T.week.max() + 1
    D = np.vstack([np.ones(m), pace.draws(m, 4000)])
    file = np.unique(np.char.add(d["recorder"].astype(str), d["file"].astype(str)), return_inverse=True)[1]
    follow, over = [], []
    for x in np.flatnonzero(np.bincount(file) > 1):
        k = np.flatnonzero(file == x)
        for n, a in enumerate(k):
            for b in k[:n]:
                (follow if min(d["end"][a], d["end"][b]) <= max(d["start"][a], d["start"][b]) else over).append((a, b))
    clear = (d["peak"] >= 8) & (d["peak"] >= 2 * d["second"])
    y = T.usual(T.y)
    for name, ok in (("All trains", s > 0), ("Clear spacing only", clear)):
        def count(P):
            i, j = (np.array(q) for q in P)
            k = ok[i] & ok[j]
            i, j = i[k], j[k]
            g = group(abs(T.sp[i] - T.sp[j]))
            return D @ np.array([np.bincount(T.week[i], g == c, m) for c in range(N)]).T, i, j, g
        near, i, j, g = count(T.pairs(pace.NEAR))
        others = {"5 to 30 days apart": count(T.pairs((120, 720)))[0], "1 to 3 days apart": count(T.pairs(pace.LATER))[0]}
        row, lap = count(zip(*follow)), count(zip(*over))
        one = {f"trains of one recording, one after the other ({len(row[1])} pairs)": row[0]}
        for cut in (.6, .3):
            one[f"   the same without differences of {cut} ms or more"] = row[0] * (EDGES[:-1] < cut)
        one[f"trains of one recording that overlap ({len(lap[1])} pairs)"] = lap[0]
        c = np.bincount(np.r_[i, j], minlength=len(s))
        w = 1 / np.sqrt(c[i] * c[j])
        a, b = (D @ np.array([np.bincount(T.week[i], w * v * (g == k), m) for k in range(N)]).T for v in (y[i] * y[j], (y[i] ** 2 + y[j] ** 2) / 2))
        print(f"{name}: one whale heard again among the {(g >= FIRST).sum()} pairs 0.15 ms or more apart, by the limit of 'nearly equal'")
        got, ends = [], []
        for what, o in others.items():
            print(f"  other whales read as trains {what}")
            for sample, q in one.items():
                r = [reckon(near, o, q, a, b, k) for k in LIMITS.values()]
                got += [x[3][0] for x in r[:3]]
                ends += [np.nanpercentile(x[3], 97.5) for x in r[:3]]
                print(f"    {sample:75s}" + "".join(f"  {l:.2f} ms {x[3][0]:4.0%}" for l, x in zip(LIMITS, r)) + f"   at 0.15 ms {say(r[2][3], True)}, other whales alike by {say(r[2][2])}")
        print(f"  over all choices with a limit of 0.15 ms or less: {min(got):.0%} to {max(got):.0%}")
        for sample, q in (("one after the other", row[0]), ("overlapping", lap[0])):
            print(f"  other whales alike, if a returned pair weighs k times as much as another one, one whale by trains {sample}: "
                  + ", ".join(f"k {k:g} {v:+.2f}" for k, v in uneven(near, others["5 to 30 days apart"], q, a, b)))
        A, same = a[0, FIRST:].sum() / b[0, FIRST:].sum(), a[0, :FIRST].sum() / b[0, :FIRST].sum()
        print(f"  if other whales were not alike at all, a returned one among these pairs would have to be alike by {A / max(got):+.2f} with the largest share, {max(got):.0%}, and by {A / max(ends):+.2f} with its largest upper end, {max(ends):.0%}. Pairs less than 0.15 ms apart are alike by {same:+.2f}")
        n, q = near[0] / near[0].sum(), row[0][0] / row[0][0].sum()
        top = min(n[k] / q[k] for k in range(N) if q[k] > 0)
        print(f"  with nothing assumed on other whales, trains one after the other as one whale: any share from 0 to {top:.0%} of all near pairs, 0 to {top * q[FIRST:].sum() / n[FIRST:].sum():.0%} of these")
        for least in (.3, .6, 1):
            k = EDGES[:-1] >= least
            print(f"  pairs {least} ms or more apart, no reckoning: {(g >= np.argmax(k)).sum()} pairs, alike by {say(a[:, k].sum(1) / b[:, k].sum(1))}")
    print("recorders:", ", ".join(sorted({str(x) for x in d['recorder']})))


if __name__ == "__main__":
    main()
