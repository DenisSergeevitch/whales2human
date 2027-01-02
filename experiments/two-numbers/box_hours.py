#!/usr/bin/env python3
"""More hours for a question that came up after the count: does the box of the recorder make the two numbers, and not the ground?

    python3 box_hours.py box_hours.csv [CLOSED]

Box RH405 stood at S3 moved, where the numbers are high, and before that at S7. The test has one whale from RH405 at S7. So here are all other hours of that recorder (dep01_s7) with a row of clicks of 18 dB or more in ../deep-gulf/trains.csv.gz, the loudest first. Hours within 3 h of the closed ones are left out, as in choose_hours.py.
"""
import csv, gzip, sys
import gulf, whale as w
from choose_hours import HOURS, OLD, clock, closed

if __name__ == "__main__":
    d, least = "dep01_s7", 18.; loud = {}; away = closed(sys.argv[2], d) if sys.argv[2:] else []; had = {r["file"] for r in csv.DictReader(open(gulf.HERE / "hours.csv"))}
    for r in csv.DictReader(gzip.open(OLD / "deep-gulf/trains.csv.gz", "rt")):
        if r["recorder"] == d: loud[r["file"]] = max(loud.get(r["file"], -99.), float(r["level"]))
    files = {w.stamp(a) + "Z": (a, b, m) for a, b, m in w.recordings(d)}; out = [dict(deployment=d, place=gulf.RECORDERS[d]["place"], file=files[f][0], bytes=files[f][1], md5=files[f][2], level=v) for f, v in sorted(loud.items(), key=lambda q: (-q[1], q[0])) if v >= least and files[f][0] not in had and not any(abs(clock(f) - c) <= HOURS + 1 for c in away)]
    with open(sys.argv[1], "w", newline="") as f: o = csv.DictWriter(f, list(out[0])); o.writeheader(); o.writerows(out)
    print(len(out), "hours,", round(sum(r["bytes"] for r in out) / 1e9), "GB")
