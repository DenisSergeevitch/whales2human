"""Reconstruct the gap opportunities from list times and sensor coverage."""
from collections import Counter, defaultdict
from pathlib import Path
import math
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs

STEP = {"091a": 6432, "078c": 16346}
# Bad pressure spans in deciseconds. Start-of-file faults cannot reach trimmed wear.
FAULT = {"114a": [(119733, 119754)], "119b": [(10212, 10213), (28198, 28198)],
         "078a": [(39991, 39991)], "078b": [(35240, 35276)],
         "115b": [(70383, 70416), (70925, 70954)], "133a": [(293990, 293991)]}


def ticks(path):
    labels = {f'"{tag}"'.encode(): tag for tag in inputs.TAGS}
    records = defaultdict(list)
    n = 0
    with path.open("rb") as src:
        next(src)
        for line in src:
            _, time, label, _ = line.split()
            if label in labels:
                n += 1
                if math.isfinite(float(time)):
                    records[labels[label]].append(float(time))
    result = {k: np.unique(v) for k, v in records.items()}
    distinct = sum(map(len, result.values()))
    print("listed finite distinct", n, sum(map(len, records.values())), distinct)
    assert distinct == 512475
    return result


def detect(x, hidden, key, wear, a, p, dives, cuts):
    size = 8 + hidden
    grid = np.lib.stride_tricks.sliding_window_view(x, size)
    left, right = grid[:, 0], grid[:, -1]
    u, v = grid[:, 3], grid[:, 4 + hidden]
    sides = np.diff(grid, axis=1)[:, [0, 1, 2, -3, -2, -1]]
    h = np.median(sides, axis=1)
    w = v - u
    offset = np.where((key == "091a") & (left > 6432), 11.23, 0)
    t = (u+v)/2 - offset
    i = np.floor(10*t).astype(int)
    step = STEP.get(key, -1000)
    lo, hi = wear
    keep = np.ones(len(i), dtype=bool)

    def select(test, reason):
        cuts[reason] += int(np.count_nonzero(keep & ~test))
        keep[:] &= test

    def coverage(before, after):
        start = np.minimum(left-offset, (i-before)/10)
        end = np.maximum(right-offset, (i+after)/10)
        return (start >= lo) & (end < hi) & ((end < step-30) | (start > step+30))

    def finite(samples, before, after):
        bad = np.r_[0, np.cumsum(~samples)]
        return bad[(i-before).clip(0, len(samples))] == bad[(i+after+1).clip(0, len(samples))]

    cuts["windows"] += len(i)
    select((h >= .4) & (h <= 1) & (abs(sides - h[:, None]) <= .1*h[:, None]).all(1), "pace")
    select((w/h >= 1.9) & (w/h <= 2.1), "width")
    if hidden:
        for gap in (grid[:, 4]-u, v-grid[:, 4]):
            select((gap >= .9*h) & (gap <= 1.1*h), "inner")
    if key == "091a":
        select((right < 6432) | (left > 6432), "clock")
    select(coverage(42, 11), "wear")
    valid = np.isfinite(a).all(1)
    select(finite(valid, 42, 11) & np.isfinite(p[i.clip(0, len(p)-1)]), "invalid")
    cuts["recovered"] += int(keep.sum())
    select(coverage(255, 55), "wide")
    select(finite(valid & np.isfinite(p), 255, 55), "nonfinite")
    for start, end in FAULT.get(key, []):
        select((i+55 < start-10) | (i-255 > end+10), "fault")
    dive = np.full(len(i), -1)
    for k, r in enumerate(dives):
        inside = ((np.minimum(left-offset, (i-255)/10) >= int(r["start_s"]))
                  & (np.maximum(right-offset, (i+55)/10) < int(r["end_s"])))
        assert (dive[inside] == -1).all()
        dive[inside] = k
    select(dive >= 0, "outside_dive")
    cuts["usable"] += int(keep.sum())
    return np.rec.fromarrays([np.flatnonzero(keep)+1, dive[keep], t[keep], i[keep],
                              p[i[keep]], h[keep], w[keep]], names="id,dive,t,i,p,h,w")


def panel(root):
    inputs.tags(root)
    times = ticks(root / "clall.txt")
    wear = {r["tag"]: (int(r["on_whale_s"])+30, int(r["off_whale_s"])-30)
            for r in inputs.rows(inputs.WEAR)}
    data = inputs.rows(inputs.NOSE)
    budgets = [Counter(), Counter()]
    sources = []
    for tag in inputs.TAGS:
        key = tag[-4:]
        path = root / "S06" / (tag + "prh10.mat")
        m = loadmat(path, squeeze_me=True, variable_names=["fs", "A", "p"])
        a, p = m["A"], m["p"]
        assert m["fs"] == 10 and a.shape == (len(p), 3) and len(p) >= 10*wear[tag][1]
        dives = sorted((r for r in data if r["tag"] == tag), key=lambda r: int(r["start_s"]))
        d, h = [detect(times[tag], k, key, wear[tag], a, p, dives, cuts)
                for k, cuts in enumerate(budgets)]
        sources.append((key, path, dives, d, h))
    for label, cuts, expected in zip("DH", budgets, (57, 239271)):
        print(label, *[f"{k}={v}" for k, v in cuts.items()])
        assert cuts["recovered"] == expected
    return sources


if __name__ == "__main__":
    panel(Path(sys.argv[1]))
