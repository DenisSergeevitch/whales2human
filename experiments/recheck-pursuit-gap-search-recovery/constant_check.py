"""Post hoc constant comparison from a score.py --cases ledger."""

import argparse
import json
from collections import defaultdict
from statistics import mean
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    cases = json.loads(args.ledger.read_text(encoding="utf-8"))["cases"]
    issued = [r for r in cases if "predictions" in r]
    resolved = [r for r in issued if r["label"] is not None]
    years = sorted({r["year"] for r in resolved})
    losses = []
    by_date = defaultdict(list)
    for year in years:
        train = [r["label"] for r in resolved if r["year"] != year]
        p = mean(train)
        test = [r for r in resolved if r["year"] == year]
        print(f"{year}: train constant {p:.9f}, test {sum(r['label'] for r in test)}/{len(test)}")
        for r in test:
            y = r["label"]
            row = [(p-y)**2] + [(v-y)**2 for v in r["predictions"]]
            losses.append(row)
            by_date[r["date_group"]].append(row)
    print("Columns: constant, baseline, actual, mirror")
    print("Pooled:", [round(mean(col), 9) for col in zip(*losses)])
    print("Date weighted:", [round(mean(col), 9) for col in zip(
        *[[mean(col) for col in zip(*rows)] for rows in by_date.values()]
    )])
    for year in years:
        rows = [r for r in issued if r["year"] == year]
        fallback = [all(r["predictions"][i] == r["predictions"][0] for r in rows)
                    for i in (1, 2)]
        print(f"{year}: actual and mirror equal baseline respectively {fallback}")


if __name__ == "__main__":
    main()
