"""Project the range floors of T-3596 to specific candidate first marks."""
from bisect import bisect_left
from hashlib import sha256
from itertools import product
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

REPLAY = "24d14007b156ef3934adb13045bc88b123b8e25f882cfec2870e10721a376b5e"
PRIMARY = (6, 1, 0)
GRID = list(product((0, 3, 6, 12), (0, 1, 30), (0, .25, .5)))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def opportunities(u, t, v):
    """The first A minute end at or after t, with any B within a second."""
    idx = u.searchsorted(t)
    good = idx < len(u)
    good[good] &= t[good] > u[idx[good]] - 60
    good &= v.searchsorted(t-1) < v.searchsorted(t+1, side="right")
    # Independent recut by bin slices and nearest B lookup.
    pairs = []
    for n, end in enumerate(u):
        for x in t[bisect_left(t, end-60):]:
            if x > end:
                break
            if x <= end-60 or (n and x <= u[n-1]):
                continue
            k = bisect_left(v, x)
            if (k < len(v) and v[k]-x <= 1) or (k and x-v[k-1] <= 1):
                pairs.append((n, x))
    require(pairs == list(zip(idx[good], t[good])), "candidate recut")
    return idx[good], t[good]


def anchors(a, b):
    """Exactly consecutive updates. Require positive values on the shared span."""
    t, x, _ = a
    v, y, _ = b
    kept = []
    for j in range(1, len(t)):
        u = t[j]
        if abs(t[j]-t[j-1]-60) > .001 or not (x[j-1] > 0 and x[j]-x[j-1] > 1e-9):
            continue
        k = bisect_left(v, u)
        if k == len(v) or v[k]-u > 90 or not 0 < y[k] < x[j]:
            continue
        p = bisect_left(v, u-60)
        if not (y[p:k+1] > 0).all() or (abs(np.diff(v[p:k+1])-60) > .001).any():
            continue
        kept.append((u, x[j]-y[k]))
    return kept


def project(x, windows, v, e, h):
    """Evaluate the lower envelope in elapsed time, then take the strongest anchor."""
    floor = np.zeros(len(x))
    intervals = np.zeros(len(x), dtype=bool)
    for u, level in windows:
        if level < 4+h:
            continue  # This window cannot reach the threshold even at zero loss.
        dt = x-u
        radius = np.maximum(abs(dt), abs(dt+60))
        floor = np.maximum(floor, level-h-v*(radius+e)/1000)
        if v == 0:
            intervals[:] = level-h >= 4
        else:
            width = 1000*(level-h-4)/v-e
            intervals |= (abs(x-u) <= width) & (abs(x-(u-60)) <= width)
    require(np.array_equal(floor >= 4, intervals), "dual interval calculation")
    return intervals


def summary(indices, cert):
    bins, counts = np.unique(indices, return_counts=True)
    passed = np.bincount(indices[cert], minlength=(int(bins[-1])+1 if len(bins) else 0))[bins]
    return np.array([cert.sum(), (passed > 0).sum(), (passed == counts).sum()], int)


def speed_limit(x, windows):
    if not windows or max(v for _, v in windows) < 4:
        return None
    speed = np.zeros(len(x))
    for u, level in windows:
        seconds = 1 + np.maximum(abs(x-u), abs(x-(u-60)))
        speed = np.maximum(speed, (level-4)*1000/seconds)
    return speed.min()


def edge_checks(old):
    t = np.array([0., 1., 10., 60., 61., 120., 121.])
    v = np.array([2., 11.01, 59., 62., 121.])
    u = np.array([60., 120.])
    bins, kept = opportunities(u, t, v)
    require(list(kept) == [1., 60., 61., 120.], "membership test")
    probe = lambda a: (a, np.zeros((len(a), 7)))
    require(np.array_equal(bins, old["compare"](u, probe(t), probe(v), 0)[0]), "legacy bins")
    z = np.array([0., 60., 120.])
    vals = lambda t, a: (t, np.array(a), np.zeros(3))
    a = vals(z, [1., 6., 6.])
    b = vals(z+30, [1., 1., 1.])
    require(anchors(a, b) == [(60, 5)], "known floor")
    # A 30 s tie must use the earlier of the two opposite phase readings.
    phase = (z+30, np.ones(3), np.array([0., 1., 0.]))
    require(list(old["align"](a, phase)[3]) == [True, True, False], "minute-end tie")
    require(old["bounds"](a, vals(z+150, [1., 1., 1.]))[1] == 5, "legacy 90 s boundary")
    require(not anchors(a, vals(z+150.01, [1., 1., 1.])), "outside 90 s")
    require(not anchors(a, vals(z+30, [0., 1., 1.])), "broken positive span")
    require(not anchors(a, vals(np.array([30., 91., 151.]), [1., 1., 1.])), "broken step")
    # At 10 m/s, 4.5 km reaches the midpoint but neither boundary.
    require(list(project(z/2, [(60., 4.5)], 10, 0, 0)) == [False, True, False], "midpoint")
    require(project(z/2, [(60., 4.5)], 0, 30, .5).all(), "zero velocity")
    require(project(z/2, [(60., 4.75)], 12.5, 0, 0).all(), "inclusive 4 km")
    require(project(z/2, [(60., 4.75)], 12, 1, 0).all(), "both endpoints")
    print("Edge checks passed")


