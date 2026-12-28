"""The table for recount.py: one row for each of the 104,063 recordings, from the click times of @lemonleks.

  python3 -I table.py TABLES OUT.csv.gz      some four minutes on two processes. TABLES as in day_pace.py

It holds totals of a recording and no time of a click. The columns are explained in experiments/README.md.
"""
import concurrent.futures
import csv
import gzip
import io
import json
import pathlib
import sys
import zlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_pace as p
import recount

def read(path):
    out = []
    with gzip.open(path, "rt") as lines:
        for r in map(json.loads, lines):
            name = r["file"].split("/")[-1]
            device, hour = p.when(name)
            shots, whale = len(r.get("shots") or []), [q for q in r.get("pieces") or [] if q]
            row = dict(recording=name, station=r["station"], deployment=device, week=int(hour // 168),
                       solar_hour=f"{(hour + p.EAST[device] / 15) % 24:.3f}", shots=shots, unreadable=int(bool(r.get("short"))), whale_minutes=len(whale))
            if len(whale) >= p.MINUTES and shots < p.FEW:
                steady = np.concatenate([p.steady(np.array(q["tc"])) for q in whale])
                row["steady"] = len(steady)
                if len(steady) >= p.STEADY:
                    row["pace"] = repr(float(np.median(steady)))
                row["loudness"] = repr(float(np.median(np.concatenate([q["q"] for q in whale]))))
            elif len(whale) >= p.MINUTES and r.get("peaks"):
                seed = zlib.crc32(name.encode()) % 2**31
                found = [p.second(np.array(q["tc"]), np.array(k[0]), np.array(k[1]), seed + i)
                         for i, (q, k) in enumerate(zip(r["pieces"], r["peaks"])) if q and k]
                row["asked_minutes"], row["second_minutes"] = len(found), sum(found)
            out.append(row)
    return out

def text(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, recount.COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()

if __name__ == "__main__":
    folder, target = map(pathlib.Path, sys.argv[1:3])
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        rows = [r for part in pool.map(read, sorted(folder.glob("*/*part-*.jsonl.gz"))) for r in part]
    rows.sort(key=lambda r: (r["station"], r["recording"].split(".")[2]))
    for r, use in zip(rows, recount.uses(recount.columns(text(rows)))):
        r["use"] = use
    target.write_bytes(gzip.compress(text(rows).encode(), 9, mtime=0))
