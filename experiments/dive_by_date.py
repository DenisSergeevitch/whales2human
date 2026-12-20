"""Leave one recording date out of the W02 probability estimates."""
import csv
from pathlib import Path
from statistics import mean


def forecast(train, event, fields):
    group = [r for r in train if all(r[k] == event[k] for k in fields)]
    return (1 + sum(int(r["away"]) for r in group)) / (2 + len(group)), len(group)


def main():
    with Path(__file__).with_name("dive-events.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    dates = sorted({r["date"] for r in rows})
    if (len(rows), len({r["dialogue_row"] for r in rows}), len(dates)) != (45, 45, 7):
        raise ValueError("Expected the original 45 W02 events on seven dates")
    if any(r[k] not in ("0", "1") for r in rows for k in ("away", "fast", "descending")):
        raise ValueError("Expected binary decisions")

    folds = []
    pooled = []
    print("date          n  motion    joint     gain       min_joint_train")
    for day in dates:
        train = [r for r in rows if r["date"] != day]
        test = [r for r in rows if r["date"] == day]
        errors = []
        sizes = []
        for event in test:
            y = int(event["away"])
            p, _ = forecast(train, event, ("descending",))
            q, size = forecast(train, event, ("descending", "fast"))
            sizes.append(size)
            errors.append(((p - y)**2, (q - y)**2))
        pooled.extend(errors)
        a, b = map(mean, zip(*errors))
        folds.append((a, b))
        print(f"{day}   {len(test):2}  {a:.6f}  {b:.6f}  {a-b:+.6f}  {min(sizes)}")
    for label, scores in [("dates", folds), ("events", pooled)]:
        a, b = map(mean, zip(*scores))
        print(f"{label:12} {len(scores):2}  {a:.6f}  {b:.6f}  {a-b:+.6f}")
    wins = sum(a > b for a, b in folds)
    print("Dates improved", wins, "of", len(folds))
    print("Supported", wins >= 4 and mean(a-b for a, b in folds) > 0)


if __name__ == "__main__":
    main()
