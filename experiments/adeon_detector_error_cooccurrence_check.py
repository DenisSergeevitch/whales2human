#!/usr/bin/env python3
"""Independent row-key and support recount for ADEON T-2039."""
import argparse
import csv
import datetime as dt
import hashlib
import json
from collections import Counter
from pathlib import Path

HASHES = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATES_SHA = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", type=Path, required=True)
    ap.add_argument("--dates", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()
    assert sha(args.dates) == DATES_SHA
    development, reserved = set(), set()
    with args.dates.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            item = (row["site"], dt.date.fromisoformat(row["date"]))
            if row["part"] == "dev":
                development.add(item)
            elif row["part"] == "held":
                reserved.add(item)
    development = {(site, day) for site, day in development
                   if all(abs((day - old).days) > 2 for _, old in reserved)}
    rows = []
    source_n = 0
    for filename, expected in HASHES.items():
        path = args.inputs / filename
        assert sha(path) == expected
        deployment = filename.split("_")[0]
        site = filename.split("_")[-1].split(".")[0]
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            at = {name: i for i, name in enumerate(header)}
            ias = next(i for name, i in at.items() if name.startswith("AutomatedSpermWhale"))
            iaf = next(i for name, i in at.items() if name.startswith("AutomatedFinWhale"))
            for row in reader:
                source_n += 1
                when = dt.datetime.strptime(row[at["Time(UTC)"]], "%Y-%m-%d %H:%M")
                if (site, when.date()) not in development:
                    continue
                local_hour = dt.datetime.strptime(row[at["Time(local centered on noon)"]], "%Y-%m-%d %H:%M").hour
                flags = (row[at["ValidatedSpermWhale"]], row[ias],
                         row[at["ValidatedFinWhale"]], row[iaf])
                assert all(v in ("0", "1") for v in flags)
                rows.append((site, when.replace(minute=0, second=0, microsecond=0), deployment,
                             when.date(), (when.month-1)//3+1, "day" if 6 <= local_hour <= 17 else "night",
                             int(flags[0] != flags[1]), int(flags[2] != flags[3])))
    key_counts = Counter((r[0], r[1]) for r in rows)
    duplicate = {key for key, count in key_counts.items() if count > 1}
    retained = [r for r in rows if (r[0], r[1]) not in duplicate]
    cells = []
    support_n = 0
    for dep in ("ADEON3", "ADEON4"):
        for quarter in range(1, 5):
            for period in ("day", "night"):
                group = [r for r in retained if r[0] == "BLE" and r[2] == dep and r[4] == quarter and r[5] == period]
                n = len(group)
                sw = sum(r[6] for r in group)
                fin = sum(r[7] for r in group)
                ndates = len({r[3] for r in group})
                supported = n >= 10 and sw >= 10 and n-sw >= 10 and fin >= 10 and n-fin >= 10 and ndates >= 5
                support_n += supported
                cells.append({"deployment": dep, "quarter": quarter, "period": period, "n": n,
                              "sw_errors": sw, "sw_agreements": n-sw, "fin_errors": fin,
                              "fin_agreements": n-fin, "dates": ndates, "supported": supported})
    primary = json.loads(args.primary_json.read_text(encoding="utf-8"))
    assert len(rows) == 1704 and len(duplicate) == 192 and len(retained) == 1320
    assert sum(r[0] == "BLE" for r in retained) == 1224 and source_n == 36746
    assert cells == primary["support"]["cells"] and support_n == primary["support"]["supported_cells"] == 0
    print("PASS: independently reconstructed hashes, date groups, duplicate keys, BLE sample, and all 16 cell counts; no cell meets frozen support")


if __name__ == "__main__":
    main()
