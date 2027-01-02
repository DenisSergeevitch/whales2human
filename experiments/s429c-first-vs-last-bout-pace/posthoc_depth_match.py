#!/usr/bin/env python3
"""Post-hoc exploratory diagnostics for T-4090 (depth matching, literal plan rules, step-wise & regional breakdown)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
}
SEED = 202612299
N_PERM = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def load_s429c(data_dir: Path) -> tuple[dict[str, tuple[np.ndarray, np.ndarray]], dict[str, str]]:
    listed: dict[str, str] = {}
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                listed[parts[1]] = parts[2]
    raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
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
                raw[tag].append((t, z))
    out = {}
    for tag, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        out[tag] = (np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float))
    return out, listed


def sign_flip_summary(tag_vals: dict[str, list[float]], seed: int, min_per_tag: int = 1) -> dict:
    kept = {k: v for k, v in tag_vals.items() if len(v) >= min_per_tag}
    if not kept:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0}
    arr = np.asarray([float(np.mean(kept[k])) for k in sorted(kept)], float)
    n_items = sum(len(v) for v in kept.values())
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    return {
        "units": int(len(arr)),
        "items": int(n_items),
        "mean_stat": obs,
        "p_val": p_val,
        "pos_units": int(np.sum(arr > 0.0)),
    }


def split_segments(t: np.ndarray, z: np.ndarray, require_min_len: bool = True) -> list[tuple[int, int]]:
    if len(t) == 0:
        return []
    e = np.flatnonzero(np.diff(t) > 120.0)
    starts = np.concatenate(([0], e + 1))
    ends = np.concatenate((e, [len(t) - 1]))
    segs = []
    for i, j in zip(starts, ends):
        if float(np.max(z[i : j + 1])) < 200.0:
            continue
        if require_min_len and ((j - i) < 29 or (t[j] - t[i]) < 300.0):
            continue
        segs.append((int(i), int(j) + 1))
    return segs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--json-out")
    args = ap.parse_args()
    data_dir = Path(args.data_dir)
    for fn, exp in SHAS.items():
        got = sha256_file(data_dir / fn)
        if got != exp:
            raise SystemExit(f"SHA mismatch for {fn}: {got} != {exp}")
    clicks, regions = load_s429c(data_dir)

    # 1. Depth-matched segments, step-wise ratios, buzz-approach share, regional split on scored P1 segments
    dz_buckets: dict[int, dict[str, list[float]]] = {25: defaultdict(list), 50: defaultdict(list), 100: defaultdict(list)}
    step_first: dict[str, list[float]] = defaultdict(list)
    step_last: dict[str, list[float]] = defaultdict(list)
    g4_literal: dict[str, list[float]] = defaultdict(list)
    gt_05_only: dict[str, list[float]] = defaultdict(list)
    reg_vals: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    plan_no_len_filter: dict[str, list[float]] = defaultdict(list)
    no_gt60_gap: dict[str, list[float]] = defaultdict(list)

    first_depths, last_depths, dz_list = [], [], []
    first_le05, first_tot, last_le05, last_tot = 0, 0, 0, 0
    segs_with_gt60 = 0
    total_p1_segs = 0

    for tag in sorted(clicks):
        t, z = clicks[tag]
        reg = regions.get(tag, "unknown")
        # Plan text without >=30 clicks / >=300 s filter
        for i, j in split_segments(t, z, require_min_len=False):
            ts = t[i:j]
            gaps = np.flatnonzero(np.diff(ts) > 5.0)
            bs = np.concatenate(([0], gaps + 1))
            be = np.concatenate((gaps, [len(ts) - 1]))
            bouts = []
            for a, b in zip(bs, be):
                if b - a + 1 < 5:
                    continue
                dt = np.diff(ts[a : b + 1])
                u = dt[(dt > 0.20) & (dt <= 2.50)]
                if len(u) >= 4:
                    bouts.append(float(np.median(u)))
            if len(bouts) >= 3:
                plan_no_len_filter[tag].append(math.log(bouts[-1] / bouts[0]))

        # Coded P1 segments (collect per tag first, then restrict to tags with >= 3 segments)
        tag_segs = []
        for i, j in split_segments(t, z, require_min_len=True):
            ts, zs = t[i:j], z[i:j]
            dts_seg = np.diff(ts)
            has_gt60 = bool(np.any(dts_seg > 60.0))
            gaps = np.flatnonzero(dts_seg > 5.0)
            bs = np.concatenate(([0], gaps + 1))
            be = np.concatenate((gaps, [len(ts) - 1]))
            bouts = []
            for a, b in zip(bs, be):
                if b - a + 1 < 5:
                    continue
                dt = np.diff(ts[a : b + 1])
                u = dt[(dt > 0.20) & (dt <= 2.50)]
                if len(u) >= 4:
                    bouts.append((float(np.median(u)), float(np.mean(zs[a : b + 1])), u))
            if len(bouts) >= 3:
                tag_segs.append((has_gt60, bouts))

        for has_gt60, bouts in tag_segs:
            z0, z1 = bouts[0][1], bouts[-1][1]
            r_full = math.log(bouts[-1][0] / bouts[0][0])
            if not has_gt60:
                no_gt60_gap[tag].append(r_full)
            if z0 >= 200.0 and z1 >= 200.0:
                g4_literal[tag].append(r_full)

        if len(tag_segs) < 3:
            continue

        for has_gt60, bouts in tag_segs:
            total_p1_segs += 1
            if has_gt60:
                segs_with_gt60 += 1

            r_full = math.log(bouts[-1][0] / bouts[0][0])
            reg_vals[reg][tag].append(r_full)
            step_first[tag].append(math.log(bouts[1][0] / bouts[0][0]))
            step_last[tag].append(math.log(bouts[-1][0] / bouts[-2][0]))

            z0, z1 = bouts[0][1], bouts[-1][1]
            dz = z1 - z0
            first_depths.append(z0)
            last_depths.append(z1)
            dz_list.append(dz)
            for thr in (25, 50, 100):
                if abs(dz) < thr:
                    dz_buckets[thr][tag].append(r_full)

            u0, u1 = bouts[0][2], bouts[-1][2]
            first_le05 += int(np.sum(u0 <= 0.5))
            first_tot += len(u0)
            last_le05 += int(np.sum(u1 <= 0.5))
            last_tot += len(u1)
            u0_gt = u0[u0 > 0.5]
            u1_gt = u1[u1 > 0.5]
            if len(u0_gt) >= 4 and len(u1_gt) >= 4:
                gt_05_only[tag].append(math.log(float(np.median(u1_gt)) / float(np.median(u0_gt))))

    out = {
        "total_p1_segs": total_p1_segs,
        "pct_segs_with_gap_gt_60s": round(100.0 * segs_with_gt60 / total_p1_segs, 2),
        "median_first_bout_depth_m": float(np.median(first_depths)),
        "median_last_bout_depth_m": float(np.median(last_depths)),
        "median_dz_m": float(np.median(dz_list)),
        "pct_first_intervals_le_0p5s": round(100.0 * first_le05 / first_tot, 2),
        "pct_last_intervals_le_0p5s": round(100.0 * last_le05 / last_tot, 2),
        "plan_no_len_filter": sign_flip_summary(plan_no_len_filter, SEED + 1, min_per_tag=3),
        "exclude_segs_with_gap_gt_60s": sign_flip_summary(no_gt60_gap, SEED + 2, min_per_tag=3),
        "g4_literal_both_ge_200m": sign_flip_summary(g4_literal, SEED + 3, min_per_tag=3),
        "depth_matched_abs_dz_lt_25m": sign_flip_summary(dz_buckets[25], SEED + 4, min_per_tag=1),
        "depth_matched_abs_dz_lt_50m": sign_flip_summary(dz_buckets[50], SEED + 5, min_per_tag=1),
        "depth_matched_abs_dz_lt_100m": sign_flip_summary(dz_buckets[100], SEED + 6, min_per_tag=1),
        "step_first_ln_b2_over_b1": sign_flip_summary(step_first, SEED + 7, min_per_tag=3),
        "step_last_ln_blast_over_blastm1": sign_flip_summary(step_last, SEED + 8, min_per_tag=3),
        "intervals_gt_0p5s_only": sign_flip_summary(gt_05_only, SEED + 9, min_per_tag=1),
        "by_region": {reg: sign_flip_summary(tv, SEED + 20 + idx, min_per_tag=3) for idx, (reg, tv) in enumerate(sorted(reg_vals.items()))},
    }
    text = json.dumps(out, indent=2)
    if args.json_out:
        Path(args.json_out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
