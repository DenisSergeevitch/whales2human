"""T-238. Compare tag file time with Tønnesen et al. (2018), Fig. 1a,d."""
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy.io import loadmat


def pinned(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    return path


def profile(root, calf):
    pdf = pinned(root / "T18.pdf", "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf")
    if calf:
        tag = pinned(root / "S06/sw16_133bprh13.mat",
                     "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3")
        lo, hi, zero, scale = 55, 115, 61.794, 400 / (115.588 - 61.794)
        offsets = np.arange(20000, 26001) / 10
    else:
        tag = pinned(root / "S06/sw16_133aprh10.mat",
                     "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261")
        lo, hi, zero, scale = 263, 326, 270.185, 800 / (318.6 - 270.185)
        offsets = np.arange(76001) / 10
    print(tag.name)
    calls = pinned(root / "dialogues.csv",
                   "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    with pymupdf.open(pdf) as doc:
        paths = [d for d in doc[3].get_drawings()
                 if lo <= d["rect"].y0 < hi and d["rect"].x0 > 210 and d["color"]]
    # Manually located axes in PDF points, including the 0 and 4 hour ticks.
    def seconds(x):
        return (x - 217.895) * 14400 / (421.761 - 217.895)

    curve = max((d for d in paths if d["color"] == (0., 0., 0.)),
                key=lambda d: len(d["items"]))["items"]
    if not all(v[0] in ("l", "c") for v in curve):
        raise ValueError("Check depth path")
    # Use the end of each straight or cubic segment, never the control points.
    times = seconds(np.array([v[-1].x for v in curve]))
    depth = (np.array([v[-1].y for v in curve]) - zero) * scale
    bars = [(seconds(d["rect"].x0), seconds(d["rect"].x1)) for d in paths
            if np.allclose(d["color"], (.75, 0, .75), atol=.01)]
    data = loadmat(tag, variable_names=["p", "fs"], squeeze_me=True)
    p, fs = data["p"], data["fs"]
    deep = depth > 10

    def error(offset):
        u = (times[deep] + offset) * fs
        i = np.floor(u).astype(int)
        estimate = p[i] + (u - i) * (p[i+1] - p[i])
        return np.mean(abs(estimate - depth[deep]))
    origin = min(offsets, key=error)
    print(len(curve), "vertices after start,", sum(deep), "deep,", len(bars), "bars")
    print(f"Origin {origin:.1f} s, end {times[-1]+origin:.1f} s, MAE {error(origin):.3f} m")
    labels = pinned(root / "labels.csv",
                    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    for path in (calls, labels):
        with path.open(encoding="utf-8", newline="") as f:
            starts = [float(r["TsTo"]) for r in csv.DictReader(f)
                      if r["REC"].startswith("sw133b" if calf else "sw133a")]

        def inside(offset):
            return sum(any(a-1 <= t-offset <= b+1 for a, b in bars) for t in starts)

        print(path.name, len(starts), "inside as elapsed", inside(0),
              "as file time", inside(origin),
              "shifted by -60, -30, 30, 60 s", [inside(origin-k) for k in (-60, -30, 30, 60)])
    return p, fs


def adult_links(root, adult, calf):
    """Use S19A times directly, independently of the checker's S01 offset bins."""
    with (root / "dialogues.csv").open(encoding="utf-8", newline="") as f:
        original = [(i, v) for i, v in enumerate(csv.DictReader(f), 2)
                    if v["REC"].startswith("sw133")]
    with (root / "labels.csv").open(encoding="utf-8", newline="") as f:
        labels = [r for r in csv.DictReader(f) if r["Tag"].startswith("sw133")]

    def key(r):
        return tuple(round(float(r[f"ICI{k}"]), 7) for k in range(1, 5))

    def line(r):
        (i, v), = [(i, v) for i, v in original
                   if v["REC"] == r["REC"] and key(v) == key(r)]
        return i, float(v["TsTo"]) - float(r["TsTo"])

    def prior(sensor, r, shift=0):
        p, fs = sensor
        t = float(r["TsTo"]) + shift

        def at(u):
            return np.median(p[int((u-1)*fs)+1:int(u*fs)+1])
        return at(t) - at(t-6)

    a = [r for r in labels if r["Tag"] == "sw133a"]
    b = [r for r in labels if r["Tag"] == "sw133b"]
    print("Adult S01 minus S19A seconds", sorted({round(line(r)[1], 4) for r in a}))
    print("Calf S01 minus S19A seconds", sorted({round(line(r)[1], 4) for r in b}))
    print("adult calf lines, offset s, max gap difference ms, max IPI difference ms, prior 6 s (m)")
    linked = []
    for x in a:
        for y in b:
            if min(int(x["nClicks"]), int(y["nClicks"])) < 5:
                continue
            diff = max(abs(u-v) for u, v in zip(key(x), key(y)))
            if diff <= .001:
                linked.append((x, y))
                ipi = max(abs(float(x[k])-float(y[k])) for k in ("IPI1", "IPI2", "IPI3"))
                print(line(x)[0], line(y)[0], f"{float(x['TsTo'])-float(y['TsTo']):.4f}",
                      f"{1000*diff:.4f} {ipi:.4f} {prior(adult,x):+.3f} {prior(calf,y):+.3f}",
                      x["Name"], x["IDN"], x["Focal"], y["Whale"])
    for shift in (-1, -.5, 0, .5, 1):
        exceptions = [line(y)[0] for x, y in linked
                      if max(prior(adult, x, shift), prior(calf, y, shift)) >= 0]
        print("shift s", shift, "both rose", len(linked)-len(exceptions), "exceptions", exceptions)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    baby = profile(folder, True)
    adult_links(folder, profile(folder, False), baby)
