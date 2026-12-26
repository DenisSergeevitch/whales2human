"""Independent row join and window count. Run after audit.py has checked all files."""
import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

directory = Path(sys.argv[1])
with (directory / "decisions.csv").open() as stream:
    issues = list(csv.DictReader(stream))
slots = defaultdict(list)
outcomes = defaultdict(list)
for recorder in sorted({i["rec"] for i in issues}):
    with gzip.open(directory / (recorder + ".csv.gz"), "rt") as table:
        for row in csv.DictReader(table):
            key = recorder, row["recording"], row["whale"]
            assert key not in slots
            # Start of each potential one-minute detection up to the last listed centre.
            slots[key] = range(int(row["first"]) - 30, int(row["last"]), 30)
            assert len(slots[key]) >= 5
closed = partial = wait = 0
for row in issues:
    deadline = 60 * (1 + int(row["m"]))
    possible = [slots[row["rec"], row["file"], row[k]] for k in ("B", "minus", "plus") if row[k]]
    enough = all(sum(x <= deadline - 60 for x in p) >= 5 for p in possible)
    closed += enough
    partial += all(sum(x < deadline for x in p) >= 5 for p in possible)
    wait += all(sum(x <= deadline for x in p) >= 5 for p in possible)
    if row["y"] in {"0", "1"}:
        y = int(row["y"])
        d = (float(row["motion"]) - y)**2 - (float(row["cue"]) - y)**2
        outcomes["published"].append((row["block"], row["file"][:8], d))
        if enough:
            outcomes["closed"].append((row["block"], row["file"][:8], d))
assert (closed, partial, wait) == (316, 416, 607)
print("Recount by enumerating slots through last centre:", closed, partial, wait)
print("Post hoc comparison to parent weighting, reusing published block labels")
for group, values in outcomes.items():
    days, by_block = defaultdict(list), defaultdict(list)
    for block, day, gain in values:
        days[block, day].append(gain)
    for (block, day), gains in days.items():
        by_block[block].append(mean(gains))
    print(group, "n, flat gain, blocks, gain by date then block:", len(values),
          "%.6f" % mean([v[2] for v in values]), len(by_block),
          "%.6f" % mean([mean(d) for d in by_block.values()]))
