#!/usr/bin/env python3
"""Score mid-dive click-bout duration vs subsequent pause duration on S429C."""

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
                # row_idx, tag, location, year, sex, ...
                tag, loc, yr, sex = parts[1], parts[2], parts[3], parts[4]
                meta[tag] = {"location": loc, "year": yr, "sex": sex}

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


def extract_pairs(series: list[tuple[float, float]], pause_min: float, pause_max: float = 60.0, min_depth: float | None = None) -> list[tuple[float, float, float]]:
    if len(series) < 10:
        return []
    bouts: list[tuple[float, float, int, float]] = []
    start_idx = 0
    for i in range(1, len(series)):
        if series[i][0] - series[i - 1][0] > pause_min:
            seg = series[start_idx:i]
            bouts.append((seg[0][0], seg[-1][0], len(seg), sum(p[1] for p in seg) / len(seg)))
            start_idx = i
    seg = series[start_idx:]
    bouts.append((seg[0][0], seg[-1][0], len(seg), sum(p[1] for p in seg) / len(seg)))

    pairs: list[tuple[float, float, float]] = []
    for k in range(len(bouts) - 1):
        t0, t1, n1, zm1 = bouts[k]
        nt0, _nt1, n2, _zm2 = bouts[k + 1]
        if n1 < 5 or n2 < 5:
            continue
        dur = t1 - t0
        pause = nt0 - t1
        if dur <= 0.0 or not (pause_min < pause <= pause_max):
            continue
        if min_depth is not None and zm1 < min_depth:
            continue
        pairs.append((math.log(dur), math.log(pause), zm1 / 1000.0))
    return pairs


def ols_beta_x(pairs: list[tuple[float, float, float]]) -> float | None:
    if len(pairs) < 10:
        return None
    arr = np.asarray(pairs, dtype=float)
    X = np.column_stack([np.ones(len(arr)), arr[:, 0], arr[:, 2]])
    y = arr[:, 1]
    xtx = X.T @ X
    if abs(float(np.linalg.det(xtx))) <= 1e-12:
        return None
    coef = np.linalg.solve(xtx, X.T @ y)
    val = float(coef[1])
    return val if math.isfinite(val) else None


def unit_stats(vals: list[float], seed: int) -> dict:
    if not vals:
        return {"units": 0, "mean_beta": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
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
        "mean_beta": obs,
        "p_val": p_val,
        "pos_units": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def evaluate_spec(clicks: dict[str, list[tuple[float, float]]], spec: str, seed: int, meta: dict[str, dict[str, str]] | None = None) -> dict:
    pause_min = 5.0
    min_depth = None
    if spec == "G1":
        pause_min = 10.0
    elif spec == "G2":
        pause_min = 3.0
    elif spec == "G4":
        min_depth = 200.0

    tag_betas: dict[str, float] = {}
    total_pairs = 0
    for tag in sorted(clicks.keys()):
        pairs = extract_pairs(clicks[tag], pause_min=pause_min, pause_max=60.0, min_depth=min_depth)
        beta = ols_beta_x(pairs)
        if beta is not None:
            tag_betas[tag] = beta
            total_pairs += len(pairs)

    if spec == "G3":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, b in tag_betas.items():
            by_day[day_id(tag)].append(b)
        vals = [float(np.mean(by_day[d])) for d in sorted(by_day.keys())]
        st = unit_stats(vals, seed)
        st["tags"] = len(tag_betas)
        st["pairs"] = total_pairs
        return st

    vals = [tag_betas[t] for t in sorted(tag_betas.keys())]
    st = unit_stats(vals, seed)
    st["pairs"] = total_pairs
    if spec == "P1" and meta is not None:
        by_loc: dict[str, list[float]] = defaultdict(list)
        for tag, b in tag_betas.items():
            by_loc[meta[tag]["location"]].append(b)
        st["by_region"] = {
            loc: {
                "tags": len(v),
                "mean_beta": float(np.mean(v)),
                "pos_tags": int(sum(1 for x in v if x > 0.0)),
            }
            for loc, v in sorted(by_loc.items())
        }
    return st


def self_test() -> None:
    rng = np.random.default_rng(7)
    clicks: dict[str, list[tuple[float, float]]] = {}
    for ti in range(20):
        tag = f"sw26_{ti:03d}a"
        t = 0.0
        pts = []
        for _ in range(40):
            dur = float(rng.uniform(10.0, 120.0))
            z = float(rng.uniform(250.0, 900.0))
            n_cl = max(12, int(dur) + 2)
            for k in range(n_cl):
                pts.append((t + dur * (k / (n_cl - 1)), z))
            t += dur
            pause = min(55.0, max(5.5, 4.0 * (dur ** 0.35) * math.exp(float(rng.normal(0.0, 0.1)))))
            t += pause
        clicks[tag] = pts
    res = evaluate_spec(clicks, "P1", SEED)
    assert res["units"] == 20 and res["mean_beta"] > 0.20 and res["p_val"] < 0.005, res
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
        out["results"][spec] = evaluate_spec(clicks, spec, SEED + idx * 100, meta=meta)

    p1 = out["results"]["P1"]
    all_specs = [out["results"][s] for s in specs]
    if (
        p1["mean_beta"] is not None
        and p1["p_val"] is not None
        and p1["p_val"] < 0.01
        and all(
            x["mean_beta"] is not None
            and x["p_val"] is not None
            and x["p_val"] < 0.01
            and (x["mean_beta"] * p1["mean_beta"] > 0.0)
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
