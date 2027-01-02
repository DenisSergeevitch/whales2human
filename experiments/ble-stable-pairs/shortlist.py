"""Post-score ambiguity audit. No new filter on the planned result."""

import csv
import sys
from pathlib import Path


def load(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


d = Path(sys.argv[1])
original = {r["start_utc"]: r for r in load(d / "windows.csv")}
raw = {r["utc"]: r for r in load(d / "tilts.csv")}
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(
    "utc A m B original_group raw_old_group raw_new_group multiple_original_choices match1 match2 bins depth_order_pass depth_gap_A_m depth_gap_B_m".split()
)
for r in load(Path(sys.argv[2])):
    if r["accepted"] != "1":
        continue
    t = r["utc"]
    p = original[t]
    q = raw[t]
    assert (
        p["triple10"] == "True" and r["m"] == p["minute"] and p["A"] == r["A"] and p["B"] == r["B"]
    )
    out.writerow(
        [
            t,
            r["A"],
            r["m"],
            r["B"],
            p["group"],
            q["raw_old"],
            q["raw_new"],
            int("True" in (p["multi"], p["multiEarly"])),
            r["match1"],
            r["match2"],
            r["bins"],
            r["depth"],
            p["dzA"],
            p["dzB"],
        ]
    )
