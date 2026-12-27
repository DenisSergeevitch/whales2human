"""Second program, written apart with pandas, from another file: the logbook table of whalinghistory.org. python second.py AOWL_FILE

In that file NStruck counts only whales struck and not processed. Struck plus tried gives the number in the workbook
(Census voyages, right whales: 159 + 144 = 303). The first run of this program took NStruck alone and gave 0.12 strikes a day."""
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

d = pd.read_csv(sys.argv[1], sep="\t", low_memory=False)
d = d[d.Source.isin(["Maury", "CoML"]) & d.Lat.notna() & d.Lon.notna()]
d["E"], d["east"] = d.Encounter.fillna("NoEnc"), d.Lon % 360
d["day"] = pd.PeriodIndex.from_fields(year=d.Year, month=d.Month.clip(1, 12), freq="M").to_timestamp() + pd.to_timedelta(d.Day - 1, unit="D")
d["total"] = d.NStruck.fillna(0) + d.NTried.fillna(0)
has = set(zip(d.VoyageID, d.day))
one = pd.Timedelta(days=1)
rows = d.groupby(["VoyageID", "day"]).E.transform("size")
alone = (rows == 1) & np.array([(v, t - one) not in has and (v, t + one) not in has for v, t in zip(d.VoyageID, d.day)])
d = d[~alone]
north = d[(d.Lat > 10) & d.east.between(110, 250) & (d.Species == "Right")]
met = d[d.E != "NoEnc"].groupby("VoyageID").E.agg(["size", lambda e: (e == "Strike").sum()])
silent = met.index[(met["size"] >= 10) & (met.iloc[:, 1] == 0)]
s = north.groupby(["VoyageID", "day"], as_index=False).agg(Lat=("Lat", "first"), east=("east", "first"), Source=("Source", "first"), struck=("total", "sum"))
xyz = np.column_stack([np.cos(np.radians(s.Lat)) * np.cos(np.radians(s.east)), np.cos(np.radians(s.Lat)) * np.sin(np.radians(s.east)), np.sin(np.radians(s.Lat))])
near = np.degrees(np.arccos(np.clip(xyz @ xyz.T, -1, 1))) * 60 * 1.852 < 1000
t = (s.day - pd.Timestamp("1800-01-01")).dt.days.to_numpy()
s["lag"] = (t - np.where(near, t[None, :], 10 ** 9).min(1)) / 365.25
s = s[s.Lat.between(30, 61, inclusive="neither") & ~s.VoyageID.isin(silent) & ((s.lag < 2.4) | s.lag.between(5, 26, inclusive="left"))]
s["early"], s["year"] = (s.lag < 2.4).astype(float), s.day.dt.year
s["ground"] = np.select([(s.east < 142.5) & (s.Lat < 52), (s.east < 156) & (s.Lat >= 44), s.east < 180], ["J", "O", "K"], "E")
s["era"] = pd.cut(s.year, [0, 1843, 1845, 1847, 1849, 9999]).astype(str)
w = 2 * np.pi * s.day.dt.day_of_year / 365.25
print("days, voyages:", {k: (len(q), q.VoyageID.nunique()) for k, q in s.groupby("early")}, "raw", s.groupby("early").struck.mean().round(3).to_dict())
for name, cols in (("years held", ["ground", "era"]), ("years free", ["ground"])):
    X = np.column_stack([np.ones(len(s)), s.early, np.sin(w), np.cos(w), s.Source == "CoML", pd.get_dummies(s[cols], drop_first=True)]).astype(float)
    y = s.struck.to_numpy(float)

    def fit(n):
        f = lambda b: ((n * (np.exp(X @ b) - y * (X @ b))).sum() / n.sum(), X.T @ (n * (np.exp(X @ b) - y)) / n.sum())
        return minimize(f, np.r_[np.log(y.mean()), np.zeros(X.shape[1] - 1)], jac=True, method="BFGS").x[1]
    code, names = pd.factorize(s.VoyageID)
    rng = np.random.default_rng(7)
    many = [fit(np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[code]) for _ in range(500)]
    print(name, round(fit(np.ones(len(s))), 3), np.percentile(many, [2.5, 97.5]).round(3))
