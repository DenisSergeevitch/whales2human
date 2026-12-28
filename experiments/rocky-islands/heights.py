#!/usr/bin/env python3
"""How high above the ground does the hydrophone hang? NOAA lists 10 m for all. The echo of a whale right overhead comes 2 x height / speed of sound after the click, so 10 m allow 13.3 ms and 14.5 m allow 19.3 ms.

    python3 heights.py SETS/*.pkl > heights.txt

The way of each whale's echo is looked for as in ../seabed-copy/way.py, with one height after the other. A height that is too low forbids the true echo of a steep whale, and the way then collects less or runs along something else.
Printed for each place: what the ways of all whales with a score of 2 or more collect together. Only the delay of the echo has a part in this, not how much comes back.
"""
import pathlib, pickle, sys
from collections import defaultdict
import numpy as np
import islands
import region
from pairs import axis
from way import whale as follow

HEIGHTS = (10., 11., 12., 12.5, 13., 13.5, 14., 14.5, 15., 16., 17.)

if __name__ == "__main__":
    A, late = defaultdict(list), defaultdict(list)
    for f in sys.argv[1:]:
        for w in pickle.load(open(f, "rb")):
            D, depth, dep = axis(w["rate"])[2], region.depth(w["file"] + ".npz"), region.deployment(w["file"] + ".npz"); n = [follow(w["M"], depth, h, D) for h in HEIGHTS]; s = [q["score"] if q["tries"] < 3 else -9. for q in n]; A[w["place"]].append(s); k = n[-1]["each"] > 0
            if s[-1] >= 2: late[dep].append(float(n[-1]["D"][k].max()))
    print("height in m   " + " ".join(f"{h:6.1f}" for h in HEIGHTS)); every = sum(A.values(), [])
    for p, v in [*sorted(A.items()), ("all places", every)]: v = np.array(v); print(f"{p:13s} " + " ".join(f"{x:6.0f}" for x in np.where(v >= 2, v, 0).sum(0)) + f"   {len(v)} whales")
    print("\nLatest echo that was followed, with 17 m allowed, the three latest whales of each recorder, in ms"); print("\n".join(f"{d:13s} " + ", ".join(f"{x:.1f}" for x in sorted(v)[::-1][:3]) + f"   {len(v)} whales" for d, v in sorted(late.items())))
