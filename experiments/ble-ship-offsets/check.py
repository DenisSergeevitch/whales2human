"""Study 81. Refit the published ship bearings and test the position correction."""
import csv
import datetime as dt
import gzip
import hashlib
import math
import sys
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import least_squares

# Derived inputs from T-3158, 165c04869b419bb9090265b91d7f5f25b279bf8a.
DIGESTS = {
    "moved.csv": "a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308",
    "recorders.csv": "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e",
    "ships-heard.csv.gz": "afeac54c07fe4e68204e2ec037d129b441befb6e3821ed45181434880bace0c9",
    "ships-passed.csv.gz": "a14f05c1e1d9232e36d8601052a5b3745b5564b7e90b00bc1cbfdc77d6bb9b10",
    "ships.csv": "6e3d6387bdf4f2f9e816436a55ef03e9318ed0f5cf01808f7bba2e6acc6b9a2c",
}
B, A = "BLE2019-705", "BLE2018-384"


@dataclass(eq=False)
class Pass:
    days: set
    ship: str
    length: float
    speed: float
    track: np.ndarray
    t: np.ndarray
    heard: np.ndarray


def read(folder, name, recorder):
    path = folder / name
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["recorder"] == recorder]


def bearings(d, v):
    lean, az = np.radians([float(v[k]) for k in ("lean", "toward")])
    up = np.array([np.sin(lean)*np.cos(az), np.sin(lean)*np.sin(az), np.cos(lean)])
    x = np.array([1., 0., 0.]) - up[0]*up
    x /= np.linalg.norm(x)
    return np.degrees(np.arctan2(d @ np.cross(up, x), d @ x))


def load(folder, recorder):
    initial, = read(folder, "recorders.csv", recorder)
    moved = read(folder, "moved.csv", recorder)
    tracks, sounds = defaultdict(list), defaultdict(list)
    for name, groups in [("passed", tracks), ("heard", sounds)]:
        for row in read(folder, f"ships-{name}.csv.gz", recorder):
            groups[row["recording"]].append(row)
    if tracks.keys() != sounds.keys():
        raise ValueError("unmatched recordings")
    out, inside, qualified, skipped = [], 0, 0, 0
    excluded = []
    for stamp, rows in sorted(sounds.items()):
        if recorder == A and stamp >= "20191003":
            skipped += 1
            continue
        vertical = ([initial] + [v for v in moved if v["from"] <= stamp])[-1]
        ship = tracks[stamp][0]
        tr = np.array([[float(r[k]) for k in ("second", "east", "north")] for r in tracks[stamp]])
        d = np.array([[float(r[k]) for k in ("second", "x", "y", "up", "agree")] for r in rows])
        start = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        end = start + dt.timedelta(seconds=float(max(d[:, 0])))
        days = {(start.date() + dt.timedelta(days=i)).isoformat()
                for i in range((end.date() - start.date()).days + 1)}
        inside += len(d)
        d = d[(d[:, 4] > .65) & (d[:, 0] > tr[0, 0]) & (d[:, 0] < tr[-1, 0])]
        qualified += len(d)
        if len(d) >= 8:
            out.append(Pass(days, ship["ship"], max(30., float(ship["length"])),
                            max(1., .514*float(ship["knots"])), tr, d[:, 0],
                            bearings(d[:, 1:4], vertical)))
        else:
            excluded.append(f"{start.date()} ({len(d)})")
    print(f"Recordings {len(sounds)}, out of period {skipped}, eligible {len(out)}")
    print(f"Directions in period {inside}, passed sample screen {qualified}, retained {sum(len(p.t) for p in out)}")
    print("Excluded recordings by date (eligible directions)", ", ".join(excluded) or "none")
    return out


def grouped(data):
    remaining = data.copy()
    while remaining:
        group = [remaining.pop(0)]
        for p in group:  # Includes newly joined recordings, so links are transitive.
            for other in remaining.copy():
                if p.ship == other.ship or p.days & other.days:
                    group.append(other)
                    remaining.remove(other)
        yield group


def wrap(a):
    return (a + 180) % 360 - 180


