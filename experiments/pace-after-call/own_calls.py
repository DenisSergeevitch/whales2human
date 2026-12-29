#!/usr/bin/env python3
"""Does a whale hunt in the last seconds before it begins to call? Tagged whales off Dominica. Reads only the time before their own calls.

    python3 own_calls.py S19A.csv clall.txt        the coda table of 2014 to 2016 and the listed clicks of S429C, neither in this repository

Counts own calls (Focal 1) with no own call in the 120 s before that lie between the first and the last listed click of the tag: how many have 7 listed clicks or more in the 15 s before, and how many of these have one in the last 2 s. Prints totals only. Needs numpy.
"""
import collections, csv, sys
import numpy as np

if len(sys.argv) < 3 or "--help" in sys.argv: raise SystemExit(__doc__)
own, clicks = collections.defaultdict(list), collections.defaultdict(list)
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["Focal"].strip() in ("1", "1.0"): own[r["Tag"].strip()[2:]].append(float(r["TsTo"]))
with open(sys.argv[2]) as f:
    next(f)
    for line in f:
        _, t, tag, _ = line.split(); tag = tag.strip('"')
        if tag[:5] in ("sw14_", "sw15_", "sw16_") and tag != "sw16_134a": clicks[tag[5:].replace("134ad", "134a")].append(float(t))      # sw16_134a is a whale off Norway, sw16_134ad the one off Dominica
calls = near = late = 0; tags = set()
for tag, T in own.items():
    k = np.sort(clicks[tag])
    for i, t in enumerate(sorted(T)):
        if i and t - sorted(T)[i - 1] < 120 or not len(k) or not k[0] < t < k[-1]: continue
        calls += 1; tags.add(tag); w = k[(k >= t - 15) & (k < t)]; near += len(w) >= 7; late += len(w) >= 7 and t - w[-1] <= 2
print(f"{calls} own calls on {len(tags)} tags after 120 s without one; 7 listed clicks or more in the 15 s before: {near}; of these with a click in the last 2 s: {late}")
