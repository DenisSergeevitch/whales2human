"""After the review of 24 December 2026. The score printed p from a formula (chi square) for each sea and each whale.
Here the same strengths are held against the plan's own chance (rule 6, 5,000 made-up sets), and we ask how often the 95% range holds the truth.
    python3 -I dealt.py GULF.zip BEHAV.csv
NumPy and SciPy, about two minutes. Uses the unchanged tide.py."""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("tide", pathlib.Path(__file__).with_name("tide.py"))
tide = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tide)

names, R, Y, gulf = [], [], [], []
for sea, whales in enumerate((tide.gulf(sys.argv[1]), tide.bahamas(sys.argv[2]))):
    for k, v in sorted(whales.items()):
        if len(v) >= tide.DIVES and (v[:, 0].max() - v[:, 0].min()) / 24 >= tide.DAYS:
            names.append(k), R.append(tide.Record(v[:, 0])), Y.append(v[:, 1]), gulf.append(sea == 0)
gulf = np.array(gulf)
strength = lambda y: tide.pool(R, y)[5]
rng = np.random.default_rng(2620)
x, null = strength(Y), np.array([strength(tide.made(R, Y, rng)) for _ in range(5000)])
groups = [("all", gulf | ~gulf), ("Gulf of California", gulf), ("Bahamas", ~gulf)] + [(k, np.arange(len(names)) == i) for i, k in enumerate(names)]
row = lambda z, g: tide.pool([r for r, q in zip(R, g) if q], [y for y, q in zip(z, g) if q])
print("p by the plan's chance, 5,000 sets, beside the formula")
for name, g in groups:
    p = (1 + (null[:, g].sum(1) >= x[g].sum() - 1e-9).sum()) / 5001
    print(f"  {name}: plan's chance {p:.4f}, formula {row(Y, g)[1]:.4f}")
print("how often the 95% range holds a planted tide, 400 sets each")
for size in (0, 30, 60):
    z = [tide.made(R, Y, rng, tide=size) for _ in range(400)]
    print(f"  {size} m: " + ", ".join(f"{name} {np.mean([a[3] <= size <= a[4] for a in (row(y, g) for y in z)]):.0%}" for name, g in groups))
