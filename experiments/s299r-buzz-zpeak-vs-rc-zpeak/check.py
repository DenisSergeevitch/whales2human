#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s299r-buzz-zpeak-vs-rc-zpeak (no numpy)."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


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


def read_rows(data_dir: Path):
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out.append({
                "ind": (r.get("ind") or "").strip(),
                "sfromtot": pfloat(r.get("sfromtot")),
                "dur": pfloat(r.get("duration")),
                "label": (r.get("label") or "").strip(),
                "pausedur": pfloat(r.get("pausedur")),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "depth_first": pfloat(r.get("depth_first")),
                "vspeed": pfloat(r.get("vspeed_mean")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_first": pfloat(r.get("ICI_first")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "rms1": pfloat(r.get("rms1_25")),
                "rms2": pfloat(r.get("rms2_25")),
            })
    return out


def extract_vals(rows, spec):
    by_ind = defaultdict(list)
    for r in rows:
        by_ind[r["ind"]].append(r)
    out = []
    for ind, seq in sorted(by_ind.items()):
        seq.sort(key=lambda x: x["sfromtot"] if x["sfromtot"] is not None else -1.0)
        for i in range(1, len(seq)):
            p, c = seq[i - 1], seq[i]
            if p["label"] != "RC" or c["label"] != "BUZZ":
                continue
            if spec != "G1" and (p["exp"] != "BP" or c["exp"] != "BP"):
                continue
            if spec == "G2" and c["state"] != "3":
                continue
            if spec == "G3" and (c["depth_first"] is None or c["depth_first"] < 200.0):
                continue
            if spec == "G4" and (p["pausedur"] is None or p["pausedur"] > 5.0):
                continue
            if p["zpeak0"] is not None and c["zpeak0"] is not None:
                out.append((ind, c["zpeak0"] - p["zpeak0"]))
    return out


def compute_spec(rows, spec):
    pts = extract_vals(rows, spec)
    by_i = defaultdict(list)
    for ind, v in pts:
        by_i[ind].append(v)
    vals, n_items = [], 0
    for ind in sorted(by_i):
        arr = by_i[ind]
        if len(arr) >= 6:
            vals.append(sum(arr) / len(arr))
            n_items += len(arr)
    return len(vals), n_items, (sum(vals) / len(vals) if vals else None)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = read_rows(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        u, it, m = compute_spec(rows, spec)
        s = scored[spec]
        assert u == s["units"], f"{spec} units: {u} vs {s['units']}"
        assert it == s["items"], f"{spec} items: {it} vs {s['items']}"
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
        else:
            assert m is None and s["mean_stat"] is None
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
