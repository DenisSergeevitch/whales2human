"""Profile distance with one omitted S09 delay. No source or buoy locations printed."""
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np

PINS = {
    "s09-3of4-pace-clicks.tsv": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "s09-3of4-pace-buoys.tsv": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
    "male-slow-clicks-bouts.tsv": "c4022cf75a0d123d96e3ceb3e77808d27c0ebcc15734b8481a379e356fdeddcc",
    "male-slow-clicks-windows.tsv": "c81583dc5e10a6f1f8d9d6f2ae0734592e83062d0133b36e657a369821ae29ce"
}
C = 1469.1
R = 2.**(np.arange(-80, 201)/40)
NOISE = np.array(list(product([-.5, 0., .5], repeat=2)))


def table(name):
    raw = (Path("experiments")/name).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode().splitlines(), delimiter="\t"))


def geometry(row):
    order = row["ref"]+"ABCD".replace(row["ref"], "")
    x = np.array([[float(row[b+"_"+axis]) for axis in "xyz"] for b in order])
    scale = np.linalg.norm(x[:, None]-x, axis=2).max()
    assert scale > 0
    return order, (x-x[0])/scale, 1000*scale/C


def surface(b, delay, h, ms, expanded):
    """Use only the two retained differences. Return candidate points and omitted predictions."""
    keep = [j for j in (1, 2, 3) if j != h]
    m = b[keep]
    if np.linalg.matrix_rank(m) < 2:
        return np.empty((0, 3)), np.array([])
    normal = np.cross(*m)
    normal /= np.linalg.norm(normal)
    d = (delay[keep]+(NOISE if expanded else np.zeros((1, 2))))[:, None, :]/ms
    rhs = .5*((m*m).sum(axis=1)-d*d)-R[:, None]*d
    base = rhs @ np.linalg.pinv(m).T
    rest = R**2-(base*base).sum(axis=2)
    ok = (rest >= -1.e-10) & np.all(R[:, None]+d >= 0, axis=2)
    v = np.sqrt(np.maximum(rest[ok], 0.))[:, None]*normal
    points = np.concatenate([base[ok]+v, base[ok]-v])
    distance = np.tile(R[np.where(ok)[1]], 2)
    pred = (np.linalg.norm(points-b[h], axis=1)-distance)*ms
    return points, pred


def spread(x):
    r = np.linalg.norm(x[:, :2], axis=1)
    factor = r.max() >= 2*r.min() and r.max() > 0
    # If all directions are within 30 degrees of the first, the range
    # after centering gives their exact largest pair separation.
    u = x[r > 1.e-8, :2]
    if len(u) < 2:
        return factor, False
    a = np.rad2deg(np.arctan2(u[:, 1], u[:, 0]))
    angle = np.ptp((a-a[0]+180.) % 360.-180.) >= 30.
    return factor, angle


def real(b, ms, delay, expanded):
    out = np.zeros(6, int)
    for h in (1, 2, 3):
        p, pred = surface(b, delay, h, ms, expanded)
        hit = p[abs(pred-delay[h]) <= 2.5]
        ambiguous = spread(hit) if len(hit) else (False, False)
        out += [1, not len(p), len(hit) > 0, np.any(abs(pred-delay[h]-30.) <= 2.5), *ambiguous]
    return out


def bounds(a, b):
    if not len(a) or not len(b):
        return "skip"
    l1, u1 = a[:, :2].min(0), a[:, :2].max(0)
    l2, u2 = b[:, :2].min(0), b[:, :2].max(0)
    hi = np.linalg.norm(np.maximum(u2-l1, u1-l2))
    lo = np.linalg.norm(np.maximum(0., np.maximum(l2-u1, l1-u2)))
    return "near" if hi < 2.5 else "far" if lo >= 2.5 else "skip"


