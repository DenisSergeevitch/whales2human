#!/usr/bin/env python3
"""Score Same-caller vs. cross-caller lag-1 closing-interval (ICI_last) persistence in S19A on reused S19A (one-view-per-date)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED = 202612425
N_PERM = 10000
N_BOOT = 5000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


_HEB_MONTH = {"\u05de\u05e8\u05e5": "03", "\u05de\u05d0\u05d9": "05"}


def norm_s19a_date(s: str) -> str:
    s = (s or "").strip().replace("/", "-")
    if not s:
        return ""
    parts = s.split("-")
    if len(parts) == 3:
        d, m, y = parts[0].zfill(2), _HEB_MONTH.get(parts[1], parts[1]).zfill(2), parts[2]
        out = f"{d}-{m}-{y}"
        assert "\u05de\u05e8\u05e5" not in out and "\u05de\u05d0\u05d9" not in out
        return out
    return s


def pfloat(s: str | None) -> float | None:
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() == "NA":
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def load_pairs(data_dir: Path) -> list[dict]:
    p = data_dir / "S19A.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch for S19A.csv")
    raw, dtc = [], defaultdict(Counter)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt, tag = norm_s19a_date(r.get("Date") or ""), (r.get("Tag") or "").strip()
            if not dt or not tag:
                continue
            dtc[dt][tag] += 1
            icis = [v for k in range(1, 41) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            n_int = int(round(nc)) if nc is not None else 0
            dur = pfloat(r.get("Duration"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "bout": (r.get("Bout") or "").strip(), "whale": (r.get("Whale") or "").strip(),
                "t0": pfloat(r.get("TsTo")), "dur": dur,
                "nclicks": float(n_int) if n_int >= 3 else None,
                "n_int": n_int,
                "mean_ici": (dur / (n_int - 1)) if (dur and dur > 0 and n_int >= 3) else None,
                "ici1": icis[0] if icis else None,
                "ici_last": icis[-1] if (icis and n_int >= 2 and len(icis) == n_int - 1) else None,
                "focal": int(round(foc)) if foc is not None else -1,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    by_rb = defaultdict(list)
    for row in raw:
        if row["tag"] == best_tag[row["date"]] and row["rec"] and row["bout"] and row["whale"] and row["t0"] is not None and row["dur"] is not None and row["dur"] > 0:
            by_rb[(row["date"], row["rec"], row["bout"])].append(row)
    pairs = []
    for (dt, rec, bout), seq in sorted(by_rb.items()):
        seq.sort(key=lambda x: x["t0"])
        for i in range(1, len(seq)):
            p_c, c_c = seq[i - 1], seq[i]
            pairs.append({
                "date": dt, "rec": rec,
                "same": p_c["whale"] == c_c["whale"],
                "gap": c_c["t0"] - (p_c["t0"] + p_c["dur"]),
                "prev": p_c, "cur": c_c,
            })
    return pairs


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


def unit_stats(dvals: dict[str, float], n_items: int, seed: int) -> dict:
    if not dvals:
        return {"units": 0, "items": 0, "mean_stat": None, "p_val": None, "pos_units": 0, "ci95": [None, None]}
    keys = sorted(dvals.keys())
    arr = np.asarray([dvals[k] for k in keys], dtype=float)
    obs = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_PERM, len(arr)))
    p_val = float((1 + int(np.sum(np.abs(np.mean(signs * arr[None, :], axis=1)) >= abs(obs) - 1e-15))) / (N_PERM + 1))
    b_idx = rng.integers(0, len(arr), size=(N_BOOT, len(arr)))
    lo, hi = np.percentile(np.mean(arr[b_idx], axis=1), [2.5, 97.5])
    return {"units": len(arr), "items": n_items, "mean_stat": obs, "p_val": p_val, "pos_units": int(np.sum(arr > 0.0)), "ci95": [float(lo), float(hi)]}


def evaluate_spec(pairs, spec: str, seed: int) -> dict:
    max_gap = 2.0 if spec == "G1" else 5.0
    by_d = defaultdict(lambda: {"same": [], "cross": []})
    for pr in pairs:
        if not (0.0 < pr["gap"] <= max_gap):
            continue
        if spec == "G2" and pr["rec"] == "sw061b00":
            continue
        if spec == "G3" and pr["cur"]["focal"] != 1:
            continue
        if spec == "G4" and (pr["prev"]["n_int"] < 4 or pr["cur"]["n_int"] < 4):
            continue
        x, y = pr["prev"]["ici_last"], pr["cur"]["ici_last"]
        if x is not None and y is not None:
            by_d[pr["date"]]["same" if pr["same"] else "cross"].append((x, y))
    dvals, n_items = {}, 0
    for dt in sorted(by_d):
        ps, pc = by_d[dt]["same"], by_d[dt]["cross"]
        if len(ps) < 6 or len(pc) < 6:
            continue
        rs = spearman_rho([a[0] for a in ps], [a[1] for a in ps])
        rc = spearman_rho([a[0] for a in pc], [a[1] for a in pc])
        if rs is not None and rc is not None:
            dvals[dt] = rs - rc
            n_items += len(ps) + len(pc)
    return unit_stats(dvals, n_items, seed)


def self_test() -> None:
    pairs = []
    for di in range(10):
        for k in range(10):
            v = 0.5 + 0.1 * k
            c1 = {"dur": v, "nclicks": 4.0 + k, "n_int": 4 + k, "mean_ici": v / 4, "ici1": 0.1 + 0.02 * k, "ici_last": 0.1 + 0.02 * k, "focal": 1}
            c2 = {"dur": 1.5 - 0.1 * k, "nclicks": 14.0 - k, "n_int": 14 - k, "mean_ici": (1.5 - 0.1 * k) / 4, "ici1": 0.3 - 0.02 * k, "ici_last": 0.3 - 0.02 * k, "focal": 1}
            pairs.append({"date": f"2015-03-{di+1:02d}", "rec": "r1", "same": True, "gap": 1.0, "prev": c1, "cur": c1})
            pairs.append({"date": f"2015-03-{di+1:02d}", "rec": "r1", "same": False, "gap": 1.0, "prev": c1, "cur": c2})
    res = evaluate_spec(pairs, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 1.5 and res["p_val"] < 0.01, res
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
    pairs = load_pairs(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(pairs, spec, SEED + idx * 100)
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
