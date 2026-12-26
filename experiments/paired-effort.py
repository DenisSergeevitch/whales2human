"""T-3404. Cross-tag forecast from primitive vectors of S2648R v1."""
from collections import Counter
import gzip
import hashlib
from pathlib import Path
import struct
import sys
from typing import NamedTuple

import numpy as np

SHA = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
GROUPS = ("199a 199b 199c", "182a 182b", "186a 186b", "244a 245a", "255b 255c", "259a 259b")
STEP = np.log(1.05)


class Track(NamedTuple):
    time: np.ndarray
    depth: np.ndarray
    effort: np.ndarray
    strokes: np.ndarray
    valid: np.ndarray
    stop: float
    row: np.ndarray
    start: np.ndarray
    end: np.ndarray


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Need S2648R experiment_clean.RData v1")

    def strings(offset, n):
        pos = offset-base
        if struct.unpack_from(">I", raw, pos+4)[0] != n:
            raise ValueError("string count")
        pos += 8
        for _ in range(n):
            kind, size = struct.unpack_from(">Ii", raw, pos)
            if kind & 255 != 9 or not -1 <= size <= 65535:
                raise ValueError("string header")
            pos += 8
            yield raw[pos:pos+max(size, 0)]
            pos += max(size, 0)

    def vector(offset, n, dtype=">f8"):
        pos = offset-base
        if struct.unpack_from(">I", raw, pos+4)[0] != n:
            raise ValueError("vector count")
        return np.frombuffer(raw, dtype, n, pos+8)

    with gzip.open(path) as f:
        base, n = 177151528, 37301
        f.seek(base)
        raw = f.read(230738000-base)
        names = list(strings(230734150, 182))
        if [names[i] for i in (0, 1, 2, 6, 20, 23, 25, 36)] != [
                b"datetime", b"Deploy", b"sfromtot", b"depth_first",
                b"odba_rms", b"fluken", b"audits", b"Session"]:
            raise ValueError("mtab_all")
        time, seconds, depth, effort, strokes, audits = [
            vector(k, n) for k in (177151536, 178084153, 179277817,
                                   183455641, 184350889, 185290117)]
        deploy = np.array(list(strings(177450028, n)))
        baseline = np.array(list(strings(188572693, n))) == b"Baseline"

        # Event locations from @gulldan's click-imprint/intervals.py (#2648).
        base, n = 527381899, 53567
        f.seek(base)
        raw = f.read(534988661-base+1024)
        levels = raw.index(struct.pack(">II", 16, 44), 16+4*n)
        tags = list(strings(base+levels, 44))
        ids = vector(527381907, n, ">i4")
        elapsed = vector(527596981, n)
        utc = vector(528025525, n)
        duration = vector(528454145, n)
        buzz = np.array(list(strings(528882689, n))) == b"BUZZ"

    print("mtab_all fluken zeros", (strokes == 0).sum(), len(strokes))
    result = {}
    for group, year in zip(GROUPS, ("05", "17", "17", "19", "19", "19")):
        for tag in group.split():
            name = f"sw{year}_{tag}".encode()
            ix = np.flatnonzero(deploy == name)
            t = np.rint(1000*time[ix]).astype(np.int64)
            origin = time[ix]-seconds[ix]
            hit = buzz & (ids == tags.index(name)+1)
            if not (len(ix) and np.all(np.diff(t) == 60000) and np.ptp(origin) < .001
                    and hit.any() and np.max(abs(utc[hit]-elapsed[hit]-origin[0])) < 1
                    and np.all(np.isfinite(duration[hit]) & (duration[hit] > 0))):
                raise ValueError(tag)
            s = origin[0]+elapsed[hit]
            start, end = [np.rint(1000*x).astype(np.int64) for x in (s, s+duration[hit])]
            stop = min(t[~baseline[ix]], default=np.inf)
            print("source", tag, len(ix), len(s), np.max(abs(utc[hit]-s)))
            result[tag] = Track(t, depth[ix], effort[ix], strokes[ix],
                                baseline[ix] & (audits[ix] == 1), stop, ix+1, start, end)
    return result


def history(x, i):
    if i < 5:
        return None
    w = slice(i-5, i)
    z, f, e = x.depth[i-5:i+1], x.strokes[w], x.effort[w]
    if not (x.valid[w].all() and np.isfinite(z).all() and z[-1] >= 100
            and np.isfinite(f).all() and min(f) >= 0 and np.isfinite(e).all() and min(e) > 0):
        return None
    return [z[-1], z[-1]-z[-2], z[-1]-z[0], np.log(e[-1]), np.log(e).mean(), f[-1], f.mean()]


