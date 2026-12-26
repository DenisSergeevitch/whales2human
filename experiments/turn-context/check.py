"""Recount the summary or compare it against three local study 76 sheets."""
import csv
from collections import Counter
from pathlib import Path
import sys


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def indexed(rows):
    rows = list(rows)
    table = {(r["id"], int(r["time"])): r for r in rows}
    if len(table) != len(rows):
        raise ValueError("Repeated anchor")
    return table


def recount(folder, uploads):
    observations = indexed(read(folder / "observations.csv"))
    counts = indexed(r for r in read(folder / "new.csv") if r["shift"] == "0")
    copies = indexed(read(folder / "echoes.csv"))
    expected = {(u, 4 + 8 * i) for u, n in uploads.items() for i in range(n)}
    if not expected == observations.keys() == counts.keys() == copies.keys():
        raise ValueError("Anchor sets differ")
    totals = {u: Counter() for u in uploads}
    for key in expected:
        row, c, e = observations[key], counts[key], copies[key]
        a, b = row["rater1"], row["rater2"]
        keep = a[0] == b[0] == "0" and a[2] == b[2] and a[2] in "01"
        if keep != (row["decision"] == "include"):
            raise ValueError("Check visual exclusions")
        if int(c["n80"]) != int(e["retained"]) + int(e["suspect"]):
            raise ValueError("Copy totals differ")
        v = totals[key[0]]
        v["blocks"] += 1
        v["kept"] += keep
        v["turns"] += int(a[2]) if keep else 0
        for suffix, value in (("25", c["n25"]), ("80", c["n80"]),
                              ("120", c["n120"]), ("_copy_screen", e["retained"])):
            v["high" + suffix] += int(value) > 20
            v["kept" + suffix] += keep and int(value) > 20
    return totals


rows = read(Path(__file__).with_name("counts.csv"))
by_upload = {r["upload"]: Counter({k: int(v) for k, v in r.items() if k != "upload"})
             for r in rows}
if len(sys.argv) > 2:
    raise SystemExit("Supply at most one directory of local sheets")
if len(sys.argv) == 2:
    got = recount(Path(sys.argv[1]), {u: r["blocks"] for u, r in by_upload.items()})
    if got != by_upload:
        raise ValueError("Local sheets disagree with published counts")
    print("Local sheets match")
total = sum(by_upload.values(), Counter())
if total["turns"] != 0:
    raise ValueError("Need a joint table of positive outcomes and predictions")
print("Blocks, kept, turns", total["blocks"], total["kept"], total["turns"])
for suffix in ("25", "80", "120", "_copy_screen"):
    print(suffix, "all high, kept high", total["high" + suffix], total["kept" + suffix])
print("80 ms errors, no-turn errors", total["kept80"], 0)
