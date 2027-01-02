#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s01-113-burst-gap3-vs-gap4-symmetry (no numpy)."""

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


def spearman_py(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den > 1e-12 else None


def norm_s01_date(raw: str) -> str:
    s = (raw or "").strip().replace("-", "/")
    parts = s.split("/")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return f"{int(parts[0]):02d}/{int(parts[1]):02d}/{int(parts[2]):04d}"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = []
    with (args.data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("CodaType") or "").strip() != "1+1+3":
                continue
            icis = [pfloat(r.get(f"ICI{k}")) for k in range(1, 5)]
            if any(v is None or v <= 0 for v in icis):
                continue
            nc, dur = pfloat(r.get("nClicks")), pfloat(r.get("Duration"))
            if nc is None or int(round(nc)) != 5 or dur is None or dur <= 0:
                continue
            rows.append({"date": norm_s01_date(r.get("Date") or ""), "unit": (r.get("Unit") or "").strip(), "dur": dur, "icis": icis})
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        min_n = 15 if spec == "G1" else 6
        by_k = defaultdict(list)
        for r in rows:
            if not r["date"]:
                continue
            if spec == "G3" and not (0.5 <= r["dur"] <= 2.0):
                continue
            if spec in ("G2", "G4") and (not r["unit"] or r["unit"].upper() == "UNK"):
                continue
            key = r["unit"] if spec == "G2" else r["date"]
            icis = r["icis"]
            val = (math.log(icis[3] / icis[2])); by_k[key].append(val)
        vals, n_items = [], 0
        for key in sorted(by_k):
            arr = by_k[key]
            if len(arr) >= min_n:
                vals.append(sum(arr) / len(arr))
                n_items += len(arr)
        s = scored[spec]
        assert len(vals) == s["units"], f"{spec} units: {len(vals)} vs {s['units']}"
        assert n_items == s["items"], f"{spec} items: {n_items} vs {s['items']}"
        m = sum(vals) / len(vals) if vals else None
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
