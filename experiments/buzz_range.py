"""Check travel time on the 26 overlapping windows. No positions in output."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata

from . import buzz_ffi as ffi
from .buzz_ffi_overlap import CLOCK, common


def range_km(a, b):
    lat, lon = a.T
    other, meridian = b.T
    h = np.sin((lat-other)/2)**2 + np.cos(lat)*np.cos(other)*np.sin((lon-meridian)/2)**2
    arc = 12742*np.arcsin(np.sqrt(h))

    def vector(x, y):
        return np.stack([np.cos(x)*np.cos(y), np.cos(x)*np.sin(y), np.sin(x)], axis=1)

    chord = 6371*np.linalg.norm(vector(lat, lon)-vector(other, meridian), axis=1)
    np.testing.assert_allclose(arc, chord, atol=.001, rtol=0)
    return arc


def audit(r, lower, upper):
    for speed in (1.5, 1.6):
        print("speed, least correction A to B", speed, round(min(r/speed-upper), 4))
        for shift in (0, 3.8, .5, 2.4, 1., 12.6, -.1):
            for key, delay in (("A to B", upper+shift), ("B to A", -lower-shift)):
                slack = (r-speed*delay)/2
                feasible = np.where(delay >= 0, np.maximum(0, slack), np.inf)
                print(key, "shift, counts at 0/1 km, least km", shift, sum(feasible == 0),
                      sum(feasible <= 1), round(min(feasible), 4))


def longer(a, b, extent):
    # A and B times are relative to 20:22:16.2 on the published clocks.
    # One-based S101B rows 2629 on A and 2483-2485 on B.
    own = [(-14.5, .6), (3.1, 27.3), (29.3, 55.)]
    shifts = [(-2., 2.)]+[(s, s) for s in (0, 3.8, .5, 2.4, 1., 12.6, -.1)]
    for whole in (False, True):
        train = a[(a >= 0) & (a < 60)] if whole else a[(a >= 17.9) & (a <= 30.2)]
        for reverse in (False, True):
            hits = list(common(train, b, 60, reverse))
            if not hits:
                print("empty", whole, reverse)
                continue
            x, y, lower, upper = np.array(hits).T
            print("minute, reverse, total", whole, reverse, len(hits))
            last = b[np.searchsorted(b, y)+19]
            inside = np.any([(y >= u) & (last <= v) for u, v in own], axis=0)
            for error in (0, 1, 3):
                low, high = (18-2*error)/1.6, (extent+2*error)/1.4
                for s, t in shifts:
                    ok = (upper+t >= low) & (lower+s <= high)
                    print("compatible", error, s, int(sum(ok)), int(sum(ok & inside)))
                    if error == 1 and s == -2 and ok.any():
                        print("A and B span", x[ok].min(), x[ok].max(), y[ok].min(), last[ok].max())
                        for k in range(21, len(train)+2):
                            if not any(h+t >= low and l+s <= high
                                       for _, _, l, h in common(train, b, 60, reverse, k)):
                                print("longest", k-1)
                                break


def nearby(m, start):
    # Distance envelope at all surrounding signal starts, including regular clicks.
    points = []
    for tag in ("182b", "182a"):
        g = m[m.ind == "sw17_"+tag].dropna(subset=["Lat_whale", "Lon_whale"])
        t = g.sfromtot+CLOCK[tag]-start
        keep = ((t >= 0) & (t <= 60)) | (t == t[t < 0].max()) | (t == t[t > 60].min())
        print("bracket seconds", tag, t[keep].min(), t[keep].max(), int(keep.sum()))
        points.append(np.radians(g.loc[keep, ["Lat_whale", "Lon_whale"]].to_numpy()))
    a, b = points
    ranges = range_km(np.repeat(a, len(b), axis=0), np.tile(b, (len(a), 1)))
    print("horizontal bracket km", ranges.min(), ranges.max())


def recount(a, b):
    """Subtract the actual timestamps directly, independent of cumulative gap sums."""
    a = a[(a >= 17.9) & (a <= 30.2)]
    b = b[(b >= -43) & (b <= 91)]

    def windows(v, k):
        return np.array([v[j:j+k] for j in range(len(v)-k+1)
                         if np.max(np.diff(v[j:j+k])) <= .100000001])

    def intervals(k):
        w = windows(b, k)
        pairs = []
        for train in windows(a, k):
            delta = w-train
            ok = ((abs(delta).max(axis=1) <= 60.002001) &
                  (abs(np.diff(delta)).max(axis=1) <= .002001) &
                  (delta.max(axis=1)-delta.min(axis=1) <= .004001))
            if ok.any():
                pairs.extend(zip(delta[ok].max(axis=1)-.002, delta[ok].min(axis=1)+.002))
        return np.asarray(pairs).reshape((-1, 2))

    lo, hi = intervals(20).T
    print("direct subtraction", len(lo), max(hi[hi < 8]), min(lo[lo > 16.7]))
    print("least clock error", np.maximum(10-hi, lo-20.5/1.4).min())
    for error, start, end in [(1, -2, 2), (3, -2, 2), (1, 12.6, 12.6)]:
        left, right = (18-2*error)/1.6-end, (18.5+2*error)/1.4-start
        hits = sum((hi >= left) & (lo <= right))
        print("recount", error, start, hits)
        if hits:
            for k in range(21, len(a)+2):
                low, high = intervals(k).T
                if not ((high >= left) & (low <= right)).any():
                    print("longest compatible", k-1)
                    break


def direct(a, b, reverse):
    """Match by direct subtraction, keeping both sets of absolute pulse times."""
    def rapid(t):
        w = np.lib.stride_tricks.sliding_window_view(t, 20)
        return w[np.diff(w).max(axis=1) <= .100000001]

    target = rapid(b[(b >= -61) & (b <= 121)])
    for x in rapid(a[(a >= 0) & (a < 60)]):
        y = target[abs(target[:, 0]-x[0]) <= 60.002001]
        times = y[:, :1]+y[:, -1:]-y[:, ::-1] if reverse else y
        delta = times-x
        lo = np.maximum(-60, delta.max(axis=1)-.002)
        hi = np.minimum(60, delta.min(axis=1)+.002)
        for i in np.flatnonzero((abs(np.diff(delta)).max(axis=1) <= .002001) & (lo <= hi+1e-6)):
            yield x, y[i], lo[i], hi[i]


def motion(m, minutes, start, a, b):
    """Intersect direct-path bounds on the first pulse from all local fixes."""
    ffi.slowing.check(minutes, ffi.level.EARLY)
    rows = rdata.read_rda(minutes)["mtab"]

    def fixes(data, tag, lat, lon):
        t = data.sfromtot + CLOCK[tag] - start
        use = (data.ind == "sw17_"+tag) & (abs(t) <= 300)
        g = data.loc[use, [lat, lon, "depth_first"]].dropna()
        phi, lam = np.radians(g[[lat, lon]].to_numpy(dtype=float)).T
        radius = 6371000-g.depth_first.to_numpy(dtype=float)
        xyz = radius[:, None]*np.c_[np.cos(phi)*np.cos(lam), np.cos(phi)*np.sin(lam), np.sin(phi)]
        assert len(g) and np.max(np.linalg.norm(xyz[:, None]-xyz, axis=2)) <= 2000
        return t.loc[g.index].to_numpy(dtype=float), xyz, (phi, lam, radius)

    original, target = [fixes(m, tag, "Lat_whale", "Lon_whale") for tag in ("182b", "182a")]
    minute = fixes(rows.rename(columns={"Tag_ID": "ind"}), "182b", "Lat", "Lon")
    tb, pb, (lat, lon, radius) = target
    for reverse in (False, True):
        x, y, lo, hi = np.array(list(common(a[(a >= 0) & (a < 60)], b, 60, reverse))).T
        xv, yv, low, high = map(np.array, zip(*direct(a, b, reverse)))
        for left, right in zip((x, y, lo, hi), (xv[:, 0], yv[:, 0], low, high)):
            np.testing.assert_allclose(left, right, rtol=0, atol=1e-8)
        for name, (ta, pa, polar), extra in (("starts", original, 0), ("minutes", minute, 60),
                                             ("exact", minute, 0), ("edges", minute, 0)):
            d = np.linalg.norm(pa[:, None]-pb, axis=2)
            phi, lam, r = (v[:, None] for v in polar)
            h = np.sin((phi-lat)/2)**2+np.cos(phi)*np.cos(lat)*np.sin((lam-lon)/2)**2
            chord = np.sqrt((r-radius)**2+4*r*radius*h)
            np.testing.assert_allclose(d, chord, atol=1e-5, rtol=0)
            # The distance bands already overlap at zero speed. Find the
            # minimum speed needed to reach the common travel interval.
            assert np.ptp(d) <= 4000
            needed = np.zeros(len(x))
            for i, j in np.ndindex(d.shape):
                age = abs(ta[i]-x)+extra
                if name == "edges":
                    age = np.maximum(age, abs(ta[i]+60-x))
                seconds = age+abs(tb[j]-y)+4
                short = d[i, j]-2000-1600*(hi+2)
                late = 1400*(lo-2)-d[i, j]-2000
                needed = np.maximum(needed, np.maximum(short, late)/seconds)
            needed[hi+2 < 0] = np.inf
            # Independently intersect the allowed times at 10 m/s.
            def bounds(u, v):
                age = abs(ta-u)+extra
                if name == "edges":
                    age = np.maximum(age, abs(ta+60-u))
                slack = 2000+10*(age[..., None]+abs(tb-v)[..., None, :]+4)
                return ((chord-slack).max(axis=(-2, -1))/1600-2,
                        (chord+slack).min(axis=(-2, -1))/1400+2)

            left, right = bounds(xv[:, :1], yv[:, :1])
            ok = (low <= right) & (high >= left)
            np.testing.assert_array_equal(ok, needed <= 10)
            for k in np.flatnonzero(ok):
                u, v = xv[k], yv[k]
                left, right = bounds(u[:, None], v[:, None])
                begin, end = max(low[k], left.max()), min(high[k], right.min())
                print("survivor", name, reverse, u[0], u[-1], v[0], v[-1], begin, end)
            print("motion", name, reverse, len(ta), len(tb), len(x),
                  int(sum(needed <= 10)), round(min(needed), 4))


def main(mask, plots, table, minutes=None):
    for file, digest in [
        (mask, "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"),
        (plots, ffi.PLOTS),
        (table, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")]:
        ffi.slowing.check(file, digest)
    m = pd.read_csv(mask)
    start = 20*3600+22*60+16.2
    tags = ["182b", "182a"]
    clicks = {k: [] for k in tags}
    with table.open("rb") as f:
        next(f)
        for line in f:
            if b'"sw17_182' in line:
                _, ts, tag, _ = line.split()
                k = tag[-5:-1].decode()
                if k in tags:
                    clicks[k].append(float(ts)+CLOCK[k]-start)
    a, b = [np.unique(clicks[k]) for k in tags]
    x, y, lower, upper = np.array(list(common(a[(a >= 0) & (a < 60)], b, 5))).T
    assert len(x) == 26
    if minutes is not None:
        motion(m, minutes, start, a, b)
    nearby(m, start)
    for extent in (18.2, 18.5):
        print("upper nominal km", extent)
        longer(a, b, extent)
    recount(a, b)
    locations, depths, leading = [], [], []
    with ffi.pymupdf.open(plots) as doc:
        for who, times, limits in zip(tags, (x, y), ([17.9], [3.1, 29.3])):
            u, z = next(ffi.panel(doc[ffi.EARLY[who]-1]))
            u += 22*3600+18*60-start
            depth = []
            for t in times:
                j = np.argmin(abs(t-u))
                assert abs(u[j]-t) <= 3
                depth.append(z[j])
            depths.append(np.asarray(depth))
            g = m[(m.ind == "sw17_"+who) & (m.label == "BUZZ")]
            onset = g.sfromtot + CLOCK[who] - start
            rows = g[onset.round(2).isin(limits)]
            assert len(rows) == len(limits)
            locations.append(np.radians(rows[["Lat_whale", "Lon_whale"]].to_numpy()))
            leading.append(rows.depth_first.to_numpy())
    p = np.repeat(locations[0], len(x), axis=0)
    for which, frac in (("interpolated", (y-3.1)/26.2), ("early", 0*y), ("late", 0*y+1)):
        b = locations[1][0]+frac[:, None]*np.diff(locations[1], axis=0)
        horizontal = range_km(p, b)
        for name, dz in (("plot", depths[0]-depths[1]),
                         ("starts", leading[0]-np.interp(frac, [0, 1], leading[1]))):
            r = np.hypot(horizontal, dz/1000)
            print("distance", which, name, round(min(r), 4), round(max(r), 4))
            audit(r, lower, upper)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
