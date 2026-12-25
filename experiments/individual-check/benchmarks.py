"""Reproduce the two constant forecasts using only the T-487 date counts."""
import csv
from pathlib import Path
from statistics import mean


def brier(row, p):
    observed = int(row["other"]) / int(row["n"])
    return observed * (1 - p) ** 2 + (1 - observed) * p ** 2


def main():
    with Path(__file__).with_name("dates.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    for period in ("early", "late"):
        scores = []
        for test in rows:
            if test["period"] != period:
                continue
            train = [r for r in rows if r["period"] == "early" and r["day"] != test["day"]]
            fraction = sum(int(r["other"]) for r in train) / sum(int(r["n"]) for r in train)
            scores.append((brier(test, 0.5), brier(test, fraction),
                           float(test["baseline"]), float(test["personal"])))
        print(period, "50%, training fraction, baseline, departure",
              *(f"{mean(col):.6f}" for col in zip(*scores)))


if __name__ == "__main__":
    main()
