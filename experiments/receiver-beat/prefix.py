"""Run every issued decision on its prefix and an adversarial extension."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from directions import FS, Marks, cones, load_clicks
from issues import inputs


def check(r, raw):
    h = int(r["h"])*FS
    edge = int(r["b"]) + (8*int(r["p"]) + 4)//5
    past = raw.window(h-30*FS, edge)
    # Copy the anchor itself (including its direction) to the first excluded sample.
    i, = np.flatnonzero(past.row == int(r["anchor"]))
    extra = past.take(slice(i, i+1))._replace(t=np.array([edge]), row=np.array([-2]))
    extended = Marks(*(np.concatenate((a, b)) for a, b in zip(past, extra)))
    for marks in (past, extended):
        group = cones(marks, h, Counter())
        x, = (f for f in inputs(marks, h, group, Counter()) if f["anchor"] == int(r["anchor"]))
        for k, v in x.items():
            if abs(float(r[k]) - v) > 1e-10:
                raise ValueError((r["unit"], r["stamp"], r["anchor"], k, v, r[k]))


def main(folder):
    sources.verify(folder)
    by_unit = defaultdict(list)
    for name in ("train", "test", "audit"):
        with (folder / (name+".csv")).open() as f:
            for r in csv.DictReader(f):
                by_unit[r["unit"]].append(r)
    for unit, rows in sorted(by_unit.items()):
        table = load_clicks(folder / (unit+".parquet"), {r["stamp"] for r in rows})
        for row in rows:
            x = table[row["stamp"]]
            check(row, x._replace(t=x.t-int(row["shift"])*FS))
        exact = sum(int(r["p"]) % 5 == 0 for r in rows)
        print(unit, len(rows), "decisions unchanged twice, including", exact, "exact boundaries")
    print("PASS")


if __name__ == "__main__":
    main(sources.external(sys.argv[1]))
