"""Can two sets of one-minute stroke counts share one event sequence?"""
import argparse
from bisect import bisect_left, bisect_right
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
STEP = 600  # tenths of seconds


def counts(frame, tag):
    sub = frame[frame.ind == "sw19_"+tag].sort_values("datetime")
    ts = sub.datetime.to_numpy(float)*10
    x = sub.fluken.to_numpy(float)
    if not (len(x) and np.all(np.isfinite(x)) and np.all(x >= 0)
            and np.all(x == np.rint(x)) and np.all(abs(ts-np.rint(ts)) < .001)
            and np.all(np.diff(np.rint(ts)) == STEP)):
        raise ValueError(f"{tag} unresolved")
    return int(round(ts[0])), list(map(int, x))


def bounds(a, b):
    """At each b edge compare counts with the enclosing a edges."""
    start, x = a
    later, y = b
    prefix = list(accumulate(x, initial=0))
    edges = [start+STEP*i for i in range(len(prefix))]
    low, high = [], []
    for j, total in enumerate(accumulate(y, initial=0)):
        t = later+j*STEP
        i = bisect_right(edges, t)-1
        if i >= 0:
            low.append((prefix[i]-total, i, j))
        i = bisect_left(edges, t)
        if i < len(edges):
            high.append((prefix[i]-total, i, j))
    return max(low), min(high)


def restrict(series, start):
    t, x = series
    first = int(-((t-start)//STEP))
    end = (start+30*STEP-t)//STEP
    return t+first*STEP, x[first:end]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rdata", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    if sha256(args.rdata.read_bytes()).hexdigest() != SHA:
        raise ValueError("S160W input required")
    # Synthetic counts on aligned and staggered grids.
    reference = (0, [1, 2, 1])
    for peer in (reference, (300, [1, 2])):
        lo, hi = bounds(reference, peer)
        assert lo[0] <= hi[0]
    lo, hi = bounds(reference, (300, [4, 0]))
    assert lo[0] > hi[0]
    m = rdata.read_rda(args.rdata)["mtab"]
    for pair in ("248", "250"):
        a, b = (counts(m, pair+k) for k in "ab")
        print(pair, "bins", len(a[1]), len(b[1]), "b phase seconds", (b[0]-a[0]) % STEP/10)
        for shift in (0, -1, 1):
            lo, hi = bounds(a, (b[0]+10*shift, b[1]))
            print("b shift (s)", shift, "lower/upper (value, a edge, b edge)", lo, hi,
                  "feasible", lo[0] <= hi[0])
        first = max(a[0], b[0])
        last = min(t+len(x)*STEP for t, x in (a, b))
        total = (last-first)//(30*STEP)
        success = [0, 0, 0]
        for i in range(total):
            start = first+i*30*STEP
            left = restrict(a, start)
            t, x = restrict(b, start)
            flags = []
            for j, offset in enumerate((0, -1, 1)):
                lo, hi = bounds(left, (t, x[offset:]+x[:offset]))
                ok = lo[0] <= hi[0]
                success[j] += ok
                flags.append(int(ok))
            if args.details:
                print(pair, "block", i+1, "bins", len(left[1]), len(x), "fits", flags)
        print("blocks", total, "fits as-is, rotate right, rotate left", success)


if __name__ == "__main__":
    main()
