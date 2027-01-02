"""Recount 199c using a second-indexed depth lookup and backward endpoint pairing."""
from pathlib import Path
from math import ceil, floor
from statistics import median
from hashlib import file_digest
from bisect import bisect_right
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def depth(records, minutes, end):
    m = minutes[:, 0]
    mid = (m[0]+m[-1])/2
    u = np.rint(m).astype(int)
    assert np.allclose(m-u, .2, atol=1e-6)
    # Store nearest reading at each candidate second once, before any shift.
    index = {}
    for t, z in records:
        if abs(t-end) <= 600:
            continue
        for s in range(ceil(t-1.2), floor(t+.8)+1):
            v = (abs(t-(s+.2)), t, z)
            if s not in index or v < index[s]:
                index[s] = v
    lower = u.min()-7200
    table = np.full(u.max()+7201-lower, np.nan)
    for s, (_, _, z) in index.items():
        if 0 <= s-lower < len(table):
            table[s-lower] = z

    def fit(side):
        grid = np.arange(-7200, 7201)
        hits = np.zeros(len(grid), int)
        ok = side & (abs(m-end) > 600)
        for s, z in zip(u[ok], minutes[ok, 1]):
            hits += abs(table[s-lower-grid]-z) <= 3
        def errors(shift):
            e = abs(table[u[ok]-lower-shift]-minutes[ok, 1])
            return e[np.isfinite(e)]
        best = min(grid[hits == hits.max()], key=lambda x: (median(errors(x)), abs(x), x))
        e = errors(-7)
        print("winner", best, "at -7", len(e), int(sum(e <= 3)),
              "%.4f %.4f" % (median(e), np.quantile(e, .9)))
        return best

    assert fit(m < mid) == -7
    assert fit(m >= mid) == -6
    return mid


def check(clall, path):
    with clall.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == audit.score.CLICKS
    with clall.open("rb") as f:
        raw = [line.split() for line in f if b'"sw05_199c"' in line]
    records = sorted((float(r[1]), float(r[3])) for r in raw)
    ids, t, utc, d, lab, _ = audit.audit_columns(path)
    # Connected components of interval endpoints. Open before closing on ties.
    points = []
    for x, length in zip(t[(ids == 4) & (lab == b"RC")], d[(ids == 4) & (lab == b"RC")]):
        if length > 0:
            points.extend([(round(x*1e6), -1), (round((x+length)*1e6), 1)])
    refs = []
    active = 0
    for x, step in sorted(points):
        active -= step
        if active == 0:
            refs.append(x)
    assert len(refs) == 384
    end = refs[152]
    mid = depth(records, audit.score.tables(path)["sw05_199c"][1], end/1e6)*1e6
    times = np.array(sorted({round(t*1e6) for t, _ in records}))
    gaps = np.diff(times)
    cut = np.flatnonzero((gaps < 300000) | (gaps > 2000000))+1
    trains = [x[-1] for x in np.split(times, cut) if len(x) >= 4]
    cue = sorted(utc[(ids == 3) & (lab == b"SC")])[6]-median((utc-t)[ids == 4])
    last = min(trains, key=lambda x: abs(x-end))
    print("last minus cue ms", round((last/1e6-cue)*1000, 1))
    assert round((last/1e6-cue)*1000, 1) == 481.5
    assert times[bisect_right(times, last)]-last > 2000000
    for half in (0, 1):
        def keep(x):
            return (x >= mid) == half and abs(x-end) > 600000000
        a = [x for x in refs if keep(x)]
        b = [x for x in trains if keep(x)]
        counts = {}
        for shift in range(-30, 31):
            j = len(b)
            hits = 0
            for x in reversed(a):
                z = x-shift*1000000
                j = bisect_right(b, z+500000, hi=j)
                if j and b[j-1] >= z-500000:
                    hits += 1
                    j -= 1
            counts[shift] = hits
        result = len(a), counts[0], counts[-7], max(v for k,v in counts.items() if k)
        print("half", half, *result)
        assert result == [(314, 271, 3, 32), (53, 30, 0, 2)][half]
    print("verified")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
