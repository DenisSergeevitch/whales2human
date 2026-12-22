"""Independent row-level replay of the retained decisions, plus pressure checks."""
import csv
import sys
from decimal import Decimal as D
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter


def gap(r, k):
    return D(r[f"ICI{k}"])


def series(r):
    t = D(r["TsTo"])
    yield t
    for k in range(1, int(r["nClicks"])):
        t += gap(r, k)
        yield t


def speed(d, k):
    return (d[k-10]-d[k-60])/5


def read(d, tag):
    m = loadmat(next(d.glob(f"sw*_{tag}prh10.mat")), squeeze_me=True,
                variable_names=["p", "pitch", "fs"])
    assert m["fs"] == 10
    p = m["p"]
    p[0] = p[1]
    return np.roll(median_filter(p, 5), 2), m["pitch"]


def visit(d, k, level):
    ok = d[k:k+12049] <= level
    at = np.flatnonzero(np.convolve(ok, np.ones(50, int), "valid") == 50)
    return at[0]/10 if len(at) else 1200


def main(root, report):
    with (root/"sperm-whale-dialogues.csv").open(newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    hits = np.zeros(9, int)
    total = np.zeros(9, int)
    n = 0
    decoy = np.zeros(21, int)
    linked = []
    visited = set()
    strata = {True: [], False: []}
    stress = {k: 0 for k in (-30, -5, -1, 0, 1, 5, 30)}
    for line in report.read_text().splitlines():
        if not line.startswith("case "):
            continue
        _, row, a, b, fast, sa, sb, angle, delay, onset, fifth, _ = line.split(maxsplit=11)
        x = rows[int(row)]
        assert x["REC"][2:6] == a and x["Whale"] == "1"
        assert (row, b) not in visited
        visited.add((row, b))
        n += 1
        left = [r for r in rows.values() if r["REC"][2:6] == a and int(r["nClicks"]) >= 5]
        right = {i: r for i, r in rows.items() if r["REC"][2:6] == b}
        # Recover just the published modal bin, independently of the first program.
        mode = round(D(onset)/10**9-D(x["TsTo"]))
        anchors = [(D(u["TsTo"]), D(v["TsTo"])-D(u["TsTo"])) for v in right.values() for u in left
                   if v["nClicks"] == u["nClicks"] and
                   round(D(v["TsTo"])-D(u["TsTo"])) == mode and
                   max(abs(gap(u, k)-gap(v, k)) for k in range(1, 5)) < D(".002")]
        offsets = [d for t, d in anchors]
        assert len(offsets) >= 5
        shift = median(offsets)
        times = list(series(x))
        t1, t5 = times[0]+shift, times[4]+shift
        assert t1*10**9 == int(onset) and t5*10**9 == int(fifth)
        quick = t5-t1 < D(".5")
        assert int(quick) == int(fast)
        i, j = int(10*t1), int(10*t5)
        d, pitch = read(root, b)
        p, _ = read(root, a)
        u = int(10*times[0])
        v, w = speed(d, i), speed(p, u)
        theta = np.rad2deg(median(pitch[i-19:i-9]))
        np.testing.assert_allclose([v, w, theta], [float(sb), float(sa), float(angle)], atol=1e-8)
        wait = visit(d, j, 10)
        away = wait == 1200
        assert wait == min(float(delay), 1200)
        own = v >= .9
        strata[away].append(d[i-10])
        for h in stress:
            k = i+10*h
            stress[h] += int((speed(d, k) >= .9 or d[k-10] > 50) == away)
        recent = d[i-609:i-9]
        assert len(recent) == 600
        # Has a complete visit ended at or before the last pre-cue sample?
        shallow = np.convolve((d[4:i-9] <= 10).astype(int), np.ones(50, int), "valid")
        ends = np.flatnonzero(shallow == 50) + 4 + 50
        elapsed = (i-10-ends[-1])/10 if len(ends) else None
        before = [d[i-10] > 50, None if elapsed is None else elapsed >= 60,
                  max(recent) > 50]
        for k, pred in enumerate([quick, own, own or theta <= -45, *before,
                                  *(None if feature is None else own or feature for feature in before)]):
            if pred is not None:
                total[k] += 1
                hits[k] += int(pred == away)
        changes = [level for level in [5, 15] if (visit(d, j, level) == 1200) != away]
        print("history", row, "B m", round(d[i-10], 2), "since", elapsed,
              "peak", round(max(recent), 2), "outcome flips", changes)

        def match(offset):
            return [(k, r) for k, r in right.items()
                    if r["Whale"] != "1" and int(r["nClicks"]) >= 5 and
                    abs(D(r["TsTo"])-t1-offset) <= D(".2") and
                    all(abs(gap(r, h)-gap(x, h)) < D(".002") for h in range(1, 5))]

        decoy += np.array([len(match(h)) for h in range(-10, 11)])
        if len(match(0)) == 1:
            (k, r), = match(0)
            z = list(series(r))[:5]
            competing = {m for m, r2 in right.items() if m != k for t in series(r2)
                         if any(abs(t-q) < D(".002") for q in z)}
            m, l = int(z[0]*10), int(z[-1]*10)
            target = visit(d, l, 10) == 1200
            acoustic = z[-1]-z[0] < D(".5")
            print("copy", row, k, "A minus B mapped fifth ms", float(1000*(t5-z[4])),
                  "competitors", sorted(competing), "B depth", round(d[l], 2))
            linked.append([acoustic == target, (speed(d, m) >= .9) == target,
                           (speed(d, m) >= .9 or
                            np.rad2deg(median(pitch[m-19:m-9])) <= -45) == target,
                           (speed(d, m) >= .9 or d[m-10] > 50) == target])
        if row in ("1532", "2061"):
            span = float(t5-t1)
            dz = float(min(abs(d[i:j+1]-p[u])))
            nearest = min(anchors, key=lambda a: abs(a[0]-times[0]))
            print("path", row, "first depth", p[u], "dz", dz, "interval", span,
                  "shortfall ms", [round(1000*((dz-h)/c-span), 3)
                                   for c in (1536, 1600) for h in (0, 20)])
            print("anchor", row, "distance s", float(nearest[0]-times[0]),
                  "range ms relative to median", float(1000*(min(offsets)-shift)),
                  float(1000*(max(offsets)-shift)))
            print("depth each 10 s", row, np.round(d[j:j+601:100], 2).tolist())
            near = min(right, key=lambda k: abs(D(right[k]["TsTo"])-t1))
            delta = D(right[near]["TsTo"])-t1
            minute = d[j:j+600]
            vel = (d[j:j+649]-d[j-50:j+599])/5
            onset = np.flatnonzero(np.convolve(vel >= .9, np.ones(50, int), "valid") == 50)
            print("trace", row, "depths at fifth", p[int(times[4]*10)], d[j],
                  "min", min(minute), "at", np.argmin(minute)/10,
                  "descent", onset[0]/10 if len(onset) else None,
                  "nearest", near, float(delta))
    print("speed or 50m stress", stress)
    print("highest return, lowest stay", max(strata[False]), min(strata[True]))
    print("wrong and true alignments", decoy.tolist())
    print("on B", len(linked), np.sum(linked, axis=0).tolist())
    print("correct", hits.tolist(), "of", total.tolist())
    assert n == 12 and hits[:3].tolist() == [12, 10, 10]


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
