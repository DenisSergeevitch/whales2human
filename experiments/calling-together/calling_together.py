"""Do two companions that were heard calling while both rested leave the surface together?

calling_together.py S06 retag.csv --plan   stays, exposure and power; codas of the new dates are not read
calling_together.py S06 retag.csv          the score

Prints counts only. Rules: plan.md. Needs numpy and scipy.
"""
import csv
import hashlib
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Known dates: clocks of T-1229. New dates: 133 from nine shared codas (T-1405), the rest nominal from TagOnTime.
OLD = {"sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84}, "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84},
       "sw15_090": {"a": 0, "b": 1449.72}, "sw15_091": {"a": 0, "b": 2011.47}}
NEW = {"sw14_106": {"a": 0, "b": 12898.0}, "sw14_114": {"a": 0, "b": 4286.0}, "sw15_100": {"a": 0, "b": 2751.0}, "sw16_133": {"a": 0, "b": 109.28}}
SKIP = {"sw15_091a": (6432, 11.23), "sw15_078c": (16346, 12.0)}
SURFACE, UNDER, DEEP, TOGETHER, SHORTEST = 10.0, 50.0, 200.0, 60.0, 60.0


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def common(tag, t, clocks):
    t = np.asarray(t, float)
    at, length = SKIP.get(tag, (np.inf, 0))
    return t + np.where(t > at, length, 0) + clocks[tag[:8]][tag[8]]


