#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s299r-rc-band-ratio-vs-depth (no numpy)."""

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
    out = []
    for r in rows:
        if r["label"] != "RC":
            continue
        if spec != "G1" and r["exp"] != "BP":
            continue
        if spec == "G2" and r["state"] != "3":
            continue
        if spec == "G3" and (r["depth_first"] is None or r["depth_first"] < 200.0):
            continue
        if spec == "G4" and (r["clickn"] is None or r["clickn"] < 20.0):
            continue
        if r["depth_first"] is not None and r["rms1"] is not None and r["rms2"] is not None:
            out.append((r["ind"], r["depth_first"], r["rms2"] - r["rms1"]))
    return out


def avg_ranks_py(vals):
    indexed = sorted(enumerate(vals), key=lambda kv: kv[1])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = r
        i = j + 1
    return ranks

def compute_spec(rows, spec):
    pts = extract_vals(rows, spec)
    by_i = defaultdict(list)
    for ind, x, y in pts:
        by_i[ind].append((x, y))
    vals, n_items = [], 0
    for ind in sorted(by_i):
        arr = by_i[ind]
        if len(arr) < 6:
            continue
        rx, ry = avg_ranks_py([a[0] for a in arr]), avg_ranks_py([a[1] for a in arr])
        mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
        num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
        den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
        if den > 1e-12:
            vals.append(num / den)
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
