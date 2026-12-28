"""Independent fixed-angle recount and direct products of weekly states."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import grid
from run import series
from source import AXES, calendar, readings, verify


def distance(x, y, unit):
    return abs((x - y + 180*unit) % (360*unit) - 180*unit)


def regroup(t, az, key, unit, reverse=False):
    """Count via sorted bearings at one origin. Regroup directly by distance."""
    scale = 2*unit
    x = (2*np.rint(az*unit).astype(np.int64)) % (360*scale)
    y = np.sort(x)
    ring = np.r_[y-360*scale, y, y+360*scale]
    centre = np.arange(-180, 180)*scale + key
    c = centre % (360*scale)
    counts = (np.searchsorted(ring, c + 6*scale, side="left")
              - np.searchsorted(ring, c - 6*scale, side="right"))
    priority = np.lexsort((-centre if reverse else centre, -counts))
    taken = []
    for i in priority:
        if counts[i] < 30:
            break
        if any(distance(i, j, 1) < 13 for j in taken):
            continue
        taken.append(i)
        which = np.flatnonzero(distance(x, centre[i], scale) < 6*scale)
        assert len(which) == counts[i]
        gaps = np.diff(np.sort(t[which]))
        if ((gaps > .25) & (gaps < 1.6)).sum() >= 20:
            yield i, which


def bins(t, start):
    edges = (start + np.arange(-12, 13))*5
    # 'left' on both ends excludes a peak at the last edge.
    active = np.diff(np.searchsorted(np.sort(t), edges)) >= 2
    return int(active[:12].sum()), int(active[12:].sum())


def recount(files, folder, unit, reverse, keys):
    pieces = []
    for f, t, az in readings(files, folder):
        out = grid.sweep(f, t, az, unit, reverse)
        for key in sorted(set(keys)):
            pos = out.key.searchsorted(key, side="right") - 1
            matches = np.full(out.nearby.shape[1:], grid.MISSING)
            total = np.zeros((len(f.starts), 2), int)
            groups = list(regroup(t, az, key, unit, reverse))
            for i, members in groups:
                centre = 2*unit*i + key
                hit = distance(2*unit*f.original, centre, 2*unit) <= 12*unit
                for j, split in enumerate(f.starts):
                    b, a = bins(t[members], split)
                    total[j] += [b, a]
                    assert np.all(matches[hit, j] == grid.MISSING)
                    matches[hit, j] = a-b
            assert out.count[pos] == len(groups)
            assert np.array_equal(total[:, 0], out.before[pos])
            assert np.array_equal(total[:, 1], out.after[pos])
            assert np.array_equal(matches, out.nearby[pos])
        pieces.append(series(out, f.week))
    print(files[0].year, len(files), "files at keys", *sorted(set(keys)), "all agree",
          flush=True)
    return bounds.panel(pieces)


def intervals(name, panels):
    """No ratio optimizer. Reuse weekly tables, draw weeks by indexing them."""
    keep = []
    for p in panels:
        assert np.all((p.n > 0) == (p.n[0] > 0))
        q = p.subset(slice(None), p.n[0] > 0)
        _, use = np.unique(np.c_[q.n, q.d], axis=0, return_index=True)
        keep.append(q.subset(use, slice(None)))
    weeks = np.concatenate([p.weeks for p in keep])
    assert np.all(np.diff(weeks) > 0)
    picks = np.random.default_rng(0).choice(len(weeks), (4000, len(weeks)))
    rows = np.array(list(product(*(range(len(p.key)) for p in keep))))
    # Calculate the direct resample totals once per weekly array, then combine.
    samples = []
    for p in keep:
        draws = np.where(np.isin(picks, weeks.searchsorted(p.weeks)),
                         picks - weeks.searchsorted(p.weeks[0]), len(p.weeks))
        samples.append([sum(np.pad(x, ((0, 0), (0, 1)))[:, j] for j in draws.T)
                        for x in (p.n, p.d)])
    summaries = []
    for j in range(0, len(rows), 64):
        which = rows[j:j+64].T
        n = np.hstack([p.n[i] for p, i in zip(keep, which)])
        d = np.hstack([p.d[i] for p, i in zip(keep, which)])
        point = 100*d.sum(1)/(12*n.sum(1))
        den, num = [sum(x[k][i] for x, i in zip(samples, which)) for k in (0, 1)]
        ci = np.quantile(100*num/(12*den), [.025, .975], axis=1, method="linear")
        summaries.append(np.vstack((n.sum(1), point, ci)))
    n, val, lo, hi = np.hstack(summaries)
    ok = (n >= 300) & (len(weeks) >= 12) & (lo > -4) & (hi < 4)
    print(name, "unique weekly arrays", *(len(p.key) for p in keep),
          "products", len(n), "weeks", len(weeks), "N", int(n.min()), int(n.max()))
    print("point, lower, upper endpoint ranges",
          " ".join(f"{x.min():+.6f} {x.max():+.6f}" for x in (val, lo, hi)))
    print("inside margin", int(ok.sum()), "excludes zero", int(((lo > 0) | (hi < 0)).sum()),
          flush=True)
    low, high, left, right, _ = bounds.envelope(keep)
    assert low == val.min() and high == val.max()
    assert left <= lo.min() and right >= hi.max()


def main(folder):
    verify(folder)
    # Integer keys printed by the first run. Include the yearly and omitted-week
    # extrema even if they differ from the pooled ones.
    for label, unit, reverse, keys in [
            ("primary", 10**6, False, [[0, 850399, 1549707],
             [0, 688788, 1970784, 1300921, 1525987, 289451]]),
            ("reverse", 10**6, True, [[0, 871295, 65805], [0, 1799899, 944833]]),
            ("coarser", 10**4, False, [[0, 8505, 15499], [0, 6888, 19708]])]:
        print("Recount", label)
        panels = [recount(calendar(y), folder, unit, reverse, where)
                  for y, where in zip(AXES, keys)]
        if label == "primary":
            intervals(label, panels)
            for y, p in zip(AXES, panels):
                intervals(y, [p])
            intervals("without busiest week",
                      [p.subset(slice(None), p.weeks != 2849) for p in panels])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    main(Path(sys.argv[1]))
