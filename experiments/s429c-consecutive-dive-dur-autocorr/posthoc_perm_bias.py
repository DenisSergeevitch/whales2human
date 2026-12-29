#!/usr/bin/env python3
"""Post-hoc finite-sample permutation bias check for T-3630 (S429C)."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from score import SHAS, day_id, load_s429c, pearson_r, sha256_file, spearman_rho, split_dives

SEED = 20261226
N_PERM = 5000
N_BOOT = 5000


def extract_tag_series(
    clicks: dict[str, list[tuple[float, float]]],
    min_z: float,
    mode: str,
) -> dict[str, tuple[np.ndarray, list[tuple[int, int]]]]:
    """Return {tag: (values_of_qualifying_dives, [(idx_a, idx_b), ...])} for tags with >= 6 pairs."""
    out: dict[str, tuple[np.ndarray, list[tuple[int, int]]]] = {}
    for tag in sorted(clicks.keys()):
        dives = split_dives(clicks[tag])
        info: list[tuple[float, float, float, float, bool]] = []
        for dv in dives:
            dur = dv[-1][0] - dv[0][0]
            mz = max(p[1] for p in dv) if dv else 0.0
            ok = len(dv) >= 30 and dur >= 300.0 and mz >= min_z
            info.append((dv[0][0], dv[-1][0], dur, mz, ok))

        q_orig_idx = [i for i, x in enumerate(info) if x[4]]
        if len(q_orig_idx) < 6:
            continue
        orig_to_q = {oi: qi for qi, oi in enumerate(q_orig_idx)}

        # Pair indices in the qualifying-dive array
        pairs: list[tuple[int, int]] = []
        for k in range(len(info) - 1):
            if not (info[k][4] and info[k + 1][4]):
                continue
            gap = info[k + 1][0] - info[k][1]
            if 120.0 < gap <= 3600.0:
                pairs.append((orig_to_q[k], orig_to_q[k + 1]))
        if len(pairs) < 6:
            continue

        if mode == "dur":
            vals = np.array([info[i][2] for i in q_orig_idx], dtype=float)
        elif mode == "log_dur":
            vals = np.array([math.log(info[i][2]) for i in q_orig_idx], dtype=float)
        elif mode == "depth":
            vals = np.array([info[i][3] for i in q_orig_idx], dtype=float)
        elif mode == "resid":
            lx = np.array([math.log(info[i][3]) for i in q_orig_idx], dtype=float)
            ly = np.array([math.log(info[i][2]) for i in q_orig_idx], dtype=float)
            dx = lx - np.mean(lx)
            sxx = float(np.dot(dx, dx))
            if sxx <= 1e-12:
                continue
            b = float(np.dot(dx, ly - np.mean(ly)) / sxx)
            a = float(np.mean(ly) - b * np.mean(lx))
            vals = ly - (a + b * lx)
        else:
            raise ValueError(mode)

        # Verify observed stat is finite
        fn = pearson_r if mode == "log_dur" else spearman_rho
        xs = [float(vals[a]) for a, _ in pairs]
        ys = [float(vals[b]) for _, b in pairs]
        if fn(xs, ys) is None:
            continue
        out[tag] = (vals, pairs)
    return out


def detrend_linear(vals: np.ndarray) -> np.ndarray:
    t = np.arange(len(vals), dtype=float)
    dt = t - np.mean(t)
    stt = float(np.dot(dt, dt))
    if stt <= 1e-12:
        return vals.copy()
    b = float(np.dot(dt, vals - np.mean(vals)) / stt)
    a = float(np.mean(vals) - b * np.mean(t))
    return vals - (a + b * t)


def pair_stat(vals: np.ndarray, pairs: list[tuple[int, int]], use_pearson: bool) -> float:
    xs = [float(vals[a]) for a, _ in pairs]
    ys = [float(vals[b]) for _, b in pairs]
    v = pearson_r(xs, ys) if use_pearson else spearman_rho(xs, ys)
    assert v is not None
    return v


def perm_test(
    tag_data: dict[str, tuple[np.ndarray, list[tuple[int, int]]]],
    use_pearson: bool,
    by_day: bool,
    seed: int,
    detrend: bool = False,
    block_size: int | None = None,
) -> dict:
    rng = np.random.default_rng(seed)
    tags = sorted(tag_data.keys())
    obs_by_tag: dict[str, float] = {}
    perm_by_tag = np.zeros((len(tags), N_PERM), dtype=float)

    for ti, tag in enumerate(tags):
        vals, pairs = tag_data[tag]
        n = len(vals)
        obs_vals = detrend_linear(vals) if detrend else vals
        obs_by_tag[tag] = pair_stat(obs_vals, pairs, use_pearson)

        for p in range(N_PERM):
            if block_size is None:
                order = rng.permutation(n)
            else:
                order = np.arange(n)
                for start in range(0, n, block_size):
                    end = min(n, start + block_size)
                    order[start:end] = rng.permutation(order[start:end])
            pv = vals[order]
            if detrend:
                pv = detrend_linear(pv)
            perm_by_tag[ti, p] = pair_stat(pv, pairs, use_pearson)

    if by_day:
        day_groups: dict[str, list[int]] = defaultdict(list)
        for ti, tag in enumerate(tags):
            day_groups[day_id(tag)].append(ti)
        days = sorted(day_groups.keys())
        obs_units = np.array([np.mean([obs_by_tag[tags[ti]] for ti in day_groups[d]]) for d in days], dtype=float)
        perm_units = np.array([np.mean(perm_by_tag[day_groups[d], :], axis=0) for d in days], dtype=float)
    else:
        obs_units = np.array([obs_by_tag[t] for t in tags], dtype=float)
        perm_units = perm_by_tag

    null_units = np.mean(perm_units, axis=1)
    diff_units = obs_units - null_units

    obs_mean = float(np.mean(obs_units))
    perm_means = np.mean(perm_units, axis=0)
    null_mean = float(np.mean(perm_means))
    diff_mean = float(obs_mean - null_mean)
    # Two-sided p against permutation distribution centered at null_mean
    p_perm = float(
        (1 + int(np.sum(np.abs(perm_means - null_mean) >= abs(obs_mean - null_mean) - 1e-15)))
        / (N_PERM + 1)
    )
    b_idx = rng.integers(0, len(diff_units), size=(N_BOOT, len(diff_units)))
    lo, hi = np.percentile(np.mean(diff_units[b_idx], axis=1), [2.5, 97.5])

    return {
        "units": int(len(obs_units)),
        "tags": int(len(tags)),
        "obs_mean": obs_mean,
        "null_mean": null_mean,
        "diff": diff_mean,
        "ci95_diff": [float(lo), float(hi)],
        "p_perm": p_perm,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    for fname, expected in SHAS.items():
        got = sha256_file(args.data_dir / fname)
        if got != expected:
            raise ValueError(f"SHA256 mismatch for {fname}")

    _, clicks = load_s429c(args.data_dir)
    specs = [
        ("P1", 200.0, "dur", False, False, False, None),
        ("G1", 200.0, "log_dur", True, False, False, None),
        ("G2", 200.0, "dur", False, True, False, None),
        ("G3", 400.0, "dur", False, False, False, None),
        ("G4", 200.0, "resid", False, False, False, None),
        ("P1_detrend", 200.0, "dur", False, False, True, None),
        ("P1_block4", 200.0, "dur", False, False, False, 4),
        ("depth_P1", 200.0, "depth", False, False, False, None),
    ]
    out = {"n_perm": N_PERM, "seed": SEED, "checks": {}}
    for idx, (name, min_z, mode, use_p, by_d, det, blk) in enumerate(specs):
        td = extract_tag_series(clicks, min_z, mode)
        out["checks"][name] = perm_test(td, use_p, by_d, SEED + idx * 17, detrend=det, block_size=blk)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
