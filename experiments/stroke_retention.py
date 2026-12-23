"""Post hoc T-700 bound on stroke detections that could share times."""
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
STEP = 600  # tenths of seconds


def read_bins(m, name):
    z = m[m.ind == "sw19_"+name].sort_values("datetime")
    raw = z.datetime.to_numpy(float)*10
    t = np.rint(raw).astype(np.int64)
    x = z.fluken.to_numpy(float)
    if not (np.all(abs(raw-t)<.001) and np.all(np.diff(t) == STEP)
            and np.isfinite(x).all() and np.all(x == np.floor(x)) and np.all(x >= 0)):
        raise ValueError(f"Invalid time grid or counts for {name}")
    return t, x.astype(int)


def match(x, y):
    """One start time of a one-minute bin per detection, sorted."""
    i = j = hits = 0
    while i < len(x) and j < len(y):
        if x[i]+STEP <= y[j]:
            i += 1
        elif y[j]+STEP <= x[i]:
            j += 1
        else:
            i += 1
            j += 1
            hits += 1
    return hits


def main(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W")
    assert match([0, 0, 600], [500, 600, 600]) == 2
    assert match([0], [STEP]) == 0
    table = rdata.read_rda(path)["mtab"]
    for tag in ("248", "250"):
        a, b = [read_bins(table, tag+suffix) for suffix in "ab"]
        first, last = max(a[0][0], b[0][0]), min(a[0][-1], b[0][-1])

        def kept(series, trim):
            t, n = series
            inside = (first <= t) & (t <= last)
            return t[inside][trim:inside.sum()-trim], n[inside][trim:inside.sum()-trim]

        for trim in (0, 1):
            t, left = kept(a, trim)
            u, right = kept(b, trim)
            x = np.repeat(t, left)
            print(tag, "trim", trim, "bins", len(t), len(u), "counts", left.sum(), right.sum())
            for shift in (0, -1, 1):
                v = u+10*shift
                y = np.repeat(v, right)
                number = match(x, y)
                # Nearest-minute comparator has a unique partner on these grids.
                idx = np.abs(t[:, None]-v).argmin(axis=1)
                assert len(set(idx)) == len(t) and np.all(abs(t-v[idx]) < STEP)
                nearest = np.minimum(left, right[idx]).sum()
                print("b shift (s)", shift, "max pairs", number, "nearest", nearest,
                      "retained fractions", round(2*number/(len(x)+len(y)), 7),
                      round(2*nearest/(len(x)+len(y)), 7))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
