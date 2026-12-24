"""Does a descending whale open its sonar deeper or shallower when a companion is already clicking?

sonar_on.py clall.txt --plan   counts, spread and power on wrong clocks only; the true clock is never scored
sonar_on.py clall.txt          the same, then the score and its checks
sonar_on.py clall.txt --drop shared.txt   post hoc: the score without the onsets listed on two tags
                               (shared.txt: local output of check.py --rows)

Rules and thresholds: plan.md. Needs numpy.
"""
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
QUIET, SPEED, GATE, LOOK, LEAST, KERNEL = 300, 1.3, 50.0, 60, 10, 7200.0
DRAWS, SEED, MARGIN = 4000, 20261222, 1200


def hms(h, m, s=0):
    return h * 3600.0 + m * 60 + s


# Seconds to add to each tag's own time to put a date on one clock.
MEASURED = {
    "2002-09-11 Gulf": {"sw02_254a": hms(11, 9, 24), "sw02_254b": hms(10, 28, 51), "sw02_254c": hms(10, 34, 15)},
    "2003-09-10 Med": {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
    "2014-04-29 Dominica": {"sw14_119a": 0, "sw14_119b": 1870.17},
    "2015-03-02 Dominica": {"sw15_061b": 0, "sw15_061c": 3833.84},
    "2015-03-19 Dominica": {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39},
    "2015-03-31 Dominica": {"sw15_090a": 0, "sw15_090b": 1449.80},
    "2015-04-01 Dominica": {"sw15_091a": 0, "sw15_091b": 2011.47},
    "2018-05-20 Dominica": {"sw18_140a": 0, "sw18_140b": 2093.46},
    "2021-08-03 Azores": {"sw21_215a": 0, "sw21_215b": 13570.05},
}
NOMINAL = {
    "2003-06-14 Gulf": {"sw03_165a": hms(13, 35), "sw03_165b": hms(13, 38)},
    "2010-08-10 Azores": {"pm10_222a": hms(12, 20), "pm10_222b": hms(12, 36)},
    "2010-08-16 Azores": {"pm10_228a": hms(10, 16), "pm10_228b": hms(12, 6)},
}


def read(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "a different clall.txt"
    want = {t for g in (MEASURED, NOMINAL) for o in g.values() for t in o}
    rows = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            _, second, tag, depth = line.split()
            if tag.strip('"') in want:
                rows[tag.strip('"')].append((float(second), float("nan") if depth == "NA" else float(depth)))
    out = {}
    for tag, r in rows.items():
        t, z = np.array(r).T
        t, first = np.unique(t, return_index=True)
        out[tag] = t, z[first]
    return out


def openings(t, z, strict=False):
    """Time and depth of the first click of each descent, after at least QUIET seconds without a train."""
    after = np.searchsorted(t, t + 30, "right") - np.arange(len(t))
    train = after >= LEAST
    if strict:  # sustained: at least three clicks in each of the next six 10 s bins
        edge = np.stack([np.searchsorted(t, t + 10 * k) for k in range(7)], 1)
        train = np.diff(edge, axis=1).min(1) >= 3
    out, last = [], -np.inf
    for j in np.flatnonzero(train):
        if t[j] - last > QUIET:
            later = (t > t[j] + 60) & (t < t[j] + 120)
            if later.sum() >= 3 and np.nanmedian(z[later]) - z[j] >= 20:
                out.append((t[j], z[j]))
        last = max(last, t[min(len(t) - 1, j + after[j] - 1)])
    return np.array(out).reshape(-1, 2)


def clicking(t, when, shift=0):
    """At least LEAST clicks in the LOOK seconds up to `when`, with the record rotated by `shift` within its span."""
    if shift:
        when = t[0] + (when - t[0] - shift) % (t[-1] - t[0])
    return np.searchsorted(t, when, "right") - np.searchsorted(t, when - LOOK, "right") >= LEAST


def state(t, z, when):
    """For a silent companion: under water (just before its first or after its last click of a dive) or not."""
    j = np.searchsorted(t, when, "right")
    before = j > 0 and when - t[j - 1] <= max(z[j - 1], 0) / SPEED
    opens = openings(t, z)
    k = np.searchsorted(opens[:, 0], when)
    after = k < len(opens) and opens[k, 0] - when <= max(opens[k, 1], 0) / SPEED
    return "under water" if before or after else "near the surface"


def residual(v, tag, t):
    """Each dive minus the kernel mean of the same whale's other dives (2 h scale)."""
    out = np.zeros(len(v), float)
    for name in np.unique(tag):
        k = np.flatnonzero(tag == name)
        w = np.exp(-np.abs(t[k][:, None] - t[k]) / KERNEL)
        np.fill_diagonal(w, 0)
        out[k] = v[k] - w @ v[k] / w.sum(1)
    return out


class Table:
    def __init__(self, clicks, dates, strict=False, gate=GATE, speed=SPEED, drop=()):
        self.dates, self.clicks = dates, clicks
        rows = []
        for date, clock in dates.items():
            for b, ob in clock.items():
                mine = []
                for t, z in openings(*clicks[b], strict):
                    if (b, round(t, 1)) in drop:
                        continue
                    when = t - max(0.0, z - gate) / speed + ob
                    near = [a for a, oa in clock.items() if a != b
                            and clicks[a][0][0] + oa <= when <= clicks[a][0][-1] + oa]
                    if near:
                        mine.append((date, b, t + ob, z, when, near))
                if len(mine) >= 3:
                    rows += mine
        self.rows = rows
        self.date, self.tag = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
        self.t, self.y, self.when = (np.array([r[k] for r in rows], float) for k in (2, 3, 4))
        self.near = [r[5] for r in rows]
        self.ry = residual(self.y, self.tag, self.t)

    def cue(self, rng=None):
        """1 when any recorded companion is clicking. With rng: relative clocks moved, antisymmetric within a pair."""
        c = np.zeros(len(self.rows))
        for date, clock in self.dates.items():
            turn = {}
            if rng is not None:
                span = min(np.ptp(self.clicks[a][0]) for a in clock)
                while True:
                    turn = dict(zip(clock, rng.uniform(0, span, len(clock))))
                    gaps = [abs(turn[a] - turn[b]) for a in clock for b in clock if a < b]
                    if min(gaps) >= MARGIN and max(gaps) <= span - MARGIN:
                        break
            for i in np.flatnonzero(self.date == date):
                for a in self.near[i]:
                    shift = turn[a] - turn[self.tag[i]] if turn else 0
                    c[i] = max(c[i], clicking(self.clicks[a][0], self.when[i] - clock[a], shift))
        return c

    def slope(self, c, keep=slice(None)):
        rc = residual(c, self.tag, self.t)[keep]
        return rc @ self.ry[keep] / (rc @ rc) if rc @ rc > 1e-9 else np.nan


def null(table, draws=DRAWS):
    rng = np.random.default_rng(SEED)
    return np.array([table.cue(rng) for _ in range(draws)])


def report(name, table, draws, plan):
    n = len(table.rows)
    print(f"\n== {name}: {n} dives, {len(set(table.tag))} tags, {len(set(table.date))} dates")
    moved = null(table, draws)
    b0 = np.array([table.slope(c) for c in moved])
    b0 = b0[np.isfinite(b0)]
    sd, crit = b0.std(), np.quantile(np.abs(b0 - b0.mean()), .95)
    print(f"onset depth, spread around the whale's own nearby dives: SD {table.ry.std():.1f} m")
    print(f"wrong clocks: mean {b0.mean():+.1f} m, SD {sd:.1f} m, two-sided 5% limit {crit:.1f} m")
    print("power for a planted shift:", ", ".join(
        f"{d} m {np.mean(np.abs(b0 - b0.mean() + d) > crit):.0%}" for d in (10, 20, 30, 40, 50, 60)))
    if plan:
        return None
    c = table.cue()
    b = table.slope(c)
    p = (1 + np.sum(np.abs(b0 - b0.mean()) >= abs(b - b0.mean()))) / (1 + len(b0))
    print(f"TRUE CLOCK: {b:+.1f} m when a companion clicks (95% {b - b0.mean() - crit:+.1f} to {b - b0.mean() + crit:+.1f}), p = {p:.4f}")
    return c, b, p


def main():
    plan = "--plan" in sys.argv
    clicks = read(sys.argv[1])
    if "--drop" in sys.argv:
        with open(sys.argv[sys.argv.index("--drop") + 1]) as f:
            words = [line.split() for line in f if " s, onset " in line]
        drop = {(w[0], float(w[1])) for w in words}
        assert drop, "no onsets listed: make this file with check.py --rows"
        print(f"post hoc: {len(drop)} onsets with clicks listed on two tags left out")
        report("PRIMARY without them", Table(clicks, MEASURED, drop=drop), DRAWS, False)
        report("SECOND SET without them", Table(clicks, MEASURED | NOMINAL, drop=drop), 1000, False)
        return
    primary = Table(clicks, MEASURED)
    cue = primary.cue()
    print("date                 dives  companion clicking / silent (of these: under water / near the surface)")
    where = []
    for i in range(len(primary.rows)):
        states = [state(clicks[a][0] + primary.dates[primary.date[i]][a], clicks[a][1], primary.when[i]) for a in primary.near[i]]
        where.append("clicking" if cue[i] else "under water" if "under water" in states else "near the surface")
    where = np.array(where)
    for d in MEASURED:
        k = primary.date == d
        print(f"{d:20s} {k.sum():4d}  {np.sum(where[k] == 'clicking'):3d} / {np.sum(cue[k] == 0):3d} "
              f"({np.sum(where[k] == 'under water')} / {np.sum(where[k] == 'near the surface')})")
    result = report("PRIMARY, measured clocks", primary, DRAWS, plan)
    wide = Table(clicks, MEASURED | NOMINAL)
    extended = report("SECOND SET, three nominal clocks added", wide, 1000, plan)
    if plan:
        return
    c, b, _ = result
    print("\nper date (slope of the same residuals)")
    for d in MEASURED:
        k = primary.date == d
        print(f"  {d:20s} {k.sum():3d} dives  {primary.slope(c, k):+7.1f} m   without it {primary.slope(c, ~k):+6.1f} m")
    print("\nper whale (a dash: the cue never changed)")
    for w in np.unique(primary.tag):
        k = primary.tag == w
        one = primary.slope(c, k)
        print(f"  {w} {k.sum():3d} dives " + (f"{one:+7.1f} m" if np.isfinite(one) else "      -"))
    print("\nsound or movement? mean residual depth by the companion's state")
    for s in ("clicking", "under water", "near the surface"):
        k = where == s
        print(f"  {s:17s} n {k.sum():3d}  {primary.ry[k].mean():+6.1f} m (SE {primary.ry[k].std(ddof=1) / np.sqrt(k.sum()):.1f})")
    for label, args in {"sustained train": dict(strict=True), "gate 30 m": dict(gate=30.0), "gate 100 m": dict(gate=100.0),
                        "descent 1.0 m/s": dict(speed=1.0), "descent 1.6 m/s": dict(speed=1.6)}.items():
        report(f"check: {label}", Table(clicks, MEASURED, **args), 500, False)
    print("\nforecast from earlier dives only, dates held out")
    base, more = [], []
    for d in MEASURED:
        k = primary.date == d
        fit = primary.slope(c, ~k)
        for w in np.unique(primary.tag[k]):
            j = np.flatnonzero(primary.tag == w)
            for n in range(1, len(j)):
                w_ = np.exp(-(primary.t[j[n]] - primary.t[j[:n]]) / KERNEL)
                own, seen = w_ @ primary.y[j[:n]] / w_.sum(), w_ @ c[j[:n]] / w_.sum()
                base.append((d, abs(primary.y[j[n]] - own)))
                more.append(abs(primary.y[j[n]] - own - fit * (c[j[n]] - seen)))
    e0, e1, ds = np.array([x[1] for x in base]), np.array(more), np.array([x[0] for x in base])
    print(f"  {len(e0)} forecasts, mean error {e0.mean():.2f} m from own history, {e1.mean():.2f} m with the companion")
    print("  dates improved", sum(e1[ds == d].mean() < e0[ds == d].mean() for d in set(ds)), "of", len(set(ds)))
    if "--rows" in sys.argv:
        for i in range(len(primary.rows)):
            print("row", primary.date[i][:10], primary.tag[i], f"{primary.t[i]:.1f} {primary.y[i]:.1f} {int(c[i])} {where[i]} {primary.ry[i]:+.1f}")


main()
