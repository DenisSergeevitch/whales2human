"""Bound overlap using additional statements in the public comment. No guessed labels."""

from pathlib import Path
import csv
import sys


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


r = read(Path(sys.argv[1]))
audit = read(Path(sys.argv[2]))
assert len(r) == len({v["utc"] for v in r}) == 228
original = {v["utc"] for v in r if v["original"] == "1"}
known = {v["start_utc"] for v in audit if v["priority"] == "True" or v["outlier280"] == "True"}
none = {v["utc"] for v in r if v["utc"][:10] in ["2019-10-28", "2019-11-11"]}
assert len(known) == 5 and known <= original and not known & none
print("Diagnostic using two excluded dates and five reported examples")
for pos, external in [(True, 49), (False, 59)]:
    universe = {v["utc"] for v in r if (v["utc"] in original) == pos}
    forced = universe & (none if pos else known)
    free = universe - known - none
    ours = {v["utc"] for v in r if v["utc"] in universe and int(v["raw"]) != int(pos)}
    m = external - len(forced)
    t = len(ours & forced)
    q = len(ours & free)
    print(
        "loss" if pos else "gain",
        "external",
        external,
        "ours",
        len(ours),
        "forced",
        len(forced),
        "both forced",
        t,
        "remaining pool",
        len(free),
        "overlap",
        t + max(0, q + m - len(free)),
        t + min(q, m),
    )
    for x in (0, 1):
        z = [v for v in r if v["utc"] in universe and int(v["regrouped_table"]) == x]
        print(
            "original",
            int(pos),
            "table regrouping",
            x,
            "minutes",
            len(z),
            "raw yes",
            sum(int(v["raw"]) for v in z),
        )
print("UTC original raw table")
for v in r:
    if v["utc"] in known | none:
        print(v["utc"], v["original"], v["raw"], v["regrouped_table"])
