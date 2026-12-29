"""Puts the climate index of 16 to 31 December right in the two files of the climate study, and marks the days that nobody labelled.

  python3 mend.py HOURS DAILY    HOURS is hawaii-hours.csv.gz (experiments/false-silence, T-4540), DAILY the folder with Hawaii_counts_finalData.csv, Manawai_counts_finalData.csv and allClimate.mat (doi 10.5061/dryad.3n5tb2rq4). Writes days-mended.csv

The right values are in the release itself: allClimate.mat has the three indices by month. An ENSO value stands for two months, December and January together, and the files hold it from 16 December to
15 January, the next one from 16 January to 15 February and so on. PDO and NPGO go by the calendar month."""

import pathlib
import sys
import numpy as np
import pandas as pd
from scipy.io import loadmat

daily = pathlib.Path(sys.argv[2])
hours = pd.read_csv(sys.argv[1], parse_dates=["utc"])
hours["date"] = (hours.utc - pd.Timedelta(hours=10)).dt.normalize()
listened = (hours.effort == "ok").groupby([hours.site, hours.deployment, hours.date]).sum()
CLASS = {"class1": "Md", "class2": "Zc", "class3": "Pc", "class4": "Sb", "class5_6": "Gm", "class7_8": "St", "class9": "Tt_Pe", "class10": "Ko"}
labelled = hours.groupby(["site", "deployment"])[list(CLASS.values())].count() > 0  # is there a file of labels of the class for this recorder?
m = loadmat(daily / "allClimate.mat")
month = {k: {(int(r[0]), i): r[i] for r in m[k] for i in range(1, 13)} for k in ("enso", "pdo")} | {"npgo": {(int(r[0]), int(r[1])): r[2] for r in m["npgo"]}}
nobody = set(map(tuple, pd.read_csv("days.csv").itertuples(index=False)))
out = []
for site in ("Hawaii", "Manawai"):
    d = pd.read_csv(daily / f"{site}_counts_finalData.csv")
    date = pd.Timestamp("1970-01-01") + pd.to_timedelta(d.day - 719529, unit="D")
    late = (date.dt.month == 12) & (date.dt.day >= 16)
    season = date + pd.to_timedelta(np.where(date.dt.day >= 16, 20, 0), unit="D")
    print(f"{site}: {len(d)} days, {late.sum()} of them 16 to 31 December")
    for v in ("enso", "pdo", "npgo"):
        when = season if v == "enso" else date
        right = np.array([month[v][x.year, x.month] for x in when])
        wrong = abs(d[v] - right) > 1e-6
        print(f"   {v}: {wrong.sum()} days differ from allClimate.mat, {(wrong & ~late).sum()} of them outside 16 to 31 December")
        if wrong.any():
            step = -1 if v == "enso" else 1
            other = np.array([month[v].get((x.year + step, x.month), np.nan) for x in when])
            print(f"      they have the value of the {'January' if v == 'enso' else 'December'} a year {'before' if step < 0 else 'after'}: {(abs(d[v] - other) < 1e-6)[wrong].sum()} of {wrong.sum()}")
            for y in sorted(set(date[wrong].dt.year)):
                q = wrong & (date.dt.year == y)
                print(f"      December {y}, {q.sum()} days: {d[v][q].iloc[0]:.2f}, right {right[q][0]:.2f}")
            d.loc[wrong, v] = right[wrong]
    d.insert(0, "site", site)
    number = d.dep.str.extract(r"(\d+)")[0].astype(int)
    d.insert(2, "date", date.dt.strftime("%Y-%m-%d"))
    number[(site == "Hawaii") & date.between("2014-03-24", "2014-04-03")] = 17  # the file says 16, the counts are those of 17, which was there already
    d.insert(2, "recorder", number)
    d.insert(5, "labels", ["none" if site == "Hawaii" and k in nobody else "ok" for k in zip(number, d.date)])
    d.insert(6, "hours", [listened.get(k, 0) for k in zip(d.site, d.recorder, date)])  # with a recording and labels around, T-4540
    for c, k in CLASS.items():
        d.loc[[not labelled[k][site, n] for n in d.recorder], c] = np.nan  # a zero would say that it was not there
    out.append(d)
a = pd.concat(out)
a.to_csv("days-mended.csv", index=False, float_format="%.10g")
print(len(a), "days in days-mended.csv, without labels", (a.labels == "none").sum(), "and without an hour that was listened to", (a.hours == 0).sum())
print("Empty, because the release has no labels of the class:", {f"{s} {c}": sorted(set(g.recorder[g[c].isna()])) for s, g in a.groupby("site") for c in CLASS if g[c].isna().any()})
