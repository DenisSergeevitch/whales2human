#!/usr/bin/env python3
"""The calls that a scan has found, as a plain list for who.py.

    python3 list_calls.py calls.csv scan/*.calls.json
"""
import csv, json, pathlib, sys

with open(sys.argv[1], "w", newline="") as f:
    o = csv.writer(f); o.writerow(["deployment", "file", "start", "gaps", "level"]); n = 0
    for p in sys.argv[2:]:
        for c in sorted(json.load(open(p))["calls"], key=lambda c: (c["file"], c["start"])): o.writerow([pathlib.Path(p).name.split(".")[0], pathlib.Path(c["file"]).stem, c["start"], " ".join(map(str, c["gaps"])), c["level"]]); n += 1
print(n, "calls")
