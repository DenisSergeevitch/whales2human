"""T03. Can DominicaCodas.csv test the W01 ending forecast?

Counts eligible rows and the most clicks that can follow a trigger. All times are
in seconds. Standard library only, no downloads.
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closing import opening  # noqa: E402

SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="DominicaCodas.csv from SOURCES.md S01")
    path = parser.parse_args().csv
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{path.name} differs from the release in SOURCES.md")
    clicks, eligible, issued = Counter(), 0, 0
    remaining, forecasts_by_date = Counter(), defaultdict(int)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            n = int(row["nClicks"])
            clicks[n] += 1
            gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
            if len(gaps) < 8 or opening(gaps) is None:
                continue
            eligible += 1
            k = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
            if k is None:
                continue
            issued += 1
            remaining[len(gaps) - k] += 1
            forecasts_by_date[row["Date"]] += 1
    print("rows by nClicks:", dict(sorted(clicks.items())))
    print(f"longest call: {max(clicks)} clicks")
    print(f"eligible by the W01 opening rule: {eligible}")
    print(f"forecasts issued: {issued} on {len(forecasts_by_date)} dates")
    print("clicks remaining after the trigger:", dict(sorted(remaining.items())))
    longest = max(clicks) - 1 - 8  # most gaps left after the earliest trigger (click nine)
    print(f"most clicks that can remain after any trigger: {max(longest, 0)}")
    forced = sum(v for k, v in remaining.items() if k <= 2)
    print(f"forecasts correct by length alone: {forced}/{issued}")


if __name__ == "__main__":
    main()
