"""Do sperm whales come more often off Monterey in the spring and summer after El Niño? February to July 2024 against 2023

    python3 days.py power IN       how often years without El Niño pass the line, from the authors' days of 2018 to 2022
    python3 days.py effort OUT     hours of sound on each date, no whales. Writes effort.csv
    python3 days.py tell OUT       the count, once effort.csv is public

IN holds presence.csv and recording_time.mat of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4. OUT is the folder of ../monterey-2016/scan.py
"""

import itertools
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "monterey-2016"))
import detector as d  # noqa: E402

DATES = (HERE / "dates.txt").read_text().split()  # month and day of the pairs, 29 February left out
MONTHS = ("02", "03", "04", "05", "06", "07")
LINE, MONTHS_UP, HOURS, PAIRS, PAIRS_A_MONTH = 16, 4, 23, 150, 20
STRETCH = d.NEW["B"] * d.NEW["hop"] / d.RATE  # 2.000375 s, one noise level each
FULL = int(np.ceil(HOURS * 3600 / STRETCH))  # 41,393 stretches with sound


def verdict(up, n):
    """up: sum of the differences of the pairs in each month, n: number of pairs. In whole days"""
    up, n = np.asarray(up), np.asarray(n)
    if n.sum() < PAIRS or n.min() < PAIRS_A_MONTH:
        return None
    return bool(100 * up.sum() / n.sum() >= LINE and (up > 0).sum() >= MONTHS_UP)


def power(folder):
    p = pd.read_csv(folder / "presence.csv").set_index("date").yn
    m = scipy.io.loadmat(folder / "recording_time.mat")["D"][0, 0]
    hours = pd.Series(m[1][43].sum(axis=1) / 720, pd.to_datetime(m[4].ravel() - 719529, unit="D").strftime("%Y-%m-%d"))
    p = p[hours.reindex(p.index) >= HOURS]
    cells = []
    for month in MONTHS:
        days, cell = [x for x in DATES if x[:2] == month], []
        for y in (2018, 2019, 2020, 2021):
            both = [(p[f"{y}-{x}"], p[f"{y + 1}-{x}"]) for x in days if f"{y}-{x}" in p.index and f"{y + 1}-{x}" in p.index]
            up = sum(b - a for a, b in both)
            cell += [(up, len(both)), (-up, len(both))]
        cells.append(cell)
    for together in (1, 2, 6):  # neighbouring months from the same pair of years
        blocks = [[(sum(cells[m][k][0] for m in g), [cells[m][k] for m in g]) for k in range(8)] for g in np.arange(6).reshape(-1, together)]
        for rise in (0, 10, 20, 30):
            passed = every = 0
            for choice in itertools.product(*blocks):
                up, n = np.array([c for _, g in choice for c in g]).T
                v = verdict(up + rise / 100 * n, n)
                every += v is not None
                passed += bool(v)
            print(f"{together} months together, a true rise of {rise} points: {passed:,} of {every:,} mixtures pass the line ({100 * passed / every:.1f}%)")
    for i, y in enumerate((2018, 2019, 2020, 2021)):
        up, n = sum(c[2 * i][0] for c in cells), sum(c[2 * i][1] for c in cells)
        print(f"{y + 1} less {y}: {100 * up / n:+.1f} points, {n} pairs, higher in {sum(c[2 * i][0] > 0 for c in cells)} of 6 months")


def effort(out):
    """A stretch of two seconds counts as sound if the noise level of the detector is not zero. Opens no finds"""
    n = pd.Series({f.stem: int((np.load(f)["NEW_noise"] > -29).sum()) for f in sorted(out.glob("202[3-9]-??-??.npz"))}, name="stretches", dtype=int)
    pd.DataFrame({"stretches": n, "hours": (n * STRETCH / 3600).round(2)}).to_csv(HERE / "effort.csv", index_label="date")
    print(len(n), "days with", round(n.sum() * STRETCH / 3600), "hours of sound,", int((n >= FULL).sum()), "of them with", HOURS, "or more")


def tell(out):
    n = pd.read_csv(HERE / "effort.csv", index_col="date").stretches
    missing = [f"{y}-{x}" for y in (2023, 2024) for x in DATES if f"{y}-{x}" not in n.index]
    if missing:
        raise SystemExit(f"{len(missing)} days are not fetched yet, nothing is told")
    pairs = {m: [x for x in DATES if x[:2] == m and min(n[f"2023-{x}"], n[f"2024-{x}"]) >= FULL] for m in MONTHS}
    count = [len(x) for x in pairs.values()]
    print("pairs of dates, February to July:", count, "in all", sum(count))
    if verdict([0] * 6, count) is None:
        raise SystemExit("BY THE RULE: too few pairs, no answer. No finds were opened")

    def yes(day):
        return int(d.whales(d.begin(np.load(out / f"{day}.npz")["NEW_start"], d.NEW)) > 0)

    up = []
    for m, days in pairs.items():
        a, b = sum(yes(f"2023-{x}") for x in days), sum(yes(f"2024-{x}") for x in days)
        up.append(b - a)
        print(f"month {m}: {len(days)} pairs, whales on {a} dates in 2023 and {b} in 2024, {100 * (b - a) / len(days):+.1f} points")
    print(f"2024 less 2023: {100 * sum(up) / sum(count):+.1f} points on {sum(count)} pairs, higher in {sum(x > 0 for x in up)} of 6 months")
    print("BY THE RULE:", "the rise came" if verdict(up, count) else "the line was not reached")


if __name__ == "__main__":
    {"power": power, "effort": effort, "tell": tell}[sys.argv[1]](pathlib.Path(sys.argv[2]))
