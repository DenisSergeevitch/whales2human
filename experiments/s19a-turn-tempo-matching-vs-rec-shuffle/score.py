#!/usr/bin/env python3
"""Score Turn-level mean-ICI matching between partner and recipient vs. within-REC shuffle in S19A on reused S19A (one-view-per-date)."""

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
SEED = 202612355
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


def load_s19a_turns(data_dir: Path) -> list[dict]:
    p = data_dir / "S19A.csv"
    if sha256_file(p) != EXPECTED_SHA:
        raise ValueError("SHA256 mismatch for S19A.csv")
    raw = []
    dtc = defaultdict(Counter)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt, tag = norm_s19a_date(r.get("Date") or ""), (r.get("Tag") or "").strip()
            if not dt or not tag:
                continue
            dtc[dt][tag] += 1
            icis = [v for k in range(1, 41) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "bout": (r.get("Bout") or "").strip(), "whale": (r.get("Whale") or "").strip(),
                "t0": pfloat(r.get("TsTo")), "dur": pfloat(r.get("Duration")),
                "nclicks": int(round(nc)) if nc is not None else 0,
                "focal": int(round(foc)) if foc is not None else -1,
                "ctype": (r.get("guy_coda_type") or "").strip(),
                "dt_ctype": (r.get("decision_tree_coda_type") or "").strip(),
                "ici_last": icis[-1] if icis else None,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    by_rb = defaultdict(list)
    for row in raw:
        if row["tag"] == best_tag[row["date"]] and row["rec"] and row["bout"] and row["whale"] and row["t0"] is not None and row["dur"] is not None and row["dur"] > 0:
            by_rb[(row["date"], row["rec"], row["bout"])].append(row)
    turns = []
    for (dt, rec, bout), seq in sorted(by_rb.items()):
        seq.sort(key=lambda x: x["t0"])
        last_w = {}
        for i in range(1, len(seq)):
            p_c, c_c = seq[i - 1], seq[i]
            last_w[p_c["whale"]] = p_c
            if c_c["whale"] != p_c["whale"]:
                turns.append({
                    "date": dt, "rec": rec, "bout": bout,
                    "a": p_c, "b": c_c, "b_prev": last_w.get(c_c["whale"]),
                    "gap": c_c["t0"] - (p_c["t0"] + p_c["dur"]),
                })
    assert len(turns) > 0
    return turns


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


def extract_pairs(turns, spec):
    out = []
    for tr in turns:
        gap = tr["gap"]
        if not (0.0 < gap <= (2.0 if spec == "G1" else 5.0)):
            continue
        if spec == "G2" and tr["rec"] == "sw061b00":
            continue
        if spec == "G3" and tr["b"]["focal"] != 1:
            continue
        na, nb = tr["a"]["nclicks"], tr["b"]["nclicks"]
        da, db = tr["a"]["dur"], tr["b"]["dur"]
        if na >= 3 and nb >= 3 and da > 0 and db > 0:
            out.append((tr["date"], tr["rec"], da / (na - 1), db / (nb - 1)))
    return out


def evaluate_spec(turns, spec: str, seed: int) -> dict:
    pts = extract_pairs(turns, spec)
    by_d = defaultdict(list)
    for dt, rec, ta, tb in pts:
        by_d[dt].append((rec, ta, tb))
    dvals, n_items = {}, 0
    for d_idx, dt in enumerate(sorted(by_d)):
        arr = by_d[dt]
        if len(arr) < 6:
            continue
        xs = [a[1] for a in arr]
        ys = [a[2] for a in arr]
        rho = spearman_rho(xs, ys)
        if rho is None:
            continue
        if spec == "G4":
            rng_p = np.random.default_rng(SEED + 999 + d_idx)
            by_rec = defaultdict(list)
            for idx_i, (rec, ta, _) in enumerate(arr):
                by_rec[rec].append(idx_i)
            nulls = []
            for _ in range(200):
                px = list(xs)
                for rec in sorted(by_rec):
                    idxs = by_rec[rec]
                    vals = [xs[i] for i in idxs]
                    perm = rng_p.permutation(vals)
                    for i, pv in zip(idxs, perm):
                        px[i] = float(pv)
                pr = spearman_rho(px, ys)
                if pr is not None:
                    nulls.append(pr)
            if not nulls:
                continue
            rho = rho - float(np.mean(nulls))
        dvals[dt] = rho
        n_items += len(arr)
    return unit_stats(dvals, n_items, seed)

def self_test() -> None:
    turns = []
    for di in range(10):
        for k in range(10):
            same = k % 2 == 0
            dur_a = 1.4 + 0.1 * k if same else 0.7 + 0.05 * k
            gap = 0.4 + 0.05 * k if same else 1.2 + 0.1 * k
            bp = {"t0": 0.0, "dur": 0.8, "nclicks": 5, "focal": 1, "ctype": "5R", "dt_ctype": "5R", "ici_last": 0.2}
            a = {"t0": 1.0, "dur": dur_a, "nclicks": 5, "focal": 0, "ctype": "5R", "dt_ctype": "5R", "ici_last": 0.1 + 0.04 * k}
            b = {"t0": 1.0 + dur_a + gap, "dur": dur_a, "nclicks": 5, "focal": 1, "ctype": "5R" if same else "4R", "dt_ctype": "5R" if same else "4R", "ici_last": 0.2}
            turns.append({"date": f"2015-03-{di+1:02d}", "rec": "r1", "bout": "1", "a": a, "b": b, "b_prev": bp, "gap": gap})
    res = evaluate_spec(turns, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None, res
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
    turns = load_s19a_turns(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(turns, spec, SEED + idx * 100)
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
