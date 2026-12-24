"""Second calculation. Usage: check.py S02.csv S782M.csv S01.csv experiments/magnetic/ap.csv.gz

Largest 3-hour ap of the day and the day before, ranks inside each expedition, and other years
one at a time.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

spec = importlib.util.spec_from_file_location("moon", pathlib.Path(__file__).parents[1] / "moon" / "score.py")
moon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(moon)
r = moon.read(sys.argv[1:4])
t = pd.read_csv(sys.argv[4]).iloc[:, 2:].values.astype(float).max(1)
storm = np.maximum(t, np.r_[t[0], t[:-1]])
day = (r.date.values - np.datetime64("1932-01-01")).astype("timedelta64[D]").astype(int)
block = (r.sea + r.block).values
for sea in ("Pacific", "Mediterranean", "Dominica"):
    for k in ("tempo", "count"):
        parts = [(day[block == b], rankdata(r[k].values[block == b])) for b in np.unique(block[r.sea == sea])]

        def total(shift):
            top = size = 0
            for (d, y), s in zip(parts, shift):
                x = rankdata(storm[np.clip(d + s, 0, len(storm) - 1)])
                top += (x - x.mean()) @ (y - y.mean())
                size += np.sqrt(((x - x.mean()) ** 2).sum() * ((y - y.mean()) ** 2).sum())
            return top / size
        rng = np.random.default_rng(7)
        real = total([0] * len(parts))
        fake = np.array([total([int(round((rng.integers(1932, 2026) - 1932) * 365.2425 + d.min() % 365.2425)) - d.min() for d, _ in parts]) for _ in range(3000)])
        print(f"{sea:13} {k:5} rank link {real:+.3f}  p {(1 + np.sum(np.abs(fake) >= abs(real))) / 3001:.4f}")
