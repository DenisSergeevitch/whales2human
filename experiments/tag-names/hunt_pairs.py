"""How many pairs of hunts would the new clocks add to T-2501? Counts only: no length of a hunt is compared with a companion's end.

python3 -I hunt_pairs.py clall.txt DEPLOYMENTS.csv        needs numpy
A hunt, as in T-2501: clicks without a pause of 480 s, at least 5 min long, middle depth at least 250 m. Its end is seen if the tag stays on for 480 s more and the whale was at 100 m or deeper.
"""
import csv, sys
from collections import defaultdict
import numpy as np

# seconds to add to a time on each tag to get the time on 061a or 090a
CLOCK = {"sw15_061a": 0, "sw15_061b": 4986, "sw15_061c": 8818, "sw15_090a": 0, "sw15_090b": 1449, "sw15_090c": 4789}
off = {r["tag"]: float(r["off_whale_s"]) for r in csv.DictReader(open(sys.argv[2]))}; T, start = defaultdict(list), {}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        a = line.split(); t = a[2].strip('"')
        if t in CLOCK:
            T[t].append((float(a[1]), float(a[3]) if a[3] != "NA" else np.nan))
for t, shift in CLOCK.items():
    q = np.array(sorted(T[t], key=lambda r: r[0])); q = q[q[:, 0] <= off[t]]; c, z = q.T; k = np.flatnonzero(np.diff(c) >= 480); start[t] = []; unseen = 0
    for i, j in zip(np.r_[0, k + 1], np.r_[k, len(c) - 1]):
        if c[j] - c[i] >= 300 and np.nanmedian(z[i:j + 1]) >= 250:
            seen = c[j] + 480 <= off[t] and z[j] >= 100; unseen += not seen; start[t] += [c[i] + shift] * bool(seen)
    print(f"{t}: {len(start[t])} hunts with the end seen, {unseen} without")
total = 0
for a, b in (("sw15_061a", "sw15_061b"), ("sw15_061a", "sw15_061c"), ("sw15_090a", "sw15_090c"), ("sw15_090b", "sw15_090c")):
    g = np.array([abs(x - y) / 60 for x in start[a] for y in start[b]]); n = ((g >= 3) & (g < 15)).sum(); total += n
    print(f"{a} and {b}: pairs of hunts begun under 3 min apart {(g < 3).sum()}, 3 to 15 min {n}, 15 to 60 min {((g >= 15) & (g < 60)).sum()}")
print(f"new pairs of hunts begun 3 to 15 min apart: {total}")
