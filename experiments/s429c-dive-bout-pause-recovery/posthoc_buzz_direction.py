#!/usr/bin/env python3
"""Post-hoc buzz-click removal and before-vs-after direction checks for T-3519 (per @DenisSergeevitch & @sergey-nechaev)."""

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


def mark_rapid_runs(t: np.ndarray, ici_thr: float, min_intervals: int) -> tuple[np.ndarray, int]:
    """Mark clicks belonging to runs of >= min_intervals successive ICIs < ici_thr."""
    if len(t) < min_intervals + 1:
        return np.zeros(len(t), dtype=bool), 0
    f = np.concatenate(([False], np.diff(t) < ici_thr, [False]))
    e = np.flatnonzero(np.diff(f.astype(int)))
    mask = np.zeros(len(t), dtype=bool)
    n_runs = 0
    for i, j in zip(e[::2], e[1::2]):
        if j - i >= min_intervals:
            mask[i : j + 1] = True
            n_runs += 1
    return mask, n_runs


def bouts_and_slope(t: np.ndarray, z: np.ndarray, cut: float = 5.0) -> tuple[float | None, int]:
    if len(t) < 10:
        return None, 0
    e = np.flatnonzero(np.diff(t) > cut)
    a = np.concatenate(([0], e + 1))
    b = np.concatenate((e, [len(t) - 1]))
    if len(a) < 2:
        return None, 0
    s = np.concatenate(([0.0], np.cumsum(z)))
    n = b - a + 1
    dur = t[b] - t[a]
    deep = (s[b + 1] - s[a]) / n / 1000.0
    gap = t[a[1:]] - t[b[:-1]]
    ok = (n[:-1] >= 5) & (n[1:] >= 5) & (gap <= 60.0) & (dur[:-1] > 0.0)
    k = int(np.sum(ok))
    if k < 10:
        return None, 0
    x = np.log(dur[:-1][ok])
    y = np.log(gap[ok])
    q = deep[:-1][ok]
    X = np.column_stack((np.ones(k), x, q))
    beta = float(np.linalg.lstsq(X, y, rcond=None)[0][1])
    return beta, k


def sides_slopes(t: np.ndarray, z: np.ndarray, cut: float = 5.0) -> tuple[float | None, float | None]:
    if len(t) < 10:
        return None, None
    e = np.flatnonzero(np.diff(t) > cut)
    a = np.concatenate(([0], e + 1))
    b = np.concatenate((e, [len(t) - 1]))
    if len(a) < 3:
        return None, None
    s = np.concatenate(([0.0], np.cumsum(z)))
    n = b - a + 1
    dur = t[b] - t[a]
    deep = (s[b + 1] - s[a]) / n / 1000.0
    gap = t[a[1:]] - t[b[:-1]]
    ok = (n[:-1] >= 5) & (n[1:] >= 5) & (gap <= 60.0)
    m = np.flatnonzero(ok[1:] & ok[:-1] & (dur[1:-1] > 0.0))
    if len(m) < 10:
        return None, None
    x = np.log(dur[1:-1][m])
    q = deep[1:-1][m]
    X = np.column_stack((np.ones(len(m)), x, q))
    b_after = float(np.linalg.lstsq(X, np.log(gap[1:][m]), rcond=None)[0][1])
    b_before = float(np.linalg.lstsq(X, np.log(gap[:-1][m]), rcond=None)[0][1])
    return b_after, b_before


def sign_flip_summary(vals: list[float], seed: int) -> dict:
    arr = np.asarray(vals, dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    return {"tags": len(arr), "mean": obs, "p": p, "neg_tags": int(np.sum(arr < 0.0))}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    for fname, expected in SHAS.items():
        if sha256_file(args.data_dir / fname) != expected:
            raise ValueError(f"SHA256 mismatch for {fname}")

    _, clicks = load_s429c(args.data_dir)

    # 1. T-2061 timing screen (>= 10 successive intervals < 0.1 s)
    t2061_runs = 0
    t2061_tags_with_runs = 0
    t2061_slopes = []
    t2061_pairs = 0

    # 2. Direction check (after vs before) & >= 10% buzz-click split (>= 5 successive intervals < 0.2 s)
    after_vals, before_vals = [], []
    high_listed, high_removed = [], []
    low_listed, low_removed = [], []

    for tag in sorted(clicks.keys()):
        t, z = clicks[tag]
        m10, nr10 = mark_rapid_runs(t, 0.1, 10)
        if nr10 > 0:
            t2061_runs += nr10
            t2061_tags_with_runs += 1
        b10, k10 = bouts_and_slope(t[~m10], z[~m10])
        if b10 is not None:
            t2061_slopes.append(b10)
            t2061_pairs += k10

        m5, _ = mark_rapid_runs(t, 0.2, 5)
        share = float(np.mean(m5))
        b_list, _ = bouts_and_slope(t, z)
        b_rem, _ = bouts_and_slope(t[~m5], z[~m5])
        ba, bb = sides_slopes(t, z)
        if b_list is not None and b_rem is not None and ba is not None and bb is not None:
            after_vals.append(ba)
            before_vals.append(bb)
            if share >= 0.10:
                high_listed.append(b_list)
                high_removed.append(b_rem)
            else:
                low_listed.append(b_list)
                low_removed.append(b_rem)

    diff_dir = [a - b for a, b in zip(after_vals, before_vals)]
    diff_high = [r - l for r, l in zip(high_removed, high_listed)]
    out = {
        "t2061_screen_lt01s_10": {
            "runs_count": t2061_runs,
            "tags_with_runs": t2061_tags_with_runs,
            "pairs_after_removal": t2061_pairs,
            "slope_after_removal": sign_flip_summary(t2061_slopes, SEED),
        },
        "direction_after_vs_before": {
            "after": sign_flip_summary(after_vals, SEED + 1),
            "before": sign_flip_summary(before_vals, SEED + 2),
            "after_minus_before": sign_flip_summary(diff_dir, SEED + 3),
        },
        "buzz_share_split_lt02s_5": {
            "ge_10pct_listed": sign_flip_summary(high_listed, SEED + 4),
            "ge_10pct_removed": sign_flip_summary(high_removed, SEED + 5),
            "ge_10pct_removed_minus_listed": sign_flip_summary(diff_high, SEED + 6),
            "lt_10pct_listed": sign_flip_summary(low_listed, SEED + 7),
            "lt_10pct_removed": sign_flip_summary(low_removed, SEED + 8),
        },
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
