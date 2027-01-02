"""Does the length of a coda alone do it? See "Added after the score" in plan.md.   python3 -I length.py DATA TURNED"""
import csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S


def inside(rows):
    rows.sort(key=lambda r: (r["rec"], r["t"], r["line"]))
    used = [(r, int(r["whale"] != q["whale"])) for r, q in zip(rows, rows[1:]) if r["rec"] == q["rec"]]
    return S.within_auc([r for r, _ in used], np.array([y for _, y in used]), np.array([r["d"] for r, _ in used]))


old = S.load(sys.argv[1]); r = inside([dict(q) for q in old])
print(f"real table: {r['mean']:.4f} ({r['low']:.4f} to {r['high']:.4f})")
out = []
for f in sorted(Path(sys.argv[2]).glob("turned*/sperm-whale-dialogues.csv")):
    at = {S.key(q): float(q["TsTo"]) for q in csv.DictReader(open(f))}
    out.append(inside([dict(q, t=at[q["key"]]) for q in old])["mean"])
out = np.array(out)
print(f"{len(out)} turned tables: mean {out.mean():.4f}, {out.min():.4f} to {out.max():.4f} · above .5 in {(out > .5).sum()} · as much as the real one in {(out >= r['mean']).sum()}")
