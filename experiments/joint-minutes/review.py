"""Post hoc alternative definitions. Pass the same T-3838 CSV as to check.py."""

from pathlib import Path
import hashlib, sys, csv

f = Path(sys.argv[1])
assert (
    hashlib.sha256(f.read_text().strip().encode()).hexdigest()
    == "2f26a866afd3d81c6ffac3a81072bbcf1257841349c12889c369d7b13a0adc18"
)
with f.open() as h:
    t = list(csv.DictReader(h))
rows = Path(__file__).with_name("result.txt").read_text().splitlines()[1:18]
assert len(rows) == len(t) == 17
seen = set()
links = set()
ray = set()
raw = set()
conflict = set()
angle = set()
for i, (line, r) in enumerate(zip(rows, t), 1):
    idx, fits, flags = line.split("|")
    assert int(idx.split()[0]) == i
    z = fits.split()
    if z[3] != "-":
        seen.add(i)
    if z[2] == "1":
        links.add(i)
    if z[3] == "1":
        ray.add(i)
    if z[5] == "1":
        raw.add(i)
    if int(flags.split()[7]):
        conflict.add(i)
    if any(r["angle" + j] == "wrong" or int(r["angle_sub" + j]) for j in "12"):
        angle.add(i)
print("280 m raw wins recovered", sorted(links & raw), "compatible rays", sorted(ray))
print(
    "tested",
    len(seen),
    "recovered there",
    len(links & seen),
    "empty joint placements",
    len(seen - (links & raw)),
    "of",
    len(seen),
)
print(
    "full conflicts",
    len(conflict),
    "including angle control",
    len(conflict | angle),
    "remaining",
    sorted(set(range(1, 18)) - (conflict | angle)),
)
