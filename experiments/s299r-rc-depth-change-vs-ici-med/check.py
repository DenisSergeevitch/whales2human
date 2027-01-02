#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s299r-rc-depth-change-vs-ici-med (no numpy)."""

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
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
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
    p = args.data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = args.data_dir / "Supplement_data.csv"
    seen = set()
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sf = pfloat(r.get("sfromtot"))
            if not ind or sf is None or (ind, sf) in seen:
                continue
            seen.add((ind, sf))
            rows.append({
                "ind": ind, "sfromtot": sf, "label": (r.get("label") or "").strip(),
                "exp": (r.get("ExposureType") or "").strip(), "state": (r.get("state") or "").strip(),
                "dur": pfloat(r.get("duration")), "depth_first": pfloat(r.get("depth_first")),
                "depth_last": pfloat(r.get("depth_last")), "odba": pfloat(r.get("odba_rms")),
                "fluken": pfloat(r.get("fluken")), "clickn": pfloat(r.get("ClickN")),
                "ici_med": pfloat(r.get("ICI_med")), "zpeak0": pfloat(r.get("zpeak0")),
                "rms2": pfloat(r.get("rms2_25")),
            })
    first_sonar, first_ship = {}, {}
    for r in rows:
        ind, t, exp = r["ind"], r["sfromtot"], r["exp"]
        if exp in ("CAS", "HPS", "MPS") and (ind not in first_sonar or t < first_sonar[ind]):
            first_sonar[ind] = t
        if exp in ("CAS", "HPS", "MPS", "NS") and (ind not in first_ship or t < first_ship[ind]):
            first_ship[ind] = t

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        by_i = defaultdict(list)
        for r in rows:
            if r["label"] != "RC" or r["exp"] != "BP":
                continue
            if spec != "G4" and r["sfromtot"] >= first_sonar.get(r["ind"], math.inf):
                continue
            if spec == "G2" and r["sfromtot"] >= first_ship.get(r["ind"], math.inf):
                continue
            if spec == "G1" and (r["depth_first"] is None or r["depth_first"] < 200.0):
                continue
            if spec == "G3" and r["state"] != "3":
                continue
            if r["label"] == "RC" and (r["clickn"] is None or r["clickn"] < 5 or r["dur"] is None or r["dur"] <= 0 or r["clickn"] / r["dur"] > 5.0):
                continue
            x = (r['depth_last'] - r['depth_first']) if (r['depth_last'] is not None and r['depth_first'] is not None) else None
            y = r['ici_med']
            if x is None or y is None or not (True) or not (y > 0):
                continue
            by_i[r["ind"]].append((float(x), float(y)))
        by_day = defaultdict(list)
        n_items = 0
        for ind in sorted(by_i):
            arr = by_i[ind]
            if len(arr) < 6:
                continue
            rho = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            if rho is not None:
                by_day[ind[:-1]].append(rho)
                n_items += len(arr)
        dvals = [sum(by_day[d]) / len(by_day[d]) for d in sorted(by_day)]
        s = scored[spec]
        assert len(dvals) == s["units"], f"{spec} units: {len(dvals)} vs {s['units']}"
        assert n_items == s["items"], f"{spec} items: {n_items} vs {s['items']}"
        if dvals:
            diff = abs(sum(dvals) / len(dvals) - s["mean_stat"])
            max_diff = max(max_diff, diff)
            assert diff < 1e-12, f"{spec} diff={diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
