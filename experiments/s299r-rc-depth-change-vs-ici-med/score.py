#!/usr/bin/env python3
"""Score s299r-rc-depth-change-vs-ici-med on deduplicated pre-sonar S299R grouped by deployment date."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SEED = 2026122906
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


def load_s299r(data_dir: Path) -> list[dict]:
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch for S299R")
    seen = set()
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sf = pfloat(r.get("sfromtot"))
            if not ind or sf is None:
                continue
            key = (ind, sf)
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "ind": ind,
                "sfromtot": sf,
                "label": (r.get("label") or "").strip(),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "dur": pfloat(r.get("duration")),
                "depth_first": pfloat(r.get("depth_first")),
                "depth_last": pfloat(r.get("depth_last")),
                "odba": pfloat(r.get("odba_rms")),
                "fluken": pfloat(r.get("fluken")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "rms2": pfloat(r.get("rms2_25")),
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


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None


def date_stats(ivals: dict[str, float], n_items: int, seed: int) -> dict:
    by_day: dict[str, list[float]] = defaultdict(list)
    for ind, v in ivals.items():
        by_day[ind[:-1]].append(v)
    if not by_day:
        return {"units": 0, "tags": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    d_means = [float(np.mean(by_day[d])) for d in sorted(by_day)]
    arr = np.asarray(d_means, dtype=float)
    n = len(arr)
    obs = float(np.mean(arr))
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
    p_val = float(ge / (1 << n))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[idx], axis=1), [2.5, 97.5])
    return {"units": n, "tags": len(ivals), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def evaluate_spec(rows: list[dict], spec: str, seed: int) -> dict:
    first_sonar: dict[str, float] = {}
    first_ship: dict[str, float] = {}
    for r in rows:
        ind, t, exp = r["ind"], r["sfromtot"], r["exp"]
        if exp in ("CAS", "HPS", "MPS"):
            if ind not in first_sonar or t < first_sonar[ind]:
                first_sonar[ind] = t
        if exp in ("CAS", "HPS", "MPS", "NS"):
            if ind not in first_ship or t < first_ship[ind]:
                first_ship[ind] = t

    by_i: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        if r["label"] != "RC" or r["exp"] != "BP":
            continue
        if spec != "G4" and r["sfromtot"] >= first_sonar.get(r["ind"], math.inf):
            continue
        if spec == "G2" and r["sfromtot"] >= first_ship.get(r["ind"], math.inf):
            continue
        if spec == "G1" and (r["depth_first"] is None or r["depth_first"] < 200.0):
            continue
        if spec == "G3" and r["state"] != "3":
            continue
        if r["label"] == "RC" and (r["clickn"] is None or r["clickn"] < 5 or r["dur"] is None or r["dur"] <= 0 or r["clickn"] / r["dur"] > 5.0):
            continue
        x = (r['depth_last'] - r['depth_first']) if (r['depth_last'] is not None and r['depth_first'] is not None) else None
        y = r['ici_med']
        if x is None or y is None:
            continue
        if not (True) or not (y > 0):
            continue
        by_i[r["ind"]].append((float(x), float(y)))

    ivals, n_items = {}, 0
    for ind in sorted(by_i):
        arr = by_i[ind]
        if len(arr) < 6:
            continue
        rho = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            ivals[ind] = rho
            n_items += len(arr)
    return date_stats(ivals, n_items, seed)


def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(10):
            v = 1.0 + 0.2 * k
            rows.append({
                "ind": f"sw16_{di:03d}a", "sfromtot": float(k * 100), "label": "RC",
                "exp": "BP", "state": "3", "dur": 10.0 + k, "depth_first": 300.0 + 10.0 * k,
                "depth_last": 310.0 + 20.0 * k, "odba": v, "fluken": (10.0 + k) * (0.2 + 0.05 * k),
                "clickn": (10.0 + k) * (1.0 + 0.1 * k), "ici_med": 0.4 + 0.05 * k,
                "zpeak0": 160.0 + 2.0 * k, "rms2": 80.0 + 1.5 * k,
            })
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 0.8 and res["p_val"] < 0.01, res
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
    rows = load_s299r(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)
    p1 = out["results"]["P1"]
    ok = (
        p1["mean_stat"] is not None and p1["units"] >= 6 and p1["p_val"] < 0.01
        and all(
            out["results"][s]["mean_stat"] is not None
            and out["results"][s]["units"] >= 6
            and out["results"][s]["p_val"] < 0.01
            and out["results"][s]["mean_stat"] * p1["mean_stat"] > 0
            for s in ("G1", "G2", "G3", "G4")
        )
    )
    out["verdict"] = "SUPPORTED" if ok else "NOT_SUPPORTED"
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
