"""Does a whale that starts later take up the click pace of the one already heard? See newcomer-plan.md.

    python3 newcomer.py design               counts and power on the test tables, only with partners of other days
    python3 newcomer.py score development
    python3 newcomer.py score test           the planned score, once"""
import sys

import numpy as np

import lead as L

LATER = 120.0                        # s, least difference of the first moments the two whales were heard
DRAWS = 200


def cases(name):
    """Pairs of whales as in lead.py, the later one first"""
    d, out = L.load(name), []
    order = np.argsort(d["recording"], kind="stable")
    for g in np.split(order, np.flatnonzero(np.diff(np.unique(d["recording"][order], return_inverse=True)[1])) + 1):
        for x, i in enumerate(g):
            for j in g[:x]:
                if min(d["end"][i], d["end"][j]) - max(d["start"][i], d["start"][j]) >= L.TOGETHER and abs(L.turn(d["bearing"][i] - d["bearing"][j])) >= L.APART \
                        and abs(d["start"][i] - d["start"][j]) >= LATER:
                    out.append((i, j) if d["start"][i] > d["start"][j] else (j, i))
    return d, np.array(out)


def strangers(d, q, rng):
    """The same newcomers with an earlier whale of another day at the same recorder"""
    j = q[:, 1].copy()
    for s in np.unique(d["site"][q[:, 0]]):
        w = np.flatnonzero(d["site"][q[:, 0]] == s)
        j[w] = j[rng.permutation(w)]
    ok = d["station_day"][j] != d["station_day"][q[:, 0]]
    return np.c_[q[ok, 0], j[ok]]


def index(C, lags, rng=None, share=0.0):
    R = []
    for d, q in C:
        p = q if rng is None else strangers(d, q, rng)
        # terms() calls s = 1 "j is ahead", and share lets the one ahead take over. Here i is the newcomer, so it takes over with true = -1
        n, m, use = L.terms(d["z"], p, np.ones(len(p)), lags, share, -np.ones(len(p)))
        R.append((n, m, d["station_day"][p[:, 0]][use]))
    return map(np.concatenate, zip(*R))


def main(what, names):
    C = [cases(n) for n in names]
    print(", ".join(f"{n} {len(c[1])}" for n, c in zip(names, C)), "pairs with a newcomer")
    for band, lags in L.BANDS.items():
        rng = np.random.default_rng(0)
        chance = np.mean([n.sum() / m.sum() for _ in range(DRAWS) for n, m, _ in [index(C, lags, rng)]])
        print(f"{band}: partners of other days give {chance:+.3f}")
        if what == "design":
            for share in (0, .05, .1, .15, .2, .3):
                got = []
                for _ in range(DRAWS):
                    v = L.judge(*index(C, lags, rng, share), 1000)
                    got.append((v[0] - chance, v[1][0] > chance, v[1][1] < chance))
                got = np.array(got)
                print(f"  takes over {share:.2f}: {got[:, 0].mean():+.3f}, sd {got[:, 0].std():.3f}, seen {got[:, 1].mean():.1%}, the wrong way {got[:, 2].mean():.1%}")
        else:
            n, m, day = index(C, lags)
            less = lambda v: (v[0] - chance, [x - chance for x in v[1]], v[2], v[3] - chance, v[4])
            L.say("the newcomer follows, less chance", less(L.judge(n, m, day)), len(n))
            top = max(set(day), key=lambda x: m[day == x].sum())
            L.say(f"  without {top}, {m[day == top].sum() / m.sum():.0%} of the weight", less(L.judge(n[day != top], m[day != top], day[day != top])), (day != top).sum())
            for name, c in zip(names, C):
                n, m, day = index([c], lags)
                if len(set(day)) > 4:
                    L.say(f"  {name}", less(L.judge(n, m, day)), len(n))


if __name__ == "__main__":
    main(sys.argv[1], L.SETS["test" if sys.argv[1] == "design" else sys.argv[2]])
