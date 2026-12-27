"""Post hoc check of line 2084 via the T-426 checker and #2669 pitch."""
import csv
import math
import sys
from itertools import pairwise
from pathlib import Path
from statistics import mean, pstdev

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stroke_pause_check as check

root = Path(sys.argv[1])
pins = check.read_inputs(root)
rows, _ = check.codas(root)
cue = next(r for r in rows if r["ln"] == 2084)
tag = check.Tag(root / next(name for name in pins if "090aprh10" in name))
t = cue["en"]
k = math.floor(t * tag.fs)
marks = tag.marks_between(k - 300, k)
gaps = [b - a for a, b in pairwise(marks)]
amp = math.degrees(math.sqrt(mean(v * v for v in tag.y[k - 299:k + 1])))
print("line 2084", float(t), "s, marks", marks, "CV", pstdev(gaps) / mean(gaps), "RMS degrees", amp)
print("state rejection", check.state(t, tag)[0])

if len(sys.argv) == 3:
    with Path(sys.argv[2]).open(newline="") as stream:
        cases = [row for row in csv.DictReader(stream) if row["line"] != "2084"]
    for row in cases:
        row["cue"], row["Y"] = int(row["cue"]), int(row["Y"])
    if len(cases) != 12984:
        sys.exit("Expected the original table less one case")
    folds = check.score(cases, check.DEV, sorted(check.DEV))
    print("gain without 2084", mean(f["gain"] for f in folds.values()))
