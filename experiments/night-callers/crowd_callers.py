"""Off Virginia to Florida without the night callers of Virginia canyons. No vote, after #3654 by @codeproger: beside the recorders there something unseen
clicks every 1.5 to 2 s, mostly alone and by night. Our tables take it for a lone slow whale.

    python3 crowd_callers.py"""
import csv
import gzip
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "crowd-pace"))
import crowd as C  # noqa: E402

SLOW = 1.4                                                 # s, our own limit, for all recorders. #3654 advises it for the two at Virginia canyons, and only for low clicks
warnings.simplefilter("ignore")
A, U = (list(csv.DictReader(gzip.open(C.HERE / f, "rt"))) for f in ("atlantic.csv.gz", "atlantic-even.csv.gz"))    # the same rows
assert all(a["recording"] == u["recording"] for a, u in zip(A, U, strict=True))
for a, u in zip(A, U):
    a["even"] = bool(u["unevenness"]) and float(u["unevenness"]) < 0.10
R = [r for r in A if r["region"] == "Off Virginia to Florida"]


def one(rows):
    c = Counter((r["recorder"], r["recording"]) for r in rows)
    y, n, unit, day = zip(*[(np.log(float(r["interval"])), c[r["recorder"], r["recording"]] - 1, r["recorder"], r["recorder"] + r["day"]) for r in rows])
    return C.slope(np.array(y), np.array(n, float), np.array(unit), np.array(day), 98.33)


def read(label, rows):
    C.say(label, one(rows))
    C.say("      only even tracks, as whale and as company", one([r for r in rows if r["even"]]))


slow = [r for r in R if float(r["interval"]) >= SLOW]
print("whales that click every 1.4 s or slower:", dict(Counter(r["recorder"] for r in slow)))
alone = Counter((r["recorder"], r["recording"]) for r in R)
print("of these with no other in the recording:", sum(alone[r["recorder"], r["recording"]] == 1 for r in slow), "of", len(slow))
for name, vac in (("at Virginia canyons", True), ("elsewhere", False)):
    k = [alone[r["recorder"], r["recording"]] for r in slow if r["recorder"].startswith("vac") == vac]
    print(f"  {name}: {k.count(1)} of {len(k)}")
print("Virginia canyons, slow ones that are not alone, tracks in their recording:", sorted((r["recording"], alone[r["recorder"], r["recording"]]) for r in slow if r["recorder"].startswith("vac") and alone[r["recorder"], r["recording"]] > 1))
read("all, as published", R)
read("without slow ones", [r for r in R if float(r["interval"]) < SLOW])
read("without Virginia canyons", [r for r in R if not r["recorder"].startswith("vac")])
print("Virginia canyons alone")
V = [r for r in R if r["recorder"].startswith("vac")]
read("  all, as published", V)
read("  without slow ones", [r for r in V if float(r["interval"]) < SLOW])
