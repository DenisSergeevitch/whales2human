#!/usr/bin/env python3
"""Score Within-whale post-buzz pause duration vs. next RC opening interval in S299R on reused S299R."""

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
SEED = 202612365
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
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch for S299R")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "ind": (r.get("ind") or "").strip(),
                "sfromtot": pfloat(r.get("sfromtot")),
                "label": (r.get("label") or "").strip(),
                "next_label": (r.get("nextLabel") or "").strip(),
                "dur": pfloat(r.get("duration")),
                "pausedur": pfloat(r.get("pausedur")),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "depth_first": pfloat(r.get("depth_first")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_first": pfloat(r.get("ICI_first")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "rms1": pfloat(r.get("rms1_25")),
                "seastate": pfloat(r.get("SeaState")),
            })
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
    by_i = defaultdict(list)
    for r in rows:
        by_i[r["ind"]].append(r)
    out = []
    for ind, seq in sorted(by_i.items()):
        seq.sort(key=lambda x: x["sfromtot"] if x["sfromtot"] is not None else -1.0)
        for i in range(1, len(seq)):
            p, c = seq[i - 1], seq[i]
            if p["label"] != "BUZZ" or c["label"] != "RC" or p.get("next_label") != "RC":
                continue
            if p["sfromtot"] is None or c["sfromtot"] is None or p.get("dur") is None or p["pausedur"] is None:
                continue
            if abs((p["sfromtot"] + p["dur"] + p["pausedur"]) - c["sfromtot"]) > 1.0:
                continue
            if spec != "G1" and (p["exp"] != "BP" or c["exp"] != "BP"):
                continue
            if spec == "G2" and c["state"] != "3":
                continue
            if spec == "G3" and (c["depth_first"] is None or c["depth_first"] < 200.0):
                continue
            if p["pausedur"] is None or p["pausedur"] <= 0:
                continue
            if spec == "G4" and p["pausedur"] > 60.0:
                continue
            if c["ici_first"] is not None and c["ici_first"] > 0:
                out.append((ind, p["pausedur"], c["ici_first"]))
    return out


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    pts = extract_vals(rows, spec)
    by_i = defaultdict(list)
    for ind, x, y in pts:
        by_i[ind].append((x, y))
    ivals, n_items = {}, 0
    for ind in sorted(by_i):
        arr = by_i[ind]
        if len(arr) < 6:
            continue
        rho = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            ivals[ind] = rho
            n_items += len(arr)
    return unit_stats(ivals, n_items, seed)


def self_test() -> None:
    rows = []
    for wi in range(10):
        t_cur = 0.0
        for k in range(10):
            pd = 3.0 + 1.5 * k
            rows.append({
                "ind": f"sw_{wi:02d}", "sfromtot": t_cur, "label": "BUZZ", "next_label": "RC", "dur": 5.0,
                "pausedur": pd, "exp": "BP", "state": "3", "depth_first": 300.0,
                "clickn": 50.0, "ici_first": 0.02, "ici_med": 0.02,
                "zpeak0": 150.0, "rms1": 90.0, "seastate": 1.0 + 0.3 * k,
            })
            t_cur += 5.0 + pd
            rows.append({
                "ind": f"sw_{wi:02d}", "sfromtot": t_cur, "label": "RC", "next_label": "BUZZ", "dur": 10.0,
                "pausedur": 2.0, "exp": "BP", "state": "3", "depth_first": 300.0,
                "clickn": 40.0, "ici_first": 0.5 + 0.08 * k, "ici_med": 0.5 + 0.08 * k,
                "zpeak0": 160.0 + 2.0 * k, "rms1": 90.0 + 1.5 * k, "seastate": 1.0 + 0.3 * k,
            })
            t_cur += 12.0
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 0.5 and res["p_val"] < 0.01, res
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
