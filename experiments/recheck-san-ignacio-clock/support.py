"""Count the date coverage of the provisional indexed table only."""

import argparse
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("indexed_tsv", type=Path)
arguments = parser.parse_args()
counts = {"RO": Counter(), "GB": Counter()}
with arguments.indexed_tsv.open(encoding="utf-8-sig", newline="") as source:
    for row in csv.DictReader(source, delimiter="\t"):
        date = datetime.strptime(row["indexed_datetime"], "%Y-%m-%dT%H:%M:%S").date()
        counts[row["array"]][date] += 1

for array, dates in counts.items():
    print(f"{array}: {sum(dates.values())} indexed batches across {len(dates)} indexed dates")
print("No affine or ambient error estimated")
