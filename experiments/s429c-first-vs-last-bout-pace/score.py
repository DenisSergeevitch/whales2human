#!/usr/bin/env python3
"""Score Last vs. first mid-segment click-bout pace ln(ICI_last / ICI_first) in S429C on S429C (118 listed tags across 7 regions)."""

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
SEED = 202612295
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


def evaluate_spec(clicks, spec: str, seed: int) -> dict:
    min_z = 400.0 if spec == "G3" else 200.0
    tvals, n_items = {}, 0
    for tag in sorted(clicks.keys()):
        t, z = clicks[tag]
        if spec == "G1":
            t, z = strip_rapid(t, z)
        segs = split_segments(t, z, min_z)
        ratios = []
        for i, j in segs:
            ts, zs = t[i:j], z[i:j]
            gaps = np.flatnonzero(np.diff(ts) > 5.0)
            bs = np.concatenate(([0], gaps + 1))
            be = np.concatenate((gaps, [len(ts) - 1]))
            bouts = []
            for a, b in zip(bs, be):
                if b - a + 1 < 5:
                    continue
                if spec == "G4" and float(np.mean(zs[a : b + 1])) < 200.0:
                    continue
                dt = np.diff(ts[a : b + 1])
                u = dt[(dt > 0.20) & (dt <= 2.50)]
                if len(u) >= 4:
                    bouts.append(float(np.median(u)))
            if len(bouts) >= 3:
                ratios.append(math.log(bouts[-1] / bouts[0]))
        if len(ratios) >= 3:
            tvals[tag] = float(np.mean(ratios))
            n_items += len(ratios)
    return unit_stats(tvals, n_items, by_day=(spec == "G2"), seed=seed)


def self_test() -> None:
    clicks = {}
    for ti in range(20):
        ts, zs = [], []
        t0 = 0.0
        for _ in range(5):
            # 3 bouts with ICIs 0.8s, 0.7s, 0.5s
            t_cur = t0
            for ici in (0.8, 0.7, 0.5):
                for _ in range(150):
                    ts.append(t_cur)
                    zs.append(500.0)
                    t_cur += ici
                t_cur += 12.0
            t0 = t_cur + 400.0
        clicks[f"sw26_{ti:03d}a"] = (np.array(ts), np.array(zs))
    res = evaluate_spec(clicks, "P1", SEED)
    assert res["units"] == 20 and abs(res["mean_stat"] - math.log(0.5 / 0.8)) < 1e-6 and res["p_val"] < 0.001, res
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
