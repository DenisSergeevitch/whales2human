"""Does a voice score separate split rows from simultaneous rows in the very same stretch?"""
import csv
import hashlib
from pathlib import Path
from bisect import bisect_left, bisect_right
from collections import defaultdict
from statistics import mean

FILES = {
    "experiments/full-stop/pairs.csv":
        "ae1501308fb4863550737dca0b5b724b6ffb1c25a17b1ddcc19cb5676bdbcb85",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1,  = map(load, FILES)


def outrank(values, rivals):
    rivals = sorted(rivals)
    n = len(values) * len(rivals)
    points = sum(bisect_left(rivals, a) + bisect_right(rivals, a) for a in values)
    assert points == sum((a > b) + (a >= b) for a in values for b in rivals)
    return points / (2 * n)


assert outrank([1], [1]) == .5
panels = defaultdict(lambda: defaultdict(list))
for r in table1:
    if r["sea"] != "gulf":
        continue
    day = r["file"][:8]
    assert not ("_s9" in r["deployment"] and day >= "20200402")
    key = day, r["deployment"], r["file"], r["stretch"]
    panels[key][r["what"]].append(float(r["alike"]))

common = {}
supported = {}
for key, cells in panels.items():
    if cells["halves"] and cells["together"]:
        local = outrank(cells["halves"], cells["together"])
        supported[key] = local
        if cells["minutes"]:
            indirect = outrank(cells["halves"], cells["minutes"])
            common[key] = (local, indirect, indirect - local)
print("total input", len(table1), "Gulf comparisons",
      sum(len(v) for groups in panels.values() for v in groups.values()))
print("stretches, halves+together, all", len(panels), len(supported), len(common))
if not common:
    raise SystemExit("No common support")
print("all supported vs together %.6f" % mean(supported.values()))
print("common pairs by type",
      {s: sum(len(panels[k][s]) for k in common) for s in ("halves", "together", "minutes")})
print("common ranks vs together, minutes, difference: %.6f %.6f %.6f"
      % tuple(map(mean, zip(*common.values()))))
worst = min(common, key=lambda k: common[k][0])
print("minimum local rank", worst, "%.4f" % common[worst][0])
print("dates on common support: date, stretches, local, minutes, contrast")
leave = []
for day in sorted({k[0] for k in common}):
    block = [t for k, t in common.items() if k[0] == day]
    print(day, len(block), "%.4f %.4f %.4f" % tuple(map(mean, zip(*block))))
    keep = [t for k, t in common.items() if k[0] != day]
    if keep:
        leave.append(tuple(map(mean, zip(*keep))))
if leave:
    print("date omissions", len(leave))
    for name, col in zip(("local", "minutes", "contrast"), zip(*leave)):
        print(name, "%.6f to %.6f" % (min(col), max(col)))
