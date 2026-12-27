#!/usr/bin/env python3
"""Score acoustic dive duration vs subsequent inter-dive recovery gap on S429C."""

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


def load_s429c(data_dir: Path) -> tuple[dict[str, dict[str, str]], dict[str, list[tuple[float, float]]]]:
    meta: dict[str, dict[str, str]] = {}
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                meta[parts[1]] = {"location": parts[2], "year": parts[3], "sex": parts[4]}

    clicks: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in meta:
                continue
            try:
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    return meta, clicks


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


def extract_pairs(
    series: list[tuple[float, float]],
    gap_lo: float = 120.0,
    gap_hi: float = 3600.0,
    inc_lo: bool = False,
    min_z_k: float = 200.0,
) -> list[tuple[float, float]]:
    dives = split_dives(series)
    pairs = []
    for k in range(len(dives) - 1):
        d0, d1 = dives[k], dives[k + 1]
        if len(d0) < 30 or len(d1) < 30:
            continue
        dur0 = d0[-1][0] - d0[0][0]
        dur1 = d1[-1][0] - d1[0][0]
        if dur0 < 300.0 or dur1 < 300.0:
            continue
        mz0 = max(p[1] for p in d0)
        mz1 = max(p[1] for p in d1)
        if mz0 < min_z_k or mz1 < 200.0:
            continue
        gap = d1[0][0] - d0[-1][0]
        ok_lo = (gap >= gap_lo) if inc_lo else (gap > gap_lo)
        if ok_lo and gap <= gap_hi:
            pairs.append((dur0, gap))
    return pairs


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
    if denom <= 1e-12:
        return None
    return float(np.dot(dx, dy) / denom)


def log_log_slope(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    lx = np.log(np.asarray(x, dtype=float))
    ly = np.log(np.asarray(y, dtype=float))
    dx = lx - np.mean(lx)
    dy = ly - np.mean(ly)
    sxx = float(np.dot(dx, dx))
    if sxx <= 1e-12:
        return None
    return float(np.dot(dx, dy) / sxx)


def unit_stats(vals: list[float], seed: int) -> dict:
    if not vals:
        return {"units": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray(vals, dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {
        "units": len(arr),
        "mean_stat": obs,
        "p_val": p_val,
        "pos_units": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def evaluate_spec(clicks: dict[str, list[tuple[float, float]]], meta: dict[str, dict[str, str]], spec: str, seed: int) -> dict:
    gap_lo = 300.0 if spec == "G3" else 120.0
    gap_hi = 1800.0 if spec == "G3" else 3600.0
    inc_lo = spec == "G3"
    min_z_k = 400.0 if spec == "G4" else 200.0

    tag_vals: dict[str, float] = {}
    total_pairs = 0
    for tag in sorted(clicks.keys()):
        pairs = extract_pairs(clicks[tag], gap_lo=gap_lo, gap_hi=gap_hi, inc_lo=inc_lo, min_z_k=min_z_k)
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        val = log_log_slope(xs, ys) if spec == "G1" else spearman_rho(xs, ys)
        if val is not None:
            tag_vals[tag] = val
            total_pairs += len(pairs)

    if spec == "G2":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            by_day[day_id(tag)].append(v)
        vals = [float(np.mean(by_day[d])) for d in sorted(by_day.keys())]
        st = unit_stats(vals, seed)
        st["tags"] = len(tag_vals)
        st["pairs"] = total_pairs
        return st

    vals = [tag_vals[t] for t in sorted(tag_vals.keys())]
    st = unit_stats(vals, seed)
    st["pairs"] = total_pairs
    if spec == "P1":
        by_loc: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            by_loc[meta[tag]["location"]].append(v)
        st["by_region"] = {
            loc: {"tags": len(v), "mean_stat": float(np.mean(v)), "pos_tags": int(sum(1 for x in v if x > 0.0))}
            for loc, v in sorted(by_loc.items())
        }
    return st


def self_test() -> None:
    rng = np.random.default_rng(37)
    clicks: dict[str, list[tuple[float, float]]] = {}
    meta: dict[str, dict[str, str]] = {}
    for ti in range(20):
        tag = f"sw26_{ti:03d}a"
        meta[tag] = {"location": "Test", "year": "2026", "sex": "UN"}
        pts = []
        t = 0.0
        for _ in range(10):
            dur = float(rng.uniform(400.0, 2400.0))
            for k in range(50):
                pts.append((t + dur * (k / 49.0), 500.0))
            t += dur
            gap = min(3000.0, max(200.0, 0.5 * dur + float(rng.normal(0.0, 100.0))))
            t += gap
        clicks[tag] = pts
    res = evaluate_spec(clicks, meta, "P1", SEED)
    assert res["units"] == 20 and res["mean_stat"] > 0.5 and res["p_val"] < 0.005, res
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
    if not args.data_dir:
        ap.error("--data-dir required unless --self-test")

    for fname, expected in SHAS.items():
        got = sha256_file(args.data_dir / fname)
        if got != expected:
            raise ValueError(f"SHA256 mismatch for {fname}: got {got}, expected {expected}")

    meta, clicks = load_s429c(args.data_dir)
    specs = ["P1", "G1", "G2", "G3", "G4"]
    out: dict = {"seed": SEED, "listed_tags": len(meta), "results": {}}
    for idx, spec in enumerate(specs):
        out["results"][spec] = evaluate_spec(clicks, meta, spec, SEED + idx * 100)

    p1 = out["results"]["P1"]
    all_specs = [out["results"][s] for s in specs]
    if (
        p1["mean_stat"] is not None
        and p1["p_val"] is not None
        and p1["p_val"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["p_val"] is not None
            and x["p_val"] < 0.01
            and (x["mean_stat"] * p1["mean_stat"] > 0.0)
            for x in all_specs
        )
    ):
        out["verdict"] = "SUPPORTED"
    else:
        out["verdict"] = "NOT_SUPPORTED"

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
