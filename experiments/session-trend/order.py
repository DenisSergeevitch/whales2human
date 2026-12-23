"""Is the order of rows or numbers in a catalogue the order in time? Written after the first scores.

Usage: python3 -I experiments/session-trend/order.py S02.csv S782M.csv S01.csv S28V.xlsx S19A.csv
For each day with 20 calls we count steps to a call with fewer clicks. Calls in time order step
down about as often as shuffled calls do. A list sorted by click count almost never does.
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def days(d):
    """Columns set, day, order, n: observed and shuffled steps down for every day."""
    out = []
    for (name, day), g in d.sort_values("order", kind="stable").groupby(["set", "day"], sort=False):
        x = g.n.values
        if len(x) >= 20 and np.ptp(x) > 0:
            fake = np.mean([np.mean(np.diff(rng.permutation(x)) < 0) for _ in range(100)])
            out.append((name, day, len(x), np.mean(np.diff(x) < 0), fake))
    return pd.DataFrame(out, columns=["set", "day", "calls", "down", "shuffled"])


def main():
    a, b, c = (pd.read_csv(p, low_memory=False) for p in sys.argv[1:4])
    a = a[a.date.str.len() == 10]
    v = pd.read_excel(sys.argv[4], sheet_name="FULL")
    r = pd.read_csv(sys.argv[5])
    year = c.Date.str[-4:].astype(int)
    span = lambda y: np.where(y <= 2010, "2005 to 2010", np.where(y <= 2012, "2011 to 2012", "2014 to 2016"))
    vyear = np.where(v.Year <= 1995, "1981 to 1995", np.where(v.Year <= 2010, "2005 to 2010", np.where(v.Year <= 2012, "2011 to 2012", np.where(v.Year <= 2016, "2014 to 2016", "2018 to 2020"))))
    parts = [pd.DataFrame(dict(set="S02 Pacific", day=a["loc"] + a.date, order=a.coda_number.astype(str).str.extract(r"(\d+)$")[0].astype(float), n=a.nclicks)).dropna(),
             pd.DataFrame(dict(set="S782M Mediterranean", day=b["loc"] + b.date, order=b.codanum, n=b.nclicks)),
             pd.DataFrame(dict(set="S01 catalogue " + pd.Series(span(year), index=c.index), day=c.Date.str.replace("-", "/"), order=c.codaNUM2018, n=c.nClicks)),
             pd.DataFrame(dict(set="S28V " + pd.Series(vyear, index=v.index), day=v.LocName.fillna("no place").astype(str) + v.Year.astype(str) + "-" + v.Month.astype(str) + "-" + v.Day.astype(str), order=np.arange(len(v)), n=v.NumClicks)),
             pd.DataFrame(dict(set="S19A, 21 tags by tag time", day=r.Tag, order=r.TsTo, n=r.nClicks))]
    t = pd.concat([days(p) for p in parts], ignore_index=True)
    for name, g in t.groupby("set", sort=False):
        ratio = (g.down / g.shuffled)
        print(f"{name:32} days {len(g):3}  steps to fewer clicks {g.down.mean():.3f}, shuffled {g.shuffled.mean():.3f}, ratio {g.down.mean() / g.shuffled.mean():.2f}  days under half {np.sum(ratio < .5)} of {len(g)}")
    if "--list" in sys.argv:
        print(t[t.down < .5 * t.shuffled].to_string())


if __name__ == "__main__":
    main()
