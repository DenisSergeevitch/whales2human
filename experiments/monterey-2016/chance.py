"""How many days still have a row of six when nothing regular is left? From the authors' tables, without sound

    python3 chance.py TABLES.zip IN [PROCESSES]

Two ways to break what is regular, each 20 times, and each time the authors' rule:
    shifted  every find moves by up to half a second to either side
    mixed    in every stretch of 30 s the first and the last find stay, those between get new places at random, none closer than the detector allows
Neither is a rate of errors. Days with whales have more finds and so more rows by chance, and a machine that ticks is regular and no whale. Writes chance.csv
"""

import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import count as c
import detector as d

HERE = pathlib.Path(__file__).resolve().parent
TIMES, SHIFT, STRETCH = 20, 0.5, 30


def tables(path):
    global TABLES  # each process opens the archive for itself
    TABLES = c.Tables(path)


def mixed(start, k, r):
    """New places on the grid of the detector"""
    least = k["short"] + k["gap"]
    part = (start * k["hop"] / d.RATE // STRETCH).astype(int)
    first = np.r_[True, part[1:] != part[:-1]]
    group = np.cumsum(first) - 1
    a = np.flatnonzero(first)
    z = np.r_[a[1:], len(start)] - 1
    at = np.arange(len(start)) - a[group]
    room = start[z] - start[a] - (z - a) * least  # frames that are free to share out
    new = start.copy()
    inner = np.flatnonzero((at > 0) & (at < (z - a)[group]) & (room[group] >= 0))
    cut = r.integers(0, room[group[inner]] + 1)
    new[inner] = start[a][group[inner]] + cut[np.lexsort((cut, group[inner]))] + at[inner] * least
    return new


def one(day):
    k = d.OLD if day[:4] == "2016" else d.NEW
    start = np.sort(TABLES.finds(day, k)[0])
    t = d.begin(start, k)
    r = np.random.default_rng([2016, int(day.replace("-", ""))])
    shifted = sum(d.whales(np.sort(t + r.uniform(-SHIFT, SHIFT, len(t)))) > 0 for _ in range(TIMES)) / TIMES
    return day, len(t), shifted, sum(d.whales(d.begin(mixed(start, k, r), k)) > 0 for _ in range(TIMES)) / TIMES if len(t) else 0


if __name__ == "__main__":
    tables(sys.argv[1])
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4, tables, sys.argv[1:2]) as pool:
        q = pd.DataFrame(pool.imap(one, sorted(TABLES.names), chunksize=20), columns=["date", "finds", "shifted", "mixed"]).set_index("date")
    q["published"] = pd.read_csv(pathlib.Path(sys.argv[2]) / "presence.csv").set_index("date").yn
    q.to_csv(HERE / "chance.csv")
    print("year  days  published | shifted: all days, days without whales as published, days with | mixed: the same | finds a day, median")
    for y, g in q.groupby(q.index.str[:4]):
        a = [f"{100 * x[c].mean():5.1f}%" for c in ("shifted", "mixed") for x in (g, g[g.published == 0], g[g.published == 1])]
        print(f"{y}  {len(g):4}  {100 * g.published.mean():8.1f}% |", *a[:3], "|", *a[3:], f"| {g.finds.median():8,.0f}")
    month = q[q.index.str[5:7].isin(["01", "07"])].groupby(lambda x: x[5:7])[["published", "shifted", "mixed"]].mean() * 100
    print("January and July, all years:", month.round(1).to_dict("index"))
