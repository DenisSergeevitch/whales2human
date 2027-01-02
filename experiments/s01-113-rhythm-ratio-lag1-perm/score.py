#!/usr/bin/env python3
"""Score Fixed-type lag-1 rhythm-proportion persistence in Dominica 1+1+3 codas (S01) on reused S01."""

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

EXPECTED_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
SEED = 202612483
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


def load_s01(data_dir: Path) -> list[dict]:
    p = data_dir / "DominicaCodas.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch for DominicaCodas.csv")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
            if (r.get("CodaType") or "").strip() != "1+1+3":
                continue
            icis = [pfloat(r.get(f"ICI{k}")) for k in range(1, 5)]
            if any(v is None or v <= 0 for v in icis):
                continue
            nc, dur = pfloat(r.get("nClicks")), pfloat(r.get("Duration"))
            if nc is None or int(round(nc)) != 5 or dur is None or dur <= 0:
                continue
            ord_v = pfloat(r.get("codaNUM2018"))
            rows.append({
                "date": (r.get("Date") or "").strip().replace("-", "/"),
                "unit": (r.get("Unit") or "").strip(),
                "ord": ord_v if ord_v is not None else float(idx),
                "dur": dur,
                "val": math.log((icis[0] + icis[1]) / (icis[2] + icis[3])),
            })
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


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    min_n = 15 if spec == "G1" else 8
    by_k = defaultdict(list)
    for r in rows:
        if not r["date"]:
            continue
        if spec == "G3" and not (0.5 <= r["dur"] <= 2.0):
            continue
        if spec in ("G2", "G4") and (not r["unit"] or r["unit"].upper() == "UNK"):
            continue
        key = (r["unit"], r["date"]) if spec == "G2" else r["date"]
        by_k[key].append((r["ord"], r["val"]))
    dvals, n_items = {}, 0
    by_u = defaultdict(list)
    for d_idx, k in enumerate(sorted(by_k)):
        arr = by_k[k]
        if len(arr) < min_n:
            continue
        arr.sort(key=lambda x: x[0])
        xs = np.asarray([a[1] for a in arr], float)
        obs = spearman_rho(xs[:-1], xs[1:])
        if obs is None:
            continue
        rng_p = np.random.default_rng(SEED + 999 + d_idx)
        nulls = []
        for _ in range(200):
            px = rng_p.permutation(xs)
            pr = spearman_rho(px[:-1], px[1:])
            if pr is not None:
                nulls.append(pr)
        if nulls:
            exc = obs - float(np.mean(nulls))
            n_items += len(arr) - 1
            if spec == "G2":
                by_u[k[0]].append(exc)
            else:
                dvals[k] = exc
    if spec == "G2":
        dvals = {u: float(np.mean(vs)) for u, vs in by_u.items()}
    return unit_stats(dvals, n_items, seed)


def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(15):
            rows.append({"date": f"2015-01-{di+1:02d}", "unit": f"U{di}", "ord": float(k), "dur": 0.8 + 0.05 * k, "val": float(k)})
    res = evaluate_spec(rows, "P1", SEED)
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
    rows = load_s01(args.data_dir)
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
