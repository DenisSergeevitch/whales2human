#!/usr/bin/env python3
"""Score Permutation-referenced lag-1 coda tempo (mean ICI) persistence across four ocean catalogues across S02, S782M, S01, and S03."""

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

SHAS = {"pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf", "med.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71", "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45", "s03_galapagos_2023.csv": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"}
MED_DUPS = set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
SEED = 202612403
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


def extract_icis(r: dict) -> list[float]:
    return [v for k in range(1, 31) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]


def load_all(data_dir: Path) -> dict[str, list[tuple[str, float, float]]]:
    for fn, exp in SHAS.items():
        if sha256_file(data_dir / fn) != exp:
            raise ValueError(f"SHA256 mismatch for {fn}")
    cats = {"S02": [], "S782M": [], "S01": [], "S03": []}
    specs = [
        ("S02", "pacific_coda_data.csv", "date", "coda_number", False),
        ("S782M", "med.csv", "date", "codanum", True),
        ("S01", "DominicaCodas.csv", "Date", "codaNUM2018", False),
        ("S03", "s03_galapagos_2023.csv", "date", "codanum", False),
    ]
    for key, fn, dcol, ocol, is_med in specs:
        with (data_dir / fn).open("r", encoding="utf-8-sig", newline="") as f:
            for row_idx, r in enumerate(csv.DictReader(f)):
                if is_med:
                    if (r.get("codacontam") or "").strip().lower() != "clean":
                        continue
                    cn = pfloat(r.get("codanum"))
                    if cn is not None and int(round(cn)) in MED_DUPS:
                        continue
                dt = (r.get(dcol) or "").strip()
                if key == "S01":
                    dt = dt.replace("-", "/")
                icis = extract_icis(r)
                if not dt or len(icis) < 2:
                    continue
                ord_v = pfloat(r.get(ocol))
                val = sum(icis) / len(icis)
                if math.isfinite(val):
                    cats[key].append((dt, ord_v if ord_v is not None else float(row_idx), float(val)))
    return cats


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


def spearman_rho(x: np.ndarray, y: np.ndarray) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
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


def evaluate_cat(rows, cat_idx: int, seed: int) -> dict:
    by_d = defaultdict(list)
    for dt, ord_v, val in rows:
        by_d[dt].append((ord_v, val))
    dvals, n_items = {}, 0
    for d_idx, dt in enumerate(sorted(by_d)):
        arr = by_d[dt]
        if len(arr) < 8:
            continue
        arr.sort(key=lambda x: x[0])
        xs = np.asarray([a[1] for a in arr], float)
        obs = spearman_rho(xs[:-1], xs[1:])
        if obs is None:
            continue
        rng_p = np.random.default_rng(SEED + cat_idx * 1000 + d_idx)
        nulls = []
        for _ in range(200):
            px = rng_p.permutation(xs)
            pr = spearman_rho(px[:-1], px[1:])
            if pr is not None:
                nulls.append(pr)
        if nulls:
            dvals[dt] = obs - float(np.mean(nulls))
            n_items += len(arr) - 1
    return unit_stats(dvals, n_items, seed)


def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(20):
            rows.append((f"2020-01-{di+1:02d}", float(k), float(k)))
    res = evaluate_cat(rows, 0, SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 0.7 and res["p_val"] < 0.01, res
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
    cats = load_all(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, k in enumerate(["S02", "S782M", "S01", "S03"]):
        out["results"][k] = evaluate_cat(cats[k], idx, SEED + idx * 100)
    vals = [out["results"][k] for k in ("S02", "S782M", "S01", "S03")]
    p0 = vals[0]["mean_stat"]
    passed = (
        p0 is not None
        and all(
            x["mean_stat"] is not None
            and x["units"] >= 6
            and x["p_val"] < 0.01
            and x["mean_stat"] * p0 > 0
            for x in vals
        )
    )
    out["verdict"] = "EXPLORATORY_SIGNAL" if passed else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
