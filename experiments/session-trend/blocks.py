"""Is anything left of an order inside one click count, 2005 to 2010? After a review of #1459.

Usage: python3 -I experiments/session-trend/blocks.py DominicaCodas.csv Results.xlsx
Needs pandas and openpyxl. Groups of one date, unit, S82R recording, click count and type with
four calls or more, in the order of the key. Difference of duration between neighbors.
"""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1])
rec = pd.read_excel(sys.argv[2], sheet_name="allcodas", usecols=["codaNUM2018", "REC"]).drop_duplicates("codaNUM2018")
d = d.merge(rec, on="codaNUM2018").sort_values("codaNUM2018")
d = d[d.Date.str[-4:].astype(int) <= 2010]
rng, real, fake = np.random.default_rng(1), [], []
for _, g in d.groupby(["Date", "Unit", "REC", "nClicks", "CodaType"]):
    v = g.Duration.values
    if len(v) >= 4:
        real.append(np.abs(np.diff(v)).mean())
        fake.append([np.abs(np.diff(rng.permutation(v))).mean() for _ in range(200)])
null = np.mean(fake, 0)
print(f"groups {len(real)}, neighbors differ by {1000 * np.mean(real):.1f} ms, shuffled {1000 * null.mean():.1f} ms, p {(1 + np.sum(null <= np.mean(real))) / 201:.4f}")
