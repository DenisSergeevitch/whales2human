#!/usr/bin/env python3
"""Post-hoc transit-time subtraction check for T-3621 (suggested by @sergey-nechaev in review).

Removes pairs where gap <= (z_last + z_first_next) / v_swim (impossible to have surfaced)
and subtracts vertical transit time (z_last + z_first_next) / v_swim for v_swim in {1.0, 1.2, 1.4} m/s.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}
SEED = 20261226
N_PERM = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_s429c(data_dir: Path) -> dict[str, list[tuple[float, float]]]:
    listed = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                listed.add(parts[1])
    clicks: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in listed:
                continue
            try:
                t, z = float(parts[1]), float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    return clicks


def avg_ranks(vals: list[float]) -> np.ndarray:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 1e-12 else None


def eval_transit(clicks: dict[str, list[tuple[float, float]]], v_swim: float, subtract: bool, seed: int) -> dict:
    tag_rhos = []
    n_pairs = 0
    surf_est = []
    for tag in sorted(clicks.keys()):
        series = clicks[tag]
        if not series:
            continue
        dives = []
        s0 = 0
        for i in range(1, len(series)):
            if series[i][0] - series[i - 1][0] > 120.0:
                dives.append(series[s0:i])
                s0 = i
        dives.append(series[s0:])

        xs, ys = [], []
        for k in range(len(dives) - 1):
            d0, d1 = dives[k], dives[k + 1]
            if len(d0) < 30 or len(d1) < 30:
                continue
            dur0, dur1 = d0[-1][0] - d0[0][0], d1[-1][0] - d1[0][0]
            if dur0 < 300.0 or dur1 < 300.0:
                continue
            if max(p[1] for p in d0) < 200.0 or max(p[1] for p in d1) < 200.0:
                continue
            gap = d1[0][0] - d0[-1][0]
            if not (120.0 < gap <= 3600.0):
                continue
            transit = (d0[-1][1] + d1[0][1]) / v_swim
            if gap <= transit:
                continue
            rem = gap - transit
            surf_est.append(rem)
            xs.append(dur0)
            ys.append(rem if subtract else gap)
        r = spearman_rho(xs, ys)
        if r is not None:
            tag_rhos.append(r)
            n_pairs += len(xs)

    arr = np.asarray(tag_rhos, dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    return {
        "tags": len(arr),
        "pairs": n_pairs,
        "mean_rho": obs,
        "p_val": p_val,
        "pos_tags": int(np.sum(arr > 0.0)),
        "median_rem_s": float(np.median(surf_est)) if surf_est else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()
    for fname, expected in SHAS.items():
        if sha256_file(args.data_dir / fname) != expected:
            raise ValueError(f"SHA256 mismatch for {fname}")
    clicks = load_s429c(args.data_dir)
    out = {
        "drop_non_surface_1.2": eval_transit(clicks, 1.2, False, SEED),
        "subtract_transit_1.2": eval_transit(clicks, 1.2, True, SEED + 1),
        "subtract_transit_1.0": eval_transit(clicks, 1.0, True, SEED + 2),
        "subtract_transit_1.4": eval_transit(clicks, 1.4, True, SEED + 3),
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
