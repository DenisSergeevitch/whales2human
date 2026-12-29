#!/usr/bin/env python3
"""Score Paired buzz vs. preceding regular-click peak level (zpeak0_buzz - zpeak0_rc) in S299R on reused S299R."""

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

EXPECTED_SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SEED = 202612325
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


def load_s299r(data_dir: Path) -> list[dict]:
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    got = sha256_file(p)
    if got != EXPECTED_SHA:
        raise ValueError(f"SHA256 mismatch for {p.name}: {got} != {EXPECTED_SHA}")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "ind": (r.get("ind") or "").strip(),
                "sfromtot": pfloat(r.get("sfromtot")),
                "dur": pfloat(r.get("duration")),
                "label": (r.get("label") or "").strip(),
                "pausedur": pfloat(r.get("pausedur")),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "depth_first": pfloat(r.get("depth_first")),
                "vspeed": pfloat(r.get("vspeed_mean")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_first": pfloat(r.get("ICI_first")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "rms1": pfloat(r.get("rms1_25")),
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


def unit_stats(ivals: dict[str, float], n_items: int, seed: int) -> dict:
    if not ivals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    keys = sorted(ivals.keys())
    arr = np.asarray([ivals[k] for k in keys], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def extract_vals(rows, spec):
    by_ind = defaultdict(list)
    for r in rows:
        by_ind[r["ind"]].append(r)
    out = []
    for ind, seq in sorted(by_ind.items()):
        seq.sort(key=lambda x: x["sfromtot"] if x["sfromtot"] is not None else -1.0)
        for i in range(1, len(seq)):
            p, c = seq[i - 1], seq[i]
            if p["label"] != "RC" or c["label"] != "BUZZ":
                continue
            if spec != "G1" and (p["exp"] != "BP" or c["exp"] != "BP"):
                continue
            if spec == "G2" and c["state"] != "3":
                continue
            if spec == "G3" and (c["depth_first"] is None or c["depth_first"] < 200.0):
                continue
            if spec == "G4" and (p["pausedur"] is None or p["pausedur"] > 5.0):
                continue
            if p["zpeak0"] is not None and c["zpeak0"] is not None:
                out.append((ind, c["zpeak0"] - p["zpeak0"]))
    return out


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    pts = extract_vals(rows, spec)
    by_i = defaultdict(list)
    for ind, v in pts:
        by_i[ind].append(v)
    ivals, n_items = {}, 0
    for ind in sorted(by_i):
        arr = by_i[ind]
        if len(arr) >= 6:
            ivals[ind] = float(np.mean(arr))
            n_items += len(arr)
    return unit_stats(ivals, n_items, seed)

def self_test() -> None:
    rows = []
    for wi in range(10):
        for k in range(10):
            rows.append({
                "ind": f"sw_{wi:02d}", "sfromtot": float(2 * k), "dur": 10.0 + k, "label": "RC",
                "pausedur": 2.0, "exp": "BP", "state": "3", "depth_first": 250.0 + 20.0 * k,
                "vspeed": 0.1 * k, "clickn": 40.0, "ici_first": 1.2, "ici_med": 0.6 + 0.05 * k,
                "zpeak0": 170.0, "rms1": 100.0, "rms2": 100.0 + 2.0 * k,
            })
            rows.append({
                "ind": f"sw_{wi:02d}", "sfromtot": float(2 * k + 1), "dur": 5.0 + 0.8 * k, "label": "BUZZ",
                "pausedur": 2.0, "exp": "BP", "state": "3", "depth_first": 260.0 + 20.0 * k,
                "vspeed": 0.1 * k, "clickn": 50.0, "ici_first": 0.02, "ici_med": 0.02,
                "zpeak0": 150.0, "rms1": 100.0, "rms2": 105.0,
            })
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and abs(res["mean_stat"]) > 0.1 and res["p_val"] < 0.01, res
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
