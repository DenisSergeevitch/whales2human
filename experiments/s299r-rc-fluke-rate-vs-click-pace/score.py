#!/usr/bin/env python3
"""Score fluke-stroke rate vs regular search-click pace (ICI_med) in reliable S299R trains."""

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

SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SEED = 20261226
N_PERM = 10000
N_BOOT = 5000
SONAR_TYPES = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def day_id(ind: str) -> str:
    return ind[:-1] if ind and ind[-1].isalpha() else ind


def load_s299r(path: Path) -> list[dict]:
    seen = set()
    rows = []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = parse_float(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            rows.append({
                "ind": ind,
                "sfromtot": sft,
                "duration": parse_float(r.get("duration")),
                "label": (r.get("label") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(),
                "NS": parse_float(r.get("NS")) or 0.0,
                "depth_first": parse_float(r.get("depth_first")),
                "vspeed_mean": parse_float(r.get("vspeed_mean")),
                "fluken": parse_float(r.get("fluken")),
                "ClickN": parse_float(r.get("ClickN")),
                "ICI_med": parse_float(r.get("ICI_med")),
            })
    return rows


def avg_ranks(vals: list[float]) -> np.ndarray:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) < 10:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    if denom <= 1e-12:
        return None
    return float(np.dot(dx, dy) / denom)


def partial_ols(items: list[tuple[float, float, float, float]]) -> float | None:
    if len(items) < 10:
        return None
    arr = np.asarray(items, dtype=float)
    X = np.column_stack([np.ones(len(arr)), arr[:, 0], arr[:, 2] / 1000.0, np.abs(arr[:, 3])])
    y = np.log(arr[:, 1])
    xtx = X.T @ X
    if abs(float(np.linalg.det(xtx))) <= 1e-12:
        return None
    coef = np.linalg.solve(xtx, X.T @ y)
    val = float(coef[1])
    return val if math.isfinite(val) else None


def cluster_stats(day_vals: dict[str, list[float]], seed: int) -> dict:
    days = sorted(day_vals.keys())
    if not days:
        return {"days": 0, "whales": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.array([float(np.mean(day_vals[d])) for d in days], dtype=float)
    obs = float(np.mean(arr))
    n = len(arr)
    if n <= 16:
        ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
        p_day = float(ge / (1 << n))
    else:
        rng_p = np.random.default_rng(seed)
        signs = rng_p.choice([-1.0, 1.0], size=(N_PERM, n))
        p_day = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    rng_b = np.random.default_rng(seed)
    b_idx = rng_b.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {
        "days": n,
        "whales": int(sum(len(v) for v in day_vals.values())),
        "mean_stat": obs,
        "p_day": p_day,
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def evaluate_spec(rows: list[dict], spec: str, seed: int) -> dict:
    t_cut: dict[str, float] = {}
    for r in rows:
        ind = r["ind"]
        et = r["ExposureType"]
        is_cut = (et in SONAR_TYPES) or (spec == "G2" and (et == "NS" or r["NS"] > 0.0))
        if is_cut and (ind not in t_cut or r["sfromtot"] < t_cut[ind]):
            t_cut[ind] = r["sfromtot"]

    min_clicks = 6 if spec == "G4" else 5
    by_w: dict[str, list[tuple[float, float, float | None, float | None]]] = defaultdict(list)
    for r in rows:
        if r["ExposureType"] != "BP" or r["label"] != "RC":
            continue
        if r["sfromtot"] >= t_cut.get(r["ind"], float("inf")):
            continue
        cn, dur, icm, flk = r["ClickN"], r["duration"], r["ICI_med"], r["fluken"]
        if cn is None or dur is None or icm is None or flk is None:
            continue
        if cn < min_clicks or dur <= 0.0 or (cn / dur) > 5.0 or icm <= 0.0 or flk < 0.0:
            continue
        dep, vs = r["depth_first"], r["vspeed_mean"]
        if spec == "G1" and (dep is None or dep < 200.0):
            continue
        if spec == "G3" and (dep is None or vs is None):
            continue
        by_w[r["ind"]].append((flk / dur, icm, dep, vs))

    day_vals: dict[str, list[float]] = defaultdict(list)
    n_trains = 0
    for ind in sorted(by_w.keys()):
        items = by_w[ind]
        if spec == "G3":
            val = partial_ols([(sr, icm, dep, vs) for sr, icm, dep, vs in items if dep is not None and vs is not None])
        else:
            val = spearman_rho([x[0] for x in items], [x[1] for x in items])
        if val is not None:
            day_vals[day_id(ind)].append(val)
            n_trains += len(items)

    st = cluster_stats(day_vals, seed)
    st["trains"] = n_trains
    return st


def self_test() -> None:
    rng = np.random.default_rng(43)
    rows = []
    for wi in range(12):
        ind = f"sw16_{100 + wi}a"
        for k in range(30):
            sr = float(rng.uniform(0.05, 0.35))
            icm = 0.9 * math.exp(-1.5 * sr + float(rng.normal(0.0, 0.05)))
            rows.append({
                "ind": ind, "sfromtot": float(k * 60), "duration": 20.0, "label": "RC",
                "ExposureType": "BP", "NS": 0.0, "depth_first": 400.0, "vspeed_mean": 0.5,
                "fluken": sr * 20.0, "ClickN": 30.0, "ICI_med": icm,
            })
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_stat"] < -0.5 and res["p_day"] < 0.005, res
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

    csv_path = args.data_dir / "s299r_supplement.csv"
    got = sha256_file(csv_path)
    if got != SHA:
        raise ValueError(f"SHA256 mismatch: got {got}, expected {SHA}")

    rows = load_s299r(csv_path)
    specs = ["P1", "G1", "G2", "G3", "G4"]
    out: dict = {"seed": SEED, "dedup_rows": len(rows), "results": {}}
    for idx, spec in enumerate(specs):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)

    p1 = out["results"]["P1"]
    all_specs = [out["results"][s] for s in specs]
    if (
        p1["mean_stat"] is not None
        and p1["p_day"] is not None
        and p1["p_day"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["p_day"] is not None
            and x["p_day"] < 0.01
            and (x["mean_stat"] * p1["mean_stat"] > 0.0)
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
