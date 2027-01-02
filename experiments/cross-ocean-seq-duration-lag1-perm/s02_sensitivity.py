#!/usr/bin/env python3
"""Replayable S02 sensitivity check for T-4158: ICI1-ICI30 and numeric coda_number filter."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SEED = 202612401
N_NULL = 200

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

def pfloat(s):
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

def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals)
    order = np.argsort(vals, kind="mergesort")
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks

def spearman_rho(x: np.ndarray, y: np.ndarray) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None

def eval_s02(rows: list[tuple[str, float, float]], seed: int) -> dict:
    by_d = defaultdict(list)
    for dt, ord_v, val in rows:
        by_d[dt].append((ord_v, val))
    dvals = {}
    pairs = 0
    for d_idx, dt in enumerate(sorted(by_d)):
        arr = [v for _, v in sorted(by_d[dt], key=lambda x: x[0])]
        if len(arr) < 8:
            continue
        a = np.asarray(arr, dtype=float)
        obs = spearman_rho(a[:-1], a[1:])
        if obs is None:
            continue
        rng_p = np.random.default_rng(seed + d_idx)
        nulls = []
        for _ in range(N_NULL):
            perm = rng_p.permutation(a)
            r0 = spearman_rho(perm[:-1], perm[1:])
            if r0 is not None:
                nulls.append(r0)
        if not nulls:
            continue
        dvals[dt] = obs - float(np.mean(nulls))
        pairs += len(arr) - 1
    vals = np.asarray([dvals[k] for k in sorted(dvals)], dtype=float)
    return {"dates": len(vals), "pairs": pairs, "mean_excess_rho": float(np.mean(vals))}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "pacific_coda_data.csv"
    assert sha256_file(p) == EXPECTED_SHA
    all30, num30 = [], []
    nonnum_count = 0
    gt25_count = 0
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for row_idx, r in enumerate(csv.DictReader(f)):
            dt = (r.get("date") or "").strip()
            icis30 = [v for k in range(1, 31) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            icis25 = [v for k in range(1, 26) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if len(icis30) > len(icis25):
                gt25_count += 1
            ord_v = pfloat(r.get("coda_number"))
            if ord_v is None:
                nonnum_count += 1
            if not dt or len(icis30) < 2:
                continue
            val = float(sum(icis30))
            if ord_v is None:
                all30.append((dt, float(row_idx), val))
            else:
                all30.append((dt, ord_v, val))
                num30.append((dt, ord_v, val))
    out = {
        "nonnumeric_coda_number_rows": nonnum_count,
        "rows_with_ici_beyond_25": gt25_count,
        "s02_ici30_all_rows": eval_s02(all30, SEED),
        "s02_ici30_numeric_id_only": eval_s02(num30, SEED),
    }
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
