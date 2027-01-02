"""Audit any scored windows intersecting a departure from the 60 second S08K clock."""

import runpy
import sys
from pathlib import Path

import numpy as np

root, repo, folder = map(Path, sys.argv[1:4])
sys.path.insert(0, str(root / "pacific"))
import gather

x = runpy.run_path(str(repo / "experiments/array_codas.py"))
y = runpy.run_path(str(repo / "experiments/beat_clicks.py"))
w = x["when"]
for k, m in y["manifest"]().items():
    starters = np.array([(w(f[0]) - w(m[0][0])).total_seconds() for f in m])
    departures = [
        (starters[i] + 60, starters[i + 1]) for i in np.nonzero(np.diff(starters) != 60)[0]
    ]
    print(k, starters[-1] + 60, departures)
    if not departures:
        continue
    for f in sorted((folder / "S08K").rglob(k + "*.npy")):
        name = str(f.relative_to(folder / "S08K"))
        lag = 60 * int(f.stem[-2:]) if "/" in name else 0
        _, _, rs = gather.rows((repo, folder / "S08K", name, False))
        v = [r for r in rs if not r["risk"]]
        affected = [
            r
            for r in v
            if any(
                r["t"] + 22 + h >= min(i, j) and r["t"] - 40 + h <= max(i, j)
                for i, j in departures
                for h in {0, lag}
            )
        ]
        print(
            name,
            "total affected",
            len(v),
            len(affected),
            "available",
            sum(r["ok"] for r in affected),
            "strict usable",
            sum(r.get("strictok", False) for r in affected),
            "times",
            sorted(set(r["t"] for r in affected)),
        )
        if lag:
            # Does actual clock shift differ from the nominal integer minute shift?
            mismatch = [a for a, b in zip(starters, starters[lag // 60 :]) if b - a != lag]
            bad = [
                r
                for r in v
                if any(r["t"] + 22 >= s and r["t"] - 40 <= s + 60 for s in mismatch)
            ]
            print(
                name,
                "misaligned",
                len(bad),
                "strict usable",
                sum(r.get("strictok", False) for r in bad),
            )
