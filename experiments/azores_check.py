"""Re-read both plots, then check timing using only strips before issue."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
from statistics import median

import numpy as np
import pymupdf

from .azores_angles import Decision, PANELS, HASHES, analyze, match, select

VISUAL = {
    "211b": [121,128,257,262,267,392,398,431,558,564,568,598,645,653,657,662],
    "222a": [972,1138,1146,1152,1158,1220,1224,1285,1311,1378],
    "222b": [127,173,179,208,217,252,259,286,295,329,332,362,370,400,405,
             410,444,456,462,471,480,487,510,517,524,538,542,557,562,567,571,641,649],
    "226a": [905,912,941,1026,1206,1267,1310,1322,1332,1337,1379,1394],
    "228a": [160,165,186,191,210,218,301,306,310,541,545,551,564,584],
}


def align(x, y):
    best = np.zeros((len(x)+1, len(y)+1), int)
    for i, t in enumerate(x, 1):
        for j, u in enumerate(y, 1):
            best[i, j] = max(best[i-1, j], best[i, j-1], best[i-1, j-1]+(abs(t-u) <= 10))
    return best[-1, -1]


def clusters(weights, minimum=3, mass=0):
    lo = hi = -10
    for x in [*np.nonzero(weights >= minimum)[0], 2000]:
        if x > hi+3:
            if lo >= 0 and sum(weights[lo:hi+1]) >= mass:
                yield (lo+hi)/2
            lo = x
        hi = x


def orange(pic):
    return (pic[:, :, 0] > pic[:, :, 2]+100) & (pic[:, :, 0] > pic[:, :, 1]+45)


def read(pdf, index):
    pix = pymupdf.Pixmap(pdf, index)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3).astype(int)


def unpack(p, a, d, trim=False):
    own = orange(a[p.top:p.bottom+1, p.x:p.x+601]).sum(0)
    ref = orange(d[p.zero-5:p.zero+81, 104:p.end]).sum(0)
    x = np.array(list(clusters(own)))*60/p.scale
    y = np.array(list(clusters(ref)))*25/22
    scores = [align(q, y) for q in (x, x*5-30, x*5+30, x*5)]
    assert len(match(x*5, y)) == scores[-1]
    dark = (a[p.top+6:p.bottom-5, p.x:p.x+595] < 130).all(2)
    dark[:, :6] = False
    mid = int(round((p.bottom-p.top)/2))-6
    dark[mid-2:mid+3, :8] = False
    marks = [np.array(list(clusters(dark.sum(0), 1, m)))*300/p.scale for m in (0, 10)]
    z = np.full((3, d.shape[1]), np.nan)
    for j in range(110, p.end-5):
        h = [k*500/31 for k in range(-2, 75) if min(d[p.zero+k, j]) < 190
             and (not trim or max(d[p.zero+k, j]) >= 50)]
        if h:
            z[:, j] = median(h), min(h), max(h)
    print(p.tag, "orange, matches", len(x), *scores,
          "dark raw / cleaned", *map(len, marks))
    return z, x*5, *marks


def scan(p, z, own, other):
    # Work backwards from candidate issues on the image columns.
    for j in range(130, p.end-5):
        t = (j-104)*25/22
        if (j-104+13)*25/22 > min(p.minutes, 180000/p.scale):
            continue
        if p.tag == "226a" and j+13 > 1005:
            continue
        if not (z[j] < 300 and all(z[k] < 500 for k in range(j-12, j+1))):
            continue
        if not all(np.isfinite(z[k]) for k in range(j+1, j+14)):
            continue
        n = 0
        while z[j-13-n] >= 500:
            n += 1
        if n < 10 or not z[j-13-n] < 500:
            continue
        def earlier(v):
            return any(6 <= t-u <= 36 for u in v)
        yield Decision(p.tag, j, t, z[j], n*25/22, earlier(own), earlier(other),
                       max(z[j+1:j+14]) < 500)


def verify(rows, log):
    expected = [s.split() for s in log.read_text().splitlines() if s.startswith("trial ")]
    assert len(expected) == len(rows) == 61
    for r, (_, tag, col, t, z, deep, *flags) in zip(rows, expected):
        assert (r.tag, r.x) == (tag, int(col))
        assert np.allclose(r[2:5], list(map(float, [t, z, deep])), atol=.0051)
        assert tuple(r[5:]) == tuple(map(int, flags))
    for k in (0, 1):
        loss = Counter()
        n = Counter()
        for r in rows:
            forecast = 20-10*(r.depth >= 100)+15*(r.deep >= 40)+15*r.own+20*k*r.cue
            loss[r.tag[:3]] += (forecast-100*int(r.delay))**2
            n[r.tag[:3]] += 1
        print("independent score", sum(loss[d]/n[d] for d in n)/40000)


def earlier_pixels(row, p, a, shift, guard):
    tile = a[p.top+9:p.bottom-8, p.x+9:p.x+592]
    times = np.arange(9, 592)*300/p.scale
    def enough(mask, t):
        keep = (t >= row.issue-36) & (t <= row.issue-guard)
        weights = mask[:, keep].sum(0)
        return bool(len(weights) >= 7 and max(np.convolve(weights, np.ones(7), "valid")) >= 10)
    return row._replace(own=enough(orange(tile), times),
                        cue=enough((tile < 130).all(2), times+shift))


def weights(rows):
    # Average within dates, then give equal weight to dates.
    by_day = []
    for day in sorted({r.tag[:3] for r in rows}):
        day_values = []
        for r in rows:
            if r.tag[:3] == day:
                s = (.2 if r.depth < 100 else .1)+.15*(r.deep >= 40)+.15*r.own
                e = r.delay-s
                day_values.append([e*r.cue, r.cue, e**2, (e+.1*r.cue)**2, (e+.1)**2, r.delay])
        by_day.append(np.mean(day_values, axis=0))
    print("cue residual, rate, shared, subtract if cued, subtract always, zero",
          np.mean(by_day, axis=0).round(7))


def main(path, log):
    with pymupdf.open(path) as pdf:
        first, second = sorted(pdf[5].get_images(), key=lambda x: -x[3])
        for obj, raw, expected in zip((first, second), (True, False), HASHES, strict=True):
            stream = pdf.xref_stream_raw if raw else pdf.xref_stream
            assert hashlib.sha256(stream(obj[0])).hexdigest() == expected
        a, d = read(pdf, first[0]), read(pdf, second[0])
    inputs = {p.tag: (p, *unpack(p, a, d)) for p in PANELS}
    original, clean, visual = [], [], []
    for p, z, own, other, revised in inputs.values():
        original.extend(scan(p, z[0], own, other))
        clean.extend(scan(p, z[0], own, revised))
        hand = (np.array(VISUAL[p.tag])-p.x)*300/p.scale
        visual.extend(select(p, z[0], own, hand, Counter(), guard=10))
    verify(original, log)
    print("ticks removed", sum(x.cue != y.cue for x, y in zip(original, clean)))
    analyze(clean)
    print("visual guard 10")
    analyze(visual)
    for shift, guard in ((0, 6), (0, 10), (0, 15), (-5, 6), (5, 6)):
        cases = [earlier_pixels(r, inputs[r.tag][0], a, shift, guard) for r in original]
        print("pixel shift, guard", shift, guard)
        analyze(cases, (shift, guard) == (0, 6))
        if (shift, guard) == (0, 6):
            weights(cases)
            for r in cases:
                if r.cue:
                    print("pixel cue", r.tag, r.x, r.own, r.delay)
            print("shallower than 100")
            analyze([r for r in cases if r.depth < 100])
            print("no deepening")
            analyze([r for r in cases if r.depth <= inputs[r.tag][1][0, r.x-2]])
    for idx in (1, 2):
        print("depth extreme", idx)
        alt = [r for p, z, own, other, _ in inputs.values() for r in scan(p, z[idx], own, other)]
        analyze(alt)
        analyze([earlier_pixels(r, inputs[r.tag][0], a, 0, 6) for r in alt])

    clean_inputs = [(p, *unpack(p, a, d, True)) for p in PANELS]
    for clearance in (6, 10):
        alt = []
        for p, z, own, other, _ in clean_inputs:
            z[0, p.end-clearance+1:] = np.nan
            alt.extend(earlier_pixels(r, p, a, 0, 6)
                       for r in scan(p, z[0], own, other))
        print("color check, clearance", clearance)
        analyze(alt)
        weights(alt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    main(args.paper, args.log)
