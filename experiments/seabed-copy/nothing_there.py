#!/usr/bin/env python3
"""Control: the same search where the bottom cannot be. 13.7 to 19.3 ms after the click there is no copy off a bottom 10 m below the microphone. Two spans of the same width, .9 to 6.5 and 6.5 to 12.1 ms, for comparison.

    python3 nothing_there.py nothing.pkl sets/g_*.pkl          Gulf only
    python3 nothing_there.py table nothing*.pkl > nothing_there.txt
"""
import pickle, sys
import numpy as np
import region
from pairs import axis
from way import follow, table

SPANS = (.9, 6.5), (6.5, 12.1), (13.7, 19.3)

if __name__ == "__main__":
    if sys.argv[1] == "table":
        R = [r for f in sys.argv[2:] for r in pickle.load(open(f, "rb"))]; print("share of whales whose best way scores 2 or more, and 3 or more\n\nplace     whales " + " ".join(f"{a:7.1f} to {b:4.1f} ms" for a, b in SPANS))
        for p in [*sorted({r[0] for r in R}), "all"]: Q = np.array([r[1] for r in R if p in (r[0], "all")]); print(f"{p:9s} {len(Q):6d} " + " ".join(f"{(q >= 2).mean():10.2f} {(q >= 3).mean():6.2f}" for q in Q.T))
        sys.exit()
    out = []
    for f in sys.argv[2:]:
        z = pickle.load(open(f, "rb")); D = axis(z["rate"])[2]
        for M in z["whales"]: L = np.maximum(table(M, region.depth(f), 99., D), -3.5); out.append((region.place(f), [follow(np.where((D >= a) & (D < b), L, -60.), M, D)["score"] for a, b in SPANS]))
    pickle.dump(out, open(sys.argv[1], "wb"))
