#!/usr/bin/env python3
"""Score Post-buzz vs. pre-buzz reliable RC median click pace (ICI_med) in S299R on S299R (before first active sonar, day-clustered)."""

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
SONAR = {"CAS", "HPS", "MPS"}
SEED = 202612277
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def pf(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_s299r(csv_path: Path) -> list[dict]:
    seen = set()
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pf(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            rows.append({
                "ind": ind,
                "sfromtot": sft,
                "duration": pf(r.get("duration")),
                "label": (r.get("label") or "").strip(),
                "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(),
                "NS": (r.get("NS") or "").strip(),
                "depth_first": pf(r.get("depth_first")),
                "depth_last": pf(r.get("depth_last")),
                "pitch_first": pf(r.get("pitch_first")),
                "pitch_mean": pf(r.get("pitch_mean")),
                "vspeed_mean": pf(r.get("vspeed_mean")),
                "odba_rms": pf(r.get("odba_rms")),
                "fluken": pf(r.get("fluken")),
                "ClickN": pf(r.get("ClickN")),
                "ICI_first": pf(r.get("ICI_first")),
                "ICI_med": pf(r.get("ICI_med")),
                "rms1_25": pf(r.get("rms1_25")),
                "rms2_25": pf(r.get("rms2_25")),
            })
    rows.sort(key=lambda x: (x["ind"], x["sfromtot"]))
    return rows


def day_id(ind: str) -> str:
    return ind[:-1] if ind and ind[-1].isalpha() else ind


def avg_ranks(vals: list[float]) -> np.ndarray:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = np.zeros(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def spearman_rho(x: list[float], y: list[float], min_n: int = 10) -> float | None:
    if len(x) < min_n:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    denom = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / denom) if denom > 1e-12 else None


def partial_ols_beta1(x: list[float], y: list[float], z1: list[float], z2: list[float], min_n: int = 10) -> float | None:
    if len(x) < min_n:
        return None
    X = np.column_stack((np.ones(len(x)), np.asarray(x, float), np.asarray(z1, float), np.asarray(z2, float)))
    yv = np.asarray(y, float)
    if np.linalg.matrix_rank(X) < X.shape[1]:
        return None
    return float(np.linalg.lstsq(X, yv, rcond=None)[0][1])


def day_cluster_stats(whale_vals: dict[str, float], n_items: int, seed: int) -> dict:
    by_day: dict[str, list[float]] = defaultdict(list)
    for ind, v in whale_vals.items():
        by_day[day_id(ind)].append(v)
    days = sorted(by_day.keys())
    if not days:
        return {"days": 0, "whales": 0, "items": 0, "mean_stat": None, "p_day": None, "pos_days": 0, "ci95": [None, None]}
    arr = np.asarray([float(np.mean(by_day[d])) for d in days], dtype=float)
    n = len(arr)
    obs = float(np.mean(arr))
    ge = sum(
        1
        for bits in itertools.product((-1.0, 1.0), repeat=n)
        if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15
    )
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[idx], axis=1), [2.5, 97.5])
    return {
        "days": n,
        "whales": len(whale_vals),
        "items": n_items,
        "mean_stat": obs,
        "p_day": float(ge / (1 << n)),
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def cut_times(rows: list[dict]) -> tuple[dict[str, float], dict[str, float]]:
    t_sonar: dict[str, float] = {}
    t_ns: dict[str, float] = {}
    for r in rows:
        ind = r["ind"]
        if r["ExposureType"] in SONAR:
            if ind not in t_sonar or r["sfromtot"] < t_sonar[ind]:
                t_sonar[ind] = r["sfromtot"]
        if r["NS"] in ("1", "1.0", "TRUE", "True") or r["ExposureType"] == "NS":
            if ind not in t_ns or r["sfromtot"] < t_ns[ind]:
                t_ns[ind] = r["sfromtot"]
    return t_sonar, t_ns


def is_reliable_rc(r: dict) -> bool:
    cn, dur = r["ClickN"], r["duration"]
    return r["label"] == "RC" and cn is not None and dur is not None and cn >= 5.0 and dur > 0.0 and (cn / dur) <= 5.0


def is_valid_buzz(r: dict) -> bool:
    dur = r["duration"]
    return r["label"] == "BUZZ" and dur is not None and dur > 0.0


def evaluate_spec(rows: list[dict], spec: str, seed: int) -> dict:
    t_sonar, t_ns = cut_times(rows)
    max_gap = 30.0 if spec == "G3" else 60.0
    by_w: dict[str, list[float]] = defaultdict(list)
    for i in range(len(rows) - 2):
        r0, r1, r2 = rows[i], rows[i + 1], rows[i + 2]
        if not (r0["ind"] == r1["ind"] == r2["ind"]):
            continue
        if not (is_reliable_rc(r0) and is_valid_buzz(r1) and is_reliable_rc(r2)):
            continue
        if r0["nextLabel"] != "BUZZ":
            continue
        if not (r0["ExposureType"] == "BP" and r1["ExposureType"] == "BP" and r2["ExposureType"] == "BP"):
            continue
        ind = r0["ind"]
        if spec != "G4":
            cut = t_sonar.get(ind, float("inf"))
            if not (r0["sfromtot"] < cut and r1["sfromtot"] < cut and r2["sfromtot"] < cut):
                continue
        if spec == "G2":
            cn = t_ns.get(ind, float("inf"))
            if not (r0["sfromtot"] < cn and r1["sfromtot"] < cn and r2["sfromtot"] < cn):
                continue
        g1 = r1["sfromtot"] - (r0["sfromtot"] + r0["duration"])
        g2 = r2["sfromtot"] - (r1["sfromtot"] + r1["duration"])
        if g1 > max_gap or g2 > max_gap:
            continue
        if spec == "G1" and (r1["depth_first"] is None or r1["depth_first"] < 200.0):
            continue
        i0, i2 = r0["ICI_med"], r2["ICI_med"]
        if i0 is None or i2 is None or i0 <= 0.0 or i2 <= 0.0:
            continue
        by_w[ind].append(math.log(i2 / i0))
    wvals = {ind: float(np.mean(v)) for ind, v in by_w.items() if len(v) >= 5}
    return day_cluster_stats(wvals, sum(len(v) for ind, v in by_w.items() if ind in wvals), seed)


def self_test() -> None:
    rows = []
    for d in range(1, 13):
        ind = f"sw16_{d:03d}a"
        t = 0.0
        for _ in range(8):
            rows.append({"ind": ind, "sfromtot": t, "duration": 20.0, "label": "RC", "nextLabel": "BUZZ", "ExposureType": "BP", "NS": "0", "depth_first": 400.0, "ICI_med": 0.5, "ClickN": 30.0})
            rows.append({"ind": ind, "sfromtot": t + 22.0, "duration": 10.0, "label": "BUZZ", "nextLabel": "RC", "ExposureType": "BP", "NS": "0", "depth_first": 400.0, "ICI_med": 0.05, "ClickN": 50.0})
            rows.append({"ind": ind, "sfromtot": t + 34.0, "duration": 20.0, "label": "RC", "nextLabel": "RC", "ExposureType": "BP", "NS": "0", "depth_first": 400.0, "ICI_med": 0.75, "ClickN": 30.0})
            t += 100.0
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and abs(res["mean_stat"] - math.log(1.5)) < 1e-9 and res["p_day"] < 0.001, res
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
    out: dict = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(specs):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)

    p1 = out["results"]["P1"]
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G3", "G4")]
    if (
        p1["mean_stat"] is not None
        and p1["p_day"] is not None
        and p1["p_day"] < 0.01
        and all(
            x["mean_stat"] is not None
            and x["p_day"] is not None
            and x["p_day"] < 0.01
            and (x["mean_stat"] * p1["mean_stat"] > 0.0)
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