def miss(p, compass, east, north, clock, behind):
    t, e, n = p.track.T
    q = p.t - clock - behind / p.speed
    predicted = np.degrees(np.arctan2(np.interp(q, t, e) - east, np.interp(q, t, n) - north))
    return wrap(p.heard - compass - predicted)


class NoFit(Exception):
    pass


def solve(data, scale):
    ships = sorted({p.ship for p in data})
    lengths = np.array([next(p.length for p in data if p.ship == ship) for ship in ships])
    raw = np.concatenate([miss(p, 0, 0, 0, 0, 0) for p in data])
    starts = sorted(range(-180, 180, 5), key=lambda x: -np.count_nonzero(abs(wrap(raw - x)) < 12))[:3]

    def unpack(x):
        return x if scale else np.r_[x[0], 0., 0., x[1:]]

    def residuals(v):
        return [miss(p, *v[:4], v[4+ships.index(p.ship)]) for p in data]

    def cost(x):
        v = unpack(x)
        rows = [r / 3 * math.sqrt(12 / len(r)) for r in residuals(v)]
        if scale:
            rows.append(v[1:3] / scale)
        return np.concatenate([*rows, v[3:4] / 60, (v[4:] - .4*lengths) / (.35*lengths)])

    axes = [100., 100.] if scale else []
    fits = [least_squares(cost, [g, *([0.]*len(axes)), 0., *(.4*lengths)],
                          loss="cauchy", x_scale=[3., *axes, 10., *([50.]*len(ships))])
            for g in starts]
    best = min(fits, key=lambda fit: fit.cost)
    if not best.success or not np.isfinite(best.x).all() or not math.isfinite(best.cost):
        raise NoFit("fit did not converge")
    v = unpack(best.x)
    return v[:4], residuals(v)


def fit(data, scale=300):
    if len({p.ship for p in data}) < 3:
        raise NoFit("fewer than three training ships")
    v, errors = solve(data, scale)
    keep = [p for p, r in zip(data, errors) if np.median(abs(r)) < 15]
    if len({p.ship for p in keep}) < 3:
        raise NoFit("fewer than three ships after training screen")
    if len(keep) != len(data):
        v, errors = solve(keep, scale)
    return v, keep, np.median(abs(np.concatenate(errors)))


def scalar_score(p, v):
    """Independent replay of all held directions, including endpoint clamping."""
    compass, east, north, clock = v
    times = p.track[:, 0].tolist()
    errors = []
    for t, observed in zip(p.t, p.heard):
        q = t - clock - .4 * p.length / p.speed
        j = bisect_right(times, q)
        if j == 0 or j == len(times):
            e, n = p.track[0 if j == 0 else -1, 1:]
        else:
            a = (q - times[j-1]) / (times[j] - times[j-1])
            e, n = [(1-a)*p.track[j-1, k] + a*p.track[j, k] for k in (1, 2)]
        theta = 90 - math.degrees(math.atan2(n-north, e-east))
        errors.append(abs(math.remainder(observed - compass - theta, 360)))
    return median(errors)


def score(group, v):
    by_ship = defaultdict(list)
    check = defaultdict(list)
    for p in group:
        r = miss(p, *v, .4 * p.length)
        by_ship[p.ship].append(float(np.median(abs(r))))
        check[p.ship].append(scalar_score(p, v))
        np.testing.assert_allclose(by_ship[p.ship][-1], check[p.ship][-1], rtol=0, atol=1e-8)
    result = np.array([median(by_ship[s]) for s in sorted(by_ship)])
    np.testing.assert_allclose(result, [median(check[s]) for s in sorted(check)], rtol=0, atol=1e-8)
    return result


def synthetic():
    # A stationary set of sources in eight directions isolates the position signs.
    data = []
    for i, a in enumerate(range(0, 360, 45)):
        e, n = 2000*math.cos(math.radians(a)), 2000*math.sin(math.radians(a))
        tr = np.array([[-60., e, n], [120., e, n]])
        bearing = 28 + 90 - math.degrees(math.atan2(n+80, e-120))
        data.append(Pass(set(), str(i), 100., 5., tr, np.arange(0., 60., 5.), np.full(12, bearing)))
    v, _, _ = fit(data)
    np.testing.assert_allclose(v[1:3], [120., -80.], rtol=0, atol=1.)
    print(f"Synthetic E,N (+120,-80) m recovered as {v[1]:+.2f},{v[2]:+.2f} m")


