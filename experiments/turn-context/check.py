"""Recount all public blocks and optionally check the local sheets."""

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


def check_local(folder, blocks):
    observations = indexed(read(folder / "observations.csv"))
    counts = indexed(r for r in read(folder / "new.csv") if r["shift"] == "0")
    copies = indexed(read(folder / "echoes.csv"))
    expected = blocks.keys()
    if not expected == observations.keys() == counts.keys() == copies.keys():
        raise ValueError("Anchor sets differ")
    for key, block in blocks.items():
        for table in (observations, counts, copies):
            row = table[key]
            if any(row[k] != block[k] for k in row.keys() & block.keys()):
                raise ValueError(f"Local fields disagree at {key}")


def recount(blocks, uploads):
    expected = {(u, 4 + 8 * i) for u, n in uploads.items() for i in range(n)}
    if expected != blocks.keys() or len(expected) != 26:
        raise ValueError("Incomplete anchor grid")
    totals = {u: Counter() for u in uploads}
    for key in sorted(expected):
        row = blocks[key]
        mask = row["copy_mask"]
        if (
            set(mask) - set("01")
            or mask.count("1") != int(row["suspect"])
            or mask.count("0") != int(row["retained"])
        ):
            raise ValueError(f"Copy flags disagree at {key}")
        a, b = row["rater1"], row["rater2"]
        keep = a[0] == b[0] == "0" and a[2] == b[2] and a[2] in "01"
        if keep != (row["decision"] == "include"):
            raise ValueError("Check visual exclusions")
        if len(mask) != int(row["n80"]):
            raise ValueError("Copy totals differ")
        if int(row["n80"]) > 20:
            print(
                "Above 20 at 80 ms", *key, row["decision"], row["n80"], row["retained"]
            )
        v = totals[key[0]]
        v["blocks"] += 1
        v["kept"] += keep
        v["turns"] += int(a[2]) if keep else 0
        for suffix, value in (
            ("25", row["n25"]),
            ("80", row["n80"]),
            ("120", row["n120"]),
            ("_copy_screen", row["retained"]),
        ):
            v["high" + suffix] += int(value) > 20
            v["kept" + suffix] += keep and int(value) > 20
    return totals


rows = read(Path(__file__).with_name("counts.csv"))
by_upload = {
    r["upload"]: Counter({k: int(v) for k, v in r.items() if k != "upload"})
    for r in rows
}
blocks = indexed(read(Path(__file__).with_name("blocks.csv")))
if len(sys.argv) > 2:
    raise SystemExit("Supply at most one directory of local sheets")
if len(sys.argv) == 2:
    check_local(Path(sys.argv[1]), blocks)
got = recount(blocks, {u: r["blocks"] for u, r in by_upload.items()})
if got != by_upload:
    raise ValueError("Block recount disagrees with published counts")
total = sum(got.values(), Counter())
if total["turns"] != 0:
    raise ValueError("Need a joint table of positive outcomes and predictions")
print("Blocks, kept, turns", total["blocks"], total["kept"], total["turns"])
for suffix in ("25", "80", "120", "_copy_screen"):
    print(suffix, "all high, kept high", total["high" + suffix], total["kept" + suffix])
print("80 ms errors, no-turn errors", total["kept80"], 0)
