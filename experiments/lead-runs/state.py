"""Exploratory context using only depth and speed from before each predicted continuation."""

import sys
from collections import Counter
from hashlib import sha256
from math import floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import manifest
from runs import S, prepare, read, selected, windows


def load_depth(folder):
    tags = {}
    off = {
        "061b": 26830,
        "078a": 35600,
        "085a": 34260,
        "106a": 30655,
        "114b": 23390,
        "119a": 33470,
    }
    # If flag absent only the extent of the finite sensor record can be checked.
    for name, digest, *_ in manifest("motion.tsv"):
        k = name[5:9]
        p = Path(folder) / "S06" / name
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        z = loadmat(p, squeeze_me=True, variable_names=["p", "fs"])
        fs = float(z["fs"])
        x = z["p"].astype(float)
        if k in off:
            x = x[: int((off[k] - 30) * fs)]
        x[0] = x[1]
        width = round(0.5 * fs)
        width += int(width % 2 == 0)
        y = np.roll(median_filter(x, size=width, mode="nearest"), width // 2)
        y[: width - 1] = np.nan
        tags["sw" + k] = (fs, y)
        print(
            "sensor",
            k,
            "Hz",
            fs,
            "duration after screen",
            round(len(x) / fs, 1),
            "missing",
            int((~np.isfinite(x)).sum()),
        )
    return tags


def state(w, tags, delta=0):
    fs, y = tags[w.key[0][:6]]
    tf = w.calls[3].t / S + 0.5 + delta
    j = [floor(fs * (tf - a)) for a in [0, 1, 6]]
    if min(j) < 0 or max(j) >= len(y) or not np.isfinite(y[j]).all():
        return None
    now, prev, prev6 = y[j]
    return float(now), float((prev - prev6) / 5)


def tbl(pairs, k, rule):
    z = Counter()
    for w, (d, s) in pairs:
        z[(w.switch, bool(rule(d, s)), w.held(k))] += 1
    return [
        (
            lab,
            *[
                (z[(sw, active, True)], z[(sw, active, True)] + z[(sw, active, False)])
                for active in [True, False]
            ],
        )
        for sw, lab in [(True, "change"), (False, "same")]
    ]


def main(root, folder):
    tags = load_depth(folder)
    raw = read(root, "S19A")
    ev = windows(prepare(raw, selected(raw))[0], 999)
    for k in [4, 6]:
        e = [w for w in ev if len(w.calls) >= 2 * k]
        for delta in [0, -10, 10]:
            a = [
                (w, state(w, tags, delta))
                for w in e
                if state(w, tags, delta) is not None
            ]
            print(
                "pairs required",
                k,
                "origin",
                delta,
                "windows",
                len(e),
                "covered",
                len(a),
                "missing",
                [(w.loc) for w in e if state(w, tags, delta) is None],
            )
            fast = lambda d, s: d > 10 and s >= 0.9
            print(" W02 descent vs rest", tbl(a, k, fast))
            print(" any positive vs rest", tbl(a, k, lambda d, s: s > 0))
            b = [x for x in a if x[0].day not in ["2015-03-02", "2015-04-01"]]
            print(" omit 2 March and 1 April", tbl(b, k, fast))
            if delta == 0:
                for day in sorted({x.day for x, _ in a}):
                    part = [(w, q) for w, q in a if w.day == day]
                    print(" ", day, tbl(part, k, fast))
                for w, (d, s) in a:
                    if w.switch:
                        print(
                            "   case",
                            w.loc,
                            w.order,
                            round(d, 2),
                            round(s, 3),
                            "descent",
                            int(fast(d, s)),
                            "held",
                            int(w.held(k)),
                        )


if __name__ == "__main__":
    main(*sys.argv[1:])
