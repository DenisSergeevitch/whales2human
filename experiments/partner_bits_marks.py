"""Post-result provenance check for S01 CSV lines 1685 and 1686.

python3 -IB partner_bits_marks.py inputs/sperm-whale-dialogues.csv inputs/retagged.csv

The same deployment occurs in both tables. This compares their encodings.
It does not score predictions, change marks, or use the transfer deployment.
DenisSergeevitch flagged the first interval on line 1685 in the review at
https://github.com/DenisSergeevitch/whales2human/pull/38#pullrequestreview-6430991111
"""
import csv
import hashlib
import sys
from decimal import Decimal as D
from pathlib import Path

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REC = "sw085a001_1851"


def extract(path, checksum):
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Unexpected source SHA-256 for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return {i: row for i, row in enumerate(csv.DictReader(stream), 2)
                if row["REC"] == REC}


def gaps(row):
    return tuple(D(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"])))


def main(source, retagged):
    original = extract(source, S01)
    tagged = extract(retagged, S19A)
    print("Same recording only:", REC, "(CSV header = line 1)")
    print("S01 S19A onset_s Whale Focal clicks codaNUM2018 tree_type "
          "ICI1_S01_s ICI1_S19A_s duration_delta_s")
    for i in range(1683, 1691):
        x = original[i]
        # Match only by the recording key and onset. Check the other fields separately.
        (j, y), = [(j, y) for j, y in tagged.items() if D(y["TsTo"]) == D(x["TsTo"])]
        if (x["Whale"] != y["Whale"] or x["nClicks"] != y["nClicks"]
                or gaps(x) != gaps(y)):
            raise ValueError(f"Roles, count or active ICIs differ at S01 line {i}")
        print(i, j, x["TsTo"], x["Whale"], y["Focal"], x["nClicks"],
              y["codaNUM2018"], y["decision_tree_coda_type"], x["ICI1"],
              y["ICI1"], D(x["Duration"]) - D(y["Duration"]))
        if i == 1685:
            print("  S19A date, tag, bout, IDN, IPI1, IPI2:",
                  *(y[field] for field in ("Date", "Tag", "Bout", "IDN", "IPI1", "IPI2")))
    prev, a, b = (original[i] for i in (1684, 1685, 1686))
    intervals = gaps(a)
    print("A first ICI (microseconds):", intervals[0] * 1_000_000)
    print("A smallest other ICI (s):", min(intervals[1:]))
    print("A second ICI / first ICI:", intervals[1] / intervals[0])
    print("A sum of ICIs and annotated duration (s):", sum(intervals), a["Duration"])
    print("Overlap with prior event (s):",
          D(prev["TsTo"]) + sum(gaps(prev)) - D(a["TsTo"]))
    print("B onset minus A last click (s):",
          D(b["TsTo"]) - D(a["TsTo"]) - sum(intervals))
    print("Matching encodings do not establish the acoustic cause.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: partner_bits_marks.py sperm-whale-dialogues.csv retagged.csv")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
