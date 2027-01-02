"""How much hangs on which recording goes into which fold? See "Added after the score" in plan.md.   python3 -I folds.py DATA TURNED"""
import csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S

old = S.load(sys.argv[1]); names = sorted({r["rec"] for r in old}); rng = np.random.default_rng(20270102)
orders = [dict(zip(names, rng.permutation(len(names)))) for _ in range(20)]


def inside(rows):
    """One inside AUC and one printed AUC for each of the 20 orders."""
    rows.sort(key=lambda r: (r["rec"], r["t"], r["line"]))
    used = [(r, int(r["whale"] != q["whale"])) for r, q in zip(rows, rows[1:]) if r["rec"] == q["rec"]]
    rows, y = [r for r, _ in used], np.array([v for _, v in used]); X, out = S.table(rows, "timing without R"), []
    for o in orders:
        s, fold = S.forecast(X, y, np.array([o[r["rec"]] for r in rows])); r = S.within_auc(rows, y, s)
        out.append([r["mean"], S.mean_auc(y, s, fold), r["low"], r["high"], r["drop"][0]])
    return np.array(out)


real = inside([dict(q) for q in old]); a = real[:, 0]
print(f"real table, 20 orders: forecast {real[:, 1].mean():.4f} ({real[:, 1].min():.4f} to {real[:, 1].max():.4f}) · inside one caller and recording {a.mean():.4f} ({a.min():.4f} to {a.max():.4f})")
print(f"range of the plan above .5, and without any one day, in {((real[:, 2] > .5) & (real[:, 4] > .5)).sum()} of 20 orders", flush=True)
moved = []
for f in sorted(Path(sys.argv[2]).glob("turned*/sperm-whale-dialogues.csv")):
    at = {S.key(q): float(q["TsTo"]) for q in csv.DictReader(open(f))}
    moved.append(inside([dict(q, t=at[q["key"]]) for q in old])[:, 0])
moved = np.array(moved)
print(f"{len(moved)} turned tables: mean {moved.mean():.4f} · as much as the real one, order by order: {(moved >= a).sum(0).tolist()}")
print(f"on the mean of the 20 orders: {(moved.mean(1) >= a.mean()).sum()} of {len(moved)}, highest {moved.mean(1).max():.4f}")
