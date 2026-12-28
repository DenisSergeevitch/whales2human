"""Ceiling from the two measured rosters and observed timing, before geometry scores."""

import csv
from pathlib import Path

with Path(__file__).with_name("retest.csv").open() as f:
    rows = list(csv.DictReader(f))
complete = [
    i
    for i, r in enumerate(rows, 1)
    if not {r["full1"], r["full2"]} & {"missing", "no_fit"}
]
eligible = [
    i
    for i in complete
    if all(
        int(rows[i - 1][k])
        for k in ("real", "followup_labels", "audio", "original_labels")
    )
]
print(
    "complete both", complete, "also continuation and coverage", eligible, "required 3"
)
