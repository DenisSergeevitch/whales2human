#!/usr/bin/env python3
"""Score opening vs median ICI inside a priori reliable S299R regular click trains before first sonar."""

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
            if not ind or sft is None:
                continue
            key = (ind, sft)
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "ind": ind,
                "sfromtot": sft,
                "duration": parse_float(r.get("duration")),
                "label": (r.get("label") or "").strip(),
                "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(),
                "NS": parse_float(r.get("NS")) or 0.0,
                "depth_first": parse_float(r.get("depth_first")),
                "ClickN": parse_float(r.get("ClickN")),
                "ICI_first": parse_float(r.get("ICI_first")),
                "ICI_med": parse_float(r.get("ICI_med")),
            })
    return rows


def cluster_stats(day_vals: dict[str, list[float]], seed: int) -> dict:
    days = sorted(day_vals.keys())
    if not days:
        return {"days": 0, "whales": 0, "mean_d": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.array([float(np.mean(day_vals[d])) for d in days], dtype=float)
    obs = float(np.mean(arr))
    n = len(arr)
    if n <= 16:
        total = 1 << n
        ge = 0
        for bits in itertools.product((-1.0, 1.0), repeat=n):
            m = sum(b * x for b, x in zip(bits, arr)) / n
            if abs(m) >= abs(obs) - 1e-15:
                ge += 1
        p_day = float(ge / total)
    else:
        rng_p = np.random.default_rng(seed)
        signs = rng_p.choice([-1.0, 1.0], size=(N_PERM, n))
        perm_means = np.mean(signs * arr[None, :], axis=1)
        p_day = float((1 + int(np.sum(np.abs(perm_means) >= abs(obs) - 1e-15))) / (N_PERM + 1))

    rng_b = np.random.default_rng(seed)
    b_idx = rng_b.integers(0, n, size=(N_BOOT, n))
    b_means = np.mean(arr[b_idx], axis=1)
    lo, hi = np.percentile(b_means, [2.5, 97.5])
    return {
        "days": n,
        "whales": int(sum(len(v) for v in day_vals.values())),
        "mean_d": obs,
        "p_day": p_day,
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def evaluate_spec(rows: list[dict], spec: str, seed: int) -> dict:
    t_cut: dict[str, float] = {}
    for r in rows:
        ind = r["ind"]
        et = r["ExposureType"]
        is_cut = (et in SONAR_TYPES) or (spec == "G3" and (et == "NS" or r["NS"] > 0.0))
        if is_cut:
            if ind not in t_cut or r["sfromtot"] < t_cut[ind]:
                t_cut[ind] = r["sfromtot"]

    min_clicks = 6 if spec == "G4" else 5
    by_whale: dict[str, list[tuple[float, str]]] = defaultdict(list)
    for r in rows:
        ind = r["ind"]
        if r["ExposureType"] != "BP":
            continue
        if r["sfromtot"] >= t_cut.get(ind, float("inf")):
            continue
        if r["label"] != "RC":
            continue
        cn, dur, icf, icm = r["ClickN"], r["duration"], r["ICI_first"], r["ICI_med"]
        if cn is None or dur is None or icf is None or icm is None:
            continue
        if cn < min_clicks or dur <= 0.0 or (cn / dur) > 5.0:
            continue
        if icf <= 0.0 or icm <= 0.0:
            continue
        if spec == "G2" and (r["depth_first"] is None or r["depth_first"] < 200.0):
            continue
        by_whale[ind].append((math.log(icm / icf), r["nextLabel"]))

    day_vals: dict[str, list[float]] = defaultdict(list)
    n_trains = 0
    for ind in sorted(by_whale.keys()):
        items = by_whale[ind]
        if spec == "G1":
            buzz_d = [d for d, nl in items if nl == "BUZZ"]
            rc_d = [d for d, nl in items if nl == "RC"]
            if len(buzz_d) >= 3 and len(rc_d) >= 3:
                day_vals[day_id(ind)].append(float(np.mean(buzz_d) - np.mean(rc_d)))
                n_trains += len(buzz_d) + len(rc_d)
        else:
            if len(items) >= 5:
                day_vals[day_id(ind)].append(float(np.mean([d for d, _ in items])))
                n_trains += len(items)

    st = cluster_stats(day_vals, seed)
    st["trains"] = n_trains
    return st


def self_test() -> None:
    rng = np.random.default_rng(13)
    rows = []
    for wi in range(12):
        ind = f"sw16_{100 + wi}a"
        for k in range(30):
            icf = 0.80
            icm = icf * math.exp(-0.20 + float(rng.normal(0.0, 0.05)))
            rows.append({
                "ind": ind, "sfromtot": float(k * 60), "duration": 20.0, "label": "RC",
                "nextLabel": "BUZZ" if k % 2 == 0 else "RC", "ExposureType": "BP", "NS": 0.0,
                "depth_first": 350.0, "ClickN": 30.0, "ICI_first": icf, "ICI_med": icm,
            })
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_d"] < -0.15 and res["p_day"] < 0.005, res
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
    gate = [out["results"][s] for s in ("P1", "G2", "G3", "G4")]
    if (
        p1["mean_d"] is not None
        and p1["p_day"] is not None
        and p1["p_day"] < 0.01
        and all(
            x["mean_d"] is not None
            and x["p_day"] is not None
            and x["p_day"] < 0.01
            and (x["mean_d"] * p1["mean_d"] > 0.0)
            for x in gate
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
