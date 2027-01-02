"""Post hoc date-held-out plain-rate check using score.py's private ledger."""

import argparse
import json
from collections import defaultdict
from math import log
from pathlib import Path
from statistics import mean


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.ledger.read_text(encoding="utf-8"))["cases"]
    for key in ("primary", "prefix", "broad"):
        groups = defaultdict(list)
        for row in cases:
            if key in row.get("predictions", {}):
                groups[row["date"]].append(row)
        n = sum(map(len, groups.values()))
        buzz = sum(r["target"] for rows in groups.values() for r in rows)
        losses, squared = {}, []
        for date, rows in groups.items():
            p = (buzz-sum(r["target"] for r in rows))/(n-len(rows))
            values = []
            for row in rows:
                y = row["target"]
                probs = [p] + row["predictions"][key][:2]
                values.append([-y*log(v)-(1-y)*log(1-v) for v in probs])
                squared.append([(v-y)**2 for v in probs])
            losses[date] = [mean(col) for col in zip(*values)]
        print(key, "equal-date log loss (constant, baseline, cue):",
              *(f"{mean(col):.6f}" for col in zip(*losses.values())))
        print("Pooled Brier:", *(f"{mean(col):.6f}" for col in zip(*squared)))
        if key == "primary":
            first = next(iter(groups))
            gains = [v[1]-v[2] for v in losses.values()]
            print("First date:", first, len(groups[first]),
                  sum(r["target"] for r in groups[first]),
                  "gain", f"{losses[first][1]-losses[first][2]:.6f}")
            print("Gain without first date:", f"{mean(gains[1:]):.6f}")


if __name__ == "__main__":
    main()
