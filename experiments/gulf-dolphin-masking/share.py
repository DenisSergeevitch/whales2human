"""How much of the recorded time has many dolphin clicks? Written after the review of 25 December 2026, for one number of the page.

  python3 -I share.py gulf-5min.csv.xz

Time is counted in pieces of 5 minutes, in two ways: where the dolphin lists were recording, as in part 6 of
after.py, and where the sperm whale list was recording as well.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gulf as G

rows = G.read(sys.argv[1])
print("share of recorded time with at least so many dolphin clicks in 5 minutes")
for s in G.SITES:
    k = [rows[s, n] for n in G.KINDS.values() if (s, n) in rows]
    on = np.all([x >= 0 for x in k], 0)
    dose = sum(np.maximum(x, 0) for x in k)
    for name, t in (("dolphin lists recording", on), ("whale list recording too", on & (rows[s, "sperm"] >= 0))):
        print(f"  {s}, {name:24s}: pieces {t.sum()}   " + "   ".join(f"{n:,} or more {(dose[t] >= n).mean():.4f}" for n in (1, 200, 1000)))
