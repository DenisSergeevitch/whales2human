#!/usr/bin/env python3
"""Score s299r-focal-rc-ici-ratio-vs-depth-first on S299R pre-sonar supplement (focal-only P1, date-grouped exact sign-flip)."""

from __future__ import annotations
import argparse, csv, hashlib, itertools, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
LABEL_KIND = "RC"
DUR_MIN = 10.0
SEED = 20261229124
N_BOOT = 5000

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

def load_s299r(data_dir: Path) -> list[dict]:
    p = data_dir / "s299r_supplement.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch")
    seen = set()
    raw = []
    first_sonar = {}
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pfloat(r.get("sfromtot"))
            if not ind or sft is None:
                continue
            key = (ind, sft)
            if key in seen:
                continue
            seen.add(key)
            exp = (r.get("ExposureType") or "").strip().upper()
            if exp in ("CAS", "HPS", "MPS"):
                if ind not in first_sonar or sft < first_sonar[ind]:
                    first_sonar[ind] = sft
            raw.append((ind, sft, exp, r))
    rows = []
    for ind, sft, exp, r in raw:
        if exp != "BP":
            continue
        if ind in first_sonar and sft >= first_sonar[ind]:
            continue
        if (r.get("label") or "").strip().upper() != LABEL_KIND:
            continue
        focal = (r.get("Focal") or "").strip().upper() == "TRUE"
        rows.append({
            "date": ind[:-1],
            "ind": ind,
            "focal": focal,
            "dur": pfloat(r.get("duration")),
            "pausedur": pfloat(r.get("pausedur")),
            "depth_first": pfloat(r.get("depth_first")),
            "pitch_first": pfloat(r.get("pitch_first")),
            "pitch_mean": pfloat(r.get("pitch_mean")),
            "vspeed": pfloat(r.get("vspeed_mean")),
            "odba": pfloat(r.get("odba_rms")),
            "clickn": pfloat(r.get("ClickN")),
            "ici_first": pfloat(r.get("ICI_first")),
            "ici_med": pfloat(r.get("ICI_med")),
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
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks

def spearman_rho(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None

def unit_stats(dvals: dict[str, float], n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray([dvals[k] for k in sorted(dvals)], dtype=float)
    n = len(arr)
    obs = float(np.mean(arr))
    if n <= 16:
        cnt = 0
        total = 1 << n
        for signs in itertools.product((-1.0, 1.0), repeat=n):
            m = sum(s * v for s, v in zip(signs, arr)) / n
            if abs(m) >= abs(obs) - 1e-15:
                cnt += 1
        p_val = float(cnt / total)
    else:
        rng = np.random.default_rng(seed)
        signs = rng.choice([-1.0, 1.0], size=(10000, n))
        p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / 10001)
    rng = np.random.default_rng(seed + 7)
    b_idx = rng.integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": n, "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}

def extract_xy(r):
    x = r['depth_first']
    y = math.log(r['ici_first'] / r['ici_med']) if (r['ici_first'] is not None and r['ici_med'] is not None and r['ici_first'] > 0 and r['ici_med'] > 0) else None
    if x is None or y is None:
        return None
    if not (x > 0) or not (True):
        return None
    return (x, y)

def evaluate_spec(rows, spec: str, seed: int) -> dict:
    by_d = defaultdict(list)
    for r in rows:
        if spec != "G1" and not r["focal"]:
            continue
        if spec == "G2" and (r["depth_first"] is None or r["depth_first"] < 300.0):
            continue
        if spec == "G3" and (r["depth_first"] is None or r["depth_first"] >= 300.0):
            continue
        if spec == "G4" and (r["dur"] is None or r["dur"] < DUR_MIN):
            continue
        xy = extract_xy(r)
        if xy is not None:
            by_d[r["date"]].append(xy)
    dvals = {}
    n_items = 0
    for d, arr in by_d.items():
        if len(arr) < 6:
            continue
        rho = spearman_rho([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            dvals[d] = rho
            n_items += len(arr)
    return unit_stats(dvals, n_items, seed)

def run_self_test():
    syn = []
    for d in range(8):
        for i in range(10):
            syn.append({
                "date": f"sw09_{d:03d}", "ind": f"sw09_{d:03d}a", "focal": True,
                "dur": 20.0 + i, "pausedur": 5.0 + i, "depth_first": 200.0 + 30.0 * i,
                "pitch_first": -20.0 + 5.0 * i, "pitch_mean": -10.0 + 3.0 * i,
                "vspeed": -1.0 + 0.3 * i, "odba": 0.1 + 0.05 * i, "clickn": 10.0 + 2.0 * i,
                "ici_first": 0.4 + 0.05 * i, "ici_med": 0.5 + 0.05 * i,
                "rms1": 90.0 + i, "rms2": 95.0 + 2.0 * i,
            })
    s = evaluate_spec(syn, "P1", 1)
    assert s["units"] == 8 and abs(s["mean_stat"] - 1.0) < 1e-12
    print("SELF_TEST_PASS")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    rows = load_s299r(args.data_dir)
    res = {s: evaluate_spec(rows, s, SEED + i * 101) for i, s in enumerate(["P1", "G1", "G2", "G3", "G4"])}
    p1 = res["P1"]
    ok = (
        p1["units"] >= 6 and p1["mean_stat"] is not None and p1["p_val"] < 0.01
        and all(
            res[g]["units"] >= 6 and res[g]["mean_stat"] is not None
            and res[g]["p_val"] < 0.01 and (res[g]["mean_stat"] * p1["mean_stat"] > 0)
            for g in ["G1", "G2", "G3", "G4"]
        )
    )
    out = {"verdict": "SUPPORTED" if ok else "NOT_SUPPORTED", "specs": res}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
