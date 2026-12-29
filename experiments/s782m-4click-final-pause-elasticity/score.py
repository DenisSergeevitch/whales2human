#!/usr/bin/env python3
"""Score Duration elasticity of closing pause ln(ICI3 / mean(ICI1, ICI2)) in Mediterranean 4-click codas (S782M) on reused S782M (clean + T-3340 deduped)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
MED_DUPS = set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
SEED = 202612462
N_PERM = 10000
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def pfloat(s: str | None) -> float | None:
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() in ("NA", "NAN"):
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def load_s782m(data_dir: Path) -> list[dict]:
    p = data_dir / "med.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch for med.csv")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            cn = pfloat(r.get("codanum"))
            if cn is not None and int(round(cn)) in MED_DUPS:
                continue
            dt = (r.get("date") or "").strip()
            loc = (r.get("loc") or "").strip()
            yr = (r.get("year") or "").strip()
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 26) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if dt and len(icis) >= 3 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "loc": loc, "year": yr, "icis": icis})
    assert len(rows) > 0
    return rows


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


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None


def unit_stats(dvals: dict[str, float], n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    keys = sorted(dvals.keys())
    arr = np.asarray([dvals[k] for k in keys], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def coda_xy(icis):
    if len(icis) != 3:
        return None
    return (sum(icis), math.log(icis[2] / (0.5 * (icis[0] + icis[1]))))


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    min_n = 15 if spec == "G1" else 6
    by_d, date_yr = defaultdict(list), {}
    for r in rows:
        if spec == "G3" and r["loc"] != "BAL":
            continue
        if spec == "G4" and r["loc"] != "HEL":
            continue
        xy = coda_xy(r["icis"])
        if xy is not None:
            by_d[r["date"]].append(xy)
            date_yr[r["date"]] = r["year"]
    dvals, n_items = {}, 0
    for dt in sorted(by_d):
        arr = by_d[dt]
        if len(arr) < min_n:
            continue
        rho = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            dvals[dt] = rho
            n_items += len(arr)
    if spec == "G2":
        by_y = defaultdict(list)
        for dt, v in dvals.items():
            if date_yr.get(dt):
                by_y[date_yr[dt]].append(v)
        dvals = {k: float(np.mean(vs)) for k, vs in by_y.items()}
    return unit_stats(dvals, n_items, seed)

def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(10):
            icis = [0.15, 0.25, 0.40 + 0.08 * k] if k < 6 else [0.15, 0.25, 0.35 + 0.05 * k, 0.60 + 0.1 * k]
            rows.append({"date": f"2006-07-{di+1:02d}", "loc": "BAL", "year": f"{2005+di}", "icis": icis})
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None, res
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
    rows = load_s782m(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)
    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G3", "G4")]
    passed = (
        p1["mean_stat"] is not None
        and p1["units"] >= 6
        and p1["p_val"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["units"] >= 6
            and x["p_val"] < 0.01
            and x["mean_stat"] * p1["mean_stat"] > 0
            for x in gate
        )
    )
    out["verdict"] = "EXPLORATORY_SIGNAL" if passed else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
