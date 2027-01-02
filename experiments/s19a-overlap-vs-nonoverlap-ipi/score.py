#!/usr/bin/env python3
"""Score Overlapping vs. non-overlapping exchange coda median IPI in S19A on reused S19A (one-view-per-date)."""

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
SEED = 202612475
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


def load_s19a(data_dir: Path):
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
            ipis = [v for k in range(1, 41) if (v := pfloat(r.get(f"IPI{k}"))) is not None and 2.0 <= v <= 9.0]
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            n_int = int(round(nc)) if nc is not None else 0
            dur = pfloat(r.get("Duration"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "bout": (r.get("Bout") or "").strip(), "whale": (r.get("Whale") or "").strip(),
                "t0": pfloat(r.get("TsTo")), "dur": dur, "nclicks": n_int,
                "mean_ici": (dur / (n_int - 1)) if (dur and dur > 0 and n_int >= 3) else None,
                "focal": int(round(foc)) if foc is not None else -1,
                "pcat": (r.get("pair_category") or "").strip(),
                "n_ipi": len(ipis),
                "med_ipi": float(np.median(ipis)) if ipis else None,
                "ipi_first": ipis[0] if ipis else None,
                "ipi_last": ipis[-1] if ipis else None,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    kept = [r for r in raw if r["tag"] == best_tag[r["date"]]]
    by_rb = defaultdict(list)
    for row in kept:
        if row["rec"] and row["bout"] and row["whale"] and row["t0"] is not None and row["dur"] is not None and row["dur"] > 0:
            by_rb[(row["date"], row["rec"], row["bout"])].append(row)
    turns = []
    for (dt, rec, bout), seq in sorted(by_rb.items()):
        seq.sort(key=lambda x: x["t0"])
        for i in range(1, len(seq)):
            p_c, c_c = seq[i - 1], seq[i]
            if c_c["whale"] != p_c["whale"]:
                turns.append({"date": dt, "rec": rec, "a": p_c, "b": c_c, "gap": c_c["t0"] - (p_c["t0"] + p_c["dur"])})
    return kept, turns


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


def evaluate_spec(rows, turns, spec: str, seed: int) -> dict:
    min_ipi = 4 if spec == "G4" else 1
    by_d = defaultdict(lambda: {"A": [], "B": []})
    for r in rows:
        pc = r["pcat"]
        if pc in ("overlap_pair", "reverse_overlap_pair"):
            grp = "A"
        elif pc in ("non_overlap_pair", "reverse_non_overlap_pair"):
            grp = "B"
        else:
            continue
        if r["n_ipi"] < min_ipi:
            continue
        if spec == "G1" and r["nclicks"] < 4:
            continue
        if spec == "G2" and r["rec"] == "sw061b00":
            continue
        if spec == "G3" and r["focal"] != 1:
            continue
        by_d[r["date"]][grp].append(r["med_ipi"])
    dvals, n_items = {}, 0
    for dt in sorted(by_d):
        va, vb = by_d[dt]["A"], by_d[dt]["B"]
        if len(va) >= 3 and len(vb) >= 3:
            dvals[dt] = math.log(float(np.median(va)) / float(np.median(vb)))
            n_items += len(va) + len(vb)
    return unit_stats(dvals, n_items, seed)


def self_test() -> None:
    rows, turns = [], []
    for di in range(10):
        for k in range(10):
            ipi = 3.0 + 0.3 * k
            pcat = "overlap_pair" if k >= 5 else "non_overlap_pair"
            c = {"date": f"2015-03-{di+1:02d}", "rec": "r1", "dur": 0.6 + 0.1 * k, "nclicks": 5, "mean_ici": 0.15 + 0.02 * k, "focal": 1, "pcat": pcat, "n_ipi": 5, "med_ipi": ipi, "ipi_first": 3.0, "ipi_last": 4.2}
            rows.append(c)
            turns.append({"date": c["date"], "rec": "r1", "a": c, "b": c, "gap": 1.0})
    res = evaluate_spec(rows, turns, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 0.2 and res["p_val"] < 0.01, res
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
    rows, turns = load_s19a(args.data_dir)
    out = {"seed": SEED, "results": {}}
    for idx, spec in enumerate(["P1", "G1", "G2", "G3", "G4"]):
        out["results"][spec] = evaluate_spec(rows, turns, spec, SEED + idx * 100)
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
