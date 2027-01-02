"""Post-hoc challenge of the least favorable non-overlap grid point."""

from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import role_grid as grid
from endpoint import Estimate, inputs


def rows(f, x, clip, deltas):
    result = f[clip].copy()
    for k, role, delta in deltas:
        r = x[clip][k]
        result.append(a.Row(r.name, role, tuple(u + delta for u in r.clicks)))
    return result


def table(records, times, model, coef):
    counts = np.zeros(len(times), dtype=int)
    risk = np.zeros((len(times), len(coef)))
    num = np.zeros_like(risk)
    idx, hits, v = grid.design(records, a.waits(records), times, model)
    if idx.size:
        eta = np.einsum("ikd,kd->ik", v, coef)
        np.add.at(counts, idx[hits], 1)
        np.add.at(risk, idx, np.exp(eta))
        np.add.at(num, idx[hits], eta[hits])
    return counts, risk, num


def sweep(f, x, model, params, ms=range(-20, 21)):
    """Fix c2.1=B. Vary c2.2=A and c9.1=A. Other candidates absent."""
    coef = grid.predictors(params)
    u = a.U // 1000
    best = {k: (float("inf"), None) for k in grid.KEYS}
    fails = np.zeros(len(best), dtype=int)
    nc = 0
    tested = 0
    fixed = [r for k, r in f.items() if k not in (2, 9)]
    grid_floor = float("inf")
    for b in ms:
        left = [rows(f, x, 2, [(0, "B", b * u), (1, "A", q * u)]) for q in ms]
        right = [rows(f, x, 9, [(0, "A", q * u)]) for q in ms]
        times = sorted(
            {e for w in fixed + left + right for _, e, yes in a.waits(w) if yes}
        )

        def many(data):
            return [
                np.stack(z) for z in zip(*(table(r, times, model, coef) for r in data))
            ]

        const = [ar.sum(axis=0) for ar in many(fixed)]
        n, z, top = [
            p[:, None] + q[None, :] + c
            for p, q, c in zip(many(left), many(right), const)
        ]
        assert np.all(z[n > 0] > 0)
        count = n.sum(axis=2)
        ll = (top - n[:, :, :, None] * np.log(np.where(z > 0, z, 1.0))).sum(
            axis=2
        ) / count[:, :, None]
        delta = ll[:, :, 1:2] - ll[:, :, [0, 2, 3, 4]]
        fails += (delta <= 0).sum(axis=(0, 1))
        nc += int((delta.min(axis=2) <= 0).sum())
        tested += count.size
        if b in (-20, 0, 20):
            ids = [j for j, v in enumerate(ms) if v in (-20, 0, 20)]
            grid_floor = min(grid_floor, float(delta[ids][:, ids].min()))
        for j, k in enumerate(grid.KEYS):
            m = delta[:, :, j]
            idx = np.unravel_index(np.argmin(m), m.shape)
            if m[idx] < best[k][0]:
                best[k] = (float(m[idx]), [b, ms[idx[0]], ms[idx[1]]])
    assert abs(grid_floor - 9.7587348713013e-6) < 1e-11
    return dict(
        roles="BA..A",
        unit="ms",
        total=tested,
        failures=nc,
        by_criterion=dict(zip(grid.KEYS, map(int, fails))),
        minima=best,
        original_grid=grid_floor,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("data", "private", "gaps", "transfer"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    f, x, _ = a.read_data(args.data, args.private)
    model = Estimate(g for d, g, z in inputs(args.gaps)["S19A"])
    out = sweep(f, x, model, json.loads(args.transfer.read_text())["all"]["weights"])
    print(json.dumps(out, indent=2, allow_nan=False))
