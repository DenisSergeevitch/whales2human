"""Post hoc leave-year-out constant check using score.py's private ledger."""

import argparse
import json
from pathlib import Path
from statistics import mean


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    rows = json.loads(args.ledger.read_text(encoding="utf-8"))["forecasts"]["baseline"]
    years = sorted({r["year"] for r in rows})
    rates = {y: mean(r["y"] for r in rows if r["year"] == y) for y in years}
    losses = []
    for y in years:
        p = mean(rates[t] for t in years if t != y)
        test = [r for r in rows if r["year"] == y]
        values = [mean((p-r["y"])**2 for r in test)]
        values += [mean((r[key]-r["y"])**2 for r in test) for key in ("lean", "rich")]
        losses.append(values)
        print(y, "constant, without age, with age:", *(f"{v:.6f}" for v in values))
    print("Equal-year mean:", *(f"{mean(col):.6f}" for col in zip(*losses)))


if __name__ == "__main__":
    main()
