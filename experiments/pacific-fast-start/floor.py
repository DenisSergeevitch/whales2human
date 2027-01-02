#!/usr/bin/env python3
"""What changes with the depth of the sea floor from ships' soundings in place of the depth in the head of the files?

    python3 -I floor.py > floor.txt          standard library, from the tables here and in ../rocky-islands
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import afterwards as first                                                       # noqa: E402

read = lambda path: list(csv.DictReader(open(path)))
head = {r["recorder"]: max(map(float, r["recorder_m"].split())) for r in read(HERE / "effort.csv") if r["recorder_m"].split()}
floor = {r["deployment"].replace("hawaii_k_", "hawaii_"): r for r in read(HERE.parent / "rocky-islands" / "recorders.csv")}
sounded = head | {k: float(floor[k]["depth_m"]) for k in head if k in floor}

print("1. The head of the file is off by more than 100 m from NOAA's list and from the ships' soundings:")
print("   recorder    head  list  ships")
for k, r in floor.items():
    if k in head and min(abs(head[k] - float(r[c])) for c in ("listed_m", "depth_m")) > 100:
        print(f"   {k:10s} {head[k]:5.0f} {r['listed_m']:>5s} {r['depth_m']:>6s}")

print("\n2. Strong lines that come later than an echo off the surface can (5% allowed):")
minutes = [r for r in read(HERE / "minutes.csv") if first.one.num(r["z"]) >= 7]
for name, deep in (("head of the file", head), ("ships' soundings", sounded)):
    end = {k: 2e3 * m / first.SOUND * 1.05 for k, m in deep.items()}
    q = [first.one.num(r["delay_ms"]) > end[r["recorder"]] for r in minutes if end.get(r["recorder"], 1200) < 1200]
    print(f"   {name}: {sum(q)} of {len(q)}, {sum(q) / len(q):.0%}")

print("\n3. The whale of PHR_B_09_160706_073000, 218.9 s, echoes of 232 and 992 ms that change by -0.3 and +0.3 ms/s:")
for name, deep in (("head of the file", head["phr_b_09"]), ("ships' soundings", sounded["phr_b_09"]), ("NOAA's list", float(floor["phr_b_09"]["listed_m"]))):
    (z, x), (later, _) = first.whale(232, 992, deep), first.whale(232 - 18, 992 + 18, deep)
    print(f"   {name}, {deep:.0f} m: {z} m deep, {x / 1e3:.1f} km away, rises by {(z - later) / 60:.2f} m/s")
