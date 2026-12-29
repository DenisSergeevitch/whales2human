"""How many of the pairs of T-2666 are one whale heard again, and are the others still alike in pace? After the score, no plan, from the published tables only.

    python3 returns.py           returns.txt
    python3 returns.py made      made-up pairs with a known answer, returns-made-up.txt

Trains half an hour to three hours apart are a mixture of one whale heard again and of other whales. How far apart ONE whale reads is taken from trains of one recording that
follow each other, OTHER whales from trains of one recorder 5 to 30 days apart. The surplus of nearly equal sizes then gives the share of returns, and with it the share p in each
class of size difference. A line of the likeness on p, drawn to p = 0, gives the likeness of the other whales. Whole weeks of a recorder drawn again for every range."""
import sys

import numpy as np

import pace
from repeat import Halves

EDGES = np.array([0, .04, .08, .15, .3, .6, 1, 2, 7])                        # ms between the spacings. The plan calls 0.15 or more two whales
N, FIRST = len(EDGES) - 1, 3
group = lambda g: np.clip(np.searchsorted(EDGES, g, side="right") - 1, 0, N - 1)   # noqa: E731


def reckon(near, days, one, a, b, below=FIRST):
    """rows of draws x classes -> share of returns, their share in each class, likeness of other whales, share in the planned pairs, likeness of these, of one whale with itself"""
    near, days, one = (x / x.sum(1, keepdims=True) for x in (near, days, one))
    s = [x[:, :below].sum(1) for x in (near, days, one)]
    r = (s[0] - s[1]) / (s[2] - s[1])
    with np.errstate(all="ignore"):
        p = np.clip(r[:, None] * one / near, 0, 1)
        x, y = (b * p).sum(1) / b.sum(1), a.sum(1) / b.sum(1)
        slope = ((p - x[:, None]) * (a - b * y[:, None])).sum(1) / (b * (p - x[:, None]) ** 2).sum(1)
        planned = r * one[:, FIRST:].sum(1) / near[:, FIRST:].sum(1)
        return r, p, y - slope * x, planned, a[:, FIRST:].sum(1) / b[:, FIRST:].sum(1), y + slope * (1 - x)


def say(x, share=False):
    f = "{:.0%}" if share else "{:+.2f}"
    return "{} ({} to {})".format(*(f.format(v) for v in (x[0], np.nanpercentile(x[1:], 2.5), np.nanpercentile(x[1:], 97.5))))


def main():
    T = Halves(pace.TEST)
    s, d, m = np.log(T.sp), T.d, T.week.max() + 1
    D = np.vstack([np.ones(m), pace.draws(m, 4000)])
    file = np.unique(np.char.add(d["recorder"].astype(str), d["file"].astype(str)), return_inverse=True)[1]
    follow = [(a, b) for x in np.flatnonzero(np.bincount(file) > 1) for k in [np.flatnonzero(file == x)] for n, a in enumerate(k) for b in k[:n]
              if min(d["end"][a], d["end"][b]) <= max(d["start"][a], d["start"][b])]
    P = T.pairs(pace.NEAR), T.pairs((120, 720)), tuple(np.array(follow).T), T.pairs(pace.LATER)
    paces = ("pace", T.usual(T.y)), ("size taken out", T.usual(T.y, [s, s ** 2])), ("everything taken out", T.usual(T.y, T.conditions()))
    clear = (d["peak"] >= 8) & (d["peak"] >= 2 * d["second"])
    for name, ok in (("All trains of the test", s > 0), ("Clear spacing only, peak 8 or more and twice the next", clear), ("Sure spacing only, both halves of a train within 0.05 ms", T.off <= .05)):
        Q = [(i[k], j[k]) for i, j in P for k in [ok[i] & ok[j]]]
        G = [group(abs(T.sp[i] - T.sp[j])) for i, j in Q]
        W = [D @ np.array([np.bincount(T.week[i], g == c, m) for c in range(N)]).T for (i, _), g in zip(Q, G)]
        print(f"{name}: {len(Q[0][0])} pairs 0.5 to 3.1 h apart, {len(Q[2][0])} pairs of one recording, one after the other")
        i, j = Q[0]
        c = np.bincount(np.r_[i, j], minlength=len(s))
        w = 1 / np.sqrt(c[i] * c[j])
        for n, (what, y) in enumerate(paces):
            a, b = (D @ np.array([np.bincount(T.week[i], w * v * (G[0] == k), m) for k in range(N)]).T for v in (y[i] * y[j], (y[i] ** 2 + y[j] ** 2) / 2))
            r, p, other, planned, A, own = reckon(*W[:3], a, b)
            if not n:
                print("   ms apart     near   days apart   one recording   returns among near   likeness")
                for k in range(N):
                    print(f"   {EDGES[k]:.2f} to {EDGES[k + 1]:.2f}" + "".join(f"{v[0, k] / v[0].sum():9.1%}" for v in W[:3]) + f"{p[0, k]:12.0%}{a[0, k] / b[0, k]:+16.2f}")
                print("   one whale heard again:", say(r, True), "of all near pairs,", say(planned, True), "of those 0.15 ms or more apart")
                print("      by sizes within 0.04 ms:", say(reckon(*W[:3], a, b, 1)[0], True), "and", say(reckon(*W[:3], a, b, 1)[3], True))
                h = D @ np.array([np.bincount(T.week[ok], group(T.apart[ok]) == k, m) for k in range(N)]).T
                u = reckon(W[0], W[1], h, a, b)
                v = reckon(W[0], W[3], W[2], a, b)
                print("      other whales read as trains 1 to 3 days apart:", say(v[0], True), "and", say(v[3], True))
                if name[:4] != "Sure":                                       # chosen by their halves, which then say nothing
                    print("      one whale read as in the two halves of a train:", say(u[0], True), "and", say(u[3], True))
            print(f"   {what}: pairs 0.15 ms or more apart {say(A)}, other whales {say(other)}, one whale with itself {say(own)}")
            if not n:
                print("      other whales, by sizes within 0.04 ms:", say(reckon(*W[:3], a, b, 1)[2]) + ("" if name[:4] == "Sure" else f", one whale read as in the halves of a train: {say(u[2])}") + f", other whales read as 1 to 3 days apart: {say(v[2])}")
        e, f = Q[2]
        g, y = G[2] < FIRST, paces[0][1]
        print(f"   one whale within one recording: {(y[e] * y[f])[g].sum() / ((y[e] ** 2 + y[f] ** 2)[g] / 2).sum():+.2f}")


