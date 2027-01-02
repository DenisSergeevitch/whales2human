#!/usr/bin/env python3
"""Post-hoc rapid-click list split and between-gap reference check for T-3619 (per @sergey-nechaev & @DenisSergeevitch)."""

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


def load_s429c(data_dir: Path) -> tuple[dict[str, str], dict[str, tuple[np.ndarray, np.ndarray]]]:
    sea: dict[str, str] = {}
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                sea[parts[1]] = parts[2]
    raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in sea:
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
    return sea, out


def rapid_runs(t: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if len(t) < 6:
        return np.array([], dtype=int), np.array([], dtype=int), np.zeros(len(t), dtype=bool)
    e = np.flatnonzero(np.diff(np.concatenate(([0], (np.diff(t) < 0.2).astype(int), [0]))))
    a, b = e[::2], e[1::2]
    k = (b - a) >= 5
    a, b = a[k], b[k]
    mask = np.zeros(len(t), dtype=bool)
    for i, j in zip(a, b):
        mask[i : j + 1] = True
    return a, b, mask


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


def tag_offset(
    t: np.ndarray,
    z: np.ndarray,
    ref_mask: np.ndarray | None = None,
    between_gaps: bool = False,
) -> float | None:
    vals = []
    for i, j in split_dives(t, z, 200.0):
        g = np.diff(t[i:j])
        ok = (g > 5.0) & (g <= 20.0)
        if int(np.sum(ok)) < 2:
            continue
        mid = 0.5 * (z[i : j - 1] + z[i + 1 : j])
        use = np.ones(j - i, dtype=bool) if ref_mask is None else ref_mask[i:j].copy()
        if between_gaps:
            f = np.flatnonzero(ok)
            use[: f[0]] = False
            use[f[-1] + 2 :] = False
        if not np.any(use):
            continue
        vals.append(float(np.mean(mid[ok]) - np.mean(z[i:j][use])))
    return float(np.mean(vals)) if len(vals) >= 3 else None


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
    return {"units": len(arr), "mean_m": obs, "p": p, "pos": int(np.sum(arr > 0.0))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()
    for fname, expected in SHAS.items():
        if sha256_file(args.data_dir / fname) != expected:
            raise ValueError(f"SHA256 mismatch for {fname}")

    sea, clicks = load_s429c(args.data_dir)
    many_lists = 0
    few_listed, few_out = {}, {}
    many_listed, many_out, many_other_mean, many_buzz = {}, {}, {}, {}
    all_out, all_between = {}, {}

    for tag in sorted(clicks.keys()):
        t, z = clicks[tag]
        a, b, buzz = rapid_runs(t)
        share = float(np.mean(buzz))
        is_many = share >= 0.10
        if is_many:
            many_lists += 1
        u, w = t[~buzz], z[~buzz]

        v_list = tag_offset(t, z)
        v_out = tag_offset(u, w)
        v_other = tag_offset(t, z, ref_mask=~buzz)
        v_bet = tag_offset(u, w, between_gaps=True)

        if v_out is not None:
            all_out[tag] = v_out
        if v_bet is not None:
            all_between[tag] = v_bet
        if is_many:
            if v_list is not None:
                many_listed[tag] = v_list
            if v_out is not None:
                many_out[tag] = v_out
            if v_other is not None:
                many_other_mean[tag] = v_other
            bvals = []
            for i, j in split_dives(t, z, 200.0):
                k = (a >= i) & (b < j)
                if int(np.sum(k)) >= 2 and np.any(~buzz[i:j]):
                    bvals.append(float(np.mean(0.5 * (z[a[k]] + z[b[k]])) - np.mean(z[i:j][~buzz[i:j]])))
            if len(bvals) >= 3:
                many_buzz[tag] = float(np.mean(bvals))
        else:
            if v_list is not None:
                few_listed[tag] = v_list
            if v_out is not None:
                few_out[tag] = v_out

    out = {
        "lists_ge_10pct_rapid": many_lists,
        "few_listed": summarize(few_listed, False, SEED),
        "few_removed": summarize(few_out, False, SEED + 1),
        "many_listed": summarize(many_listed, False, SEED + 2),
        "many_removed": summarize(many_out, False, SEED + 3),
        "many_same_gaps_other_mean": summarize(many_other_mean, False, SEED + 4),
        "many_rapid_runs_depth": summarize(many_buzz, False, SEED + 5),
        "all_removed_by_tag": summarize(all_out, False, SEED + 6),
        "all_removed_by_day": summarize(all_out, True, SEED + 7),
        "all_between_first_last_gap_by_tag": summarize(all_between, False, SEED + 8),
        "all_between_first_last_gap_by_day": summarize(all_between, True, SEED + 9),
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
