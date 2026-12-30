"""Does the hunting depth that one group of whales shares come back with the tide?

python -I tide_return.py FOLDER --plan   counts and made-up seas, never a true depth
python -I tide_return.py FOLDER          the score and the planned rows
FOLDER holds accessory.csv.zip and gps.csv of S-GOC. Definitions are in plan.md. The agreement is the score of T-1401, unchanged. Needs NumPy.
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent / "far-drift"), str(here.parent / "shared-layer")]
import far_drift as fd  # noqa: E402
import goc  # noqa: E402
import shared_layer as sl  # noqa: E402

TIDE = 12.4206012 * 3600  # the main tide of the moon (M2), in seconds
TIDES = tuple(k * TIDE for k in (1, 2, 3, 4))
HALVES = tuple((k - .5) * TIDE for k in (1, 2, 3, 4))
# made-up seas: (part of the common drift that is the tide, memory of the rest in seconds, hours by which the moment of the tide differs between dates)
NONE = (0, 3600, 0), (0, 10800, 0), (0, 21600, 0)
HALF = (.5, 3600, 0), (.5, 10800, 0), (.5, 3600, 1.5), (.5, 10800, 1.5)
QUARTER = (.25, 3600, 0), (.25, 10800, 0), (.25, 3600, 1.5), (.25, 10800, 1.5)
SEAS = NONE + ((.1, 3600, 0), (.1, 10800, 0)) + QUARTER + HALF + ((1, 3600, 0), (1, 10800, 0), (1, 3600, 1.5))
# set by --plan on seas 0 to 999 of each kind (power.txt) and written into plan.md before the score
TOP_NONE, LOW_HALF, LOW_QUARTER = 0.31, 0.08, -0.16


def group(folder):
    """hunts by whale and date, the matches of T-1401 for the March group under 3 km, and its whales and dates"""
    H, P = goc.whole(folder)
    L = fd.arm(H, fd.links(H, P), 0, 3, lambda a, b: a in goc.MARCH and b in goc.MARCH)
    return H, L, sorted({t for _, a, b in L for t in (a, b)})


def later(H, days, lags, own=False, least=300):
    """{(lags, a, b): matrix}. Hunt i of whale and date a is matched with hunt j of b if j, moved back by one of `lags` seconds,
    overlaps i by `least` seconds. a and b are different whales, with `own` the same whale. Both need three matched hunts."""
    out = {}
    for a in days:
        for b in days:
            if (a[0] == b[0]) == own:
                g, w = H[a], 0
                for lag in lags:
                    s = H[b][:, :2] - lag
                    w = w + (np.minimum(g[:, None, 1], s[None, :, 1]) - np.maximum(g[:, None, 0], s[None, :, 0]) >= least)
                w = (w > 0).astype(float)
                if min(w.any(0).sum(), w.any(1).sum()) >= 3:
                    out[tuple(lags), a, b] = w
    return out


def agree(M, Z):
    return sl.agree(M, {t: z[None] for t, z in Z.items()})[0] if M else np.nan


def verdict(a0, tide, half):
    share = tide / a0
    if share >= .5:
        return "THE TIDE BRINGS IT BACK" if half < tide / 2 else "IT COMES BACK, BUT NOT BY THE CLOCK OF THE TIDE"
    return "LESS THAN HALF IS THE TIDE" if share < LOW_HALF else "UNDECIDED"


def sea(H, days, q, tau, slip, rng, share=.6):
    """made-up hunting depths at the real hunt times. `share` of the variance is common to the group. Of that common part, `q` is
    a wave of 12.42 hours with a moment drawn at random, the rest a drift with memory `tau`. Each whale has its own drift with the
    same memory. With `slip`, the moment of the wave is off on each date by its own amount, drawn evenly within that many hours."""
    HK = {t: H[t] for t in days}
    rest = fd.made_up(HK, share * (1 - q) / (1 - share * q), tau, rng)
    phase = rng.uniform(0, 2 * np.pi)
    off = {d: rng.uniform(-slip, slip) * 3600 for d in sorted({t[1] for t in days})}
    return {t: np.sqrt(1 - share * q) * rest[t] + np.sqrt(2 * share * q) * np.cos(2 * np.pi * (HK[t][:, :2].mean(1) + off[t[1]]) / TIDE + phase)
            for t in days}


def ready(*a):
    global HUNTS, SAME, DAYS, BACK, MID
    HUNTS, SAME, DAYS = a
    BACK, MID = later(HUNTS, DAYS, TIDES), later(HUNTS, DAYS, HALVES)


def trial(a):
    q, tau, slip, seed = a
    rng = np.random.default_rng([int(1000 * q), tau, int(10 * slip), seed])
    Z = sea(HUNTS, DAYS, q, tau, slip, rng)
    a0, tide, half = agree(SAME, Z), agree(BACK, Z), agree(MID, Z)
    return a0, tide, half, sl.test(BACK, Z, rng, 199)[2]


def seas(ex, n=2000):
    """{kind: rows of (agreement at the same time, a tide later, half a tide later, p by turning)} for seas 0 to n - 1"""
    return {k: np.array(list(ex.map(trial, [(*k, s) for s in range(n)], chunksize=50))) for k in SEAS}


def name(k):
    q, tau, slip = k
    return "tide %-4s of the common part, memory %d h%s" % ("%.0f%%" % (100 * q), tau // 3600, ", moment off by up to %.1f h" % slip if slip else "")


def counts(H, L, days):
    print("the March group, under 3 km: %d pairs and dates, %d dates, %d matches, %d whales and dates, %d hunts" % (
        len(L), len({q[0] for q in L}), sum(w.sum() for w in L.values()), len(days), sum(len(H[t]) for t in days)))
    for label, lags in [("%d tide%s later, %.2f h" % (k, "s" * (k > 1), k * TIDE / 3600), (k * TIDE,)) for k in range(1, 7)] + [
            ("1 to 4 tides later, together", TIDES), ("half a tide off: 0.5 to 3.5 tides later", HALVES), ("24 and 48 h later", (86400, 172800))]:
        M = later(H, days, lags)
        by = Counter()
        for (_, a, b), w in M.items():
            by[str(np.datetime64(a[1], "D"))[8:] + ">" + str(np.datetime64(b[1], "D"))[8:]] += int(w.sum())
        print("%-42s %2d pairs of a whale and date, %3d matches: %s" % (label, len(M), sum(by.values()), ", ".join("%s %d" % i for i in sorted(by.items()))))
    M = later(H, days, TIDES, own=True)
    print("%-42s %2d pairs of a whale and date, %3d matches" % ("a whale and itself, 1 to 4 tides later", len(M), sum(w.sum() for w in M.values())))


def plan(H, L, days):
    print("\nMADE-UP SEAS, 2,000 of each kind. The common part is .6 of the variance. Share = agreement a tide later / agreement at the same time.")
    print("The limits come from seas 0 to 999. The rule is then tried on seas 1,000 to 1,999.")
    with ProcessPoolExecutor(6, initializer=ready, initargs=(H, L, days)) as ex:
        R = seas(ex)
    share = {k: r[:, 1] / r[:, 0] for k, r in R.items()}
    top, low, lowq = (f(np.quantile(share[k][:1000], x) for k in kinds) for f, x, kinds in ((max, .95, NONE), (min, .05, HALF), (min, .05, QUARTER)))
    print("LIMITS: 95%% of seas without a tide give a share under %+.3f. 95%% of seas where half is the tide give more than %+.3f, a quarter more than %+.3f" % (top, low, lowq))
    print("in the program, rounded away from a claim: %+.2f, %+.2f, %+.2f" % (TOP_NONE, LOW_HALF, LOW_QUARTER))
    for k, r in R.items():
        s, new = share[k], r[1000:]
        v = Counter(verdict(*x[:3]) for x in new)
        print("%-58s same time %+.2f, a tide later %+.2f, half a tide off %+.2f | share: 5%% %+.2f, middle %+.2f, 95%% %+.2f | p by turning at most .05 in %2.0f%% | rule: %s" % (
            name(k), *r[:, :3].mean(0), *np.quantile(s, [.05, .5, .95]), 100 * (r[:, 3] <= .05).mean(), ", ".join("%s %.0f%%" % (a, n / 10) for a, n in v.most_common())), flush=True)


def line(label, M, Z, rng, n=1999, of=None):
    """one row: the agreement, the mean and p of the chance of T-1401, and with `of` the share of that agreement at the same time"""
    if not M:
        return print("%-50s no pair has three matched hunts" % label)
    got, null, p = sl.test(M, Z, rng, n)
    print("%-50s %2d pairs %4d matches  %+.2f (chance %+.2f) p %.4f%s" % (
        label, len(M), sum(w.sum() for w in M.values()), got, null, p, "" if of is None else " | at the same time %+.2f, share %+.2f" % (of, got / of)), flush=True)
    return got


def score(H, L, days, rng):
    Z = {t: H[t][:, 2] for t in days}
    back, mid = later(H, days, TIDES), later(H, days, HALVES)
    print("\nTHE SCORE")
    a0, _, p0 = sl.test(L, Z, rng)
    print("agreement at the same time %+.2f, p %.4f by turning the depths round" % (a0, p0))
    tide = line("1 to 4 tides later", back, Z, rng, sl.DRAWS)
    half = line("half a tide off (0.5 to 3.5 tides later)", mid, Z, rng, sl.DRAWS)
    print("the tide brings back %.0f%% of the agreement (share %+.2f)" % (100 * tide / a0, tide / a0))
    print("By the plan:", verdict(a0, tide, half) if p0 <= .05 else "NOTHING TO EXPLAIN")
    print("less than a quarter by the made-up seas:", "yes" if tide / a0 < LOW_QUARTER else "no")

    print("\nWHERE THE MADE-UP SEAS LIE, 2,000 of each kind")
    with ProcessPoolExecutor(6, initializer=ready, initargs=(H, L, days)) as ex:
        R = seas(ex)
    for k, r in R.items():
        s = r[:, 1] / r[:, 0]
        print("%-58s share: 5%% %+.2f, middle %+.2f, 95%% %+.2f | as low as ours in %5.1f%%, as high as ours in %5.1f%%" % (
            name(k), *np.quantile(s, [.05, .5, .95]), 100 * (s <= tide / a0).mean(), 100 * (s >= tide / a0).mean()))

    print("\nPLANNED ROWS")
    for k in (1, 2, 3, 4):
        line("%d tide%s later, %.2f h" % (k, "s" * (k > 1), k * TIDE / 3600), later(H, days, (k * TIDE,)), Z, rng)
    line("odd tides, 12.42 and 37.26 h", later(H, days, (TIDE, 3 * TIDE)), Z, rng)
    line("even tides, 24.84 and 49.68 h", later(H, days, (2 * TIDE, 4 * TIDE)), Z, rng)
    line("the same clock hour, 24 and 48 h later", later(H, days, (86400, 172800)), Z, rng)
    date = lambda t: str(np.datetime64(t[1], "D"))[5:]
    for d in sorted({(date(a), date(b)) for _, a, b in back}):
        line("1 to 4 tides later, hunts of %s and of %s" % d, {q: w for q, w in back.items() if (date(q[1]), date(q[2])) == d}, Z, rng)
    for d in sorted({t[1] for t in days}):
        line("1 to 4 tides later, without %s" % np.datetime64(d, "D"), later(H, [t for t in days if t[1] != d], TIDES), Z, rng,
             of=agree({q: w for q, w in L.items() if q[0] != d}, Z))
    for w in goc.MARCH:
        line("1 to 4 tides later, without whale %s" % w, later(H, [t for t in days if t[0] != w], TIDES), Z, rng,
             of=agree({q: m for q, m in L.items() if w not in (q[1][0], q[2][0])}, Z))
    line("a whale and itself, 1 to 4 tides later", later(H, days, TIDES, own=True), Z, rng)
    line("a whale and itself, half a tide off", later(H, days, HALVES, own=True), Z, rng)
    long = sorted(t for t in H if t[0] == "4405963")
    ZL = {t: H[t][:, 2] for t in long}
    print("4405963 alone, %d dates to %s, the whale in which T-2620 found a swing of 51 m:" % (len(long), np.datetime64(long[-1][1], "D")))
    line("  itself 1 to 19 tides later", later(H, long, tuple(k * TIDE for k in range(1, 20)), own=True), ZL, rng)
    line("  itself half a tide off, 0.5 to 18.5", later(H, long, tuple((k - .5) * TIDE for k in range(1, 20)), own=True), ZL, rng)

    print("\nEVERY HOUR. Agreement of two whales with the second one taken so many hours later, no test")
    for a in range(1, 51, 10):
        print("  ".join("%2d h %+.2f" % (h, agree(later(H, days, (h * 3600,)), Z)) for h in range(a, a + 10)))


if __name__ == "__main__":
    H, L, days = group(sys.argv[1])
    counts(H, L, days)
    plan(H, L, days) if "--plan" in sys.argv else score(H, L, days, np.random.default_rng(sl.SEED))
