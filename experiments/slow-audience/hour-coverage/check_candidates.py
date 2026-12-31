"""Recount the published aggregate candidate checks. No recordings or individual scores."""
import csv
from pathlib import Path

UNITS = ("bouts", "recordings", "hours")
FLAGS = ("primary_clear", "matched", "clear_and_matched", "clear_in_both", "direction_ok")

# Number of trials by count across all 39 selected files. These are separate marginals.
SHIFTED = {
    "bouts": {2: 2, 3: 3, 4: 2, 5: 4, 6: 11, 7: 15, 8: 13, 9: 13,
              10: 16, 11: 7, 12: 4, 13: 4, 14: 3, 15: 3},
    "clear": {0: 71, 1: 24, 2: 5},
}


def main():
    with Path(__file__).with_name("candidate_counts.csv").open(newline="") as src:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(src)]
    for r in rows:
        if any(r[k] not in (0, 1) for k in FLAGS) or any(r[k] < 0 for k in UNITS):
            raise ValueError("Invalid flag or count")
        joint = r["primary_clear"] * r["matched"]
        # A file or hour can contain a clear bout and a different matched bout.
        if not (r["clear_in_both"] <= r["clear_and_matched"] <= joint):
            raise ValueError("Invalid intersection")
        if r["bouts"] and r["clear_and_matched"] != joint:
            raise ValueError("Inconsistent bout flags")

    print("check", *UNITS)
    for flag in ("all", *FLAGS):
        subset = [r for r in rows if flag == "all" or r[flag]]
        print(flag, *(sum(r[unit] for r in subset) for unit in UNITS))
    for label, histogram in SHIFTED.items():
        n = sum(histogram.values())
        if n != 100:
            raise ValueError("Expected 100 timing trials")
        mean = sum(count * freq for count, freq in histogram.items()) / n
        print(f"shifted {label}: mean {mean:.2f}, range {min(histogram)} to {max(histogram)}")


if __name__ == "__main__":
    main()
