"""Exact-overlap finder (PLAN.md artefact checks 3 and 5).

usage: python3 -I overlap.py D OUT_DIR      (writes OUT_DIR/overlaps.csv)
Pairs of clips with the same rate and channel count that share >= 50 ms of
identical multichannel PCM (>= 16 distinct channel-1 values in the run).
Candidates come from 16-frame keys around the 300 strongest strict channel-1
peaks (|x| above every other sample within 1 ms) of each file.
Columns: a, b (a < b), a0, b0 (first shared frame in each), frames, fs.
"""
import csv
import os
import sys
from collections import defaultdict
from functools import lru_cache

import numpy as np
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import inputs, inventory, read_pcm

S07, _ = inputs(sys.argv[1])
OUT = os.path.join(sys.argv[2], "overlaps.csv")
NPK, HALF = 300, 8


@lru_cache(maxsize=64)
def pcm(c):
    return read_pcm(f"{S07}/{c}.wav")


def keys(c):
    x, fs = pcm(c)
    a = np.abs(x[:, 0].astype(np.int32))
    r = int(np.ceil(0.001 * fs))
    mx = maximum_filter1d(a, size=2 * r + 1)
    cand = np.where((a == mx) & (a > 0))[0]
    cand = cand[np.argsort(-a[cand], kind="stable")[:3000]]
    # strict: no other sample within r equals the max
    keep = []
    for i in cand:
        lo, hi = max(0, i - r), min(len(a), i + r + 1)
        if (a[lo:hi] == a[i]).sum() == 1 and HALF <= i < len(a) - HALF:
            keep.append(i)
    keep = np.array(keep, int)
    if len(keep) > NPK:
        keep = keep[np.argsort(-a[keep])[:NPK]]
    return {x[i - HALF:i + HALF].tobytes(): int(i) for i in keep}


def run(a, b, ia, ib):
    xa, fs = pcm(a)
    xb, _ = pcm(b)
    d = ia - ib  # frame in a = frame in b + d
    lo_b, hi_b = max(0, -d), min(len(xb), len(xa) - d)
    if hi_b <= lo_b:
        return None
    eq = np.all(xa[lo_b + d:hi_b + d] == xb[lo_b:hi_b], axis=1)
    k = ib - lo_b
    if not eq[k]:
        return None
    s = k
    while s > 0 and eq[s - 1]:
        s -= 1
    e = k
    while e + 1 < len(eq) and eq[e + 1]:
        e += 1
    frames = e - s + 1
    if frames < 0.05 * fs:
        return None
    seg = xb[lo_b + s:lo_b + e + 1, 0]
    if len(np.unique(seg)) < 16:
        return None
    return (lo_b + s + d, lo_b + s, frames, fs)


def main():
    inv = inventory(S07)
    groups = defaultdict(list)
    for c in sorted(inv):
        groups[inv[c][:2]].append(c)
    out = []
    for fmt, cs in groups.items():
        index = defaultdict(list)
        for c in cs:
            for k, i in keys(c).items():
                index[k].append((c, i))
        seen = set()
        for k, lst in index.items():
            if len(lst) < 2:
                continue
            for u in range(len(lst)):
                for v in range(u + 1, len(lst)):
                    (a, ia), (b, ib) = sorted([lst[u], lst[v]])
                    if a == b or (a, b, ia - ib) in seen:
                        continue
                    seen.add((a, b, ia - ib))
                    r = run(a, b, ia, ib)
                    if r:
                        out.append(dict(a=a, b=b, a0=r[0], b0=r[1], frames=r[2], fs=r[3]))
        print(fmt, len(cs), "files", sum(1 for o in out if o["fs"] == fmt[0]), "pairs so far")
    # one row per (a, b, offset)
    uniq = {}
    for o in out:
        uniq.setdefault((o["a"], o["b"], o["a0"] - o["b0"]), o)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["a", "b", "a0", "b0", "frames", "fs"])
        w.writeheader()
        w.writerows(sorted(uniq.values(), key=lambda o: (o["a"], o["b"])))
    print("pairs", len({(o['a'], o['b']) for o in uniq.values()}), "rows", len(uniq))


if __name__ == "__main__":
    main()
