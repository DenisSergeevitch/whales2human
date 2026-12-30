"""Do the months with more whales off Oregon have fewer off Monterey? Seen after both counts, so a lead and no result

python3 mirror.py PRESENCE.csv YEAR2016.csv     the two tables of monterey.py

Runs of twelve months from August to July, without December (a plan of ../monterey-lengths keeps the end of December 2018). Off Oregon the months of months.csv with 5 days or more. Off Monterey all days of a month with an answer, 10 or more, for 2023 only
the days that we have scanned, most of them days of the lists for Oregon. Then Monterey's runs of other years are put in the place of the right ones, in every way in which three of eight runs can be dealt to three places. The usual season stays in every run
"""

import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

import monterey

HERE = pathlib.Path(__file__).resolve().parent
OREGON = (2016, 2021, 2022)
MONTHS = (8, 9, 10, 11, 1, 2, 3, 4, 5, 6, 7)


def run(first):
    """The months of a run by their names"""
    return [f"{first + (m < 8)}-{m:02d}" for m in MONTHS]


def table(presence, year):
    for f, pin in zip((presence, year), monterey.PINS):
        if hashlib.sha256(f.read_bytes()).hexdigest() != pin:
            raise SystemExit(f"{f} is not the table that we read")
    a, b = pd.read_csv(presence).set_index("date").yn, pd.read_csv(year).set_index("date").counted_alike
    ours = pd.concat([pd.read_csv(HERE / f) for f in ("monterey.csv", "winter-monterey.csv")]).drop_duplicates("date").set_index("date").yes
    d = pd.concat([a[~a.index.str.startswith("2016") & (a.index < "2023")], b, ours[ours.index >= "2023"]])
    assert d.index.is_unique and d.isin([0, 1]).all()
    g = d.groupby(d.index.str[:7]).agg(["mean", "size"])
    return 100 * g["mean"].where(g["size"] >= 10)


def r(x, y):
    x, y = (np.concatenate(list(v)) for v in (x, y))
    k = np.isfinite(x) & np.isfinite(y)
    return np.corrcoef(x[k], y[k])[0, 1], int(k.sum())


def main(presence, year, t=None, years=OREGON):
    """t: months, days, oregon_percent, and years: the first year of each run. Others than those of months.csv come from ../oregon-days"""
    t, m = (pd.read_csv(HERE / "months.csv") if t is None else t).set_index("month"), table(presence, year)
    here = {a: t.oregon_percent.where(t.days >= 5).reindex(run(a)).to_numpy() for a in years}
    there = {a: m.reindex(run(a)).to_numpy() for a in range(2015, 2023)}
    print("months with an answer off Monterey, by run:", {f"{a}/{a + 1}": int(np.isfinite(v).sum()) for a, v in there.items()})
    right, n = r(here.values(), [there[a] for a in years])
    print(f"the right years: r = {right:.2f} over {n} months. By run:", ", ".join(f"{a}/{a + 1} {r([here[a]], [there[a]])[0]:.2f}" for a in years))
    every = np.array([r(here.values(), [there[a] for a in c])[0] for c in itertools.permutations(there, 3)])
    print(f"all {len(every)} ways to deal three of the eight runs: middle {np.median(every):.2f}, lowest {every.min():.2f}, as low as the right one or lower {np.sum(every <= right + 1e-12)}, the right one with them")
    level = m.groupby(m.index.str[5:]).mean()
    usual = t.oregon_percent.where(t.days >= 5).groupby(t.index.str[5:]).mean()
    x, y = ([v - w.reindex([k[5:] for k in run(a)]).to_numpy() for a, v in q.items()] for q, w in ((here, usual), ({a: there[a] for a in years}, level)))
    print(f"each month against the usual one of its place: r = {r(x, y)[0]:.2f}")
    if len(years) > 2:
        print("without one of the years:", ", ".join(f"{a}/{a + 1} {r([here[b] for b in years if b != a], [there[b] for b in years if b != a])[0]:.2f}" for a in years))


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))
