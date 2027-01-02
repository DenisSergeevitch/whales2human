"""How many pairs of dates the count on El Niño has, from the hours of sound alone. After `days.py effort` and before `days.py tell`, no find is opened

python3 pairs.py
"""

import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "monterey-days"))
import days as y


def pairs(stretches):
    """For each month the dates that have enough sound in 2023 and in 2024, by the words of ../monterey-days/days.py"""
    missing = [f"{year}-{x}" for year in (2023, 2024) for x in y.DATES if f"{year}-{x}" not in stretches.index]
    if missing:
        raise SystemExit(f"{len(missing)} days are not fetched yet: {', '.join(missing[:5])}")
    return {m: sum(min(stretches[f"2023-{x}"], stretches[f"2024-{x}"]) >= y.FULL for x in y.DATES if x[:2] == m) for m in y.MONTHS}


if __name__ == "__main__":
    n = pairs(pd.read_csv(y.HERE / "effort.csv", index_col="date").stretches)
    print("pairs of dates with", y.HOURS, "hours or more in both years: " + ", ".join(f"{m} {v}" for m, v in n.items()) + f", in all {sum(n.values())} of {len(y.DATES)}")
    print("the count will be opened" if y.verdict([0] * len(n), list(n.values())) is not None else "too few for an answer, no find will be opened")