def made(tries=500):
    rng = np.random.default_rng(5)
    days = np.array([.105, .102, .146, .171, .125, .141, .160, .052])        # as main() prints them
    one = np.array([.274, .195, .186, .179, .055, .044, .031, .035])
    days, one = days / days.sum(), one / one.sum()
    draw = lambda p, n: rng.choice(N, n, p=p)   # noqa: E731
    count = lambda k, w=None: np.bincount(k, w, N)[None].astype(float)   # noqa: E731

    def world(R, S, O, C, wide):
        kind = np.searchsorted(np.cumsum([R, C]), rng.random(7298), side="right")
        k = draw(days, len(kind))
        k[kind == 0] = draw(one, (kind == 0).sum())
        q = draw(one, (kind == 1).sum())
        k[kind == 1] = group(abs(rng.normal(0, wide, len(q)) + rng.choice([-1, 1], len(q)) * rng.uniform(EDGES[q], EDGES[q + 1])))
        c = np.where(kind == 0, S, O)
        a = rng.normal(size=len(k))
        y = c * a + np.sqrt(1 - c ** 2) * rng.normal(size=len(k))
        r, _, other, planned, A, _ = reckon(count(k), count(draw(days, 20000)), count(draw(one, 452)), count(k, a * y), count(k, (a * a + y * y) / 2))
        return r[0], planned[0], (kind[k >= FIRST] == 0).mean(), A[0], other[0]

    print(f"{tries} worlds of 7,298 pairs each. Pairs are independent here, so the scatter is smaller than in the real test")
    for name, R, S, O, C, wide in (("half are returns, and only they are alike", .55, .3, 0, 0, 0), ("the same, one whale as alike as in one recording", .55, .53, 0, 0, 0), ("half are returns, all are alike", .55, .2, .15, 0, 0),
                                   ("a third returns, a third companions 0.3 ms apart, only returns alike", .33, .4, 0, .33, .3), ("no returns, half companions 0.3 ms apart", 0, 0, .15, .5, .3), ("no returns, half companions 0.1 ms apart", 0, 0, .15, .5, .1)):
        x = np.array([world(R, S, O, C, wide) for _ in range(tries)])
        q = np.nanmedian(x, 0)
        print(f"   {name}: returns found {q[0]:.0%} (true {R:.0%}), in planned pairs {q[1]:.0%} (true {q[2]:.0%}), likeness of planned pairs {q[3]:+.2f}, of other whales "
              + (f"{q[4]:+.2f} (true {O:+.2f}, 95% of tries {np.nanpercentile(x[:, 4], 2.5):+.2f} to {np.nanpercentile(x[:, 4], 97.5):+.2f})" if q[0] > .1 else "not to be found without returns"))


if __name__ == "__main__":
    made() if sys.argv[1:] == ["made"] else main()
