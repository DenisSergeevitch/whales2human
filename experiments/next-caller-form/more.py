"""Attack 3 of plan.md, for reading only: who began before the coda had ended, and who after.   python3 -I more.py DATA"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S

rows = [r for r in S.load(sys.argv[1]) if r["next"]]
y = np.array([r["whale"] != r["next"]["whale"] for r in rows], int)
early = np.array([r["next"]["t"] < r["t"] + r["d"] for r in rows])
s, _ = S.forecast(S.table(rows, "timing without R"), y, np.array([r["rec"] for r in rows]))
keep, high, _ = S.long_codas(rows); long = np.zeros(len(rows), bool); long[keep] = True; front = np.zeros(len(rows), bool); front[keep] = high
print("changed", int(y.sum()), "· of these before the end", int((y.astype(bool) & early).sum()), "· unchanged but before the end", int((~y.astype(bool) & early).sum()))
for name, use in (("before the end", (y == 0) | early), ("after the end", (y == 0) | ~early)):
    i = np.where(use)[0]; r = S.within_auc([rows[k] for k in i], y[i], s[i])
    j = np.where(use & long)[0]; g = S.within_gap([rows[k] for k in j], y[j], front[j])
    print(f"{name}: forecast, same caller and recording {r['mean']:.4f} ({r['low']:.4f} to {r['high']:.4f}) · long codas {g['mean']:+.4f} ({g['low']:+.4f} to {g['high']:+.4f}), {len(j)} codas")
