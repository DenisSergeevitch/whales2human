"""T-1755: every reading of the four rules that the plan left open, through the planned score and through the later test that keeps the phase of the dive.

  rules.py EXPERIMENTS CLALL
air    'cut'  clicks before 15:20 on 2002-09-11 are dropped (score.py) | 'moment' dives stay whole, only seconds from 15:20 count (T-1229) | 'kept' nothing dropped
skip   'cut'  a dive across a clock skip is cut there (score.py) | 'whole' it is dropped or kept as a whole, on sw15_091a only seconds after the skip count
twice  'all'  shared clicks are looked for among all listed clicks (score.py) | 'usual' among usual clicks (T-1229)
dates  'nine' and on all nine dates (score.py) | 'seven' only on the seven whose clocks come from shared clicks (T-1229), so nothing is left out on sw02_254 and sw19_241
roll   'clock' left-out seconds move along with the rolled record (score.py) | 'first' they are taken out before rolling
"""
import math, os, sys
from itertools import combinations, product
from multiprocessing import get_context
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
sys.path.insert(0, sys.argv[1] + "/one-sonar")
import score as s, phase as ph
cs, ht = s.cs, s.ht


def usual(t):
    g = np.r_[9, np.diff(t), 9]
    return t[(g[:-1] > .2) & (g[1:] > .2)]


def build(clicks, air, skip, twice, dates):
    flat, deep = [], []
    for date, groups in ht.NEAR.items():
        gun = cs.QUIET.get(date, -np.inf)
        for number, g in enumerate(groups):
            for a, b in combinations(g, 2):
                T, dives, plain, start = {}, {}, {}, []
                for tag in (a, b):
                    t, z = clicks[tag]; o = g[tag]
                    lo, hi = cs.SPAN.get((date, number, tag), (-np.inf, np.inf)); late = s.LATE.get(tag, -np.inf)
                    keep = np.ones(len(t), bool)
                    if skip == "cut": keep &= (t >= max(lo, late)) & (t <= hi)
                    if air == "cut": keep &= t + o >= gun
                    w = cs.Whale(t[keep], z[keep])
                    ok = w.hunt if skip == "cut" else w.hunt & (w.start >= lo) & (w.end <= hi)
                    dives[tag] = [(u + o, v + o) for u, v in zip(w.start[ok], w.end[ok])]
                    T[tag] = t[keep] + o
                    plain[tag] = T[tag] if twice == "all" else usual(t[keep]) + o
                    if skip == "whole": start.append(late + o)
                if air == "moment": start.append(gun)
                first = max(start, default=-np.inf)
                both = np.unique(np.r_[cs.shared(plain[a], plain[b]), cs.shared(plain[b], plain[a])])
                if dates == "seven" and date not in cs.SHARED_CLICKS: both = both[:0]
                quiet = [[s.silent(T[k], np.arange(math.ceil(u), math.floor(v))) for u, v in dives[k]] for k in (a, b)]
                for i, (u, v) in enumerate(dives[a]):
                    for j, (u2, v2) in enumerate(dives[b]):
                        lo, hi = math.ceil(max(u, u2, first)), math.floor(min(v, v2))
                        if hi - lo < s.SHORTEST: continue
                        clear = np.ones(hi - lo, bool)
                        for x in both[(both > lo - s.BESIDE) & (both < hi + s.BESIDE)]:
                            clear[max(0, int(x - lo) - s.BESIDE):int(x - lo) + s.BESIDE + 1] = False
                        p, q = lo - math.ceil(u), lo - math.ceil(u2)
                        flat.append((date, a + b[-1], [quiet[0][i][p:p + hi - lo], quiet[1][j][q:q + hi - lo]], clear))
                        deep.append(dict(date=date, tags=(a, b), close=(v, v2), quiet=quiet, at=(i, j), clear=clear, begin=(p, q), end=(math.floor(v) - hi, math.floor(v2) - hi)))
    return flat, deep


def job(k):
    flat, deep = build(CLICKS, *k); out = []
    for roll in ("clock", "first"):
        w = flat if roll == "clock" else [(d, n, [x[c], y[c]], np.ones(c.sum(), bool)) for d, n, (x, y), c in flat]
        r = s.Test(w).run(); left = s.without(w); buzz = s.Test([q for q in w if q[0] in s.BUZZES]); b = float(np.exp(buzz.total(buzz.seen)))
        out.append((*k, roll, r["windows"], r["hours"], r["seen"], r["expected"], r["ratio"], *s.limits(r), r["high"], min(left.values()), max(left.values()), s.reading(r, left, b)))
    end = [(how, ph.test(deep, how, np.random.default_rng(s.SEED))) for how in ("start", "end")]
    return out, (k, end)


if __name__ == "__main__":
    CLICKS = {k: v for k, v in cs.read(sys.argv[2]).items() if any(k in g for gs in ht.NEAR.values() for g in gs)}
    keys = list(product(("cut", "moment", "kept"), ("cut", "whole"), ("all", "usual"), ("nine", "seven")))
    with get_context("fork").Pool(8) as p: R = p.map(job, keys, 1)
    print("planned score. air guns, clock skip, shared clicks among, on dates, rolling | stretches, hours, both silent seen, expected | ratio (95%), p high | without any one date | reading")
    for out, _ in R:
        for a, k, t, d, r, n, h, o, e, x, lo, hi, p, m, M, word in out:
            print(f"{a:6s} {k:5s} {t:5s} {d:5s} {r:5s} | {n:3d} {h:5.2f} {o:5.0f} {e:7.1f} | {x:.4f} ({lo:.3f}-{hi:.3f}) {p:.4f} | {m:.3f} to {M:.3f} | {word}")
    print("\nchance that keeps the phase of the dive (rolling plays no part)")
    for _, (k, end) in R:
        print(f"{k[0]:6s} {k[1]:5s} {k[2]:5s} {k[3]:5s} | " + " | ".join(f"from the {how}: {q['n']} stretches, {q['ratio']:.3f} ({q['lo']:.3f}-{q['hi']:.3f}), p low {q['low']:.3f} high {q['high']:.3f}, without one date {min(q['out']):.3f} to {max(q['out']):.3f}" for how, q in end))
