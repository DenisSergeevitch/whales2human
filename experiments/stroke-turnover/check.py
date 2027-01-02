"""Run once via turned.py raw to save a private table, then via both to compare."""

import csv
import hashlib
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import stroke_pause_check as check

root, saved = map(Path, sys.argv[1:3])
pins = check.read_inputs(root)
stays = (HERE / "nose-axis/stays.csv").read_bytes()
if (
    hashlib.sha256(stays).hexdigest()
    != "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"
):
    sys.exit("Unexpected calibration")
all_rows, dates = check.codas(root)
rows = [r for r in all_rows if r["td"] in check.DEV]
for name in pins:
    if name.startswith("S06/") and dates.get(name[9:13]) in check.DEV and not (root / name).is_file():
        sys.exit(f"Missing {name}")
cases, _, _ = check.cohort(root, pins, rows, dates, check.duplicates(rows))
print(
    "labels",
    hashlib.sha256(
        "".join(sorted(f"{r['tag']} {r['line']} {r['t']:.9f} {r['Y']}\n" for r in cases)).encode()
    ).hexdigest(),
    flush=True,
)
columns = ["tag", "date", "t", "line", "cue", "Y", *check.FEAT]
if sys.argv[3] == "save":
    with saved.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(cases)
    sys.exit(0)

with saved.open(newline="") as stream:
    original = list(csv.DictReader(stream))
for row in original:
    for col in columns[2:]:
        row[col] = float(row[col])


def index(table):
    result = {(r["date"], r["tag"], r["t"], r["line"]): r for r in table}
    if len(result) != len(table):
        sys.exit("Duplicate case")
    return result


old, new = index(original), index(cases)
keys = sorted(old.keys() & new.keys())
for cue in (1, 0):
    subset = [k for k in keys if old[k]["cue"] == cue]
    print("cue", cue, "common", len(subset))
    for before in (0, 1):
        for after in (0, 1):
            hits = [k for k in subset if old[k]["Y"] == before and new[k]["Y"] == after]
            print(before, after, len(hits), [int(k[3]) for k in hits] if cue and before != after else "")

for table in (old, new):
    for labels in (old, new):
        paired = [dict(table[k], Y=labels[k]["Y"]) for k in keys]
        scores = check.score(paired, check.DEV, sorted(check.DEV))
        print(
            "features",
            "old" if table is old else "new",
            "labels",
            "old" if labels is old else "new",
            f"{mean(v['gain'] for v in scores.values()):+.10f}",
            flush=True,
        )

for arm in (1, 0):
    retained = [row for key, row in old.items() if key in new or row["cue"] != arm]
    scores = check.score(retained, check.DEV, sorted(check.DEV))
    print("drop exclusive cue", arm, f"{mean(v['gain'] for v in scores.values()):+.10f}", flush=True)
