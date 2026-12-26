#!/usr/bin/env python3
"""Score paired vertical-speed shift during foraging buzzes vs preceding reliable RC trains on S299R."""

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
                "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(),
                "NS": parse_float(r.get("NS")) or 0.0,
                "depth_first": parse_float(r.get("depth_first")),
                "vspeed_mean": parse_float(r.get("vspeed_mean")),
                "pitch_mean": parse_float(r.get("pitch_mean")),
                "ClickN": parse_float(r.get("ClickN")),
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
        ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, arr)) / n) >= abs(obs) - 1e-15)
        p_day = float(ge / total)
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
        "mean_d": obs,
        "p_day": p_day,
        "pos_days": int(np.sum(arr > 0.0)),
        "ci95": [float(lo), float(hi)],
    }


def evaluate_spec(rows: list[dict], spec: str, seed: int) -> dict:
    t_cut: dict[str, float] = {}
    if spec != "G4":
        for r in rows:
            ind = r["ind"]
            et = r["ExposureType"]
            is_cut = (et in SONAR_TYPES) or (spec == "G2" and (et == "NS" or r["NS"] > 0.0))
            if is_cut and (ind not in t_cut or r["sfromtot"] < t_cut[ind]):
                t_cut[ind] = r["sfromtot"]

    by_w: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_w[r["ind"]].append(r)

    day_vals: dict[str, list[float]] = defaultdict(list)
    raw_buzz_day: dict[str, list[float]] = defaultdict(list)
    total_pairs = 0
    for ind in sorted(by_w.keys()):
        seq = sorted(by_w[ind], key=lambda x: x["sfromtot"])
        cut = t_cut.get(ind, float("inf"))
        diffs = []
        raw_bz = []
        for i in range(len(seq) - 1):
            r0, r1 = seq[i], seq[i + 1]
            if r0["ExposureType"] != "BP" or r1["ExposureType"] != "BP":
                continue
            if spec != "G4" and (r0["sfromtot"] >= cut or r1["sfromtot"] >= cut):
                continue
            if r0["label"] != "RC" or r0["nextLabel"] != "BUZZ" or r1["label"] != "BUZZ":
                continue
            cn0, dur0, dur1 = r0["ClickN"], r0["duration"], r1["duration"]
            if cn0 is None or dur0 is None or dur1 is None or cn0 < 5 or dur0 <= 0.0 or dur1 <= 0.0 or (cn0 / dur0) > 5.0:
                continue
            if r1["sfromtot"] - (r0["sfromtot"] + dur0) > 60.0:
                continue
            if spec == "G1" and (r1["depth_first"] is None or r1["depth_first"] < 200.0):
                continue
            if spec == "G3":
                p0, p1 = r0["pitch_mean"], r1["pitch_mean"]
                if p0 is None or p1 is None:
                    continue
                diffs.append(p1 - p0)
            else:
                v0, v1 = r0["vspeed_mean"], r1["vspeed_mean"]
                if v0 is None or v1 is None:
                    continue
                diffs.append(v1 - v0)
                raw_bz.append(v1)
        if len(diffs) >= 5:
            day_vals[day_id(ind)].append(float(np.mean(diffs)))
            if raw_bz:
                raw_buzz_day[day_id(ind)].append(float(np.mean(raw_bz)))
            total_pairs += len(diffs)

    st = cluster_stats(day_vals, seed)
    st["pairs"] = total_pairs
    if spec == "P1" and raw_buzz_day:
        st["raw_buzz_vspeed_mean"] = float(np.mean([float(np.mean(v)) for v in raw_buzz_day.values()]))
    return st


def self_test() -> None:
    rng = np.random.default_rng(23)
    rows = []
    for wi in range(12):
        ind = f"sw16_{100 + wi}a"
        t = 0.0
        for _ in range(15):
            v_rc = 0.50
            v_bz = v_rc - 0.30 + float(rng.normal(0.0, 0.05))
            rows.append({
                "ind": ind, "sfromtot": t, "duration": 20.0, "label": "RC", "nextLabel": "BUZZ",
                "ExposureType": "BP", "NS": 0.0, "depth_first": 400.0, "vspeed_mean": v_rc, "pitch_mean": -0.4, "ClickN": 30.0,
            })
            rows.append({
                "ind": ind, "sfromtot": t + 21.0, "duration": 10.0, "label": "BUZZ", "nextLabel": "RC",
                "ExposureType": "BP", "NS": 0.0, "depth_first": 410.0, "vspeed_mean": v_bz, "pitch_mean": -0.1, "ClickN": 50.0,
            })
            t += 60.0
    res = evaluate_spec(rows, "P1", SEED)
    assert res["days"] == 12 and res["mean_d"] < -0.20 and res["p_day"] < 0.005, res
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
    gate = [out["results"][s] for s in ("P1", "G1", "G2", "G4")]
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
