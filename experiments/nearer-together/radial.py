"""How fast does each whale come nearer or go away? From the echoes of its clicks alone, no bearing is used.

    python3 radial.py made-up            whales whose movement we know, sent through our own ray model
    python3 radial.py whales OUT.csv     every whale with a distance in table/distances.csv

A click reaches a recorder on the sea floor straight and, later, off the surface and the floor. When the whale goes away these delays shrink in a way that only its distance,
its depth and the water decide. The arrivals of each minute are by @lemonleks (table/README.md). For each whale we look for the straight way, away at v m/s and down at w m/s,
that explains the arrivals of all its minutes best."""
import csv
import functools
import gzip
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLE = HERE / "table"
ANGLES = np.radians(np.r_[np.arange(0.05, 12, 0.03), np.arange(12, 60, 0.1)])          # at the floor, over the horizon
NODES = np.array([10, 50, 100, 200, 250.0])                                             # m, sensors of buoy M01
WIDE, STEP = 0.30, 0.01                                                                 # log distance: how far around the distance of the table, and in which steps
DOWN = 10.0                                                                             # m, steps of whale depth
MS, SHARE, DEGREES, LOST = 1.0, 0.004, 2.0, 9.0                                         # error of a delay (ms, and share of it), of a steepness, and the most that one arrival may cost
SPEEDS, DIVES, FASTEST = np.arange(-2.5, 2.51, 0.1), np.arange(-0.6, 0.61, 0.15), 2.5
LEAST = 3                                                                               # minutes


def sound(t, s, z):
    """Mackenzie 1981, m/s"""
    return (1448.96 + 4.591 * t - 5.304e-2 * t ** 2 + 2.374e-4 * t ** 3 + 1.340 * (s - 35) + 1.630e-2 * z + 1.675e-7 * z ** 2 - 1.025e-2 * t * (s - 35) - 7.139e-13 * t * z ** 3)


@functools.cache
def months():
    """speed of sound at the sensors of the buoy, month by month, and beside each recorder on the floor"""
    v = defaultdict(list)
    for r in list(csv.DictReader(gzip.open(TABLE / "M01.csv.gz", "rt")))[1:]:
        if float(r["depth"]) in NODES and r["temperature"] not in ("", "NaN") and r["salinity"] not in ("", "NaN"):
            z = float(r["depth"])
            v[r["time"][:4] + r["time"][5:7], z].append(sound(float(r["temperature"]), float(r["salinity"]), z))
    floor = {(r["recorder"], r["month"]): float(r["c"]) for r in csv.DictReader(open(TABLE / "deep.csv"))}
    return {k: float(np.mean(x)) for k, x in v.items()}, floor


def water(recorder, month, depth):
    """speed of sound at every metre. A month without a sensor gets the same month of other years, the deep water is put to what was measured beside the recorder"""
    v, floor = months()
    c = []
    for z in NODES:
        x = v.get((month, z)) or np.mean([y for (m, q), y in v.items() if q == z and m[4:] == month[4:]] or [y for (m, q), y in v.items() if q == z])
        c.append(float(x))
    z = np.arange(0, depth + 0.5)
    c = np.interp(z, NODES, c)
    if (recorder, month) in floor:
        c += (floor[recorder, month] - c[-1]) * np.clip((z - 50) / (depth - 50), 0, 1)
    return c


