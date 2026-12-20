"""Independent sensor context for the selected April run. No audio or clock calibration in MAT."""

import csv
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import S, read
from views import link_index

HASHES = {
    "a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}


def sensor(root, k):
    p = Path(root) / "S06" / ("sw15_091" + k + "prh10.mat")
    assert sha256(p.read_bytes()).hexdigest() == HASHES[k]
    m = loadmat(p, variable_names=["p", "fs", "pitch", "roll", "head"], squeeze_me=True)
    assert m["fs"] == 10 and m["p"].ndim == 1
    return m


def at(d, start, duration=31.6):
    i, j = round(start * 10), round((start + duration) * 10)
    data = d["p"][i : j + 1]
    assert len(data) > 0 and np.isfinite(data).all()
    return data


def fmt(v):
    return [round(float(x), 3) for x in v]


def limits(v):
    return fmt([min(v), median(v), max(v)])


def main(root, folder):
    raw = read(root, "S19A")
    names = {"a": "sw091a003_15145", "b": "sw091b002_13142"}
    vv = {
        k: [c for c in raw[z] if c.row >= {"a": 2684, "b": 2754}[k]]
        for k, z in names.items()
    }
    t = {k: q[0].t / S for k, q in vv.items()}
    data = {k: sensor(folder, k) for k in "ab"}
    tags = defaultdict(set)
    with (Path(root) / "S19A/sw103a.csv").open() as f:
        for r in csv.DictReader(f):
            if r["Tag"].startswith("sw091"):
                h, m, s = map(int, r["TagOnTime"].split(":"))
                tags[r["Tag"][-1]].add((r["Name"], h * 3600 + m * 60 + s))
    print("metadata", dict(tags), "first starts", t)
    dt = next(iter(tags["b"]))[1] - next(iter(tags["a"]))[1]
    off = t["a"] - t["b"]
    print("label difference", dt, "first acoustic", off, "mismatch", round(dt - off, 6))
    left, right = (
        {r: v for r, v in raw.items() if r.startswith("sw091" + k)} for k in "ba"
    )
    f, r = link_index(left, right)
    matches = [
        (x.t / S, (ls[0][2].t - x.t) / S, x.row, ls[0][2].row)
        for x, ls in f.items()
        if len(ls) == 1 and len(r[ls[0][2]]) == 1
    ]
    near = [q for q in matches if abs(q[1] - off) < 1]
    print(
        "unique cross-tag fingerprints",
        len(matches),
        "within 1s of opening",
        len(near),
        "range",
        limits([x[1] for x in near]),
    )
    for x in sorted(m for m in matches if abs(m[0] - t["b"]) > 60):
        print("external timing", x[2:], round(x[0], 3), round(x[1], 4))
    for k, z in data.items():
        d = at(z, t[k])
        dt0 = round(t[k] * 10)
        tilt = z["pitch"][dt0 : dt0 + 317]
        print(
            k,
            "depth m endpoints",
            fmt([d[0], d[-1]]),
            "change",
            round(float(d[-1] - d[0]), 3),
            "pitch deg",
            limits(np.rad2deg(tilt)),
        )
        for radius in [1, 10, 15, 60]:
            diff = [
                (a[-1] - a[0])
                for j in range(-radius * 10, radius * 10 + 1)
                if len(a := at(z, t[k] + j / 10))
            ]
            print("origin +/-", radius, "s", "change m", limits(diff))
        # Context: clock-relative position of most recent 10-m crossing and observed continuation.
        before = np.flatnonzero(z["p"][:dt0] < 10)
        after = np.flatnonzero(z["p"][dt0:] < 10)
        print(
            "since last <10m",
            (dt0 - before[-1]) / 10 if len(before) else None,
            "next <10m",
            after[0] / 10 if len(after) else None,
        )
    for tag, s1, s2 in [
        ("own clocks", t["a"], t["b"]),
        ("hold B, TagOnTime", t["b"] + dt, t["b"]),
        ("hold A, TagOnTime", t["a"], t["a"] - dt),
    ]:
        a, b = at(data["a"], s1), at(data["b"], s2)
        print(
            tag,
            "depths at start/end",
            fmt([a[0], a[-1], b[0], b[-1]]),
            "A-B",
            limits(a - b),
        )
    # No motion-based shift used for the acoustic result. Show non-uniqueness across dive bands.
    for prior, post in [(-90, 0), (0, 32), (32, 122), (-90, 122)]:

        def diff(sh, prior=prior, post=post):
            return np.median(
                abs(
                    at(data["a"], t["a"] + prior + sh, post - prior)
                    - at(data["b"], t["b"] + prior, post - prior)
                )
            )

        pool = [(diff(i / 10), i / 10) for i in range(-150, 151)]
        print(
            "nearest depths window",
            prior,
            post,
            "MAD, delta",
            fmt(min(pool)),
            "as read vs labels",
            fmt([diff(0), diff(dt - off)]),
        )
    # Within each pair the same role on both tags. Log only descriptive depths, no animal assignments.
    for j in range(0, 16, 2):
        print(
            "pair",
            1 + j // 2,
            "depth a,b",
            fmt([at(data[k], vv[k][j].t / S)[0] for k in "ab"]),
        )


if __name__ == "__main__":
    main(*sys.argv[1:])
