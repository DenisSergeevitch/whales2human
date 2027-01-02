#!/usr/bin/env python3
"""Post-hoc threshold-depth check for T-3521 (suggested by @crimeacs, refined per @DenisSergeevitch).

Compares pre-peak and post-peak acoustic duration under the threshold rule
d_cut = max(z_first, z_last) (taking the first and last marked clicks at or
deeper than d_cut), reports the endpoint depth mismatch, and checks linear
interpolation of the crossing times at d_cut on the exact same frozen dives.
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
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_s429c(data_dir: Path) -> tuple[set[str], dict[str, list[tuple[float, float]]]]:
    listed: set[str] = set()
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
            try:
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    return listed, clicks


def split_dives(series: list[tuple[float, float]]) -> list[list[tuple[float, float]]]:
    if not series:
        return []
    dives = []
    s0 = 0
    for i in range(1, len(series)):
        if series[i][0] - series[i - 1][0] > 120.0:
            dives.append(series[s0:i])
            s0 = i
    dives.append(series[s0:])
    return dives


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def interp_crossing(dv: list[tuple[float, float]], idx: int, d_cut: float, side: str) -> float:
    """Linearly interpolate time at d_cut between dv[idx] (>= d_cut) and its outside neighbor."""
    if side == "left":
        if idx == 0:
            return dv[0][0]
        t0, z0 = dv[idx - 1]
        t1, z1 = dv[idx]
        if z1 == z0:
            return t1
        return t0 + (d_cut - z0) / (z1 - z0) * (t1 - t0)
    else:
        if idx == len(dv) - 1:
            return dv[-1][0]
        t0, z0 = dv[idx]
        t1, z1 = dv[idx + 1]
        if z1 == z0:
            return t0
        return t0 + (d_cut - z0) / (z1 - z0) * (t1 - t0)


def eval_equal_depth(
    clicks: dict[str, list[tuple[float, float]]],
    listed: set[str],
    min_max_z: float,
    drop_last: bool,
    use_all: bool,
    by_day: bool,
    seed: int,
) -> dict:
    tag_eq: dict[str, float] = {}
    tag_interp: dict[str, float] = {}
    tag_dz: dict[str, float] = {}
    mismatches: list[float] = []
    n_dives = 0
    n_eq_dives = 0

    for tag in sorted(clicks.keys()):
        if not use_all and tag not in listed:
            continue
        dives = split_dives(clicks[tag])
        if drop_last and dives:
            dives = dives[:-1]
        p1_count = 0
        eq_ratios: list[float] = []
        interp_ratios: list[float] = []
        dz_list: list[float] = []
        for dv in dives:
            if len(dv) < 30 or (dv[-1][0] - dv[0][0]) < 300.0:
                continue
            max_z = max(p[1] for p in dv)
            if max_z < min_max_z:
                continue
            i_peak = next(i for i, p in enumerate(dv) if p[1] == max_z)
            if not (0 < i_peak < len(dv) - 1):
                continue
            t_pre = dv[i_peak][0] - dv[0][0]
            t_post = dv[-1][0] - dv[i_peak][0]
            if not (t_pre > 0.0 and t_post > 0.0):
                continue
            p1_count += 1
            dz_list.append(dv[-1][1] - dv[0][1])
            d_cut = max(dv[0][1], dv[-1][1])
            w = [i for i, p in enumerate(dv) if p[1] >= d_cut]
            if w:
                eq_pre = dv[i_peak][0] - dv[w[0]][0]
                eq_post = dv[w[-1]][0] - dv[i_peak][0]
                if eq_pre > 0.0 and eq_post > 0.0:
                    eq_ratios.append(math.log(eq_post / eq_pre))
                    mismatches.append(abs(dv[w[-1]][1] - dv[w[0]][1]))
                t_l = interp_crossing(dv, w[0], d_cut, "left")
                t_r = interp_crossing(dv, w[-1], d_cut, "right")
                ip_pre = dv[i_peak][0] - t_l
                ip_post = t_r - dv[i_peak][0]
                if ip_pre > 0.0 and ip_post > 0.0:
                    interp_ratios.append(math.log(ip_post / ip_pre))
        if p1_count >= 3 and eq_ratios:
            tag_eq[tag] = float(np.mean(eq_ratios))
            if interp_ratios:
                tag_interp[tag] = float(np.mean(interp_ratios))
            tag_dz[tag] = float(np.mean(dz_list))
            n_dives += p1_count
            n_eq_dives += len(eq_ratios)

    if by_day:
        days: dict[str, list[float]] = defaultdict(list)
        days_ip: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_eq.items():
            days[day_id(tag)].append(v)
        for tag, v in tag_interp.items():
            days_ip[day_id(tag)].append(v)
        arr = np.asarray([float(np.mean(days[d])) for d in sorted(days)], dtype=float)
        arr_ip = np.asarray([float(np.mean(days_ip[d])) for d in sorted(days_ip)], dtype=float)
    else:
        arr = np.asarray([tag_eq[t] for t in sorted(tag_eq)], dtype=float)
        arr_ip = np.asarray([tag_interp[t] for t in sorted(tag_interp)], dtype=float)

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[idx], axis=1), [2.5, 97.5])
    out = {
        "units": len(arr),
        "dives_p1": n_dives,
        "dives_eq": n_eq_dives,
        "mean_eq_dt": float(np.mean(arr)),
        "mean_interp_dt": float(np.mean(arr_ip)) if len(arr_ip) else None,
        "pos_units": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }
    if mismatches:
        mm = np.asarray(mismatches, dtype=float)
        out["mismatch_m"] = {
            "median": float(np.median(mm)),
            "p90": float(np.percentile(mm, 90)),
            "max": float(np.max(mm)),
            "gt_50m": int(np.sum(mm > 50.0)),
        }
    if not by_day and tag_dz:
        dz_vals = np.asarray([tag_dz[t] for t in sorted(tag_dz)], dtype=float)
        out["deeper_stop_tags"] = int(np.sum(dz_vals > 0.0))
        out["median_dz_m"] = float(np.median(dz_vals))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    for fname, expected in SHAS.items():
        got = sha256_file(args.data_dir / fname)
        if got != expected:
            raise ValueError(f"SHA256 mismatch for {fname}: got {got}, expected {expected}")

    listed, clicks = load_s429c(args.data_dir)
    res = {
        "P1_eq": eval_equal_depth(clicks, listed, 200.0, False, False, False, SEED),
        "G1_eq": eval_equal_depth(clicks, listed, 400.0, False, False, False, SEED + 1),
        "G2_day_eq": eval_equal_depth(clicks, listed, 200.0, False, False, True, SEED + 2),
        "G3_drop_last_eq": eval_equal_depth(clicks, listed, 200.0, True, False, False, SEED + 3),
        "G4_all_tags_eq": eval_equal_depth(clicks, listed, 200.0, False, True, False, SEED + 4),
    }
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
