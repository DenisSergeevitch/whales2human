"""Check the marked turns directly from source row numbers and elapsed clicks."""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view
from pyreadr import read_r

from . import buzz_level as level
from .buzz_slowing import check


# Recipient row, caller bin. Tag times in seconds UTC. 241 fails the first-half count.
ROWS = [(428, 1762), (1714, 375), (14373, 15377), (14380, 15384), (14609, 15613),
        (16432, 16130), (16554, 16252), (16565, 16263), (16640, 16338), (19661, 20867)]
CLOCK = {"241a": 30766, "241b": 34996.11, "255b": 25903, "255c": 28995,
         "259a": 33922, "259b": 37727, "182a": 60953, "182b": 62236}


def windows(times, k=20):
    if len(times) < k:
        return np.empty((0, k))
    w = sliding_window_view(times, k)
    return w[np.diff(w).max(axis=1) <= .100000001]


def common(x, y, width, reverse=False, k=20):
    # All possible diagonal alignments. Intersect allowable offset intervals.
    b = windows(y[(y > x[0]-width-1) & (y < x[-1]+width+1)], k)
    for a in windows(x, k):
        j, h = np.searchsorted(b[:, 0], [a[0]-width-.002001, a[0]+width+.002001])
        piece = b[j:h]
        if not len(piece):
            continue
        gaps = np.diff(piece)
        if reverse:
            gaps = gaps[:, ::-1]
        residual = gaps-np.diff(a)
        keep = np.all(abs(residual) <= .002001, axis=1)
        if not keep.any():
            continue
        drift = np.c_[np.zeros(sum(keep)), np.cumsum(residual[keep], axis=1)]
        begin = piece[keep, 0]
        lo = np.maximum(-width, begin-a[0]+drift.max(axis=1)-.002)
        hi = np.minimum(width, begin-a[0]+drift.min(axis=1)+.002)
        for n in np.flatnonzero(lo <= hi+1e-6):
            yield a[0], begin[n], lo[n], hi[n]


def detail(x, y, folder):
    path = folder/"sheets.zip"
    check(path, "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5")
    with zipfile.ZipFile(path) as f:
        table = pd.read_csv(f.open("IsojunnoMiller_2018_btab.csv"), low_memory=False)
    for tag in ("sw17_182b", "sw17_182a"):
        g = table[table.ind == tag]
        starts = g.sfromtot + CLOCK[tag[-4:]] - (20*3600+22*60+16.2)
        print(tag, "annotated intervals, seconds from cue bin",
              [(i+1, round(v, 2), round(v+g.duration[i], 2)) for i, v in starts.items()
               if v < 60 and v+g.duration[i] > 0])
    for reverse in (False, True):
        hits = np.array(list(common(x, y, 5, reverse)))
        print("reversed", reverse, "20-click windows", len(hits), "first and last A starts",
              hits[:, 0].min(), hits[:, 0].max(), "offset extrema", hits[:, 2].min(),
              hits[:, 3].max(), "B at or after A", (hits[:, 3] >= 0).sum(),
              "zero possible", ((hits[:, 2] <= 0) & (hits[:, 3] >= 0)).sum())
        if not reverse:
            print("B starts", hits[:, 1].min(), hits[:, 1].max())
            lo, hi = 20, 1+len(x)
            while hi-lo > 1:
                k = (lo+hi)//2
                if next(common(x, y, 5, k=k), None) is None:
                    hi = k
                else:
                    lo = k
            print("longest", lo, next(common(x, y, 5, k=lo)))
            counts = []
            for shift in range(-1200, 1201, 120):
                if shift:
                    u = y + shift
                    counts.append(sum(1 for _ in common(x, u[(u >= -6) & (u < 67)], 5)))
            print("shift counts", counts)


def local(table, path):
    # T-127 recording clocks vs relative exposure ticks on pages 94 and 110.
    from . import buzz_ffi as ffi

    check(path, ffi.PLOTS)
    start = 20*3600+22*60+16.2
    with ffi.pymupdf.open(path) as pdf:
        offsets = {}
        for tag in ("182a", "182b"):
            x, y = next(ffi.panel(pdf[ffi.EARLY[tag]-1]))
            x = x + 22*3600 + 18*60 - start
            t, z = np.asarray(table[tag]).T
            t = t+CLOCK[tag]-start
            for low, high in ((-600, 0), (60, 660), (0, 60)):
                use = (t >= low) & (t < high)
                loss = []
                for dt in np.arange(-100, 101)/10:
                    u = t[use]+dt
                    j = np.searchsorted(x, u).clip(1, len(x)-1)
                    j -= u-x[j-1] <= x[j]-u
                    r = (y[j]-z[use])[abs(u-x[j]) <= 3]
                    if len(r) < 30:
                        continue
                    loss.append([np.median(abs(r)), np.median(abs(r-np.median(r))), dt])
                if loss:
                    a = np.asarray(loss)
                    best = a[np.argmin(a[:, :2], axis=0), 2]
                    print("local", tag, low, use.sum(), best, a[:, :2].min(axis=0).round(3))
                    offsets[tag, low] = best
    for low in (-600, 60, 0):
        if not all((k, low) in offsets for k in table):
            continue
        for da, db in zip(offsets["182b", low], offsets["182a", low]):
            a, b = [np.unique(np.asarray(table[tag])[:, 0])+CLOCK[tag]+dt-start
                    for tag, dt in [("182b", da), ("182a", db)]]
            candidates = [(u, v, l, h) for u, v, l, h in
                          common(a[(a >= 0) & (a < 62)], b, 5) if u < 60]
            print("sensitivity", low, "B-A shift", round(db-da, 2), "forward, B no earlier",
                  len(candidates), sum(h >= 0 for _, _, _, h in candidates))


