"""Audit the published summary arithmetic without source media."""

from pathlib import Path
import csv


def check():
    root = Path(__file__).parent
    with (root / "scores.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    splits = {"both": (13, 4), "strict": (11, 4), "judge1": (17, 5), "judge2": (15, 6)}
    scores = {}
    for row in rows:
        d, m = splits[row["rule"]]
        value = (d * float(row["D"]) + m * float(row["M"])) / (d + m)
        assert d + m == int(row["n"])
        assert abs(value - float(row["brier"])) <= 0.0000101
        scores[row["rule"], row["model"]] = float(row["brier"])
    assert len(scores) == len(rows) == 24
    with (root / "rotations.csv").open(encoding="utf-8") as f:
        shifts = {
            (int(r["shift_D"]), int(r["shift_M"])): float(r["brier"])
            for r in csv.DictReader(f)
        }
    assert set(shifts) == {(d, m) for d in range(13) for m in range(4)}
    actual = shifts.pop((0, 0))
    assert round(actual, 5) == scores["both", "all25"]
    for rule in splits:
        delta = scores[rule, "all25"] - scores[rule, "visual"]
        print(rule, f"{delta:+.5f}")
    print(
        "Other shifts as good or better",
        sum(x <= actual for x in shifts.values()),
        "of",
        len(shifts),
    )


if __name__ == "__main__":
    check()
