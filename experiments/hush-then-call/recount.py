"""Second count with plain loops, no shared code. The same agent wrote both. recount.py clall.txt retag.csv"""
import csv
import sys
from collections import defaultdict

want = {"106a": "sw14_106a", "106b": "sw14_106b", "114b": "sw14_114b", "085a": "sw15_085a", "097a": "sw15_097a",
        "100a": "sw15_100a", "100b": "sw15_100b", "103a": "sw16_103a", "115b": "sw16_115b"}
names, click, coda = {v: k for k, v in want.items()}, defaultdict(list), defaultdict(list)
for row in csv.reader(open(sys.argv[1]), delimiter=" "):
    if len(row) == 4 and row[2] in names and row[3] != "NA":
        click[names[row[2]]].append((float(row[1]), float(row[3])))
for row in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    if row["Tag"][2:] in want:
        coda[row["Tag"][2:]].append(float(row["TsTo"]))
n = pre = post = 0
for tag in want:
    run, last = [], None
    runs = []
    for t, z in sorted(click[tag]):
        if last is not None and t - last > 300:
            runs.append(run)
            run = []
        run.append((t, z))
        last = t
    runs.append(run)
    for run in runs[1:]:
        if len(run) < 200 or max(z for _, z in run) < 200 or run[0][1] <= 30:
            continue
        left = run[0][0] - run[0][1] / 1.4
        if left < min(coda[tag]) - 600 or left > max(coda[tag]) + 600:
            continue
        n += 1
        a = any(30 <= left - c < 150 for c in coda[tag])
        b = any(30 < c - left <= 150 for c in coda[tag])
        pre += a and not b
        post += b and not a
print(f"{n} dives, only after {post}, only before {pre}")
