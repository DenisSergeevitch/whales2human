"""Independent source reconstruction and explicitly post-hoc checks. No scorer imports."""

import sys
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import rdata

PINS = (
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
)
W = 60000
WIDTHS = [60000, 10000, 1000, 100]
N = 9999


def checked(values, reference):
    if list(values) != list(reference):
        raise ValueError((values, reference))


def msec(x):
    return round(Decimal(str(x)) * 1000)


def common(a, b):
    left = max(a.index.min(), b.index.min())
    right = min(a.index.max(), b.index.max()) + W
    return [f[(f.index >= left) & (f.index + W <= right)] for f in (a, b)]


def modern(path):
    data = rdata.read_rda(path)
    m = data["mtab"]
    keep = np.asarray(data["fitBool_baseline"], dtype=float) == 1
    f = m.loc[keep & m.BUZZ_pres.isin([0, 1])].copy()
    f.index = f.datetime.map(msec)
    for a, b, expected in [
        ("241a", "241b", (997, 997, 284, 267, 241, 121)),
        ("244a", "245a", (308, 307, 68, 61, 21, 11)),
        ("255b", "255c", (472, 473, 118, 198, 73, 39)),
        ("259a", "259b", (240, 240, 98, 106, 127, 64)),
    ]:
        g, h = common(f[f.ind == "sw19_" + a], f[f.ind == "sw19_" + b])
        x = set(g[g.BUZZ_pres == 1].index)
        y = set(h[h.BUZZ_pres == 1].index)
        phase = (h.index.min() - g.index.min()) % W
        counts = [sum(v + d in y for v in x) for d in [phase - W, phase] if abs(d) < W]
        checked([len(g), len(h), len(x), len(y), sum(counts), max(counts)], expected)
        print(a, b, "overlap diagonals", counts)


def early(path, zipfile):
    m = rdata.read_rda(path)["mtab"]
    with ZipFile(zipfile) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as f:
        bytag = pd.read_csv(f, usecols=["ind", "sfromtot"], dtype=str)
    for key in ["199a", "199b", "199c", "182a", "182b", "186a", "186b"]:
        name = ("sw05_" if key[0:3] == "199" else "sw17_") + key
        g = m[m.Tag_ID.eq(name) & m.Session.eq("Baseline") & m.nBUZZ.notna()].copy()
        g.index = g.Start_UTC.map(msec)
        if key[:3] != "199":
            cap = "2017-07-01 22:18" if key[:3] == "182" else "2017-07-06 04:12"
            g = g[g.index + W <= pd.Timestamp(cap, tz="UTC").value // 1000000]
        times = np.array(
            sorted(msec(x) for x in bytag.loc[bytag.ind == name, "sfromtot"])
        )
        g["starts"] = [
            times[(times >= lo) & (times < lo + W)] + t - lo
            for t, lo in zip(g.index, g.sfromtot.map(msec), strict=True)
        ]
        yield key, g


def main(paths):
    for file, pin in zip(paths, PINS, strict=True):
        if sha256(file.read_bytes()).hexdigest() != pin:
            raise ValueError("input version mismatch")
    modern(paths[0])
    tags = dict(early(*paths[1:]))
    rng = np.random.default_rng(1320)
    shifts = {k: rng.integers(0, 600, N) * 100 for k in tags}
    sims = {k: np.zeros((2, N), dtype=int) for k in ["199", "182", "186"]}
    totals = Counter()
    exact = Counter()
    for a, b, truth, counts in [
        ("199a", "199b", (3, 5), (82, 191, 5, 0)),
        ("199a", "199c", (8, 5), (77, 215, 5, 3)),
        ("199b", "199c", (2, 2), (170, 212, 0, 3)),
        ("182a", "182b", (1, 0), (52, 41, 0, 0)),
        ("186a", "186b", (2, 2), (39, 122, 2, 1)),
    ]:
        g, h = common(tags[a], tags[b])
        x, y = np.concatenate(g.starts.to_list()), np.concatenate(h.starts.to_list())
        checked(
            (
                len(x),
                len(y),
                sum(g.starts.map(len) != g.nBUZZ),
                sum(h.starts.map(len) != h.nBUZZ),
            ),
            counts,
        )
        i, j = np.where(abs(y[None, :] - x[:, None]) < 130000)
        xx, yy = x[i], y[j]
        lag = yy - xx
        d = np.abs(lag)
        near = (d > 0) & (d <= 10000)
        checked((sum(near & (lag > 0)), sum(near & (lag < 0))), truth)
        exact[a[:3]] += sum(truth)
        fixed = (d > 2000) & (d <= 8000)
        print(a, b, "stable at +/-2 s", int(fixed.sum()), "of", sum(truth))
        totals["clock"] += int(fixed.sum())
        for width in WIDTHS:
            xa = xx - (xx - g.index.min()) % width
            ya = yy - (yy - h.index.min()) % width
            for offset in [ya - xa, xa - ya]:
                totals["forced", width] += int(
                    ((offset >= width) & (offset <= 10000 - width)).sum()
                )
                totals["possible", width] += int(
                    ((offset > -width) & (offset < 10000 + width)).sum()
                )
            totals["all origins", width] += int(
                ((d >= 2 * width) & (d <= 10000 - 2 * width)).sum()
            )
        sa, sb = shifts[a], shifts[b]
        for u, v in zip(xx, yy, strict=True):
            # Block phase shifts inside a minute preserve the count of every bin.
            du = u - (u - g.index.min()) % W
            dv = v - (v - h.index.min()) % W
            wrap = abs((dv + (v - dv + sb) % W) - (du + (u - du + sa) % W))
            rigid = abs((v + sb - 30000) - (u + sa - 30000))
            for k, delta in enumerate([wrap, rigid]):
                sims[a[:3]][k] += (delta > 0) & (delta <= 10000)
    for width, expected in zip(
        WIDTHS, [(0, 424), (0, 97), (28, 30), (30, 30)], strict=True
    ):
        checked([totals["forced", width], totals["possible", width]], expected)
    print("clock and resolution checks", totals)
    for k, which in enumerate(["wrap", "rigid"]):
        for group in [*sims, "all"]:
            ref = sum(sims.values())[k] if group == "all" else sims[group][k]
            observed = sum(exact.values()) if group == "all" else exact[group]
            upper = int((ref >= observed).sum())
            print(
                which,
                group,
                int(observed),
                float(ref.mean()),
                np.quantile(ref, [0.025, 0.975]),
                upper,
                (1 + upper) / (1 + N),
            )
    print("independent reference checks passed")


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))