def same_whale(m, ticks):
    """Measurement control only. 248a and b were on the same whale."""
    def valid(k, length):
        g = m[m.ind == "sw19_248"+k].set_index("datetime").sort_index()
        assert (np.diff(g.index.to_numpy()) == np.timedelta64(60, "s")).all()
        keep = g.depth_first.notna() & g.BUZZ_pres.isin([0, 1])
        return g.loc[keep.rolling(length).sum() == length, ["BUZZ_pres", "depth_first"]].add_suffix("_"+k)

    joined = valid("a", 3).join(valid("b", 2), how="inner")
    np.testing.assert_array_equal(joined.BUZZ_pres_a, joined.BUZZ_pres_b)
    positive = joined.BUZZ_pres_a.to_numpy() > 0
    assert (len(joined), sum(positive)) == (558, 230)
    times = np.array([u.timestamp() % 86400 for u in joined.index])
    clocks = {}
    for k, zero in [("a", 16434), ("b", 23020)]:
        t, z = np.asarray(ticks["248"+k]).T
        t = t+zero
        assert np.all(np.diff(t) >= 0)
        ix = np.searchsorted(t, times).clip(1, len(t)-1)
        ix -= abs(t[ix-1]-times) < abs(t[ix]-times)
        err = abs(z[ix]-joined["depth_first_"+k].to_numpy())[abs(t[ix]-times) <= 1]
        med, p90 = np.percentile(err, [50, 90])
        print("depth control", k, len(err), med, p90)
        assert len(err) >= 30 and med <= 5 and p90 <= 15
        clocks[k] = np.unique(t)

    x, y = clocks.values()
    begin = max(x[0], y[0])+60
    n = int((min(x[-1], y[-1])-60-begin)//60)
    assert n == 534
    seen = {}
    for key, u, v in [("a", x, y), ("b", y, x)]:
        starts = windows(u)[:, 0]
        for pad in (0, 5):
            seen[key, pad] = np.searchsorted(starts, times+60+pad) > np.searchsorted(starts, times-pad)

        def bins(seq):
            return len({int((t-begin)//60) for t in seq if begin <= t < begin+60*n})

        print("overlap control", key, bins(starts),
              *(bins(r[0] for r in common(u, v, 5, rev)) for rev in (False, True)))
    a, b = seen["a", 0], seen["b", 0]
    print("feeding control", *(sum(positive & col) for col in (a, b, a & b, b & ~a, b & ~seen["a", 5])))


def candidates(x, y, row):
    source = windows(x)[:, 0]
    source = source[(source >= 0) & (source < 60)]
    assert len(source)
    for width in (5, 60):
        def nearby(v):
            return np.any(np.searchsorted(v, source+width+.002001, side="right") >
                          np.searchsorted(v, source-width-.002001))
        print("candidate", row, width, int(nearby(y)), int(nearby(windows(y)[:, 0])))


def main(folder, path, plots):
    check(path, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    groups = {k: [] for k in CLOCK}
    paired = {"182a": [], "182b": []}
    control = {"248a": [], "248b": []}
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, sec, tag, depth = line.split()
            k = tag[-5:-1].decode()
            if k in control and tag[1:5] == b"sw19" and depth != b"NA":
                control[k].append((float(sec), float(depth)))
            if k in groups and tag[1:5] in (b"sw17", b"sw19") and depth != b"NA":
                groups[k].append(float(sec))
                if k in paired:
                    paired[k].append((float(sec), float(depth)))
    local(paired, plots)
    for k, values in groups.items():
        groups[k] = np.unique(values) + CLOCK[k]
    for file, digest, tag, stamp, flag in [
        ("Supplementary_data.Rdata", level.LATE, "ind", "datetime", "BUZZ_pres"),
        ("Manuscript_mtab_etab.Rd", level.EARLY, "Tag_ID", "Start_UTC", "nBUZZ")]:
        check(folder/file, digest)
        m = read_r(str(folder/file))["mtab"]
        if flag == "BUZZ_pres":
            same_whale(m, control)
        for i, j in ROWS:
            if (i == 19661) != (flag == "nBUZZ"):
                continue
            a, b = m.iloc[j-1], m.iloc[i-1]
            t = a[stamp].timestamp() % 86400
            assert a[flag] > 0 and 120 <= (b[stamp]-a[stamp]).total_seconds() < 180
            x, y = groups[a[tag][-4:]]-t, groups[b[tag][-4:]]-t
            if a[tag][-4:-1] in ("255", "259"):
                candidates(x, y, i)
            print("marked", i, j, a[tag], b[tag], "20-click counts")
            for pad in (0, 5):
                # Allow a window to extend beyond the bin if it starts in it.
                z = x[(x >= -pad) & (x <= 62+pad)]
                print("pad", pad, [sum(1 for u, *_ in common(z, y, w, rev) if u < 60+pad)
                                  for w in (5, 60) for rev in (False, True)])
            if i == 19661:
                detail(x[(x >= 0) & (x < 60)], y, folder)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
