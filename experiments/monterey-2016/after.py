"""What the count leaves behind, day by day, for the page. To be run once `count.py tell` has told, not before

    python3 after.py OUT TABLES.zip [PROCESSES]

Writes days.csv, all 472 days: the authors' finds beside those of our copy, and the authors' rule under both settings.
Writes rows-2016.csv, all 347 days of 2016: the rows of equal distances under both settings, how long, how fast, and how many keep the beat of a clock.
"""

import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import chance
import clocks
import detector as d

HERE = pathlib.Path(__file__).resolve().parent
LISTS = {"proof": "days-proof.txt", "2016": "days-2016.txt", "other": "days-other.txt"}


def kinds(day):
    """The settings that the authors used on this day, and the other ones"""
    return ("OLD", "NEW") if day[:4] == "2016" else ("NEW", "OLD")


def one(job):
    out, day = job
    own, other = kinds(day)
    z, k = np.load(out / f"{day}.npz"), getattr(d, own)
    start, length = chance.TABLES.finds(day, k)
    a, b = set(zip(start.tolist(), length.tolist())), set(zip(z[f"{own}_start"].tolist(), z[f"{own}_length"].tolist()))
    t = {x: d.begin(np.sort(z[f"{x}_start"]), getattr(d, x)) for x in (own, other)}
    row = [day, len(a), len(b), len(a & b), d.whales(d.begin(np.sort(start), k)), d.whales(t[own]), d.whales(t[other])]
    if day[:4] != "2016":
        return row, None
    rows = [day]
    for x in (own, other):
        r = clocks.rows(t[x])
        n, on, minutes, _ = clocks.judge(t[x])
        assert n == len(r)
        pace = [np.round(np.median(np.diff(t[x][i : j + 1])) / 0.25) * 0.25 for i, j in r]
        rows += [n, max((j - i for i, j in r), default=0), sum(p == 0.5 for p in pace), on, minutes]
    return row, rows


if __name__ == "__main__":
    if not (HERE / "2016.csv").exists():
        raise SystemExit("count.py tell comes first")
    out = pathlib.Path(sys.argv[1])
    lists = {k: (HERE / f).read_text().split() for k, f in LISTS.items()}
    days = sorted(set().union(*lists.values()))
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 1, chance.tables, sys.argv[2:3]) as pool:
        got = list(pool.imap(one, [(out, x) for x in days], chunksize=8))
    q = pd.DataFrame([r for r, _ in got], columns=["date", "finds_theirs", "finds_ours", "finds_the_same", "intervals_theirs", "intervals_ours", "intervals_other_settings"])
    q.insert(1, "lists", [" ".join(k for k, v in lists.items() if x in v) for x in q.date])
    q.to_csv(HERE / "days.csv", index=False)
    names = [f"{a}_{b}" for b in ("settings_of_2016", "settings_of_other_years") for a in ("rows", "longest", "half_second_rows", "rows_on_a_clock", "minutes_with_a_clock")]
    pd.DataFrame([r for _, r in got if r], columns=["date", *names]).to_csv(HERE / "rows-2016.csv", index=False)
    print(len(q), "days,", len(days), "distinct dates")
