"""Second count with plain loops, no shared code. The same agent wrote both. recount.py S06 retag.csv"""
import csv
import sys

from scipy.io import loadmat

ADD = {"a": ("sw16_133aprh10.mat", 0), "b": ("sw16_133bprh13.mat", 109.28)}
stay, coda = {}, []
for x, (name, add) in ADD.items():
    m = loadmat(f"{sys.argv[1]}/{name}", variable_names=["p", "fs"])
    fs, p, out = float(m["fs"].ravel()[0]), m["p"].ravel().tolist(), []
    for i in range(1, len(p)):
        if p[i] >= 200 > p[i - 1]:                 # passes 200 m on the way down: walk back to the surface
            left = i
            while left >= 0 and p[left] >= 10:
                left -= 1
            came = left
            while came >= 0 and p[came] <= 50:
                came -= 1
            new = (came / fs + add, (left + 1) / fs + add)
            if came >= 0 and new not in out:
                out.append(new)
    stay[x] = out
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    if r["Tag"] in ("sw133a", "sw133b"):
        coda.append(float(r["TsTo"]) + ADD[r["Tag"][-1]][1])
res = {}
for a0, a1 in stay["a"]:
    for b0, b1 in stay["b"]:
        end = min(a1, b1)
        if end - max(a0, b0) >= 60 and min(coda) - 600 <= end <= max(coda) + 600:
            k = res.setdefault("together" if abs(a1 - b1) < 60 else "apart", [0, 0, 0])
            k[0] += 1
            k[1] += any(max(end - 120, a0, b0) < c <= end for c in coda)
            k[2] += any(end < c <= end + 120 for c in coda)
print("dives", {x: len(v) for x, v in stay.items()}, "| stays, coda in the 2 min before, after:", res)
