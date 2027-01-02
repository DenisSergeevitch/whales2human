#!/usr/bin/env python3
"""Score Within-whale sonar exposure vs. baseline regular-click pace (ICI_med) in S299R on reused S299R."""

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
SEED = 202612391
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
                "label": (r.get("label") or "").strip(),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "depth_first": pfloat(r.get("depth_first")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "odba": pfloat(r.get("odba_rms")),
                "dur": pfloat(r.get("duration")),
            })
    return rows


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


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    by_i = defaultdict(lambda: {"E": [], "B": []})
    for r in rows:
        if r["label"] != "RC":
            continue
        if spec == "G1" and r["state"] != "3":
            continue
        if spec == "G2" and (r["depth_first"] is None or r["depth_first"] < 200.0):
            continue
        if spec == "G3" and (r["clickn"] is None or r["clickn"] < 20.0):
            continue
        exp = r["exp"]
        if exp == "BP":
            grp = "B"
        elif spec == "G4":
            if exp in ("CAS", "MPS", "HPS"):
                grp = "E"
            else:
                continue
        elif exp:
            grp = "E"
        else:
            continue
        val = r["ici_med"]
        if val is not None and (val > 0):
            by_i[r["ind"]][grp].append(val)
    ivals, n_items = {}, 0
    for ind in sorted(by_i):
        ve, vb = by_i[ind]["E"], by_i[ind]["B"]
        if len(ve) >= 3 and len(vb) >= 3:
            ivals[ind] = math.log(float(np.median(ve)) / float(np.median(vb)))
            n_items += len(ve) + len(vb)
    return unit_stats(ivals, n_items, seed)


def self_test() -> None:
    rows = []
    for wi in range(10):
        for _ in range(4):
            rows.append({"ind": f"sw_{wi:02d}", "label": "RC", "exp": "CAS", "state": "3", "depth_first": 300.0, "clickn": 50.0, "ici_med": 1.2, "zpeak0": 175.0, "odba": 0.4, "dur": 20.0})
            rows.append({"ind": f"sw_{wi:02d}", "label": "RC", "exp": "BP", "state": "3", "depth_first": 300.0, "clickn": 50.0, "ici_med": 0.7, "zpeak0": 160.0, "odba": 0.2, "dur": 10.0})
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 0.3 and res["p_val"] < 0.01, res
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