def cases(tracks, shift, dates):
    for group in dates:
        names = group.split()
        for a, b in zip(names, names[1:]+names[:1]):
            A, B = tracks[a], tracks[b]
            stop = min(A.stop+shift, B.stop)
            counts = Counter()
            for i, t in enumerate(B.time):
                if t >= stop:
                    counts["protocol"] += 1
                    continue
                j = A.time.searchsorted(t-shift, side="right")-1
                if j < 0 or t-shift-A.time[j] >= 60000:
                    counts["alignment"] += 1
                    continue
                ha, hb = history(A, j), history(B, i)
                if ha is None or hb is None:
                    counts["history/depth"] += 1
                    continue
                age = t-shift-A.end
                recent = (15000 <= age) & (age < 75000)
                older = (195000 <= age) & (age < 255000)
                if any(((abs(B.start-A.start[k]-shift) <= 1000)
                        & (abs(B.end-A.end[k]-shift) <= 1000) & (B.end <= t)).any()
                       for k in np.flatnonzero(recent | older)):
                    counts["copy"] += 1
                    continue
                ca = ((A.time[j-5] < A.end) & (A.end <= A.time[j]) & ~(recent | older)).sum()
                cb = ((B.time[i-5] < B.end) & (B.end <= t)).sum()
                design = ha+[ca]+hb+[cb, abs(ha[0]-hb[0]), (t-shift-A.time[j])/1000]
                cue = int(recent.any())
                if (t+60000 > stop or not B.valid[i] or not np.isfinite(B.effort[i])
                        or B.effort[i] <= 0):
                    counts[f"lost{cue}"] += 1
                    continue
                counts[f"score{cue}"] += 1
                yield group[:3], B.row[i], design, [np.log(B.effort[i]), cue, int(older.any())]
            print("counts", shift, a, b, len(B.time), dict(counts))


def run(tracks, shift, dates=GROUPS):
    groups, rows, features, labels = map(np.asarray, zip(*cases(tracks, shift, dates)))
    summary = []
    for group in dates:
        test = groups == group[:3]
        x = features[~test]
        mu, scale = x.mean(axis=0), x.std(axis=0)
        scale[np.ptp(x, axis=0) == 0] = 1
        z = (features-mu)/scale
        y = labels[~test]
        coef = np.linalg.solve(z[~test].T @ z[~test]+10*np.eye(z.shape[1]),
                               z[~test].T @ (y-y.mean(axis=0)))
        pred = z[test] @ coef+y.mean(axis=0)
        target = labels[test]
        residual = target[:, 1:]-pred[:, 1:].clip(0, 1)
        forecasts = np.column_stack((pred[:, 0], pred[:, :1]+STEP*residual))
        errors = forecasts-target[:, :1]
        slope = 2*np.mean(errors[:, 0]*residual[:, 0])
        curve = np.mean(residual[:, 0]**2)
        if not shift and dates == GROUPS:
            for row, actual, est, q in zip(rows[test], target, forecasts, pred[:, 1:]):
                print("case", group[:3], row, *actual, *est, *q.clip(0, 1))
        n = int(target[:, 1].sum())
        scores = np.mean(errors**2, axis=0)
        print("date", shift, group[:3], len(target), n, *scores, slope, curve)
        summary.append([*scores, slope, curve])
    for drop in [None, *range(len(dates))]:
        print("omit", shift, dates[drop][:3] if drop is not None else "none",
              *np.mean([s for k, s in enumerate(summary) if k != drop], axis=0))


def check_strokes(tracks, path):
    # Post hoc. Only use complete pairs with identical UTC and depth samples.
    import rdata

    digest = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Need S160W")
    m = rdata.read_rda(path)["mtab"]
    updated = {}
    for group in GROUPS[3:]:
        for tag in group.split():
            x = tracks[tag]
            rows = m[m.ind == "sw19_"+tag]
            t = np.rint(rows.datetime.to_numpy()*1000).astype(np.int64)
            if not np.isin(x.time, t).any():
                print("disjoint grids", tag, x.time[0]-t[0])
                continue
            idx = np.searchsorted(t, x.time)
            np.testing.assert_array_equal(t[idx], x.time)
            np.testing.assert_array_equal(rows.depth_first.to_numpy(dtype=float)[idx], x.depth)
            f = rows.fluken.to_numpy(dtype=float, na_value=np.nan)[idx]
            print("exact", tag, len(idx), (f > 0).sum(), np.isfinite(f).sum())
            updated[tag] = x._replace(strokes=f)
    dates = [g for g in GROUPS[3:] if all(k in updated for k in g.split())]
    print("matched pairs without stroke variation")
    run(tracks, 0, dates)
    print("matched pairs with S160W strokes")
    run(updated, 0, dates)


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for offset in (0, -15000, 15000):
        run(data, offset)
    if len(sys.argv) == 3:
        check_strokes(data, Path(sys.argv[2]))
