#!/usr/bin/env python3
"""Score Permutation-referenced lag-1 autocorrelation of deepest listed click depth per segment in S429C on S429C (118 listed tags across 7 regions)."""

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
SEED = 202612292
N_PERM = 10000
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


def load_s429c(data_dir: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    listed: set[str] = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                listed.add(parts[1])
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
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        out[tag] = (np.array([p[0] for p in pts], dtype=float), np.array([p[1] for p in pts], dtype=float))
    return out


def strip_rapid(t: np.ndarray, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if len(t) < 6:
        return t, z
    e = np.flatnonzero(np.diff(np.concatenate(([0], (np.diff(t) < 0.2).astype(int), [0]))))
    mask = np.zeros(len(t), dtype=bool)
    for i, j in zip(e[::2], e[1::2]):
        if j - i >= 5:
            mask[i : j + 1] = True
    return t[~mask], z[~mask]


def split_segments(t: np.ndarray, z: np.ndarray, min_z: float = 200.0) -> list[tuple[int, int]]:
    if len(t) < 30:
        return []
    e = np.flatnonzero(np.diff(t) > 120.0)
    starts = np.concatenate(([0], e + 1))
    ends = np.concatenate((e, [len(t) - 1]))
    return [
        (int(i), int(j) + 1)
        for i, j in zip(starts, ends)
        if (j - i) >= 29 and (t[j] - t[i]) >= 300.0 and float(np.max(z[i : j + 1])) >= min_z
    ]


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        ranks[order[i : j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float], min_n: int = 6) -> float | None:
    if len(x) < min_n:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None


def unit_stats(tag_vals: dict[str, float], n_items: int, by_day: bool, seed: int) -> dict:
    if not tag_vals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    if by_day:
        d: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            d[day_id(tag)].append(v)
        arr = np.asarray([float(np.mean(d[k])) for k in sorted(d.keys())], dtype=float)
    else:
        arr = np.asarray([tag_vals[k] for k in sorted(tag_vals.keys())], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def detrend_arr(vals: np.ndarray) -> np.ndarray:
    t = np.arange(len(vals), dtype=float)
    dt = t - np.mean(t)
    s = float(np.dot(dt, dt))
    if s <= 1e-12:
        return vals.copy()
    b = float(np.dot(dt, vals - np.mean(vals)) / s)
    a = float(np.mean(vals) - b * np.mean(t))
    return vals - (a + b * t)


def evaluate_spec(clicks, spec: str, seed: int) -> dict:
    min_z = 400.0 if spec == "G3" else 200.0
    n_p = 2000
    rng = np.random.default_rng(seed)
    tag_obs, tag_perm = {}, {}
    n_pairs = 0
    for tag in sorted(clicks.keys()):
        t, z = clicks[tag]
        if spec == "G1":
            t, z = strip_rapid(t, z)
        if len(t) < 30:
            continue
        e = np.flatnonzero(np.diff(t) > 120.0)
        starts = np.concatenate(([0], e + 1))
        ends = np.concatenate((e, [len(t) - 1]))
        info = []
        for i, j in zip(starts, ends):
            dur = float(t[j] - t[i])
            mz = float(np.max(z[i : j + 1]))
            ok = (j - i) >= 29 and dur >= 300.0 and mz >= min_z
            info.append((float(t[i]), float(t[j]), mz, ok))
        q_idx = [k for k, x in enumerate(info) if x[3]]
        if len(q_idx) < 6:
            continue
        o2q = {oi: qi for qi, oi in enumerate(q_idx)}
        pa, pb = [], []
        for k in range(len(info) - 1):
            if info[k][3] and info[k + 1][3] and 120.0 < (info[k + 1][0] - info[k][1]) <= 3600.0:
                pa.append(o2q[k])
                pb.append(o2q[k + 1])
        if len(pa) < 6:
            continue
        vals = np.array([info[oi][2] for oi in q_idx], dtype=float)
        ov = detrend_arr(vals) if spec == "G4" else vals
        obs_r = spearman_rho([float(ov[a]) for a in pa], [float(ov[b]) for b in pb], min_n=6)
        if obs_r is None:
            continue
        pr = np.zeros(n_p, dtype=float)
        for p in range(n_p):
            pv = vals[rng.permutation(len(vals))]
            if spec == "G4":
                pv = detrend_arr(pv)
            rp = spearman_rho([float(pv[a]) for a in pa], [float(pv[b]) for b in pb], min_n=6)
            pr[p] = 0.0 if rp is None else rp
        tag_obs[tag] = obs_r
        tag_perm[tag] = pr
        n_pairs += len(pa)

    if spec == "G2":
        by_d = defaultdict(list)
        for tag in sorted(tag_obs.keys()):
            by_d[day_id(tag)].append(tag)
        days = sorted(by_d.keys())
        obs_u = np.array([float(np.mean([tag_obs[tg] for tg in by_d[d]])) for d in days], dtype=float)
        perm_u = np.array([np.mean([tag_perm[tg] for tg in by_d[d]], axis=0) for d in days], dtype=float)
    else:
        tags = sorted(tag_obs.keys())
        obs_u = np.array([tag_obs[tg] for tg in tags], dtype=float)
        perm_u = np.array([tag_perm[tg] for tg in tags], dtype=float)
    null_u = np.mean(perm_u, axis=1)
    diff_u = obs_u - null_u
    obs_m = float(np.mean(obs_u))
    perm_ms = np.mean(perm_u, axis=0)
    null_m = float(np.mean(perm_ms))
    excess = obs_m - null_m
    p_val = float((1 + int(np.sum(np.abs(perm_ms - null_m) >= abs(excess) - 1e-15))) / (n_p + 1))
    b_idx = rng.integers(0, len(diff_u), size=(N_BOOT, len(diff_u)))
    lo, hi = np.percentile(np.mean(diff_u[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(obs_u), "items": n_pairs, "obs_raw": obs_m, "null_mean": null_m, "mean_stat": excess, "p_val": p_val, "pos_units": int(np.sum(diff_u > 0.0)), "ci95": [float(lo), float(hi)]}


def self_test() -> None:
    rng = np.random.default_rng(92)
    clicks = {}
    for ti in range(15):
        ts, zs = [], []
        t0, dep = 0.0, 600.0
        for _ in range(12):
            dep = max(250.0, min(1200.0, 0.85 * dep + 0.15 * 600.0 + float(rng.normal(0.0, 60.0))))
            for k in range(40):
                ts.append(t0 + k * 10.0)
                zs.append(dep)
            t0 += 400.0 + 400.0
        clicks[f"sw26_{ti:03d}a"] = (np.array(ts), np.array(zs))
    res = evaluate_spec(clicks, "P1", SEED)
    assert res["units"] == 15 and res["mean_stat"] > 0.4 and res["p_val"] < 0.005, res
    print("SELF_TEST_PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    for fn, exp in SHAS.items():
        if sha256_file(args.data_dir / fn) != exp:
            raise ValueError(f"SHA256 mismatch for {fn}")
    clicks = load_s429c(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(clicks, spec, SEED + idx * 100)
    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G3", "G4")]
    out["verdict"] = "SUPPORTED" if (p1["mean_stat"] is not None and p1["p_val"] < 0.01 and all(x["mean_stat"] is not None and x["p_val"] < 0.01 and x["mean_stat"] * p1["mean_stat"] > 0 for x in gate)) else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
