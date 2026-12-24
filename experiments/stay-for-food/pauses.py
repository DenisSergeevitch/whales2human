"""On whales tagged alone, do pauses in the usual clicks follow the buzzes? Run before the plan to pick 5 to 60 s. pauses.py D"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stay_for_food as s  # noqa: E402

clicks, rows = s.cs.read(Path(sys.argv[1]) / "clall.txt"), {}
days = [k[:8] for k in clicks]
for tag, (t, z) in clicks.items():
    if days.count(tag[:8]) > 1 or len(t) < 100:
        continue
    w, b = s.cs.Whale(t, z), s.buzzes(t)
    spans = [x for x in zip(w.start[w.whole], w.end[w.whole])]
    if len(spans) < 4 or np.median([((b[:, 0] >= p) & (b[:, 0] <= q)).sum() for p, q in spans]) < 4:
        continue
    gap = np.diff(w.t)
    for low, high in ((2, 60), (3, 60), (5, 60), (5, 30), (8, 60)):
        k = (gap >= low) & (gap <= high)
        p, q = w.t[:-1][k], w.t[1:][k]
        x, y = np.array([[((v >= a) & (v < a + 600)).sum() for v in (p, b[:, 0])]
                         for f, g in spans for a in np.arange(f + 300, g - 600, 600)]).T
        r = np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(y)))[0, 1] if len(set(x)) > 1 else np.nan
        holds = np.mean([((b[:, 0] < v) & (b[:, 1] > u)).any() for u, v in zip(p, q)]) if len(p) else 0
        rows.setdefault((low, high), []).append((r, holds))
for (low, high), v in rows.items():
    v = np.array(v)
    print(f"  pauses of {low} to {high} s, {len(v)} whales: median rank correlation {np.nanmedian(v[:, 0]):.2f}, share holding a buzz {np.median(v[:, 1]):.2f}")
