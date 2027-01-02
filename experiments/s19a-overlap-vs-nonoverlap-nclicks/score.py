#!/usr/bin/env python3
"""Score Overlapping vs. non-overlapping exchange coda click count in S19A on reused S19A (one-view-per-date)."""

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
SEED = 202612372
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


def load_s19a(data_dir: Path) -> list[dict]:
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
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "pcat": (r.get("pair_category") or "").strip(),
                "dur": pfloat(r.get("Duration")),
                "nclicks": int(round(nc)) if nc is not None else 0,
                "focal": int(round(foc)) if foc is not None else -1,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    return [r for r in raw if r["tag"] == best_tag[r["date"]]]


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


def extract_grp(rows, spec):
    out = []
    for r in rows:
        pc = r["pcat"]
        if spec == "G4":
            if pc == "overlap_pair":
                grp = "A"
            elif pc == "non_overlap_pair":
                grp = "B"
            else:
                continue
        else:
            if pc in ("overlap_pair", "reverse_overlap_pair"):
                grp = "A"
            elif pc in ("non_overlap_pair", "reverse_non_overlap_pair"):
                grp = "B"
            else:
                continue
        if r["nclicks"] < 3:
            continue
        if spec == "G1" and r["nclicks"] < 4:
            continue
        if spec == "G2" and r["rec"] == "sw061b00":
            continue
        if spec == "G3" and r["focal"] != 1:
            continue
        out.append((r["date"], grp, float(r["nclicks"])))
    return out


def evaluate_spec(rows, spec: str, seed: int) -> dict:
    pts = extract_grp(rows, spec)
    by_d = defaultdict(lambda: {"A": [], "B": []})
    for dt, grp, val in pts:
        by_d[dt][grp].append(val)
    dvals, n_items = {}, 0
    for dt in sorted(by_d):
        va, vb = by_d[dt]["A"], by_d[dt]["B"]
        if len(va) >= 3 and len(vb) >= 3:
            dvals[dt] = float(np.mean(va)) - float(np.mean(vb))
            n_items += len(va) + len(vb)
    return unit_stats(dvals, n_items, seed)


def self_test() -> None:
    rows = []
    for di in range(10):
        for k in range(4):
            rows.append({"date": f"2015-03-{di+1:02d}", "rec": "r1", "pcat": "overlap_pair", "dur": 1.6, "nclicks": 6, "focal": 1})
            rows.append({"date": f"2015-03-{di+1:02d}", "rec": "r1", "pcat": "non_overlap_pair", "dur": 0.9, "nclicks": 4, "focal": 1})
            rows.append({"date": f"2015-03-{di+1:02d}", "rec": "r1", "pcat": "", "dur": 0.7, "nclicks": 4, "focal": 1})
    res = evaluate_spec(rows, "P1", SEED)
    assert res["units"] == 10 and res["mean_stat"] is not None and res["mean_stat"] > 0.1 and res["p_val"] < 0.01, res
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
    rows = load_s19a(args.data_dir)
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
