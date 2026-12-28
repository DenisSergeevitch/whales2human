"""Compare a fresh run to the small published evidence files."""
import csv
import json
from pathlib import Path
import sys

saved=Path(__file__).resolve().parent/"results"
run=Path(sys.argv[1])
if not __debug__:
    raise RuntimeError("Enable assertions")


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


for filename in ("summary.json","immediate.json"):
    assert json.loads((saved/filename).read_text())==json.loads((run/filename).read_text()),filename
assert rows(saved/"dates.csv")==rows(run/"dates.csv")
pairs=[]
for filename in ("main.csv","immediate-main.csv"):
    matched=[r for r in rows(run/filename) if r["earlier"]]
    assert matched==rows(saved/filename),filename
    pairs.append({(r["code"],r["recording"],r["k"],r["A"],r["B"]) for r in matched})
    print(filename,len(matched),"matched rows verified")
print(len(pairs[0]&pairs[1]),"common case anchors. Both summaries and date table agree.")
