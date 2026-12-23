"""Second calculation. Usage: check.py S19A.csv S06_DIR

Each call is compared with up to 20 moments of the same tag within 10 minutes and at least 30 s
away, with the nearest roll and turn in the 10 s before. Medians replace means and dates are
tested by sign flips.
"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

random = np.random.RandomState(3)
d = pd.read_csv(sys.argv[1])
d = d[(d.Tag != "sw133b") & d.Focal.notna()]
rows = {("others", "Roll"): [], ("others", "Turn"): [], ("own", "Roll"): [], ("own", "Turn"): []}
for tag, g in d.groupby("Tag"):
    m = loadmat(glob.glob(f"{sys.argv[2]}/*_{tag[2:]}prh*.mat")[0])
    at = np.round(np.arange(0, len(m["roll"]) / m["fs"][0, 0] - 1) * m["fs"][0, 0]).astype(int)
    pitch, roll, head = (m[k][at, 0] for k in ("pitch", "roll", "head"))
    lean = pd.Series(np.degrees(np.arcsin(np.clip(np.sin(roll) * np.cos(pitch), -1, 1))))
    turn = pd.Series(np.degrees((np.diff(head, append=head[-1]) + np.pi) % (2 * np.pi) - np.pi))
    turn[np.abs(pitch) > np.pi / 3] = np.nan
    past = {"Roll": lean.rolling(10).mean().shift(1), "Turn": turn.rolling(10).sum().shift(1)}
    then = {"Roll": past["Roll"].shift(-10), "Turn": past["Turn"].shift(-10)}
    for who, f in (("others", 0), ("own", 1)):
        c = g[g.Focal == f]
        for k in ("Roll", "Turn"):
            out = []
            a, b = past[k].values, then[k].values
            for t0, t1 in zip(np.floor(c.TsTo).astype(int), np.ceil(c.TsTo + c.Duration).astype(int)):
                t1 = min(t1, t0 + 3)
                if t1 >= len(b) - 11 or t0 < 20 or not np.isfinite(a[t0] + b[t1]):
                    continue
                q = np.r_[max(20, t0 - 600):max(20, t0 - 30), min(len(b) - 14, t0 + 30):min(len(b) - 14, t0 + 600)]
                q = q[np.isfinite(a[q] + b[q + t1 - t0])]
                if len(q) >= 40:
                    q = q[np.argsort(np.abs(a[q] - a[t0]))[:20]]
                    out.append((b[t1] - a[t0]) - np.mean(b[q + t1 - t0] - a[q]))
            if len(out) >= 10:
                rows[who, k].append((tag[:-1], np.median(out)))
for (who, k), v in rows.items():
    v = pd.DataFrame(v, columns=["day", "v"]).groupby("day").v.mean().values
    p = np.mean(np.abs(random.choice([-1, 1], (20000, len(v))) @ v) >= abs(v.sum()) - 1e-12)
    print(f"calls of {who:6} {k}: median {v.mean():+.2f} degrees  p {p:.4f}  dates {len(v)}  positive {np.sum(v > 0)}")