def rays(c):
    """for each angle at the floor: distance and time from the floor up to each metre, and up to the top (the surface or where the sound turns back). Layers of steady gradient"""
    p = np.cos(ANGLES)[:, None] / c[-1]
    s = p * c
    q = np.sqrt(np.maximum(1 - s ** 2, 0))
    lo, hi, qa, qb = c[:-1], c[1:], q[:, :-1], q[:, 1:]
    g = hi - lo
    g = np.where(abs(g) < 1e-4, 1e-4, g)
    with np.errstate(all="ignore"):
        end = np.sqrt(np.maximum(1 - (p * (lo + g)) ** 2, 0))
        x = (qa - end) / (p * g)
        t = np.log((lo + g) * (1 + qa) / (lo * (1 + end))) / g
        turned = s[:, :-1] >= 1                                                         # the upper edge lies above the turning point
        x = np.where(turned, qb / (p * abs(g)), x)
        t = np.where(turned, np.log((1 + qb) / (p * hi)) / abs(g), t)
    beyond = np.cumsum((s >= 1)[:, ::-1], 1)[:, ::-1] > 0                               # this depth is not reached
    use = ~beyond[:, 1:]
    up = lambda a: np.c_[np.cumsum(np.where(use, a, 0)[:, ::-1], 1)[:, ::-1], np.zeros(len(a))]
    X, T = up(x), up(t)
    return np.where(beyond, np.nan, X), np.where(beyond, np.nan, T), X[:, 0], T[:, 0]


def paths(c, far, deep, most=9, room=18):
    """delays (s, from an arbitrary zero) and steepness (degrees) of the paths from each distance and depth, in the order in which they come"""
    X, T, top, whole = rays(c)
    out = np.full((len(far), len(deep), room, 2), np.nan)
    for j, z in enumerate(deep):
        i, found = int(round(z)), [[] for _ in far]
        if np.isfinite(X[0, i]):
            for k in np.flatnonzero(far > X[0, i]):                                      # beyond the last clear path sound runs along the floor
                found[k].append((T[0, i] + (far[k] - X[0, i]) / c[-1], 0.0))
        for n in range(most):
            for x, t in ((X[:, i] + 2 * n * top, T[:, i] + 2 * n * whole), (2 * (n + 1) * top - X[:, i], 2 * (n + 1) * whole - T[:, i])):
                d = x[:, None] - far[None]
                a, k = np.nonzero((d[:-1] * d[1:] < 0) & (abs(d[:-1] - d[1:]) < 0.4 * far))
                w = d[a, k] / (d[a, k] - d[a + 1, k])
                angle = ANGLES[a] + w * (ANGLES[a + 1] - ANGLES[a])
                late = t[a] - np.cos(ANGLES[a]) / c[-1] * d[a, k]                          # along a front dt = p dx
                for b, s, h in zip(k, late, np.degrees(angle)):
                    found[b].append((s, h))
        for k, f in enumerate(found):
            if f:                                                                        # a whale above the layer that turns sound back may have no path at all
                f = sorted(f)[:room]
                out[k, j, :len(f)] = f
    return out


@functools.cache
def grid(recorder, month, depth, step):
    """distances in steps of 1%, 40 to a block, so that whales near each other share the work"""
    far = np.exp(np.arange(step, step + 101) * STEP)
    deep = np.arange(5, depth - 3, DOWN)
    return far, deep, paths(water(recorder, month, depth), far, deep)


def click(rows):
    """ms after the click and steepness of what follows it: the click is the arrival with the strongest rise near 0"""
    r = np.asarray(rows, float)
    me = np.flatnonzero((abs(r[:, 0]) <= 45) & (r[:, 3] > 0.08) & np.isfinite(r[:, 2]))
    if not len(me):
        return None
    me = me[r[me, 2].argmax()]
    late = r[:, 0] - r[me, 0]
    keep = (np.arange(len(r)) != me) & (r[:, 1] > -8) & (abs(late) >= 5) & ~((abs(late) < 16) & (abs(r[:, 1] - r[me, 1]) < 2.5))
    return np.c_[late, r[:, 1]][keep] if keep.any() else None


