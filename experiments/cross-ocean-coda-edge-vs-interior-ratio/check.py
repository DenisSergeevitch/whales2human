#!/usr/bin/env python3
"""Pure-Python stdlib verifier for cross-ocean-coda-edge-vs-interior-ratio (no numpy)."""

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


def icis_py(r):
    out = []
    for k in range(1, 26):
        v = pfloat(r.get(f"ICI{k}"))
        if v is None or v <= 0:
            break
        out.append(v)
    return out


def load_all_py(data_dir: Path):
    cats = {"S02": [], "S782M": [], "S01": [], "S03": []}
    for key, fn, dcol, is_med in [
        ("S02", "pacific_coda_data.csv", "date", False),
        ("S782M", "med.csv", "date", True),
        ("S01", "DominicaCodas.csv", "Date", False),
        ("S03", "s03_galapagos_2023.csv", "date", False),
    ]:
        with (data_dir / fn).open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if is_med:
                    if (r.get("codacontam") or "").strip().lower() != "clean":
                        continue
                    cn = pfloat(r.get("codanum"))
                    if cn is not None and int(round(cn)) in MED_DUPS:
                        continue
                dt = (r.get(dcol) or "").strip()
                if key == "S01":
                    dt = dt.replace("-", "/")
                icis = icis_py(r)
                if dt and icis:
                    cats[key].append((dt, icis))
    return cats


def coda_val(icis):
    if len(icis) < 4:
        return None
    m_edge = 0.5 * (icis[0] + icis[-1])
    inter = icis[1:-1]
    m_int = sum(inter) / len(inter)
    if m_edge <= 0 or m_int <= 0:
        return None
    return math.log(m_edge / m_int)


def eval_cat_py(rows):
    by_d = defaultdict(list)
    for dt, icis in rows:
        v = coda_val(icis)
        if v is not None:
            by_d[dt].append(v)
    vals, n_items = [], 0
    for dt in sorted(by_d):
        arr = by_d[dt]
        if len(arr) >= 6:
            vals.append(sum(arr) / len(arr))
            n_items += len(arr)
    return len(vals), n_items, (sum(vals) / len(vals) if vals else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    cats = load_all_py(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for k in ("S02", "S782M", "S01", "S03"):
        u, it, m = eval_cat_py(cats[k])
        s = scored[k]
        assert u == s["units"], f"{k} units: {u} vs {s['units']}"
        assert it == s["items"], f"{k} items: {it} vs {s['items']}"
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
        else:
            assert m is None and s["mean_stat"] is None
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
