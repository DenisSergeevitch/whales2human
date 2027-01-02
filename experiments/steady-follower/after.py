"""Made after the score, no vote: what hides the steady follower from the learner of depth, and is it hidden in the test seasons too?

    python3 after.py hide      parts of the following left out of the own past
    python3 after.py dose      how much of the gap was really closed, and followers that lose nothing when the companion falls silent
    python3 after.py same KIND straight lines: what the test seasons would have given if their whales followed, less what they gave, same days drawn
    python3 after.py strong    stronger followers
    python3 after.py draws     the planned score of the learner over 20 draws of the strangers
    python3 after.py seasons   what the test seasons would have given if their whales followed, less what they gave, over 20 draws of the strangers"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import follow as W
import learner as N
from learner import F, L

DEV, TEST = F.FILES["development"][0], F.FILES["test"][0]


def score(label, c):
    g = N.cross(c)
    print(f"  {label:58s} {L.more(c, g['true'], g['strange'])}", flush=True)


def seasons(plant, how, held, seed):
    """squared error that strangers leave and companions take away, forecast by forecast in the test seasons, each season from all others"""
    N.HELD = held
    c = N.cases("depth", DEV + TEST, plant, how, seed)
    new = np.isin(c["name"], TEST)
    out = {w: np.full(len(new), np.nan) for w in ("true", "strange")}
    for n in TEST:
        k = c["name"] == n
        tr, te = ({a: x[q] for a, x in c.items()} for q in (~k, k))
        for w in out:
            out[w][k] = L.learn(tr, te, w)
    d = {a: x[new] for a, x in c.items()}
    return d, out["true"][new], out["strange"][new]


def development(plant, how, held, seed):
    N.HELD = held
    c = N.cases("depth", DEV, plant, how, seed)
    g = N.cross(c)
    return c, g["true"], g["strange"]


def by_day(d, true, strange, days):
    w, g = F.weights(d), np.searchsorted(days, d["day"])
    return np.bincount(g, w * ((d["y"] - strange) ** 2 - (d["y"] - true) ** 2), len(days)), np.bincount(g, w * d["y"] ** 2, len(days))


if __name__ == "__main__":
    what = sys.argv[1]
    if what != "same":
        print(f"DEPTH, companions against strangers. Found in the test seasons: at most {N.FOUND['depth']}%")
    if what == "hide":
        a, b = N.cases("depth", DEV), N.cases("depth", DEV, (.2, "always"), "steady")
        score("20%, always: in the outcome and in the own depth and speed", b)
        rate = slice(4, 8)                                   # the four numbers of the own speed up or down
        c = dict(b, own=b["own"].copy(), true=b["true"].copy(), strange=b["strange"].copy())
        c["own"][:, rate] = a["own"][:, rate]
        for w in ("true", "strange"):                        # near, mean, near - own
            c[w][:, 24 + 4:24 + 8] = a[w][:, 24 + 4:24 + 8]
        score("the same, own speed as recorded", c)
    elif what == "dose":
        for how in ("steady", "full"):
            for N.HELD in (False, True):
                for plant in N.PLANTS:
                    score(f"{how}{', held' if N.HELD else ''}, {plant[0]:.0%} {plant[1]}", N.cases("depth", DEV, plant, how))
        N.HELD = False
        print("STRAIGHT LINES, closed: share of the gap left that the whale closes between the own and the foretold minutes")
        for kind in W.KINDS[:3] if len(sys.argv) < 3 else W.KINDS:
            for share in (.1, .2):
                for how in ("published", "steady", "held", "full"):
                    c = W.pairs(kind, W.DEV.get(kind, DEV), share, how)
                    w, gap = W.weight(c), c["other"] - c["own"]
                    v = W.adds(c, W.weeks_out(c))
                    extra = ""
                    if kind == "depth":
                        d, g = W.speed_weeks_out(c)
                        q = W.adds(d, g)
                        extra = f"   beside the own speed {q[0]:+.2f}% ({q[1]:+.2f} to {q[2]:+.2f})"
                    print(f"  {kind:6s} {share:.0%} {how:10s} closed {(w * gap * c['closed']).sum() / (w * gap ** 2).sum():.3f}  {W.grade(v, W.FOUND[kind]):18s} "
                          f"{v[0]:+5.1f}% ({v[1]:+.1f} to {v[2]:+.1f}){extra}", flush=True)
    elif what == "same":
        kind = sys.argv[2]
        now, drawn = W.adds(*W.from_dev(kind, 0, "recorded"), draws=True)
        print(f"{kind.upper()}, straight lines, test seasons. As recorded {now[0]:+.1f}% ({now[1]:+.1f} to {now[2]:+.1f})")
        for share in (.1, .2):
            for how in ("published", "steady", "held", "full"):
                v, d = W.adds(*W.from_dev(kind, share, how), draws=True)
                q = np.percentile(d - drawn, [2.5, 97.5])
                print(f"  {how:10s} {share:.0%}  {v[0]:+5.1f}% ({v[1]:+.1f} to {v[2]:+.1f})  less as recorded {v[0] - now[0]:+.1f} ({q[0]:+.1f} to {q[1]:+.1f})", flush=True)
    elif what == "strong":
        for share in (.4, .6, .8):
            score(f"{share:.0%}, always", N.cases("depth", DEV, (share, "always"), "steady"))
    else:
        worlds = [(None, "steady", False), *[(p, *w) for w in (("published", False), ("steady", False), ("full", True)) for p in N.PLANTS]]
        with ProcessPoolExecutor(6) as pool:
            jobs = {(w, n): pool.submit(development if what == "draws" else seasons, *w, n) for w in worlds for n in range(2, 22)}
            got = {k: j.result() for k, j in jobs.items()}
        days = np.unique(np.concatenate([g[0]["day"] for g in got.values()]))    # a draw can leave out a day
        r = np.random.default_rng(0).integers(len(days), size=(4000, len(days)))
        sums = {w: [by_day(*got[w, n], days) for n in range(2, 22)] for w in worlds}
        for w in worlds:
            one = np.array([100 * d.sum() / n.sum() for d, n in sums[w]])
            d, n = (np.mean([s[q] for s in sums[w]], 0) for q in (0, 1))
            z, e = (np.mean([s[q] for s in sums[worlds[0]]], 0) for q in (0, 1))
            v, u = 100 * d[r].sum(1) / n[r].sum(1), 100 * z[r].sum(1) / e[r].sum(1)
            a, b = np.percentile(v, [2.5, 97.5]), np.percentile(v - u, [2.5, 97.5])
            name = "as recorded" if w[0] is None else f"{w[1]}{', held' if w[2] else ''}, {w[0][0]:.0%} of the gap, {w[0][1]}"
            print(f"  {name:40s} mean of 20 draws {100 * d.sum() / n.sum():+.2f}% ({a[0]:+.2f} to {a[1]:+.2f}), single draws {one.min():+.2f} to {one.max():+.2f}"
                  + ("" if w[0] is None else f"; less as recorded {100 * (d.sum() / n.sum() - z.sum() / e.sum()):+.2f} ({b[0]:+.2f} to {b[1]:+.2f})"), flush=True)