def cost(seen, table):
    """for each distance and depth: how badly the paths explain the arrivals of a minute. The click itself may have come by any of the first three"""
    best = np.full(table.shape[:2], np.inf)
    for ref in range(3):
        t = 1000 * (table[..., 0] - table[..., ref, None, 0])
        total = np.zeros(table.shape[:2])
        for late, steep in seen:
            low = np.clip(10 - table[..., 1], 0, 5)                                      # level paths seem lower than they are
            off = np.maximum(steep - table[..., 1], np.maximum(table[..., 1] - low - steep, 0))
            e = ((late - t) / (MS + SHARE * abs(late))) ** 2 + (off / DEGREES) ** 2
            total += np.minimum(np.nanmin(np.where(np.isfinite(e), e, np.inf), -1), LOST)
        total[~np.isfinite(table[..., ref, 0])] = np.inf
        best = np.minimum(best, total)
    return best


def way(minutes, seen, recorder, month, depth, distance):
    """speed away from the recorder and its error, speed down, distance in the middle, arrivals used"""
    block = int(np.floor((np.log(distance) - 0.5) / STEP / 20 + 0.5)) * 20
    far, deep, table = grid(recorder, month, depth, block)
    ok = abs(np.log(far / distance)) <= WIDE
    far, table = far[ok], table[ok]
    at = (np.array(minutes, float) - np.mean(minutes)) * 60
    fits = np.array([cost(s, table) for s in seen])
    fits = np.where(np.isfinite(fits), fits, LOST * 12)
    lf, mid = np.log(far), far[abs(np.log(far / distance)) <= WIDE - 0.12]
    total = np.full((len(mid), len(deep), len(SPEEDS), len(DIVES)), 0.0)
    for f, t in zip(fits, at):
        r = np.maximum(mid[:, None] + SPEEDS * t, 50)
        a = np.clip((np.log(r) - lf[0]) / STEP, 0, len(far) - 1.001)
        z = np.clip((deep[:, None] + DIVES * t - deep[0]) / DOWN, 0, len(deep) - 1.001)
        i, u, j, v = a.astype(int)[:, None, :, None], (a % 1)[:, None, :, None], z.astype(int)[None, :, None, :], (z % 1)[None, :, None, :]
        total += (1 - u) * ((1 - v) * f[i, j] + v * f[i, j + 1]) + u * ((1 - v) * f[i + 1, j] + v * f[i + 1, j + 1])
    share = np.exp(-(total - total.min()) / 2) * np.exp(-0.5 * (DIVES / 0.3) ** 2)
    share /= share.sum()
    by, dive, dist = share.sum((0, 1, 3)), share.sum((0, 1, 2)), share.sum((1, 2, 3))
    v = float(SPEEDS @ by)
    return v, float(np.sqrt((SPEEDS - v) ** 2 @ by)), float(DIVES @ dive), float(mid @ dist), sum(map(len, seen)), float(total.min() / len(seen))


@functools.cache
def depths():
    return {r["recorder"]: int(r["depth_m"]) for r in csv.DictReader(open(TABLE / "recorders.csv"))}


def load():
    rows = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(gzip.open(TABLE / "arrivals.csv.gz", "rt")):
        rows[r["recorder"], r["recording"], int(r["whale"])][int(r["minute"])].append([float(r[k] or "nan") for k in ("ms", "steepness", "rise", "agreement")])
    return rows


def one(job):
    key, distance, minutes = job
    seen = [(m, s) for m, x in sorted(minutes.items()) if (s := click(x)) is not None]
    if len(seen) < LEAST:
        return None
    r = way([m for m, _ in seen], [s for _, s in seen], key[0], key[1][:6], depths()[key[0]], distance)
    half = [way([m for m, _ in p], [s for _, s in p], key[0], key[1][:6], depths()[key[0]], distance)[:2] if len(p) >= LEAST else (np.nan, np.nan) for p in (seen[::2], seen[1::2])]
    return (*key, len(seen), *r, *half[0], *half[1])