def load(folder, table, clocks):
    known = {n: h for h, n in (x.split() for x in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
    depth, codas = {}, {}
    for d, g in clocks.items():
        for x in g:
            f = Path(folder) / (f"{d}{x}prh13.mat" if d + x == "sw16_133b" else f"{d}{x}prh10.mat")
            assert digest(f) == known["S06/" + f.name], f.name
            m = loadmat(f, variable_names=["p", "fs"])
            depth[d + x] = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
            codas[d + x] = []
    if table:
        assert digest(table) == known["retag.csv"], "a different coda table"
        short = {"sw" + t[5:]: t for t in depth}
        with open(table, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Tag"] in short:
                    codas[short[r["Tag"]]].append(float(r["TsTo"]))
    return depth, {t: np.sort(common(t, v, clocks)) for t, v in codas.items()}


def rests(tag, p, fs, clocks):
    """Time above SURFACE after the last moment below UNDER, up to a dive below DEEP."""
    up, deep = np.flatnonzero(p < SURFACE), np.flatnonzero(np.diff((p >= DEEP).astype(int)) == 1) + 1
    k = np.searchsorted(up, deep) - 1
    leave, under = np.unique(up[k[k >= 0]] + 1), np.flatnonzero(p > UNDER)
    k = np.searchsorted(under, leave) - 1
    return [(float(common(tag, under[j] / fs, clocks)), float(common(tag, x / fs, clocks))) for j, x in zip(k, leave) if j >= 0]


def shared(depth, clocks):
    """date, the two tags, both up from, first departure, seconds until the other one left"""
    out = []
    for d, g in clocks.items():
        for x, y in combinations([d + k for k in g], 2):
            for (a0, a1), (b0, b1) in product(rests(x, *depth[x], clocks), rests(y, *depth[y], clocks)):
                if min(a1, b1) - max(a0, b0) >= SHORTEST:
                    out.append((d, (x, y), max(a0, b0), min(a1, b1), abs(a1 - b1)))
    return out


def called(codas, tags, a, b):
    return any(np.searchsorted(codas[t], b, "right") > np.searchsorted(codas[t], a, "left") for t in tags)


def matches(rows, codas, end="first"):
    """Every joint stay against every apart stay of its date, both cut to the shorter of the two."""
    M = np.full((len(rows), len(rows)), np.nan)
    for i, j in product(range(len(rows)), repeat=2):
        if i != j and rows[i][0] == rows[j][0]:
            m = min(rows[i][3] - rows[i][2], rows[j][3] - rows[j][2])
            r = rows[i]
            M[i, j] = called(codas, r[1], *((r[2], r[2] + m) if end == "first" else (r[3] - m, r[3])))
    return M


def contrast(M, y, day):
    """Mean of (coda in joint stay) - (coda in apart stay) over matches of equal length, each joint stay weighing the same."""
    d = []
    for i in np.flatnonzero(y):
        j = np.flatnonzero(~y & (day == day[i]))
        if len(j):
            d.append(np.mean(M[i, j] - M[j, i]))
    return np.mean(d) if d else np.nan


def exact(M, y, day):
    """All ways to deal the same number of joint departures out again within each date."""
    parts = []
    for d in sorted(set(day)):
        k = np.flatnonzero(day == d)
        parts.append([np.array(c, int) for c in combinations(k, int(y[k].sum()))])
    size = int(np.prod([len(p) for p in parts]))
    rng = np.random.default_rng(1)
    deals = product(*parts) if size <= 20000 else ([p[rng.integers(len(p))] for p in parts] for _ in range(20000))
    real, null = contrast(M, y, day), []
    for c in deals:
        z = np.zeros(len(y), bool)
        z[np.concatenate(c)] = True
        null.append(contrast(M, z, day))
    null = np.array(null)
    return real, np.nanmean(null), (np.sum(null >= real - 1e-12) + (size > 20000)) / (len(null) + (size > 20000)), len(null)


def fail_chance(k, joint=8, n=10):
    """Chance of no joint departure in k calling stays if the share is that of the known dates, uncertain as Beta(8.5, 2.5)."""
    a, b = joint + .5, n - joint + .5
    return float(np.prod([(b + i) / (a + b + i) for i in range(k)]))


def main():
    folder, table, plan = sys.argv[1], sys.argv[2], sys.argv[3:] == ["--plan"]
    depth, codas = load(folder, table, OLD)
    rows = shared(depth, OLD)
    y, day = np.array([r[4] < TOGETHER for r in rows]), np.array([r[0] for r in rows])
    long = np.array([r[3] - r[2] for r in rows]) / 60
    dn, cn = load(folder, None if plan else table, NEW)
    new = shared(dn, NEW)
    if plan:
        print(f"known dates: {len(rows)} shared stays, together {y.sum()}, apart {(~y).sum()}; median minutes {np.median(long[y]):.1f} and {np.median(long[~y]):.1f}")
        print(f"new dates: {len(new)} shared stays, together {sum(r[4] < TOGETHER for r in new)}; minutes {sorted(round((r[3] - r[2]) / 60, 1) for r in new)}")
        print("chance of no joint departure in k calling stays under the known share: " + ", ".join(f"k={k} {fail_chance(k):.3f}" for k in range(1, 8)))
        rng = np.random.default_rng(2)
        for x in (1, 3, 10):
            hit = []
            for _ in range(60):
                made, tags = {}, []
                for i, r in enumerate(rows):           # first coda of each made-up stay, rate .05 a minute, raised x times in joint stays
                    made[str(i)] = np.array([r[2] + 60 * rng.exponential(20 / (x if y[i] else 1))])
                    tags.append((r[0], (str(i),), *r[2:]))
                hit.append(exact(matches(tags, made), y, day)[2] <= .05)
            print(f"power of the equal-time test, calling raised x{x}: {np.mean(hit):.0%} of 60")
        return
    k = np.array([called(cn, r[1], r[2], r[3]) for r in new])
    ny = np.array([r[4] < TOGETHER for r in new])
    print(f"A. new dates: {k.sum()} of {len(new)} shared stays hold a listed coda; of these left together {(k & ny).sum()}; without a coda {(~k & ny).sum()} of {(~k).sum()}")
    print(f"   chance of that few under the known share: {fail_chance(int(k.sum())) if not (k & ny).any() else float('nan'):.4f}")
    for d in NEW:
        i = [n for n, r in enumerate(new) if r[0] == d]
        print(f"   {d}: stays {len(i)}, with a coda {k[i].sum()}, together {ny[i].sum()}, smallest gap between departures {min(new[n][4] for n in i) / 60:.0f} min")
    ko = np.array([called(codas, r[1], r[2], r[3]) for r in rows])
    print(f"B. known dates, whole stay: together {(ko & y).sum()} of {y.sum()}, apart {(ko & ~y).sum()} of {(~y).sum()}")
    for end in ("first", "last"):
        M = matches(rows, codas, end)
        r, luck, p, n = exact(M, y, day)
        print(f"   equal time, {end} minutes of both: difference {r:+.3f}, by chance {luck:+.3f}, one-sided p {p:.4f} ({n} deals)")
        for d in sorted(set(day[y])):
            q = day != d
            r, luck, p, n = exact(M[np.ix_(q, q)], y[q], day[q])
            print(f"      without {d}: {r:+.3f}, chance {luck:+.3f}, p {p:.4f}")
    # the rival by itself: does the length of the shared stay separate them as well?
    pairs = [(long[i] > long[j]) + .5 * (long[i] == long[j]) for i in np.flatnonzero(y) for j in np.flatnonzero(~y & (day == day[i]))]
    print(f"   the joint stay was the longer one in {np.mean(pairs):.0%} of {len(pairs)} same-date comparisons")
    print(f"   stays of 8 min or more: known dates together {(y & (long >= 8)).sum()} of {(long >= 8).sum()}, new dates {sum(r[4] < TOGETHER and r[3] - r[2] >= 480 for r in new)} of {sum(r[3] - r[2] >= 480 for r in new)}")


if __name__ == "__main__":
    main()