def compare(folder, recorder):
    print(f"\n{recorder}")
    data = load(folder, recorder)
    ships = sorted({p.ship for p in data})
    groups = list(grouped(data))
    print(f"{len(ships)} eligible ships, {len(groups)} held groups")
    v, keep, error = fit(data)
    expected, = read(folder, "ships.csv", recorder)
    compare_to = (int(expected["ships"]), int(expected["recordings"]), float(expected["north"]),
                  int(expected["clock"]), float(expected["miss"]))
    actual = (len({p.ship for p in keep}), len(keep), round(float(wrap(v[0])), 1),
              round(float(v[3])), round(float(error), 1))
    if actual != compare_to:
        raise ValueError(f"published {compare_to}, replay {actual}")
    print("Matched T-3158 (ships, recordings, compass deg, clock s, pooled error deg)", actual)
    print("Full data: penalty m | E m | N m | compass deg | clock s | pooled error deg | retained")
    for scale in [0, 100, 300, 1000]:
        x, kept, err = (v, keep, error) if scale == 300 else fit(data, scale)
        print(f"{scale or 'fixed':>5} {x[1]:8.2f} {x[2]:8.2f} {wrap(x[0]):8.3f} {x[3]:7.2f} {err:6.3f} {len(kept):3d}")

    def movement(x):
        return math.dist(v[1:3], x[1:3])

    print("One ship removed (sorted by shift): E m | N m | shift m")
    omitted = [fit([p for p in data if p.ship != s])[0] for s in ships]
    for x in sorted(omitted, key=movement):
        print(f"{x[1]:8.2f} {x[2]:8.2f} {movement(x):7.2f}")
    print("Held dates | ships | records | samples | train dropped fixed/free | fixed deg | free deg | paired gain deg | E m | N m | shift m")
    folds = []
    for group in groups:
        training = [p for p in data if p not in group]
        fixed, left, _ = fit(training, 0)
        free, right, _ = fit(training)
        a, b = score(group, fixed), score(group, free)
        dates = ",".join(sorted(set.union(*(p.days for p in group))))
        folds.append((np.median(a), np.median(b), np.median(a-b), movement(free)))
        print(f"{dates} {len(a)} {len(group)} {sum(len(p.t) for p in group)}"
              f" {len(training)-len(left)}/{len(training)-len(right)}"
              f" {np.median(a):7.4f} {np.median(b):7.4f} {np.median(a-b):+8.4f}"
              f" {free[1]:8.2f} {free[2]:8.2f} {movement(free):7.2f}")
    if len(groups) < 3:
        raise NoFit("fewer than three groups")
    fixed, free, gains, shifts = np.array(folds).T
    omit_gain = [np.median(np.delete(gains, i)) for i in range(len(gains))]
    gain, wins = np.median(gains), np.count_nonzero(gains > 0)
    single = max(map(movement, omitted))
    print(f"Median group errors fixed {np.median(fixed):.4f}, free {np.median(free):.4f} deg")
    print(f"Median paired gain {gain:+.4f} deg, positive {wins}/{len(gains)} groups")
    print(f"Omit a scored group: median gain {min(omit_gain):+.4f} to {max(omit_gain):+.4f} deg")
    print(f"Maximum displacement after omitting one ship {single:.2f} m, one group {max(shifts):.2f} m")
    print("Scalar held-out score checks passed")
    if recorder == B:
        ok = gain >= .25 and 2*wins > len(gains) and max(single, max(shifts)) <= 25
        print("B prediction", "passed" if ok else "failed")
    else:
        print("Historical A only")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for name, digest in DIGESTS.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError("wrong version of " + name)
    print("Five SHA-256 checks passed")
    synthetic()
    for name in (B, A):
        try:
            compare(root, name)
        except NoFit as reason:
            print("No verdict:", reason)
