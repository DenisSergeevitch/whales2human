"""Do whales heard at the same hour at two recorders 10 km apart click at a similar pace? See plan.md.

    python3 tenkm.py blind      false pairings and likeness inside each recorder. The true pairing is not computed
    python3 tenkm.py score      the test, once, and the readings without a vote"""
import csv
import gzip
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROCK, SHRU = HERE.parent / "deep-gulf", HERE.parent / "gulf-pace"
DAY, HOUR = 86400.0, 3600.0
PACE = 0.35, 1.4                                                   # s between clicks, both recorders
FEWEST, UNEVEN = 25, 0.045                                         # clicks of a train and its unevenness, as in T-2666
SHIFTS = [*range(-60, -3), *range(4, 61)]                          # days that do not belong together
LOCAL = 0.10                                                       # below this at most half of a full sharing (0.47), see plan.md
PAIRS = {"2018, canyon and S6, 10 km": ("dep01_s6", ("canyon2018", "rest2018")), "2019-20, canyon and S6, 10 km": ("dep04_s6", ("canyon2019",)),
         "2019-20, slope and S7, 5.5 km": ("dep04_s7", ("slope2019",))}


def stamp(s):
    return datetime.strptime(s, "%Y%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()


def trains(dep):
    """the longest train of every file: time, log of the pace, file"""
    out = {}
    for f in ("trains.csv.gz", "development-trains.csv.gz"):
        for r in csv.DictReader(gzip.open(ROCK / f, "rt")):
            n = int(r["clicks"])
            if r["recorder"] == dep and PACE[0] < float(r["pace"]) < PACE[1] and n >= FEWEST and float(r["jitter"]) <= UNEVEN and n > out.get(r["file"], (0,))[0]:
                out[r["file"]] = n, stamp(r["file"][:15]) + float(r["start"]), np.log(float(r["pace"])), r["file"]
    return sorted(v[1:] for v in out.values())


def whales(sites):
    out = []
    for s in sites:
        for r in csv.DictReader(open(SHRU / f"whales-{s}.csv")):
            if PACE[0] < float(r["interval"]) < PACE[1]:
                out.append((float(r["first"]), float(r["last"]), np.log(float(r["interval"])), (s, int(r["whale"]))))
    return sorted(out)


class Two:
    def __init__(self, dep, sites):
        T, W = trains(dep), whales(sites)
        self.t, self.file = np.array([v[0] for v in T]), [v[2] for v in T]
        self.a, self.b, self.name = np.array([w[0] for w in W]), np.array([w[1] for w in W]), [w[3] for w in W]
        self.x, self.y = (np.array(v) - np.mean(v) for v in ([v[1] for v in T], [w[2] for w in W]))

    def couples(self, near, days=0.0, but=()):
        t = self.t + days * DAY
        i, j = np.nonzero((t[:, None] > self.a[None] - near) & (t[:, None] < self.b[None] + near))
        if but:
            m = np.array([(self.file[p], self.name[q]) not in but for p, q in zip(i, j)], bool)
            i, j = i[m], j[m]
        return i, j, (t[i] // DAY).astype(int)

    def alike(self, i, j, x=None, y=None):
        """mean product over mean square, as in T-2560. A couple weighs 1 / sqrt(couples of the one x couples of the other)"""
        x, y = self.x if x is None else x, self.y if y is None else y
        w = 1 / np.sqrt(np.bincount(i, minlength=len(x))[i] * np.bincount(j, minlength=len(y))[j])
        return (w * x[i] * y[j]).sum() / np.sqrt((w * x[i] ** 2).sum() * (w * y[j] ** 2).sum()), w

    def false(self, near, without=()):
        """likeness if the days of S6 are moved by whole days: the hour of the day and slow changes stay"""
        n = len({d for d in self.couples(near)[2] if d not in without})
        out = []
        for k in SHIFTS:
            i, j, d = self.couples(near, k)
            m = ~np.isin(d, list(without))
            if len(set(d[m])) >= n / 2:
                out.append(self.alike(i[m], j[m])[0])
        return np.array(out)

    def inside(self, days):
        """S6 with itself, two files up to an hour apart, on the same days"""
        i, j = np.nonzero(np.triu(abs(self.t[:, None] - self.t[None]) < HOUR + 60, 1))
        m = np.isin((self.t[i] // DAY).astype(int), days)
        return self.alike(i[m], j[m], self.x, self.x)[0]


def runs(w, d, gap=2):
    """runs of dates: days of the heaviest, number, what they are worth"""
    D = np.unique(d)
    r = np.cumsum(np.r_[0, np.diff(D) > gap])
    q = np.bincount(r[np.searchsorted(D, d)], w)
    return set(D[r == q.argmax()].tolist()), len(q), q.sum() ** 2 / (q ** 2).sum(), q.max() / q.sum()


def same():
    """whales of the canyon heard in the same file of S6 as well"""
    return {(r["file"], (r["table"], int(r["whale"]))) for r in csv.DictReader(open(HERE / "couples.csv")) if r["one"] == "1"}


def main(what):
    for name, (dep, sites) in PAIRS.items():
        z, but = Two(dep, sites), same() if "2018," in name else set()
        for near, how in ((HOUR, "same hour"), (30.0, "same moment")):
            i, j, d = z.couples(near, 0, but)
            _, w = z.alike(i, j)
            top, n, worth, share = runs(w, d)
            if len(i) < 20:
                continue
            f = z.false(near)
            print(f"{name}, {how}: {len(i)} couples of {len(set(i))} trains and {len(set(j))} whales, {len(set(d))} days in {n} runs worth {worth:.1f}, the heaviest {share:.0%}")
            print(f"    S6 or S7 with itself {z.inside(d):+.2f}. False pairings: {len(f)}, spread {f.std():.3f}, middle {f.mean():+.3f}, 95% of them {np.percentile(f, 2.5):+.2f} to {np.percentile(f, 97.5):+.2f}")
            if "2018," in name:
                g, m = z.false(near, top), ~np.isin(d, list(top))
                print(f"    without the heaviest run ({len(set(d[m]))} days): false pairings {len(g)}, spread {g.std():.3f}, 95% below {np.percentile(g, 95):+.2f}")
            if what == "score":
                s = z.alike(i, j)[0]
                print(f"  LIKENESS {s:+.3f}, as high in {np.mean(f >= s):.1%} of false pairings")
                if "2018," in name:
                    s2 = z.alike(i[m], j[m])[0]
                    print(f"  without the heaviest run {s2:+.3f}, as high in {np.mean(g >= s2):.1%}")
                    if how == "same hour":
                        shared = s > np.percentile(f, 97.5) and s2 > np.percentile(g, 95)
                        print("  VERDICT:", "SHARED OVER 10 KM" if shared else "NOT SHARED, at most half of it" if s < LOCAL else "UNDECIDED")
                    k = z.alike(*z.couples(near)[:2])[0]
                    print(f"  with the couples that are one whale {k:+.3f}. S6 moved by days:", " ".join(f"{q:+d}: {z.alike(*z.couples(near, q)[:2])[0]:+.2f}" for q in (-3, -2, -1, 1, 2, 3)))


if __name__ == "__main__":
    main(sys.argv[1])
