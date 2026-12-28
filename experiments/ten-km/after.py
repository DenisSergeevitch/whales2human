"""After the score, no vote: the control with one whale at both recorders, hours apart, single days, and both seasons together

    python3 after.py"""
import csv
import gzip

import numpy as np

from tenkm import DAY, HERE, HOUR, PAIRS, ROCK, SHIFTS, SHRU, Two, same, stamp


def control():
    trains, minutes = {}, {}
    for f in ("trains.csv.gz", "development-trains.csv.gz"):
        for r in csv.DictReader(gzip.open(ROCK / f, "rt")):
            if r["recorder"] == "dep01_s6":
                trains.setdefault(r["file"], {})[float(r["start"])] = float(r["pace"])
    for s in ("canyon2018", "rest2018"):
        for r in csv.DictReader(gzip.open(SHRU / f"minutes-{s}.csv.gz", "rt")):
            minutes.setdefault((s, int(r["whale"])), []).append((float(r["time"]), float(r["interval"])))
    one, two = [], []
    for r in csv.DictReader(open(HERE / "couples.csv")):
        own = [p for t, p in trains.get(r["file"], {}).items() if abs(t - float(r["start"])) < 2]
        t = stamp(r["file"][:15]) + float(r["start"])
        there = [p for u, p in minutes[r["table"], int(r["whale"])] if abs(u - t) < 120]
        if own and there:
            (one if r["one"] == "1" else two).append(abs(np.log(own[0] / np.median(there))))
    for name, d in (("one whale at both recorders", one), ("two whales", two)):
        d = np.array(d)
        print(f"{name}: {len(d)} couples, pace differs by {100 * np.median(d):.1f}% in the middle, within 5% in {np.mean(d < 0.05):.0%}")


def between(z, lo, hi, but):
    """couples whose whales are lo to hi seconds apart"""
    i, j, d = z.couples(hi, 0, but)
    gap = np.maximum(np.maximum(z.a[j] - z.t[i], z.t[i] - z.b[j]), 0)
    m = (gap >= lo) & (gap < hi)
    return i[m], j[m], d[m]


def at_once(z):
    """two whales heard at once at the canyon, the pairs of T-2560"""
    k = {n: q for q, n in enumerate(z.name)}
    P = [((s, int(r["whale"])), (s, int(r["other"]))) for s in ("canyon2018", "rest2018") for r in csv.DictReader(open(SHRU / f"pairs-{s}.csv"))]
    i, j = np.array([(k[a], k[b]) for a, b in P if a in k and b in k]).T
    return i, j, (z.a[i] // DAY).astype(int)


def places(z, but, near):
    """10 km apart against one place, on the same days: up to an hour apart S6 with itself (two files) and the canyon with itself, at once two whales at the canyon"""
    A = z.couples(near, 0, but)
    days = np.unique(A[2])
    i, j = np.nonzero(np.triu(abs(z.t[:, None] - z.t[None]) < HOUR + 60, 1))
    S = i, j, (z.t[i] // DAY).astype(int)
    i, j = np.nonzero(np.triu((z.a[:, None] < z.b[None] + HOUR) & (z.b[:, None] > z.a[None] - HOUR), 1))
    C = i, j, (z.a[i] // DAY).astype(int)
    if near < HOUR:
        sets = [("10 km apart, same moment", A, z.x, z.y), ("two whales at the canyon at once", at_once(z), z.y, z.y)]
    else:
        sets = [("10 km apart, same hour", A, z.x, z.y), ("S6 with itself", S, z.x, z.x), ("canyon with itself", C, z.y, z.y)]

    def value(ds):
        """days drawn, some more than once: a couple counts as often as its day"""
        n = dict(zip(*np.unique(ds, return_counts=True)))
        out = []
        for _, (i, j, d), x, y in sets:
            w = 1 / np.sqrt(np.bincount(i, minlength=len(x))[i] * np.bincount(j, minlength=len(y))[j]) * np.array([n.get(k, 0) for k in d])
            out.append((w * x[i] * y[j]).sum() / np.sqrt((w * x[i] ** 2).sum() * (w * y[j] ** 2).sum()))
        return np.array([*out, out[0] - np.mean(out[1:])])

    run = np.cumsum(np.r_[0, np.diff(days) > 2])
    R = [days[run == k] for k in range(run.max() + 1)]
    rng = np.random.default_rng(1)
    full = value(days)
    B = np.array([value(np.concatenate([R[k] for k in rng.integers(len(R), size=len(R))])) for _ in range(2000)])
    J = np.array([value(np.concatenate([r for q, r in enumerate(R) if q != k])) for k in range(len(R))])
    for q, name in enumerate([*[s[0] for s in sets], "10 km less one place"]):
        print(f"{name}: {full[q]:+.2f}, runs drawn again {np.nanpercentile(B[:, q], 2.5):+.2f} to {np.nanpercentile(B[:, q], 97.5):+.2f}, without any one run {J[:, q].min():+.2f} to {J[:, q].max():+.2f}")
    print(f"    {len(R)} runs of dates, {len(days)} days")


def main():
    control()
    (dep, sites), winter = list(PAIRS.values())[:2]
    z, but = Two(dep, sites), same()
    for lo, hi in ((0, 1), (1, 3), (3, 6), (6, 12), (12, 24), (24, 48)):
        i, j, d = between(z, lo * HOUR, hi * HOUR, but)
        print(f"{lo} to {hi} hours apart: {z.alike(i, j)[0]:+.2f}, {len(i)} couples, {len(set(d))} days")
    i, j, d = z.couples(HOUR, 0, but)
    places(z, but, HOUR)
    places(z, but, 30.0)
    s = {k: z.alike(i[d != k], j[d != k])[0] for k in np.unique(d)}
    lo, hi = min(s, key=s.get), max(s, key=s.get)
    day = lambda k: np.datetime64(int(k), "D")                                          # noqa: E731
    print(f"without any one day {s[lo]:+.3f} (without {day(lo)}) to {s[hi]:+.3f} (without {day(hi)})")
    y = Two(*winter)

    def pooled(k):
        total = np.zeros(3)
        for q, b in ((z, but if k == 0 else set()), (y, set())):
            i, j, _ = q.couples(HOUR, k, b)
            if len(i) == 0:
                return np.nan
            w = q.alike(i, j)[1]
            total += (w * q.x[i] * q.y[j]).sum(), (w * q.x[i] ** 2).sum(), (w * q.y[j] ** 2).sum()
        return total[0] / np.sqrt(total[1] * total[2])

    f = np.array([pooled(k) for k in SHIFTS])
    f = f[np.isfinite(f)]
    print(f"2018 and the winter of 2019-20 together: {pooled(0):+.3f}, spread of {len(f)} false pairings {f.std():.3f}, as high in {np.mean(f >= pooled(0)):.1%}")
    # if a share c of a full sharing (+0.50) is true, how often is 0.164 or less seen, with the scatter of false pairings?
    g = z.false(HOUR)
    for c in (0.0, 0.25, 0.5, 0.75, 1.0):
        print(f"share {c:.0%} of a full sharing: {c * 0.5:+.3f} expected, +0.164 or less in {np.mean(c * 0.5 + g - g.mean() <= 0.164):.0%}")


if __name__ == "__main__":
    main()
