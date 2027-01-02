#!/usr/bin/env python3
"""Score s02-6click-edge-vs-interior-ratio on S02 Pacific coda catalogue."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"REG", "SH", "FP", "P1", "P2", "SL", "SP"}  # Frozen subset (matches REG, SH, FP in S02)
SEVEN_CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}  # All 7 actual S02 named clans
SEED = 2026122911
N_PERM = 10000
N_BOOT = 5000

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20): h.update(c)
    return h.hexdigest()

def pfloat(s):
    if s is None: return None
    s = s.strip()
    if not s or s.upper() in ("NA", "NAN"): return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None

def load_s02(data_dir: Path) -> list[dict]:
    p = data_dir / "pacific_coda_data.csv"
    if sha256_file(p) != EXPECTED_SHA: raise ValueError("SHA256 mismatch")
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            clan, dt, loc = (r.get("clan_name") or "").strip(), (r.get("date") or "").strip(), (r.get("loc") or "").strip()
            if clan not in CLANS or not dt or len(dt) < 8: continue
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 31) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "loc": loc, "clan": clan, "icis": icis})
    assert len(rows) > 0
    return rows

def avg_ranks(vals: np.ndarray) -> np.ndarray:
    n = len(vals); order = np.argsort(vals, kind="mergesort"); ranks = np.zeros(n, dtype=float); i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]: j += 1
        ranks[order[i:j+1]] = 0.5 * (i + j) + 1.0; i = j + 1
    return ranks

def spearman_rho(x, y):
    if len(x) < 6: return None
    rx, ry = avg_ranks(np.asarray(x, float)), avg_ranks(np.asarray(y, float))
    dx, dy = rx - np.mean(rx), ry - np.mean(ry)
    d = float(np.sqrt(np.dot(dx, dx) * np.dot(dy, dy)))
    return float(np.dot(dx, dy) / d) if d > 1e-12 else None

def coda_stat(icis):
    if len(icis) != 5:
        return None
    return math.log(((icis[0] + icis[4]) / 2.0) / ((icis[1] + icis[2] + icis[3]) / 3.0))

def unit_stats(dvals: dict[str, float], n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    arr = np.asarray([dvals[k] for k in sorted(dvals)], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}

def evaluate_spec(rows, spec: str, seed: int) -> dict:
    min_n = 20 if spec == "G1" else 6
    by_k = defaultdict(list)
    for r in rows:
        if spec == "G3" and r["clan"] != "REG": continue
        if spec == "G4" and r["clan"] != "SH": continue
        if spec == "G2" and not r["loc"]: continue
        v = coda_stat(r["icis"])
        if v is not None:
            key = (r["loc"], r["date"]) if spec == "G2" else r["date"]
            by_k[key].append(v)
    dvals, n_items = {}, 0
    by_l = defaultdict(list)
    for k in sorted(by_k):
        arr = by_k[k]
        if len(arr) < min_n: continue
        stat = float(np.mean(arr))
        if stat is not None:
            n_items += len(arr)
            if spec == "G2": by_l[k[0]].append(stat)
            else: dvals[k] = stat
    if spec == "G2":
        dvals = {loc: float(np.mean(vs)) for loc, vs in by_l.items()}
    return unit_stats(dvals, n_items, seed)

def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(10):
            icis = [0.25 + 0.05 * k, 0.12, 0.12, 0.12, 0.45 + 0.10 * k] if "s02-6click-edge-vs-interior-ratio".startswith("s02-6click") else ([0.20, 0.15, 0.45] if "s02-6click-edge-vs-interior-ratio".startswith("s02-4click") else [0.20 + 0.05 * k, 0.12, 0.12, 0.45 + 0.12 * k])
            rows.append({"date": f"2010-01-{di+1:02d}", "loc": f"L{di}", "clan": "REG", "icis": icis})
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None, res
    print("SELF_TEST_PASS")

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path); ap.add_argument("--json-out", type=Path); ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test: self_test(); return 0
    rows = load_s02(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(rows, spec, SEED + idx * 100)
    p1 = out["results"]["P1"]
    ok = p1["mean_stat"] is not None and p1["units"] >= 6 and p1["p_val"] < 0.01 and all(
        out["results"][s]["mean_stat"] is not None and out["results"][s]["units"] >= 6 and out["results"][s]["p_val"] < 0.01 and out["results"][s]["mean_stat"] * p1["mean_stat"] > 0
        for s in ("G1", "G2", "G3", "G4")
    )
    out["verdict"] = "SUPPORTED" if ok else "NOT_SUPPORTED"
    global CLANS
    _orig_clans = CLANS
    CLANS = SEVEN_CLANS
    rows7 = load_s02(args.data_dir)
    CLANS = _orig_clans
    out["seven_clan_recount"] = {s: evaluate_spec(rows7, s, SEED + i * 100) for i, s in enumerate(["P1", "G1", "G2", "G3", "G4"])}
    if args.json_out: args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__": sys.exit(main())
