#!/usr/bin/env python3
"""Score whether descent click-onset depth forecasts maximum dive depth on S429C."""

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
        _hdr = f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                meta[parts[1]] = {"location": parts[2], "year": parts[3], "sex": parts[4]}

    clicks: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        _hdr = f.readline()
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


def extract_dives(series: list[tuple[float, float]], drop_last: bool = False) -> list[tuple[float, float, float | None]]:
    dives = split_dives(series)
    if drop_last and dives:
        dives = dives[:-1]
    out = []
    for dv in dives:
        if len(dv) < 30 or (dv[-1][0] - dv[0][0]) < 300.0:
            continue
        max_z = max(p[1] for p in dv)
        z_first = dv[0][1]
        if max_z < 200.0 or not (z_first < max_z):
            continue
        # Bottom ICIs: both clicks >= 0.70 * max_z, 0.2 <= dt <= 2.0
        thresh = 0.70 * max_z
        bot_ln = []
        for i in range(len(dv) - 1):
            if dv[i][1] >= thresh and dv[i + 1][1] >= thresh:
                dt = dv[i + 1][0] - dv[i][0]
                if 0.2 <= dt <= 2.0:
                    bot_ln.append(math.log(dt))
        mean_bot = (sum(bot_ln) / len(bot_ln)) if len(bot_ln) >= 10 else None
        out.append((z_first, max_z, mean_bot))
    return out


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
    rx = avg_ranks(x)
    ry = avg_ranks(y)
    dx = rx - np.mean(rx)
    dy = ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    if denom <= 1e-12:
        return None
    return float(np.dot(dx, dy) / denom)


def simple_slope(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    xa = np.asarray(x, dtype=float)
    ya = np.asarray(y, dtype=float)
    dx = xa - np.mean(xa)
    dy = ya - np.mean(ya)
    sxx = float(np.dot(dx, dx))
    if sxx <= 1e-12:
        return None
    return float(np.dot(dx, dy) / sxx)


def partial_ols_g1(rows: list[tuple[float, float, float]]) -> float | None:
    if len(rows) < 6:
        return None
    arr = np.asarray(rows, dtype=float)
    X = np.column_stack([np.ones(len(arr)), arr[:, 0], arr[:, 1]])
    y = arr[:, 2]
    xtx = X.T @ X
    if abs(float(np.linalg.det(xtx))) <= 1e-12:
        return None
    coef = np.linalg.solve(xtx, X.T @ y)
    val = float(coef[1])
    return val if math.isfinite(val) else None


def unit_stats(vals: list[float], seed: int) -> dict:
    if not vals:
        return {"units": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray(vals, dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    perm_means = np.mean(signs * arr[None, :], axis=1)
    p_val = float((1 + int(np.sum(np.abs(perm_means) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    b_means = np.mean(arr[b_idx], axis=1)
    lo, hi = np.percentile(b_means, [2.5, 97.5])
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
    drop_last = spec == "G4"
    tag_vals: dict[str, float] = {}
    total_dives = 0
    for tag in sorted(clicks.keys()):
        dvs = extract_dives(clicks[tag], drop_last=drop_last)
        if spec == "G1":
            g1_rows = [(zf / 1000.0, mz / 1000.0, mb) for zf, mz, mb in dvs if mb is not None]
            val = partial_ols_g1(g1_rows)
            if val is not None:
                tag_vals[tag] = val
                total_dives += len(g1_rows)
        elif spec == "G2":
            val = spearman_rho([d[0] for d in dvs], [d[1] for d in dvs])
            if val is not None:
                tag_vals[tag] = val
                total_dives += len(dvs)
        else:
            val = simple_slope([d[0] for d in dvs], [d[1] for d in dvs])
            if val is not None:
                tag_vals[tag] = val
                total_dives += len(dvs)

    if spec == "G3":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            by_day[day_id(tag)].append(v)
        vals = [float(np.mean(by_day[d])) for d in sorted(by_day.keys())]
        st = unit_stats(vals, seed)
        st["tags"] = len(tag_vals)
        st["dives"] = total_dives
        return st

    vals = [tag_vals[t] for t in sorted(tag_vals.keys())]
    st = unit_stats(vals, seed)
    st["dives"] = total_dives
    if spec == "P1":
        by_loc: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            by_loc[meta[tag]["location"]].append(v)
        st["by_region"] = {
            loc: {
                "tags": len(v),
                "mean_stat": float(np.mean(v)),
                "pos_tags": int(sum(1 for x in v if x > 0.0)),
            }
            for loc, v in sorted(by_loc.items())
        }
    return st


def self_test() -> None:
    rng = np.random.default_rng(19)
    clicks: dict[str, list[tuple[float, float]]] = {}
    meta: dict[str, dict[str, str]] = {}
    for ti in range(20):
        tag = f"sw26_{ti:03d}a"
        meta[tag] = {"location": "Test", "year": "2026", "sex": "UN"}
        pts = []
        t = 0.0
        for _ in range(10):
            zf = float(rng.uniform(40.0, 220.0))
            mz = 300.0 + 2.5 * zf + float(rng.normal(0.0, 40.0))
            for k in range(60):
                frac = k / 59.0
                tt = t + frac * 600.0
                z = zf + (mz - zf) * math.sin(math.pi * frac)
                pts.append((tt, max(10.0, z)))
            t += 900.0
        clicks[tag] = pts
    res = evaluate_spec(clicks, meta, "P1", SEED)
    assert res["units"] == 20 and res["mean_stat"] > 1.5 and res["p_val"] < 0.005, res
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
    gate_specs = [out["results"][s] for s in ("P1", "G2", "G3", "G4")]
    if (
        p1["mean_stat"] is not None
        and p1["p_val"] is not None
        and p1["p_val"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["p_val"] is not None
            and x["p_val"] < 0.01
            and (x["mean_stat"] * p1["mean_stat"] > 0.0)
            for x in gate_specs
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
