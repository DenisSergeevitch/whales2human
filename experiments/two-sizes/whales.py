"""Whales with a clear pulse spacing, joined to depth, sideways speed and pace. Compares no whale with another.

    python3 whales.py          # whales.csv, whales.txt

Spacing: ../adeon/length-development.csv and length-test.csv, by ../adeon/length.py. Its whales are the tracks of ../adeon/pace.py. Depth, sideways speed and pace: ../two-ends,
other tracks of the same recordings. The two sets have other zeros of the bearing. So a turn is looked for, recorder by recorder and half month by half month, at which most
whales of one set have one of the other within 5 degrees and with the same click pace within 5%. Joined are whales that agree at that turn and overlap in time."""
import csv
import gzip
import io
from collections import defaultdict
from pathlib import Path

import numpy as np

X = Path(__file__).resolve().parents[1]
wrap = lambda a: (a + 180) % 360 - 180
read = lambda p: list(csv.DictReader(io.TextIOWrapper(gzip.open(p)) if p.suffix == ".gz" else open(p)))

size = {(r["recording"], r["whale"]): float(r["spacing"]) for f in ("length-development.csv", "length-test.csv") for r in read(X / "adeon" / f) if r["clear"] == "1"}
pace = {}
for f in ("pace-development.csv", "pace-test-ble.csv", "pace-test-other.csv", "pace-test-third.csv", "pace-late.csv"):
    pace.update({(r["recording"], r["whale"]): r for r in read(X / "adeon" / f)})
there = defaultdict(list)
for m, e in zip(read(X / "two-ends/more.csv.gz"), read(X / "two-ends/ends.csv.gz")):
    there[m["deployment"][-3:], m["file"]].append((float(e["bearing"]), float(m["pace"] or "nan"), float(m["first"]), float(m["last"]), m["deployment"], e["depth"], e["range"], m["sideways"]))

groups = defaultdict(list)
for (rec, w), r in pace.items():
    amar, t = rec.rstrip("Z").split(".")
    f = there.get((amar[4:], t))
    if f:
        groups[amar, t[:6], int(t[6:8]) > 15].append((rec, w, float(r["bearing"]), np.log(float(r["pace"])), float(r["start"]), float(r["end"]), f))
rows, text = {}, []
for g, v in sorted(groups.items()):
    near = [(wrap(x[0] - q[2]), abs(x[1] - q[3])) for q in v for x in q[6] if np.isfinite(x[1])]
    d = np.array([a for a, b in near if b < .05])
    if len(d) < 5:
        continue
    turns = np.arange(-180, 180, 1.0)
    hits = np.array([(abs(wrap(d - s)) < 4).sum() for s in turns])
    s = turns[hits.argmax()]
    s += np.median(wrap(d[abs(wrap(d - s)) < 4] - s))
    n = good = 0
    for rec, w, b, p, start, end, f in v:
        c = [x for x in f if abs(wrap(x[0] - b - s)) < 5 and (not np.isfinite(x[1]) or abs(x[1] - p) < .05) and min(end, x[3]) - max(start, x[2]) > 20]
        n += 1
        if len(c) == 1:
            good += 1
            rows[rec, w] = c[0]
    rival = hits[abs(wrap(turns - s)) > 12].max()
    text.append(f"{g[0]} {g[1]} {'late' if g[2] else 'early'}: turn {s:+.0f} degrees, {hits.max()} agree, next best {rival}, {good} of {n} joined")
with open("whales.csv", "w", newline="") as h:
    o = csv.writer(h, lineterminator="\n")
    o.writerow("recorder,file,whale,date,start,end,bearing,spacing,pace,depth,range,sideways".split(","))
    for k in sorted(size):
        if k in pace:
            r, x = pace[k], rows.get(k)
            amar, t = k[0].rstrip("Z").split(".")
            o.writerow([amar, t, k[1], t[:8], r["start"], r["end"], r["bearing"], f"{size[k]:.3f}", r["pace"]] + ([x[5], x[6], x[7]] if x else ["", "", ""]))
text.append(f"{len(size)} whales with a clear spacing, {sum(k in rows for k in size)} joined")
open("whales.txt", "w").write("\n".join(text) + "\n")
print("\n".join(text))
