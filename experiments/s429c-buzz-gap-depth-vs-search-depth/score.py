#!/usr/bin/env python3
"""Score mid-dive 5-20s silent gap depth vs dive mean usual-click depth on S429C."""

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


def dive_offsets(
    series: list[tuple[float, float]],
    min_max_z: float = 200.0,
    gap_lo: float = 5.0,
    gap_hi: float = 20.0,
    inclusive_lo: bool = False,
    relative: bool = False,
) -> list[float]:
    out = []
    for dv in split_dives(series):
        if len(dv) < 30 or (dv[-1][0] - dv[0][0]) < 300.0:
            continue
        max_z = max(p[1] for p in dv)
        if max_z < min_max_z:
            continue
        mean_all = sum(p[1] for p in dv) / len(dv)
        z_gaps = []
        for i in range(len(dv) - 1):
            dt = dv[i + 1][0] - dv[i][0]
            ok_lo = (dt >= gap_lo) if inclusive_lo else (dt > gap_lo)
            if ok_lo and dt <= gap_hi:
                z_gaps.append(0.5 * (dv[i][1] + dv[i + 1][1]))
        if len(z_gaps) >= 2:
            diff = (sum(z_gaps) / len(z_gaps)) - mean_all
            out.append((diff / max_z) if relative else diff)
    return out


def unit_stats(vals: list[float], seed: int) -> dict:
    if not vals:
        return {"units": 0, "mean_dz": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray(vals, dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {
        "units": len(arr),
        "mean_dz": obs,
        "p_val": p_val,
        "pos_units": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def evaluate_spec(clicks: dict[str, list[tuple[float, float]]], meta: dict[str, dict[str, str]], spec: str, seed: int) -> dict:
    min_max_z = 400.0 if spec == "G1" else 200.0
    gap_lo = 7.0 if spec == "G3" else 5.0
    gap_hi = 15.0 if spec == "G3" else 20.0
    inc_lo = spec == "G3"
    rel = spec == "G4"

    tag_means: dict[str, float] = {}
    total_dives = 0
    for tag in sorted(clicks.keys()):
        offs = dive_offsets(clicks[tag], min_max_z=min_max_z, gap_lo=gap_lo, gap_hi=gap_hi, inclusive_lo=inc_lo, relative=rel)
        if len(offs) >= 3:
            tag_means[tag] = float(np.mean(offs))
            total_dives += len(offs)

    if spec == "G2":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, m in tag_means.items():
            by_day[day_id(tag)].append(m)
        vals = [float(np.mean(by_day[d])) for d in sorted(by_day.keys())]
        st = unit_stats(vals, seed)
        st["tags"] = len(tag_means)
        st["dives"] = total_dives
        return st

    vals = [tag_means[t] for t in sorted(tag_means.keys())]
    st = unit_stats(vals, seed)
    st["dives"] = total_dives
    if spec == "P1":
        by_loc: dict[str, list[float]] = defaultdict(list)
        for tag, m in tag_means.items():
            by_loc[meta[tag]["location"]].append(m)
        st["by_region"] = {
            loc: {"tags": len(v), "mean_dz": float(np.mean(v)), "pos_tags": int(sum(1 for x in v if x > 0.0))}
            for loc, v in sorted(by_loc.items())
        }
    return st


def self_test() -> None:
    rng = np.random.default_rng(31)
    clicks: dict[str, list[tuple[float, float]]] = {}
    meta: dict[str, dict[str, str]] = {}
    for ti in range(20):
        tag = f"sw26_{ti:03d}a"
        meta[tag] = {"location": "Test", "year": "2026", "sex": "UN"}
        pts = []
        t = 0.0
        for _ in range(5):
            # Descent 100->700 (20 clicks, 10s apart? no, 2s apart -> 40s), bottom at 700 with three 10s buzz gaps, ascent 700->100
            for k in range(30):
                pts.append((t, 100.0 + 20.0 * k))
                t += 5.0
            for _ in range(4):
                for _ in range(10):
                    pts.append((t, 750.0 + float(rng.normal(0.0, 5.0))))
                    t += 2.0
                t += 10.0  # buzz gap at 750m
            for k in range(30):
                pts.append((t, 700.0 - 20.0 * k))
                t += 5.0
            t += 300.0
        clicks[tag] = pts
    res = evaluate_spec(clicks, meta, "P1", SEED)
    assert res["units"] == 20 and res["mean_dz"] > 100.0 and res["p_val"] < 0.005, res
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
        p1["mean_dz"] is not None
        and p1["p_val"] is not None
        and p1["p_val"] < 0.01
        and all(
            x["mean_dz"] is not None
            and x["p_val"] is not None
            and x["p_val"] < 0.01
            and (x["mean_dz"] * p1["mean_dz"] > 0.0)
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
