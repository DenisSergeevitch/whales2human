"""W02 sensitivity check. Default input is dive-speeds.csv beside this file."""
import csv
from math import exp, isfinite
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    data = {r["dialogue_row"]: r for r in rows}
    if len(rows) != 45 or len(data) != 45:
        raise ValueError("Expected 45 distinct dialogue rows")
    return data


def evaluate(events, speeds):
    if speeds.keys() != events.keys():
        raise ValueError("Speed IDs must match W02 exactly")
    for key, v in speeds.items():
        if not isfinite(v) or (v >= 0.9) != bool(int(events[key]["descending"])):
            raise ValueError(f"Check speed at dialogue row {key}")
    folds = []
    print("date         speed     +fast      gain")
    for day in sorted({r["date"] for r in events.values()}):
        losses = []
        for i, test in events.items():
            if test["date"] != day:
                continue
            hits, total = [1., 1.], [2., 2.]
            for j, train in events.items():
                if train["date"] == day:
                    continue
                z = (speeds[i] - speeds[j]) / 0.2
                weight = exp(-0.5 * z * z)
                for k in (0, 1):
                    if k and train["fast"] != test["fast"]:
                        continue
                    hits[k] += weight * int(train["away"])
                    total[k] += weight
            losses.append([(hits[k]/total[k] - int(test["away"]))**2 for k in (0, 1)])
        a, b = map(mean, zip(*losses))
        folds.append((a, b))
        print(f"{day}   {a:.6f}  {b:.6f}  {a-b:+.6f}")
    a, b = map(mean, zip(*folds))
    print(f"date mean    {a:.6f}  {b:.6f}  {a-b:+.6f}")
    print("Dates improved", sum(x > y for x, y in folds))


if __name__ == "__main__":
    events = read("dive-events.csv")
    if sys.argv[1:] == ["--demo"]:
        for low_fast in (0.1, 0.8):
            print("SYNTHETIC ONLY. Below-threshold fast speed", low_fast)
            evaluate(events, {i: 1.1 if r["descending"] == "1" else
                              low_fast if r["fast"] == "1" else 0.1
                              for i, r in events.items()})
    elif len(sys.argv) == 1:
        evaluate(events, {i: float(r["speed_m_s"])
                          for i, r in read("dive-speeds.csv").items()})
    else:
        sys.exit("Use --demo for synthetic illustrations or no arguments for measured speeds")
