"""Exploratory check after the planned analysis. Omit the largest block."""
import runpy
from pathlib import Path
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
print("omit three-minute block, no model changes")
print("n scenario assignments panels flags")
for n in (8, 10):
    for k, name in enumerate(audit["NAMES"]):
        rng = np.random.Generator(np.random.PCG64(11700 + 10*n + k))
        hits = 0
        for _ in range(audit["REPS"]):
            x, y = audit["simulate"](rng, n, k)
            m = audit["scores"](x, y)
            a, b, c = m[:, 0], (m[:, 1]+m[:, 2])/2, m[:, 6]
            z = (a[:, :, None, None] + b[:, None, :, None] + c[:, None, None, :])/3
            s = np.minimum(*z).reshape(-1)
            p = (s[0] - 1e-12 <= s).sum() / n**3
            hits += int(p <= .05 and s[0]-np.sort(s[1:])[n**3//2-1] >= .05)
        print(n, name, n**3, audit["REPS"], hits)
