"""Chosen after the score. Where do the false alarms come from, and does one bird make them?

  after.py DIR SETS     DIR as in score.py. The quick tests only
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

data, n = s.read(sys.argv[1]), int(sys.argv[2])
size = {k: [sum(len(x) for p in s.make(data, k, i) for x in p) for i in range(50)] for k in s.KINDS[:10]}
print("calls in a set, mean of 50:", {k: round(sum(v) / 50) for k, v in size.items()})

print("\nAll 32 real pairs at once")
whole, s.PAIRS = s.PAIRS, len(data["real"])
for test in ("T-124", "T-178", "T-1027", "T-2381", "T-2381 whole", "T-2408", "T-2573"):
    print(" ", test, s.run(test, data, "real", 0))
s.PAIRS = whole

print("\nT-124 and T-178 with the pairs spread over more dates (planned: 7)")
for test in ("T-124", "T-178"):
    for s.DATES in (7, 16):
        for kind in ("lonely", "strangers"):
            s.summary([s.run(test, data, kind, i) for i in range(n)], f"{test}, {s.DATES}, {kind}")
s.DATES = 7

print("\nWithout one of the two birds that give most lonely recordings, 12 pairs a set")
s.PAIRS = 12
for bird in ("B1", "B4"):
    less = dict(data, alone=[x for x in data["alone"] if x[0] != bird], real=[x for x in data["real"] if bird not in x[:2]])
    less["company"] = [x for a, b, k, u, v in less["real"] for x in ((a, "F2F", k, u), (b, "F2F", k, v))]
    print(f"  without {bird}: {len(less['alone'])} lonely recordings, {len(less['real'])} real pairs")
    for test in ("T-124", "T-178", "T-1027", "T-2381 whole"):
        for kind in ("lonely", "real"):
            if kind == "real" and len(less["real"]) < 12:
                continue
            s.summary([s.run(test, less, kind, i) for i in range(n)], f"{test}, {kind}")
