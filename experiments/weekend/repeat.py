"""Does the weekend difference repeat in other years and islands? See plan-2.md.

Usage: python3 -I experiments/weekend/repeat.py S28V.xlsx --shuffled | --real
Needs NumPy, pandas and openpyxl.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8":
    sys.exit("unexpected S28V version")
d = pd.read_excel(sys.argv[1], sheet_name="FULL")
d = d[(d.Year <= 1995) | (d.Year >= 2018)]
d = d[(d.NumClicks >= 2) & (d.TotalDur > 0)].copy()
d["date"] = pd.to_datetime(dict(year=d.Year, month=d.Month, day=d.Day), errors="coerce")
d = d.dropna(subset=["date"])
# Rows without a place name: the same unit has DOM rows on three of these days in 2018, so they belong there.
# The table does not settle the place of the others, and they are left out.
blank = d.LocName.isna()
placed = set(zip(d.date[d.LocName == "DOM"], d.FVUnit[d.LocName == "DOM"]))
d.loc[blank & np.array([k in placed for k in zip(d.date, d.FVUnit)]), "LocName"] = "DOM"
if __name__ == "__main__" and "--real" in sys.argv:
    print("rows without a place:", int(blank.sum()), "| given to DOM:", int((blank & d.LocName.notna()).sum()), "on", d.date[blank & d.LocName.notna()].nunique(), "dates | left out:", int(d.LocName.isna().sum()), "on", d.date[d.LocName.isna()].nunique(), "dates")
d = d.dropna(subset=["LocName"])
d["Count"] = np.log(d.NumClicks)
r = d.groupby(["LocName", "Year", "date"]).agg(Count=("Count", "mean"), n=("Count", "size")).reset_index()
r = r[r.n >= 5]
r = r[r.groupby(["LocName", "Year"]).date.transform("size") >= 3].copy()
r["Count"] -= r.groupby(["LocName", "Year"])["Count"].transform("mean")
r["day"] = (r.date - pd.Timestamp("2000-01-03")).dt.days % 7
rng = np.random.default_rng(1)


def gap(y, free):
    n = free.sum(-1)
    with np.errstate(all="ignore"):
        return (free * y).sum(-1) / n - (~free * y).sum(-1) / (len(y) - n)


def test(g, label, first=5):
    y, block = g.Count.values, pd.factorize(g.LocName + g.Year.astype(str))[0]
    turned = (g.day.values + rng.integers(0, 7, (20000, block.max() + 1))[:, block]) % 7
    fake = gap(y, turned >= first)
    fake = fake[np.isfinite(fake)]
    c = fake.mean()
    if "--shuffled" in sys.argv:
        limit = np.quantile(fake - c, .05)
        out = []
        for size in (0, .03, .05, .08, .10):
            hits = []
            for t in turned[:1000]:
                z = y + np.log(1 - size) * (t >= first)
                hits.append(gap(z, t >= first) - c <= limit)
            out.append(f"{100 * size:.0f}% found {np.mean(hits):.2f}")
        print(label, "dates", len(g), "blocks", block.max() + 1, "calls", int(g.n.sum()), "|", ", ".join(out))
        return
    real = gap(y, g.day.values >= first)
    half = np.quantile(np.abs(fake - c), .95)
    pct = [100 * (np.exp(v) - 1) for v in (real, real - half, real + half)]
    print(f"{label:30} dates {np.sum(g.day >= first):2} of {len(g):3}  {pct[0]:+.1f}% ({pct[1]:+.1f} to {pct[2]:+.1f})  p lower {(1 + np.sum(fake <= real)) / (len(fake) + 1):.4f}")


test(r, "all, weekend")
test(r, "all, Sunday", 6)
if "--real" in sys.argv:
    test(r[r.Year >= 2018], "2018 to 2020, weekend")
    test(r[r.Year <= 1995], "1981 to 1995, weekend")
    print("by day, Monday first, Count %", [f"{100 * (np.exp(r.Count[r.day == q].mean()) - 1):+.0f} (n {np.sum(r.day == q)})" for q in range(7)])
