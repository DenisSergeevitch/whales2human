"""One spherical path per hit versus a continuous source on each Blake link."""
import csv
import hashlib
import sys
from bisect import bisect_left
from datetime import datetime
from itertools import combinations, pairwise
from math import acos, asin, ceil, cos, degrees, dist, hypot, isfinite, pi, radians, sin
from pathlib import Path
from statistics import median
from typing import NamedTuple

L, C, EPS = 280.387, 1500., 1e-6
ROOT = Path(__file__).resolve().parents[1]
A, B = "BLE2018-384.parquet", "BLE2019-705.parquet"
PINS = {
    A: "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
    B: "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
    "windows.csv": "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49",
    "result.txt": "7463dd1a5760645707d1a5f1eefbdaa450cef6d7c8dcb4b98df5e051eb2407d9",
}


def checked(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[path.name]:
            raise ValueError(f"unexpected version of {path.name}")
    return path


def ray(az, el):
    a, e = radians(az), radians(el)
    return cos(e)*cos(a), cos(e)*sin(a), sin(e)


def angle(u, v):
    return acos(max(-1., min(1., sum(x*y for x, y in zip(u, v)))))


class Hit(NamedTuple):
    time: float  # B arrival seconds within the minute
    lag: float   # A minus B, seconds
    u: tuple     # B unit direction


def match(a, b):
    gaps = sorted(x-y for x in a for y in b if abs(x-y) < 2_000_000)
    n = {g: bisect_left(gaps, g+30000)-bisect_left(gaps, g) for g in gaps}
    start = max(n, key=n.get)
    assert n[start] >= max(12, 2*max((k for g, k in n.items() if abs(g-start) > 100000), default=0))
    times = sorted(b)
    j = 0
    hits = []
    for x in sorted(a):
        while j < len(times) and x-times[j] >= start+30000:
            j += 1
        if j < len(times) and x-times[j] >= start:
            y = times[j]
            hits.append((x//10_000_000, Hit(y/1e6, (x-y)/1e6, b[y])))
            j += 1
    assert len(hits) >= 12
    return hits


def units(folder):
    import duckdb

    checked(ROOT / "ble-baseline-transfer/result.txt")
    with checked(ROOT / "two-track-minutes/audit/windows.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["day"] in ("20191111", "20191112") and r["d_ms"]]
    assert len(rows) == 5 and all(r["day"] == "20191111" for r in rows)
    db = duckdb.connect(config={"threads": 1})
    files = [checked(folder/name) for name in (A, B)]

    def marks(k, name, track, start):
        sql = """select second, bearing, height from read_parquet(?, file_row_number=true)
                 where recording=? and whale=? and echo=false order by file_row_number"""
        data = {}
        for sec, az, el in db.execute(sql, [str(files[k]), name, track]).fetchall():
            t = round(sec*1e6)-start
            if 0 <= t < 60_000_000 and az is not None and isfinite(az):
                assert isfinite(el)
                data.setdefault(t, ray(az, el))
        return data

    total = used = shared = 0
    groups = {}
    for r in rows:
        a, b = [datetime.strptime(r[key], "%Y%m%dT%H%M%SZ") for key in "AB"]
        assert a.date() == b.date() and a.strftime("%Y%m%d") == r["day"]
        start = 60*int(r["minute"])
        shift = int((a-b).total_seconds())-51
        ids = list(map(int, r["group"].strip("()").split(",")))
        links = [match(marks(0, r["A"], i, start*10**6),
                       marks(1, r["B"], j, (start+shift)*10**6))
                 for i, j in zip(ids[::2], ids[1::2])]
        total += sum(map(len, links))
        for q in range(6):
            bins = [[hit for index, hit in link if index == q] for link in links]
            if min(map(len, bins)) < 2:
                continue
            shared += 1
            for index, hits in enumerate(bins, 1):
                used += len(hits)
                if len(hits) >= 3:
                    groups[r["A"][9:13], r["minute"], q, index] = hits
    db.close()
    assert (total, used, shared) == (651, 590, 26)
    print("matched shared_hits shared_bins scored_hits link_bins",
          total, used, shared, sum(map(len, groups.values())), len(groups))
    return groups


def path(r, theta):
    return hypot(r+L*cos(theta), L*sin(theta))-r


def min_range(floor, theta, max_path):
    if path(floor, theta) <= max_path:
        return floor
    lo, hi = floor, 4000.
    for _ in range(60):
        mid = (lo+hi)/2
        if path(mid, theta) > max_path:
            lo = mid
        else:
            hi = mid
    return lo


def test(hits, floor=500., speed=5., cone=3., e=.0005, reverse=False, rotate=False, tighten=None):
    axis = ray(172.3 + 180*reverse, 0)
    width = radians(cone)
    if rotate:
        hits = [h._replace(lag=hits[i-1].lag) for i, h in enumerate(hits)]
    if not all(isfinite(x) for h in hits for x in (*h.u, h.time, h.lag)):
        return "abstain", []
    low = [max(0., angle(axis, h.u)-width) for h in hits]
    high = [min(pi, angle(axis, h.u)+width) for h in hits]
    left = max(C*(h.lag-2*e)-path(floor, t) for h, t in zip(hits, low))
    right = min(C*(h.lag+2*e)-path(4000., t) for h, t in zip(hits, high))
    if abs(right-left) <= EPS:
        return "abstain", []
    if right < left:
        return "empty", []
    radii = [min_range(floor, t, C*(h.lag+2*e)-left) for h, t in zip(hits, high)]
    failures = []
    for i, j in combinations(range(len(hits)), 2):
        a, b = hits[i], hits[j]
        d = speed*(b.time-a.time+2*e)/(1-speed/C)
        m = min(radii[i], radii[j])
        s = m-d/2
        g = 2*sin(asin(L/s)/2) if s > L else 2.
        if tighten and s > L:
            g = tighten(axis, a.u, b.u, width, m, d)
        h = C*max(0., abs(b.lag-a.lag)-4*e)
        chord = 2*m*sin(max(0., angle(a.u, b.u)-2*width)/2)
        margins = (h-2*d, chord-d, h-g*d)
        if max(margins) > EPS:
            failures.append((i, j, *margins))
    # For any constant position the path term is absorbed in the common clock.
    v = list(map(sum, zip(*(h.u for h in hits))))
    if hypot(*v):
        u = [x/hypot(*v) for x in v]
        lag = [h.lag for h in hits]
        if max(angle(h.u, u) for h in hits) <= width and C*(4*e-max(lag)+min(lag)) > EPS:
            assert not failures
            return "fixed", []
    if any(f[2] > EPS for f in failures):
        return "lag", failures
    return ("extra" if failures else "open"), failures


def controls():
    axis = ray(172.3, 0)
    a = tuple(-L*x for x in axis)

    def simulate(positions):
        for i, p in enumerate(positions):
            r = hypot(*p)
            yield Hit(i*.5+r/C, .07+(dist(p, a)-r)/C, tuple(x/r for x in p))

    assert test(list(simulate([(0., 1000., 0.)]*4)))[0] == "fixed"
    assert test(list(simulate([(i*2., 1000., 0.) for i in range(20)])))[0] in ("fixed", "open")
    # Two opposite transverse directions at identical range and lag.
    v = ray(262.3, 0)
    jump = [Hit(i*.5, .2, tuple((-1)**i*x for x in v)) for i in range(3)]
    assert test(jump)[0] == "extra"
    gradient = [Hit(i*.5, .2+.004*(i % 2), v) for i in range(3)]
    assert test(gradient)[0] == "extra" and test(gradient)[1][0][4] > EPS
    assert test([Hit(i*.5, i, v) for i in range(3)])[0] == "empty"


def report(groups):
    steps = [(1000*abs(a.lag-b.lag), degrees(angle(a.u, b.u)))
             for hits in groups.values() for a, b in pairwise(hits)]
    for name, xs in zip(("lag_ms", "angle_deg"), zip(*steps)):
        print(name, len(xs), "median p95", f"{median(xs):.5f}", f"{sorted(xs)[ceil(.95*len(xs))-1]:.5f}")
    print("scenario A_file units empty abstain lag extra fixed open direction gradient")
    for label, kwargs in [("primary", {}), ("near", dict(floor=1.)), ("far", dict(floor=1000.)),
                          ("fast", dict(speed=10.)), ("wide", dict(cone=5., e=.0025)),
                          ("reverse", dict(reverse=True)), ("rotate", dict(rotate=True))]:
        for file in sorted({k[0] for k in groups}):
            scores = {k: test(hits, **kwargs) for k, hits in groups.items() if k[0] == file}
            states = [state for state, _ in scores.values()]
            print(label, file, len(states), *(states.count(s) for s in
                  ("empty", "abstain", "lag", "extra", "fixed", "open")),
                  *(sum(any(f[i] > EPS for f in bad) for _, bad in scores.values()) for i in (3, 4)))
            if label == "primary":
                print("file minute bin link hits status [i,j:lag,direction,gradient excess_m]")
                for k, (state, bad) in scores.items():
                    print(*k, len(groups[k]), state,
                          *(f"{i},{j}:{x:.5f},{y:.5f},{z:.5f}" for i, j, x, y, z in bad))


if __name__ == "__main__":
    controls()
    if len(sys.argv) > 1:
        report(units(Path(sys.argv[1])))
    else:
        print("synthetic controls passed")
