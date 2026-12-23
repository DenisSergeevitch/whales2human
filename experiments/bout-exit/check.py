import csv
import sys
from collections import defaultdict
from statistics import fmean

with open(sys.argv[1], newline="") as source:
    rows = dict(enumerate(csv.DictReader(source), 2))

groups = defaultdict(list)
loss = defaultdict(list)
seen = set()
with open(sys.argv[2]) as output:
    for line in output:
        if not line.startswith("case "):
            continue
        _, rec, index, back, turns, stretch, clean, p, q, pace = line.split()
        index = int(index)
        assert index not in seen
        seen.add(index)
        a = rows[index]
        role = a["Whale"]
        start = float(a["TsTo"])
        decision = start + float(a["ICI1"]) + float(a["ICI2"])
        stream = sorted((float(r["TsTo"]), i, r["Whale"]) for i, r in rows.items()
                        if r["REC"] == rec)
        b = max(r for r in stream if r[0] < start)[2]
        assert role != b
        time, returned, _ = min(r for r in stream if r[0] > decision and r[2] == b)
        assert returned == int(back) and .25 < time-decision <= 15
        count = sum(decision < t < time and who == role for t, _, who in stream)
        assert count == int(turns)
        y = int(count >= 2)
        loss[rec[:6]].append(((float(p)-y)**2, (float(q)-y)**2, y, int(stretch)))
        groups[rec, role].append((start, float(p), y, int(stretch), float(q)))

assert len(seen) == 556
means = [tuple(map(fmean, zip(*v))) for v in loss.values()]
print("baseline cue", *map(fmean, zip(*[m[:2] for m in means])))
for s in (0, 1):
    labels = [y for v in loss.values() for _, _, y, flag in v if flag == s]
    print("stretch positives total", s, sum(labels), len(labels))

rotated = defaultdict(list)
for (rec, role), cases in groups.items():
    cases.sort()
    if len(cases) < 2:
        continue
    for j, (_, p, y, _, q) in enumerate(cases):
        odds = p/(1-p) * (1.5 if cases[j-1][3] else 2/3)
        fake = odds/(1+odds)
        rotated[rec[:6]].append(((p-y)**2-(q-y)**2, (p-y)**2-(fake-y)**2))
print("rotation n dates actual shifted", sum(map(len, rotated.values())), len(rotated),
      *map(fmean, zip(*(tuple(map(fmean, zip(*v))) for v in rotated.values()))))

bounds = defaultdict(list)
for (rec, role), cases in groups.items():
    for _, p, y, _, q in cases:
        gains = [(p-z)**2-(q-z)**2 for z in range(y+1)]
        bounds[rec[:6]].append((min(gains), max(gains)))
print("missed B envelope", *map(fmean, zip(*(tuple(map(fmean, zip(*v))) for v in bounds.values()))))