def simulate(b, ms, totals):
    for angle, sep, rotation, move in product((10, 40), (1.5, 4.), range(0, 360, 45), (0., .05)):
        direction = lambda a: np.array([np.cos(np.deg2rad(a)), np.sin(np.deg2rad(a)), 0.])
        u, v = direction(rotation), direction(rotation+angle)
        rad = 2*np.cos(np.deg2rad(angle))+np.sqrt(sep**2-4*np.sin(np.deg2rad(angle))**2)
        p = np.array([2*u, rad*v])+u*move+[0., 0., -.5]
        assert abs(np.linalg.norm(p[0]-p[1])-sep) < 1e-10
        slant = np.linalg.norm(p[:, None, :]-b, axis=2)
        delays = np.rint(2*(slant-slant[:, :1])*ms)/2
        unit = p[:, :2]/np.linalg.norm(p[:, :2], axis=1)[:, None]
        simple = "near" if unit[0]@unit[1] > np.cos(np.pi/6) else "far"
        truth = "near" if sep < 2.5 else "far"
        for h in (1, 2, 3):
            sets = []
            for d in delays:
                points, forecast = surface(b, d, h, ms, True)
                sets.append(points[abs(forecast-d[h]) <= 2.5])
            answer = bounds(*sets)
            totals[angle, sep] += [1, simple == truth, answer == truth,
                                   answer not in ("skip", truth), answer == "skip"]


def coverage(snapshots):
    dates = table("male-slow-clicks-windows.tsv")
    names = {r["date"]: r["file"] for r in dates}
    assert len(names) == len(dates)
    bouts = [r for r in table("male-slow-clicks-bouts.tsv")
             if r["role"] == "holdout" and r["stream"] == "real" and int(r["n_clicks"]) >= 3]
    rows = []
    for r in bouts:
        hits = [(float(s["t0_abs"]), n) for s, n in snapshots
                if s["date"] == r["date"] and s["file"] == names[r["date"]]]
        inside = [n for t, n in hits if float(r["t0"]) <= t <= float(r["t_end"])]
        rows.append((r["date"], 1, bool(hits), bool(inside), any(n >= 2 for n in inside)))
    print("bouts and dates | same file | snapshot in span | >=2 tracks")
    for stage in range(1, 5):
        print(sum(r[stage] for r in rows), len({r[0] for r in rows if r[stage]}))


def main():
    key = lambda r: tuple(r[k] for k in ("wave", "date", "file", "seg_start", "ref"))
    clicks = defaultdict(list)
    for r in table("s09-3of4-pace-clicks.tsv"):
        if r["is_3of4"] == "0" and all(r["tau_"+k+"_ms"] for k in "ABCD"):
            clicks[key(r)].append(r)
    dates = {}
    snapshots = []
    for r in table("s09-3of4-pace-buoys.tsv"):
        day = r["date"]
        order, b, ms = geometry(r)
        if day not in dates:
            dates[day] = (b, ms, np.zeros(3, int), np.zeros((2, 6), int))
        _, _, counts, results = dates[day]
        chosen = {}
        for click in clicks[key(r)]:
            t = float(click["t_abs_s"])
            rank = (abs(t-float(r["t0_abs"])), t)
            old = chosen.get(click["tid"])
            delays = np.array([float(click["tau_"+j+"_ms"]) for j in order])
            if rank[0] <= 1 and np.isfinite(delays).all() and (not old or rank < old[0]):
                chosen[click["tid"]] = (rank, delays-delays[0])
        snapshots.append((r, len(chosen)))
        counts += [1, not chosen, len(chosen)]
        for _, delay in chosen.values():
            for k in (0, 1):
                results[k] += real(b, ms, delay, k)
    print("date snapshots empty marks | nominal and expanded each: N abstain hit shifted factor2 angle30")
    scenarios = defaultdict(lambda: np.zeros(5, int))
    passed = True
    for day, (b, ms, counts, rows) in sorted(dates.items()):
        print(day, *counts, *rows.ravel())
        simulate(b, ms, scenarios)
        if counts[2]:
            for n, _, hit, control, _, _ in rows:
                passed &= 10*hit >= 9*n and 10*control <= n
    agg = sum(z[3] for z in dates.values())
    print("all", *sum(z[2] for z in dates.values()), *agg.ravel())
    hit, factor, angular = agg[1, [2, 4, 5]]
    print("hidden and ambiguity pass", bool(passed and hit and 10*max(factor, angular) <= hit))
    print("synthetic angle separation n angle_correct distance_correct wrong abstain")
    ok = True
    for k, v in sorted(scenarios.items()):
        print(*k, *v)
        ok &= 5*v[2] >= 4*v[0] and 20*v[3] <= v[0]
    print("synthetic pass", bool(ok))
    coverage(snapshots)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main()