def whales(out):
    rows = load()
    jobs = [((r["recorder"], r["recording"], int(r["whale"])), float(r["distance"]), dict(rows[r["recorder"], r["recording"], int(r["whale"])]))
            for r in csv.DictReader(open(TABLE / "distances.csv")) if r["distance"]]
    jobs.sort(key=lambda j: (j[0][0], j[0][1][:6], j[1]))
    with Pool(4) as pool, open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder recording whale minutes away away_error down distance arrivals cost odd odd_error even even_error".split())
        got = sorted(r for r in pool.imap(one, jobs, chunksize=40) if r)
        w.writerows([x if not isinstance(x, float) else f"{x:.0f}" if i == 7 else f"{x:.3f}" for i, x in enumerate(r)] for r in got)
    print(len(jobs), "whales with a distance,", len(got), "with three minutes of echoes and more")


def invent(job):
    """a whale with a known way. Water of the month, arrivals as often lost, as stray and as rough as we take them to be, and the distance of the table wrong by a tenth"""
    seed, heard, stray = job
    rng = np.random.default_rng(seed)
    recorder, month = [("AEON4-504", "202204"), ("AEON4-504", "202207"), ("AEON2-507", "202409"), ("AEON4JOB-929", "202306")][seed % 4]
    depth, n = depths()[recorder], int(rng.integers(4, 9))
    r0, v, z0, w = float(np.exp(rng.uniform(np.log(1000), np.log(12000)))), float(rng.uniform(-1.5, 1.5)), float(rng.uniform(60, depth - 15)), float(rng.normal(0, 0.15))
    at = (np.arange(n) - (n - 1) / 2) * 60
    c, seen = water(recorder, month, depth) + rng.normal(0, 1.0) * np.linspace(1, 0, depth + 1), []
    for t in at:
        p = paths(c, np.array([r0 + v * t]), np.array([np.clip(z0 + w * t, 5, depth - 5)]))[0, 0]
        p = p[np.isfinite(p[:, 0])]
        s = np.c_[1000 * (p[1:, 0] - p[0, 0]), p[1:, 1]]
        s = s[(s[:, 0] > 5) & (s[:, 0] < 440) & (rng.random(len(s)) < heard)]
        s += np.c_[rng.normal(0, 1.2, len(s)), rng.normal(0, 1.5, len(s))]
        s = np.round(np.r_[s, np.c_[rng.uniform(5, 300, 9), rng.uniform(0, 40, 9)][:rng.poisson(stray)]])
        if len(s):
            seen.append((t / 60, s))
    if len(seen) < LEAST:
        return None
    return r0, v, *way([a for a, _ in seen], [b for _, b in seen], recorder, month, depth, r0 * float(np.exp(rng.normal(0, 0.1))))[:2]


def made_up(n, heard, stray):
    with Pool(4) as pool:
        x = np.array([r for r in pool.imap(invent, [(k, heard, stray) for k in range(n)], chunksize=10) if r])
    print(f"made-up whales, {heard:.0%} of the echoes heard and {stray} stray ones a minute: distance, how many, median error m/s, error that the program gives itself, inside twice that error, slope of found on true"
          " speed, slope on true speed times what together.py expects")
    for lo, hi in ((1, 3), (3, 5), (5, 8), (8, 12)):
        k = (x[:, 0] >= lo * 1000) & (x[:, 0] < hi * 1000)
        e, w, rho = x[k, 2] - x[k, 1], 1 / (0.25 + x[k, 3] ** 2), np.maximum(1 - x[k, 3] ** 2 / (FASTEST ** 2 / 3), 1e-4)
        print(f"  {lo} to {hi} km {k.sum():4d}  {np.median(abs(e)):.2f}  {np.median(x[k, 3]):.2f}  {np.mean(abs(e) < 2 * np.hypot(x[k, 3], 0.03)):.0%}  {(w * x[k, 1] * x[k, 2]).sum() / (w * x[k, 1] ** 2).sum():.2f}  {(rho * x[k, 1] * x[k, 2]).sum() / (rho ** 2 * x[k, 1] ** 2).sum():.2f}")


if __name__ == "__main__":
    [made_up(600, *k) for k in ((0.6, 0.7), (0.25, 1.0))] if sys.argv[1] == "made-up" else whales(sys.argv[2])