def survey(old, frame, records, tags, target):
    a, b = [old["bins"](frame, k) for k in tags]
    u, sep = old["align"](a, b)[:2]
    wa, wb = [records[k][0] for k in tags]
    idx, t = opportunities(u, wa[0], wb[0])
    require(np.array_equal(idx, old["compare"](u, wa, wb, 0)[0]), "legacy candidate rows")
    high = sep >= 4
    covered = np.unique(idx)
    print(*tags, "aligned bins, >=4, candidate bins, starts",
          len(u), high.sum(), len(covered), len(t))
    print("original flag: starts, bins", high[idx].sum(), high[covered].sum())
    max_floor = max(old["bounds"](a, b).max(), old["bounds"](b, a).max())
    ab, ba = anchors(a, b), anchors(b, a)
    windows = ab+ba
    print("anchors A/B", len(ab), len(ba), ">=4", sum(q >= 4 for _, q in windows),
          "original/retained max km", f"{max_floor:.6f}",
          f"{max((q for _, q in windows), default=0):.6f}")
    if target:
        indices, x = idx[high[idx]], t[high[idx]]
        require((high.sum(), len(np.unique(indices)), len(x)) == (16, 7, 273), "target changed")
    else:
        require(max_floor < 4 and len(t) == 26806 and len(covered) == 611, "field check")
        indices, x = idx, t
    print("v e h | starts, any, all")
    for scenario in GRID:
        result = project(x, windows, *scenario)
        print(*scenario, "|", *summary(indices, result))
    main = project(x, windows, *PRIMARY)
    limit = speed_limit(x, windows)
    print("all-start speed ceiling m/s", "none" if limit is None else f"{limit:.8f}")
    if limit is not None:
        require(project(x, windows, limit-1e-6, 1, 0).all() and
                not project(x, windows, limit+1e-6, 1, 0).all(), "speed inversion")
    if target:
        print("bin, starts, primary certified, minute bound km")
        for rank, k in enumerate(np.unique(indices), 1):
            print(rank, (indices == k).sum(), main[indices == k].sum(), f"{sep[k]:.6f}")
    leave = []
    for k in np.unique(indices):
        keep = indices != k
        leave.append([keep.sum(), *summary(indices[keep], main[keep])])
    print("leave bin: n, certified, any, all (componentwise ranges)")
    print("min", *np.min(leave, axis=0), "max", *np.max(leave, axis=0))
    omit = []
    redundant = []
    for j, (u0, level) in enumerate(windows):
        rest = windows[:j]+windows[j+1:]
        omit.append(summary(indices, project(x, rest, *PRIMARY)))
        ends = project(np.array([u0-60, u0]), rest, *PRIMARY)
        redundant.append(bool(ends.all()))
        if target:
            print("omit anchor", j+1, "starts/any/all", *omit[-1], "both ends", int(ends.all()))
    if omit:
        print("leave anchor min", *np.min(omit, axis=0), "max", *np.max(omit, axis=0))
    print("other anchors certify both ends", sum(redundant), "of", len(windows))


def main(folder, clall, root):
    source = root/"experiments/norway-overlap/check.py"
    sha = sha256(source.read_text(encoding="utf-8").encode()).hexdigest()
    require(sha == REPLAY, "use the pinned T-3596 reader")
    old = run_path(str(source))
    edge_checks(old)
    frame, ok, extra = old["load_sources"](folder, clall, root)
    survey(old, frame, ok|extra, ["sw19_255b", "sw19_255c"], True)
    survey(old, frame, ok|extra, ["sw19_241a", "sw19_241b"], False)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
