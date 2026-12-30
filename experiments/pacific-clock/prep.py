"""Join the clock times of ETP.xlsx (Bermant and others 2019, Supplementary File S7, CC BY 4.0) to our Pacific table.
Usage: uv run --no-project --with pandas --with openpyxl python -I prep.py ETP.xlsx pacific_coda_data.csv OUT_DIR"""
import sys
import numpy as np, pandas as pd
IC = [f"ICI{i}" for i in range(1, 12)]
x = pd.read_excel(sys.argv[1]); x.columns = [str(c).strip() for c in x.columns]
x["t"] = x.FullDateTime.map(lambda v: pd.to_datetime(v, format="%m/%d/%Y %H:%M:%S") if isinstance(v, str) else pd.Timestamp(v))
x["d"] = x.t.dt.strftime("%Y-%m-%d")
r = pd.read_csv(sys.argv[2], encoding="utf-8-sig", keep_default_na=False, low_memory=False)
r["row"] = np.arange(1, len(r) + 1)                      # first line below the header is row 1
r["num"] = pd.to_numeric(r.coda_number, errors="coerce")
for c in IC: r[c] = pd.to_numeric(r[c])
m = x.merge(r[["row", "num", "date", "nclicks"] + IC], left_on="CodaNum", right_on="num", suffixes=("", "_r"))
A, B = m[IC].fillna(0).to_numpy(float), m[[c + "_r" for c in IC]].to_numpy(float)
same, dbl = np.abs(A - B).max(1) <= .0015, np.abs(A - 2 * B).max(1) <= .0055
m["gaps"] = np.where(same, "same", np.where(dbl, "doubled", "differ"))
print("number found", len(m), m.gaps.value_counts().to_dict())
m = m[m.gaps != "differ"]
print("date differs", (m.d != m.date).sum(), "click count differs", (m.NumClicks != m.nclicks).sum())
print("a row used twice", m.row.duplicated().sum(), "a number used twice", m.CodaNum.duplicated().sum())
m["step_s"] = np.where(m.t.dt.year >= 2013, 9, 1)        # 2013 and 2014: stamps stand about 8.6 s apart
m["note"] = np.where(m.d != m.date, "year differs", np.where(m.NumClicks != m.nclicks, "click count differs", ""))
o = m.sort_values("row")
pd.DataFrame({"row": o.row, "coda_number": o.CodaNum, "time": o.t.dt.strftime("%Y-%m-%d %H:%M:%S"), "step_s": o.step_s,
              "gaps": o.gaps, "note": o.note}).to_csv(sys.argv[3] + "/times.csv", index=False)
new = x[~x.CodaNum.isin(m.CodaNum)]
print("matched", len(m), "not matched", len(new), "on days we lack", (~new.d.isin(set(r.date))).sum())
x["m"] = x.CodaNum.isin(m.CodaNum); x["g"] = x.CodaNum.map(m.set_index("CodaNum").gaps)
x["back"] = (x.d == x.d.shift()) & (x.t < x.t.shift())
k = r.groupby("date").size()
g = x.groupby("d").agg(etp=("t", "size"), matched=("m", "sum"), doubled=("g", lambda s: (s == "doubled").sum()), first=("t", "min"), last=("t", "max"), steps_back=("back", "sum"))
g.insert(1, "ours", [int(k.get(d, 0)) for d in g.index])
g["first"], g["last"] = g["first"].dt.strftime("%H:%M:%S"), g["last"].dt.strftime("%H:%M:%S")
g.rename_axis("day").to_csv(sys.argv[3] + "/days.csv")
