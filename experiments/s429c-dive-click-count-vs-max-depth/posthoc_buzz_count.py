#!/usr/bin/env python3
"""Post-hoc rapid-click removal check for T-3629 (per @sergey-nechaev)."""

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


def load_s429c(data_dir: Path) -> tuple[set[str], dict[str, tuple[np.ndarray, np.ndarray]]]:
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
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                raw[tag].append((t, z))
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        out[tag] = (np.array([p[0] for p in pts], dtype=float), np.array([p[1] for p in pts], dtype=float))
    return listed, out


def rapid_runs(t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    inside = np.zeros(len(t), dtype=bool)
    starts = np.zeros(len(t), dtype=bool)
    if len(t) < 6:
        return inside, starts
    e = np.flatnonzero(np.diff(np.concatenate(([0], (np.diff(t) < 0.2).astype(int), [0]))))
    for i, j in zip(e[::2], e[1::2]):
        if j - i >= 5:
            inside[i : j + 1] = True
            starts[i] = True
    return inside, starts


def split_dives(t: np.ndarray, z: np.ndarray, min_z: float = 200.0) -> list[tuple[int, int]]:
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


def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        ranks[order[i : j + 1]] = r
        i = j + 1
    return ranks


def spearman(x: np.ndarray, y: np.ndarray) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 1e-12 else None


def partial_slope(top: np.ndarray, many: np.ndarray, dur: np.ndarray) -> float | None:
    if len(top) < 6:
        return None
    X = np.column_stack((np.ones(len(top)), np.log(top), np.log(dur)))
    return float(np.linalg.lstsq(X, np.log(many), rcond=None)[0][1])


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def summarize(vals: dict[str, float], by_day: bool, seed: int) -> dict:
    if by_day:
        d: dict[str, list[float]] = defaultdict(list)
        for tag, v in vals.items():
            d[day_id(tag)].append(v)
        arr = np.array([float(np.mean(d[k])) for k in sorted(d.keys())], dtype=float)
    else:
        arr = np.array([vals[k] for k in sorted(vals.keys())], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    return {"units": len(arr), "mean": obs, "p": p, "pos": int(np.sum(arr > 0.0))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()
    for fname, expected in SHAS.items():
        if sha256_file(args.data_dir / fname) != expected:
            raise ValueError(f"SHA256 mismatch for {fname}")

    _, clicks = load_s429c(args.data_dir)
    p1_out, g1_listed, g1_out = {}, {}, {}
    g1_few_listed, g1_few_out, g1_many_listed, g1_many_out = {}, {}, {}, {}
    dur_rho, buzz_count_rho = {}, {}

    for tag in sorted(clicks.keys()):
        t, z = clicks[tag]
        buzz, starts = rapid_runs(t)
        is_many = float(np.mean(buzz)) >= 0.10

        dv_all = split_dives(t, z, 200.0)
        if len(dv_all) >= 6:
            top = np.array([float(np.max(z[i:j])) for i, j in dv_all])
            many = np.array([float(j - i) for i, j in dv_all])
            dur = np.array([float(t[j - 1] - t[i]) for i, j in dv_all])
            s1 = partial_slope(top, many, dur)
            if s1 is not None:
                g1_listed[tag] = s1
                (g1_many_listed if is_many else g1_few_listed)[tag] = s1
            dr = spearman(top, dur)
            if dr is not None:
                dur_rho[tag] = dr
            if is_many:
                bc = np.array([float(np.sum(starts[i:j])) for i, j in dv_all])
                br = spearman(top, bc)
                if br is not None:
                    buzz_count_rho[tag] = br

        u, w = t[~buzz], z[~buzz]
        dv_out = split_dives(u, w, 200.0)
        if len(dv_out) >= 6:
            top = np.array([float(np.max(w[i:j])) for i, j in dv_out])
            many = np.array([float(j - i) for i, j in dv_out])
            dur = np.array([float(u[j - 1] - u[i]) for i, j in dv_out])
            r_out = spearman(top, many)
            if r_out is not None:
                p1_out[tag] = r_out
            s_out = partial_slope(top, many, dur)
            if s_out is not None:
                g1_out[tag] = s_out
                (g1_many_out if is_many else g1_few_out)[tag] = s_out

    out = {
        "P1_rapid_removed": summarize(p1_out, False, SEED),
        "G1_listed": summarize(g1_listed, False, SEED + 1),
        "G1_rapid_removed_by_tag": summarize(g1_out, False, SEED + 2),
        "G1_rapid_removed_by_day": summarize(g1_out, True, SEED + 3),
        "G1_few_listed": summarize(g1_few_listed, False, SEED + 4),
        "G1_few_removed": summarize(g1_few_out, False, SEED + 5),
        "G1_many_listed": summarize(g1_many_listed, False, SEED + 6),
        "G1_many_removed": summarize(g1_many_out, False, SEED + 7),
        "clicking_duration_vs_depth": summarize(dur_rho, False, SEED + 8),
        "rapid_run_count_vs_depth_many": summarize(buzz_count_rho, False, SEED + 9),
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
