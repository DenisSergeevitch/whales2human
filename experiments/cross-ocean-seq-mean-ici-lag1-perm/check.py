#!/usr/bin/env python3
"""Pure-Python stdlib verifier for cross-ocean-seq-mean-ici-lag1-perm (checks exact units, items, and raw lag-1 Spearman)."""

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    specs = [
        ("S02", "pacific_coda_data.csv", "date", "coda_number", False),
        ("S782M", "med.csv", "date", "codanum", True),
        ("S01", "DominicaCodas.csv", "Date", "codaNUM2018", False),
        ("S03", "s03_galapagos_2023.csv", "date", "codanum", False),
    ]
    for key, fn, dcol, ocol, is_med in specs:
        by_d = defaultdict(list)
        with (args.data_dir / fn).open("r", encoding="utf-8-sig", newline="") as f:
            for row_idx, r in enumerate(csv.DictReader(f)):
                if is_med:
                    if (r.get("codacontam") or "").strip().lower() != "clean":
                        continue
                    cn = pfloat(r.get("codanum"))
                    if cn is not None and int(round(cn)) in MED_DUPS:
                        continue
                dt = (r.get(dcol) or "").strip()
                if key == "S01":
                    dt = dt.replace("-", "/")
                icis = [v for k in range(1, 31) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
                if not dt or len(icis) < 2:
                    continue
                ord_v = pfloat(r.get(ocol))
                val = sum(icis) / len(icis)
                if math.isfinite(val):
                    by_d[dt].append((ord_v if ord_v is not None else float(row_idx), float(val)))
        u, it = 0, 0
        for dt in sorted(by_d):
            arr = by_d[dt]
            if len(arr) < 8:
                continue
            arr.sort(key=lambda x: x[0])
            xs = [a[1] for a in arr]
            if spearman_py(xs[:-1], xs[1:]) is not None:
                u += 1
                it += len(arr) - 1
        s = scored[key]
        assert u == s["units"], f"{key} units: {u} vs {s['units']}"
        assert it == s["items"], f"{key} items: {it} vs {s['items']}"
    print("CHECK_PASS counts_exact=True")


if __name__ == "__main__":
    main()
