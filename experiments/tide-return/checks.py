"""Attacks on the result, without a vote. Parts 1 to 5 were written after the plan was pushed and before the score (commit aa6477d97).
Parts 6 and 7 were added after the score, to look at what it showed.

python -I checks.py FOLDER
FOLDER holds accessory.csv.zip and gps.csv of S-GOC. Needs NumPy.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "far-drift"), str(here.parent / "shared-layer")]
import far_drift as fd  # noqa: E402
import goc  # noqa: E402
import shared_layer as sl  # noqa: E402
import tide_return as tr  # noqa: E402

march = lambda a, b: a in goc.MARCH and b in goc.MARCH


HOURS = 1, 2, 3, 4, 6


def by_dates(M):
    """the matches of M sorted by the dates of the earlier and the later hunt"""
    out = {}
    for q, w in M.items():
        out.setdefault((q[1][1], q[2][1]), {})[q] = w
    return dict(sorted(out.items()))


def ready(*a):
    global HUNTS, SAME, DAYS, BACK, MID, LONG, PAIRS, SHORT
    HUNTS, SAME, DAYS = a
    BACK, MID = tr.later(HUNTS, DAYS, tr.TIDES), tr.later(HUNTS, DAYS, tr.HALVES)
    LONG = sorted(t for t in HUNTS if t[0] == "4405963")
    PAIRS = list(by_dates(BACK).values())
    SHORT = [tr.later(HUNTS, DAYS, (h * 3600,)) for h in HOURS]


def no_tide(a):
    """a sea without a tide: the agreement 1 to 4 tides later for each pair of dates, then at lags of 1, 2, 3, 4 and 6 hours"""
    tau, seed = a
    rng = np.random.default_rng([6, tau, seed])
    Z = tr.sea(HUNTS, DAYS, 0, tau, 0, rng)
    return [tr.agree(m, Z) for m in PAIRS + SHORT]


def other_part(a):
    """a sea of tide_return.sea with another size of the common part"""
    share, q, tau, seed = a
    rng = np.random.default_rng([int(100 * share), int(1000 * q), tau, seed])
    Z = tr.sea(HUNTS, DAYS, q, tau, 0, rng, share)
    return tr.agree(BACK, Z) / tr.agree(SAME, Z)


def two_humps(a):
    """half of the common part is a tide with two humps: a wave of 12.42 h and one of 6.21 h of the same size, each with its own moment"""
    tau, seed = a
    rng = np.random.default_rng([2, tau, seed])
    HK = {t: HUNTS[t] for t in DAYS}
    rest = fd.made_up(HK, .3 / .7, tau, rng)
    p, q = rng.uniform(0, 2 * np.pi, 2)
    Z = {t: np.sqrt(.7) * rest[t] + np.sqrt(.3) * (np.cos(2 * np.pi * h[:, :2].mean(1) / tr.TIDE + p) + np.cos(4 * np.pi * h[:, :2].mean(1) / tr.TIDE + q)) for t, h in HK.items()}
    a0, tide, half = tr.agree(SAME, Z), tr.agree(BACK, Z), tr.agree(MID, Z)
    return tide / a0, half / a0, tr.verdict(a0, tide, half)


def one_whale(a):
    """4405963 at its real hunt times on all its dates: its own drift with a standard deviation of 191 m, plus a wave of 12.42 h of `swing` metres"""
    swing, tau, seed = a
    rng = np.random.default_rng([3, int(swing), tau, seed])
    HK = {t: HUNTS[t] for t in LONG}
    own = fd.made_up(HK, 0., tau, rng)
    p = rng.uniform(0, 2 * np.pi)
    Z = {t: 191 * own[t] + swing * np.cos(2 * np.pi * h[:, :2].mean(1) / tr.TIDE + p) for t, h in HK.items()}
    return tr.agree(tr.later(HK, LONG, tuple(k * tr.TIDE for k in range(1, 20)), own=True), Z)


def main(folder):
    H, P = goc.whole(folder)
    _, L, days = tr.group(folder)
    Z = {t: h[:, 2] for t, h in H.items()}
    rng = np.random.default_rng(sl.SEED + 1)
    a0 = tr.agree(L, Z)
    back = tr.later(H, days, tr.TIDES)
    share = lambda M, of=a0: tr.agree(M, Z) / of

    print("1. IS ANY PERIOD AS GOOD? The same score with 1 to 4 periods of another length in the place of the tide")
    periods = np.arange(9.5, 16.01, .25)
    got = np.array([share(tr.later(H, days, tuple(k * p * 3600 for k in (1, 2, 3, 4)))) for p in periods])
    for a in range(0, len(periods), 9):
        print("  ".join("%5.2f h %+.2f" % x for x in zip(periods[a:a + 9], got[a:a + 9])))
    print("share at 12.42 h %+.2f. Of the %d other periods %d give at least as much, the largest %+.2f at %.2f h" % (
        share(back), len(periods), (got >= share(back) - 1e-12).sum(), got.max(), periods[got.argmax()]))

    print("\n2. OTHER WAYS TO COUNT")
    for least in (60, 1200):
        same = fd.arm(H, fd.links(H, P, least), 0, 3, march)
        d = sorted({t for _, a, b in same for t in (a, b)})
        tr.line("hunts overlap by %d min" % (least // 60), tr.later(H, d, tr.TIDES, least=least), Z, rng, of=tr.agree(same, Z))
    log = {t: np.log(z) for t, z in Z.items()}
    tr.line("log depth", back, log, rng, of=tr.agree(L, log))
    flat = {t: z - np.polyval(np.polyfit(H[t][:, 0], z, 1), H[t][:, 0]) if len(z) > 3 else z for t, z in Z.items()}
    tr.line("a straight trend out of each whale and date", back, flat, rng, of=tr.agree(L, flat))
    wide = fd.arm(H, fd.links(H, P), 0, 1e9, march)
    tr.line("no rule of distance at the same time", back, Z, rng, of=tr.agree(wide, Z))
    every = sorted(t for t in H if t[0] in goc.MARCH and t[1] <= max(x[1] for x in days) + 1)
    tr.line("all hunts of the four whales to 30 March, 1 to 6 tides", tr.later(H, every, tuple(k * tr.TIDE for k in range(1, 7))), Z, rng, of=a0)
    for h in (-2, -1, 1, 2):
        tr.line("1 to 4 tides later, all lags %+d h" % h, tr.later(H, days, tuple(x + h * 3600 for x in tr.TIDES)), Z, rng, of=a0)

    with ProcessPoolExecutor(6, initializer=ready, initargs=(H, L, days)) as ex:
        print("\n3. MADE-UP SEAS WITH ANOTHER SIZE OF THE COMMON PART, 1,000 of each kind. The plan has .6")
        for part in (.4, .8):
            for q, tau in ((0, 3600), (0, 10800), (.5, 3600), (.5, 10800)):
                s = np.array(list(ex.map(other_part, [(part, q, tau, i) for i in range(1000)], chunksize=50)))
                print("common part %.1f, tide %3.0f%% of it, memory %d h: share 5%% %+.2f, middle %+.2f, 95%% %+.2f | under +.08 in %4.1f%%, as low as ours in %4.1f%%" % (
                    part, 100 * q, tau // 3600, *np.quantile(s, [.05, .5, .95]), 100 * (s < tr.LOW_HALF).mean(), 100 * (s <= share(back)).mean()))

        print("\n4. A TIDE WITH TWO HUMPS, half of the common part, 1,000 seas of each kind")
        for tau in (3600, 10800):
            r = list(ex.map(two_humps, [(tau, i) for i in range(1000)], chunksize=50))
            s, m = np.array([x[0] for x in r]), np.array([x[1] for x in r])
            says = {v: sum(x[2] == v for x in r) / 10 for v in sorted({x[2] for x in r})}
            print("memory %d h: share 5%% %+.2f, middle %+.2f, 95%% %+.2f | half a tide off, middle %+.2f | as low as ours in %4.1f%% | rule: %s" % (
                tau // 3600, *np.quantile(s, [.05, .5, .95]), np.median(m), 100 * (s <= share(back)).mean(), ", ".join("%s %.0f%%" % x for x in says.items())))

        print("\n5. COULD THIS SCORE SEE THE SWING THAT T-2620 FOUND IN 4405963? The whale and itself 1 to 19 tides later, 1,000 made-up records of each kind")
        long = sorted(t for t in H if t[0] == "4405963")
        ours = tr.agree(tr.later(H, long, tuple(k * tr.TIDE for k in range(1, 20)), own=True), Z)
        print("ours %+.3f" % ours)
        for swing in (0, 51, 100, 150):
            for tau in (3600, 10800):
                s = np.array(list(ex.map(one_whale, [(swing, tau, i) for i in range(1000)], chunksize=50)))
                print("swing %3d m, memory %d h: 5%% %+.3f, middle %+.3f, 95%% %+.3f | at least ours in %4.1f%%" % (swing, tau // 3600, *np.quantile(s, [.05, .5, .95]), 100 * (s >= ours).mean()))

        print("\nADDED AFTER THE SCORE")
        print("6. ONE PAIR OF DATES STANDS OUT. 1 to 4 tides later by the dates of the earlier and the later hunt, beside 1,000 seas without a tide")
        pairs = by_dates(back)
        date = lambda d: str(np.datetime64(d, "D"))[8:]
        got = np.array([tr.agree(m, Z) for m in pairs.values()])
        print("ours:        " + ", ".join("%s and %s %+.2f" % (date(a), date(b), g) for (a, b), g in zip(pairs, got)))
        seas = {tau: np.array(list(ex.map(no_tide, [(tau, i) for i in range(1000)], chunksize=50))) for tau in (3600, 10800, 21600)}
        for tau, r in seas.items():
            d = r[:, :len(pairs)]
            print("memory %d h: " % (tau // 3600) + ", ".join("%s and %s %+.2f" % (date(a), date(b), m) for (a, b), m in zip(pairs, np.median(d, 0))) +
                  " in the middle | as high as ours: " + ", ".join("%.1f%%" % (100 * (d[:, i] >= got[i]).mean()) for i in range(len(pairs))) +
                  " | the highest of the five as high as our highest in %.1f%%, the lowest as low as our lowest in %.1f%%" % (
                      100 * (d.max(1) >= got.max()).mean(), 100 * (d.min(1) <= got.min()).mean()))

        print("\n7. HOW LONG DOES IT LAST? Agreement of two whales with the second one taken so many hours later, beside the same seas")
        ours = [tr.agree(tr.later(H, days, (h * 3600,)), Z) for h in HOURS]
        print("ours:        " + ", ".join("%d h %+.2f" % x for x in zip(HOURS, ours)))
        for tau, r in seas.items():
            d = r[:, len(pairs):]
            print("memory %d h: " % (tau // 3600) + ", ".join("%d h %+.2f (%+.2f to %+.2f)" % (h, *np.quantile(d[:, i], [.5, .05, .95])) for i, h in enumerate(HOURS)))


if __name__ == "__main__":
    main(sys.argv[1])
