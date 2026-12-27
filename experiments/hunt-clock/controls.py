"""T-2729. Transparent synthetic controls, no whale records required here."""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import bounds


def controls(lengths, null):
    # Both choices have 2,401 marks, all meeting the usual-click rule.
    offsets = []
    for n in (2000, 400):
        t = np.r_[np.linspace(0, 600, n+1), np.linspace(600, 1200, 2401-n)[1:]]
        z = 540 + t / 10
        point, low, high, status = bounds(t, z)
        assert np.isclose(point, 600) and low <= 600 <= high and status == "ok"
        offsets.append(np.median(z) - point)
    assert np.allclose(offsets, [-24, 24])
    rng = np.random.default_rng(20261224)
    print("synthetic rho, P(retain), click and time rejections /500 (Wilson 95%)")
    for rho in (0., .5):
        for stay in (.5, .9):
            scores = []
            for n in lengths:
                x = rng.standard_normal((500, n))
                for j in range(1, n):
                    x[:, j] = rho*x[:, j-1] + np.sqrt(1-rho*rho)*x[:, j]
                u = rng.random(x.shape)
                changes = np.where(u < np.r_[.5, np.full(n-1, stay)], 1, -1)
                d = 600 + 20*x
                both = np.array([d - 24*np.cumprod(changes, axis=1), d])
                rank = both.argsort().argsort().astype(float) - (n-1)/2
                scores.append((rank[..., :-1]*rank[..., 1:]).mean(-1) * 12/(n*n-1))
            counts = len(null) - np.searchsorted(np.sort(null), np.mean(scores, 0) - 1e-12)
            out = []
            for k in ((counts+1) / (len(null)+1) <= .05/3).sum(1):
                lo, hi = binomtest(k, 500).proportion_ci(method="wilson")
                out.append(f"{k} ({lo:.3f}–{hi:.3f})")
            print(rho, stay, *out)
