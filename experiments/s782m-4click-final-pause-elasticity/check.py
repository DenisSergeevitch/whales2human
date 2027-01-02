#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s782m-4click-final-pause-elasticity (no numpy)."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

MED_DUPS = set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}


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


def coda_xy(icis):
    if len(icis) != 3:
        return None
    return (sum(icis), math.log(icis[2] / (0.5 * (icis[0] + icis[1]))))


def eval_spec_py(rows, spec):
    min_n = 15 if spec == "G1" else 6
    by_d, date_yr = defaultdict(list), {}
    for r in rows:
        if spec == "G3" and r["loc"] != "BAL":
            continue
        if spec == "G4" and r["loc"] != "HEL":
            continue
        xy = coda_xy(r["icis"])
        if xy is not None:
            by_d[r["date"]].append(xy)
            date_yr[r["date"]] = r["year"]
    dvals, n_items = {}, 0
    for dt in sorted(by_d):
        arr = by_d[dt]
        if len(arr) < min_n:
            continue
        rho = spearman_py([a[0] for a in arr], [a[1] for a in arr])
        if rho is not None:
            dvals[dt] = rho
            n_items += len(arr)
    if spec == "G2":
        by_y = defaultdict(list)
        for dt, v in dvals.items():
            if date_yr.get(dt):
                by_y[date_yr[dt]].append(v)
        dvals = {k: sum(vs) / len(vs) for k, vs in by_y.items()}
    vals = [dvals[k] for k in sorted(dvals)]
    return len(vals), n_items, (sum(vals) / len(vals) if vals else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = []
    with (args.data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            cn = pfloat(r.get("codanum"))
            if cn is not None and int(round(cn)) in MED_DUPS:
                continue
            dt = (r.get("date") or "").strip()
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 26) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if dt and len(icis) >= 3 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "loc": (r.get("loc") or "").strip(), "year": (r.get("year") or "").strip(), "icis": icis})
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        u, it, m = eval_spec_py(rows, spec)
        s = scored[spec]
        assert u == s["units"], f"{spec} units: {u} vs {s['units']}"
        assert it == s["items"], f"{spec} items: {it} vs {s['items']}"
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
