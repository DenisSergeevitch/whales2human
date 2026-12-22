"""How the sw03_253 offsets were found, and how often chance gives as much.

clock.py clall.txt

A pattern is five successive gaps, each 0.15 to 3 s, whose longest and shortest differ by at least
20 ms. Two tags match when all five gaps agree to 1.5 ms. The offset is the 1.5 s window holding the
most matches. Decoys are tags from other dates, which share no clock with these. No click time is
printed. Needs numpy and scipy. About half a minute.
"""
import sys
from collections import defaultdict
from itertools import combinations

import numpy as np
from scipy.spatial import cKDTree

rows = defaultdict(set)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, s, tag, _ = line.replace('"', "").split()
        rows[tag].add(float(s))
T = {t: np.array(sorted(r)) for t, r in rows.items()}
TRIO = ["sw03_253a", "sw03_253b", "sw03_253c"]


def patterns(tag, gaps=5, vary=.02):
    m = np.lib.stride_tricks.sliding_window_view(np.diff(T[tag]), gaps)
    ok = (m.min(1) > .15) & (m.max(1) < 3) & (np.ptp(m, axis=1) > vary)
    return cKDTree(m[ok]), T[tag][:len(m)][ok]


def peak(a, b):
    """Offset to add to b, matches there, best count more than 5 s away, and the first click of each match on a."""
    r = a[0].sparse_distance_matrix(b[0], .0015, p=np.inf, output_type="ndarray")
    at, lag = a[1][r["i"]], a[1][r["i"]] - b[1][r["j"]]
    if not len(lag):
        return np.nan, 0, 0, at
    order = np.argsort(lag)
    at, lag = at[order], lag[order]
    n = np.searchsorted(lag, lag + 1.5, "right") - np.arange(len(lag))
    k = n.argmax()
    far = n[np.abs(lag - lag[k]) > 5]
    return np.median(lag[k:k + n[k]]), int(n[k]), int(far.max()) if len(far) else 0, np.sort(at[k:k + n[k]])


print("pair   offset (s)  matches  next best  first to last match")
found = {}
known = {t: patterns(t) for t in TRIO}
for a, b in combinations(TRIO, 2):
    offset, n, far, at = peak(known[a], known[b])
    found[a[-1] + b[-1]] = offset, at[0]
    print(f"{a[-1]}/{b[-1]}   {offset:10.2f} {n:8d} {far:10d} {at[-1] - at[0]:12.1f} s")
print(f"a/b plus b/c misses a/c by {abs(found['ab'][0] + found['bc'][0] - found['ac'][0]):.2f} s")
places = sorted([found["ab"][1], found["ac"][1], found["bc"][1] + found["ab"][0]])
print("the three stretches start", " and ".join(f"{x:.0f} s" for x in np.diff(places)), "apart, so no click serves two pairs")

print("\nmatches at that offset when the rule changes (a/b, a/c, b/c; a dash: another offset or none wins)")
for gaps in (4, 5, 6, 8):
    for vary in (.01, .02, .05):
        p = {t: patterns(t, gaps, vary) for t in TRIO}
        out = []
        for a, b in combinations(TRIO, 2):
            offset, n, far, _ = peak(p[a], p[b])
            out.append(f"{n} (next {far})" if abs(offset - found[a[-1] + b[-1]][0]) < .1 else "-")
        print(f"  {gaps} gaps varying by {vary * 1000:.0f} ms: " + ", ".join(out))

rng = np.random.default_rng(1)
others = sorted(t for t in T if 3000 < len(T[t]) < 45000 and t[:8] != "sw03_253")
decoy = list(rng.permutation(others)[:36])
p = {t: patterns(t) for t in decoy}
n = np.array([peak(known[a], p[b])[1] for a in TRIO for b in decoy])
print(f"\n{len(n)} decoy pairs, a trio tag against another date: " + ", ".join(f"{(n >= k).sum()} with {k} or more matches" for k in (2, 3, 4, 5)))
lag = {(a, b): peak(p[a], p[b])[0] for a, b in combinations(decoy, 2) if a[:8] != b[:8]}
miss = np.array([lag[a, b] + lag[b, c] - lag[a, c] for a, b, c in combinations(decoy, 3) if len({a[:8], b[:8], c[:8]}) == 3])
miss = np.abs(miss[np.isfinite(miss)])
print(f"{len(miss)} decoy trios: " + ", ".join(f"{(miss <= k).sum()} close within {k} s" for k in (.4, 5, 60)) + f", median miss {np.median(miss):.0f} s")
