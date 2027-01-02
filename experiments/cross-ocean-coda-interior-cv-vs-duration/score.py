#!/usr/bin/env python3
"""Score Within-date coda duration vs. interior-interval CV across four ocean catalogues across S02, S782M, S01, and S03."""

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
SEED = 202612343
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


def extract_icis(r: dict, max_k: int = 25) -> list[float]:
    out = []
    for k in range(1, max_k + 1):
        v = pfloat(r.get(f"ICI{k}"))
        if v is None or v <= 0:
            break
        out.append(v)
    return out


def load_all(data_dir: Path) -> dict[str, list[tuple[str, list[float]]]]:
    for fn, exp in SHAS.items():
        p = data_dir / fn
        if sha256_file(p) != exp:
            raise ValueError(f"SHA256 mismatch for {fn}")
    cats = {"S02": [], "S782M": [], "S01": [], "S03": []}
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = (r.get("date") or "").strip()
            icis = extract_icis(r, 25)
            if dt and icis:
                cats["S02"].append((dt, icis))
    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            cn = pfloat(r.get("codanum"))
            if cn is not None and int(round(cn)) in MED_DUPS:
                continue
            dt = (r.get("date") or "").strip()
            icis = extract_icis(r, 25)
            if dt and icis:
                cats["S782M"].append((dt, icis))
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = (r.get("Date") or "").strip().replace("-", "/")
            icis = extract_icis(r, 25)
            if dt and icis:
                cats["S01"].append((dt, icis))
    with (data_dir / "s03_galapagos_2023.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = (r.get("date") or "").strip()
            icis = extract_icis(r, 25)
            if dt and icis:
                cats["S03"].append((dt, icis))
    for k, v in cats.items():
        assert len(v) > 0, f"Empty catalogue {k}"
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
    if len(icis) < 4:
        return None
    tot = sum(icis)
    inter = icis[1:-1]
    mu = sum(inter) / len(inter)
    if tot <= 0 or mu <= 0:
        return None
    var = sum((x - mu) ** 2 for x in inter) / len(inter)
    return (tot, math.sqrt(var) / mu)


def evaluate_cat(rows, seed: int) -> dict:
    by_d = defaultdict(list)
    for dt, icis in rows:
        xy = coda_xy(icis)
        if xy is not None:
            by_d[dt].append(xy)
    dvals, n_items = {}, 0
    for dt in sorted(by_d):
        arr = by_d[dt]
        if len(arr) < 6:
            continue
        rho = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            dvals[dt] = rho
            n_items += len(arr)
    return unit_stats(dvals, n_items, seed)

def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(10):
            # Synthetic codas with growing length and asymmetric edge/half spacing
            m = 4 + (k % 5)
            icis = [0.40 + 0.03 * k] + [0.10 + 0.01 * j for j in range(m - 2)] + [0.35 + 0.05 * k]
            rows.append((f"2020-01-{di+1:02d}", icis))
    res = evaluate_cat(rows, SEED)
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
    cats = load_all(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, k in enumerate(["S02", "S782M", "S01", "S03"]):
        out["results"][k] = evaluate_cat(cats[k], SEED + idx * 100)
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
