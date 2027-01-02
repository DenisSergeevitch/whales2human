"""After the score. Do the rows with doubled gaps explain the 12.5 ms steps of T-3399?
Usage: uv run --no-project --with pandas --with openpyxl python -I steps.py ETP.xlsx pacific_coda_data.csv times.csv"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
IC = [f"ICI{i}" for i in range(1, 12)]
e = pd.read_excel(sys.argv[1]).set_index("CodaNum")
s = pd.read_csv(sys.argv[2], encoding="utf-8-sig", low_memory=False); s["row"] = range(1, len(s) + 1)
t = pd.read_csv(sys.argv[3]).merge(s[["row", "date", "nclicks"] + IC], on="row")
ms = lambda a: np.round(np.nan_to_num(a.to_numpy(float)) * 1000).astype(int)
A = ms(e.loc[t.coda_number, IC]); B = ms(t[IC])
coarse = t.date.between("1992-06-01", "1993-04-30") & (B % 5 == 0).all(1)          # the rule of T-3399
dbl = t.gaps == "doubled"
print("rows T-3399 calls coarse and we have a time for", coarse.sum(), "on", t[coarse].date.nunique(), "days; doubled in ETP", (coarse & dbl).sum())
print("doubled in ETP but not coarse", (dbl & ~coarse).sum())
grid = {int(np.floor(25 * k / 10 + .5) * 10) for k in range(1, 400)}                 # 25, 50, 75 ... rounded to 10 ms, halves up
def share(x):
    v = x[x > 0]; return "%.3f of %d gaps" % (np.isin(v, sorted(grid)).mean(), len(v))
print("ETP gaps on a 25 ms grid rounded to 10 ms: coarse rows", share(A[coarse]))
r = A[~dbl & (A > 0).any(1)]; print("  other rows, their gaps first rounded to 10 ms", share((np.floor(r / 10 + .5) * 10).astype(int)))
print("ETP gap exactly 2 x S02 gap, in ms, coarse and doubled rows: %.3f" % (A[coarse & dbl] == 2 * B[coarse & dbl]).all(1).mean())
v = pd.Series(A[coarse][A[coarse] > 0]); print("commonest ETP gaps, ms", v.value_counts().head(9).sort_index().to_dict())
for n in (4, 5, 6):
    q = t.nclicks == n; L = lambda M, k: np.median(M[(q & k).to_numpy()].sum(1))
    print(f"{n} clicks, median length ms: doubled rows ETP {L(A, dbl):.0f}, S02 {L(B, dbl):.0f}; other rows {L(B, ~dbl):.0f}")
