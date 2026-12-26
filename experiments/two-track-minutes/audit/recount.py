"""Offline recount for T-3063. Optionally verify local original FLAC files."""

import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
with (here / "windows.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({(r["A"], r["minute"]) for r in rows}) == 570
assert len({(r["A"], r["B"]) for r in rows}) == 190
assert all(r["cand"] in ("True", "False") for r in rows)


def yes(r, key):
    return r[key] == "True"


def count(key):
    return sum(yes(r, key) for r in rows)


for r in rows:
    assert not yes(r, "full") or (yes(r, "cand") and yes(r, "candB"))
    assert not yes(r, "late") or yes(r, "early")
    same = yes(r, "full") and yes(r, "late") and r["group"] == r["early_group"]
    assert yes(r, "same") == same
    for key, angle in [("triple", "cone5"), ("triple10", "cone10")]:
        assert yes(r, key) == (same and yes(r, "delta") and yes(r, angle))
for k in ("cand", "full", "early", "late", "swap", "plus", "minus", "same", "triple", "triple10"):
    print(k, count(k))
assert [count(k) for k in ("full", "cand", "late", "early", "triple")] == [143, 228, 94, 114, 73]

# Independent two-parameter least squares, using the stored sufficient statistics.
pts = [
    (r["day"], float(r["local_x"]), float(r["local_y"]), float(r["d_ms"]))
    for r in rows
    if r["d_ms"]
]
n = Counter(d for d, *_ in pts)
assert len(pts) == 141 and len(n) == 9


def fit(omit):
    train = [(x, y, z, 1 / n[d]) for d, x, y, z in pts if d != omit]
    a = math.fsum(x * x * w for x, y, z, w in train)
    b = math.fsum(x * y * w for x, y, z, w in train)
    c = math.fsum(y * y * w for x, y, z, w in train)
    u = math.fsum(x * z * w for x, y, z, w in train)
    v = math.fsum(y * z * w for x, y, z, w in train)
    t = (v - u * b / a) / (c - b * b / a)
    return (u - b * t) / a, t


print("effective metres %.3f" % (1.5 * math.hypot(*fit(None))))
errors = []
for day in n:
    a, b = fit(day)
    errors.extend(abs(z - a * x - b * y) for d, x, y, z in pts if d == day)
print("held out median ms %.3f, within 10 ms %d" % (median(errors), sum(e <= 10 for e in errors)))

pins = {}
for line in (here / "noaa.sha256").read_text().splitlines():
    digest, key = line.split()
    assert len(digest) == 64 and len(bytes.fromhex(digest)) == 32 and key not in pins
    pins[key] = digest
expected = {
    f"AMAR{instrument}.{r[col]}.flac"
    for r in rows
    if yes(r, "cand")
    for col, instrument in [("A", 384), ("B", 705)]
}
assert expected == set(pins) and len(set(pins.values())) == 166
print("candidate recordings", len(pins))
if len(sys.argv) == 2:
    for key, digest in pins.items():
        with (Path(sys.argv[1]) / key).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(key)
    print("verified original files", len(pins))
