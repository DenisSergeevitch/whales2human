"""Post-review T-1424 sensitivity to mutual nearest gap matching."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import runpy
from statistics import mean

base = runpy.run_path(str(Path(__file__).with_name("id_retag.py")))
helper = base["helper"]
with base["path"].open(newline="", encoding="utf-8") as src:
    print("Focal, all rows", Counter(r["Focal"] for r in csv.DictReader(src)))
groups = defaultdict(dict)
print("Focal, original supported links", Counter(
    tuple(sorted([a.credit, b.credit])) for left, right in base["pairs"]
    for a, b in helper["linked"](left, right)[1]))

# Minimize squared gap mismatch within the original candidate edges.
# Break exact ties by the other row's line number.
supported = 0
for left, right in base["pairs"]:
    nearest = {}
    for a, b in helper["candidates"](left, right):
        cost = sum((x-y)**2 for x, y in zip(a.gaps, b.gaps))
        for x, y in ((a, b), (b, a)):
            nearest[x] = min(nearest.get(x, (cost, y.line)), (cost, y.line))
    mutual = [(a, b) for a, b in helper["candidates"](left, right)
              if nearest[a][1] == b.line and nearest[b][1] == a.line]
    for a, b in mutual:
        if not any(a != x and max(abs(a.start-x.start), abs(b.start-y.start)) <= 60*10**9
                   and abs(a.start-x.start-b.start+y.start) <= 10**8 for x, y in mutual):
            continue
        supported += 1
        if {a.credit, b.credit} == {"0.0", "1.0"} and base["complete"](a) and base["complete"](b):
            if a.credit == "0.0":
                a, b = b, a
            groups[a.tag, b.tag][a.line] = (a, b)

used = set()
gains = defaultdict(list)
for pairs in groups.values():
    for _, i, j in sorted(base["edges"](list(pairs.values()))):
        events = pairs[i] + pairs[j]
        if used.intersection(events):
            continue
        used.update(events)
        a, b, c, d = [base["contour"](base["raw"][x.line], False) for x in events]
        gains[events[0].day].append(sum((w-y)*(x-z) for w,x,y,z in zip(a,b,c,d))/2)

print("mutual supported", supported, "swaps", len(used)//4)
for day, block in sorted(gains.items()):
    print(day, len(block), mean(block), "omit",
          mean(mean(v) for d, v in gains.items() if d != day))
print("equal date", mean(map(mean, gains.values())),
      "pooled", mean(v for block in gains.values() for v in block))
