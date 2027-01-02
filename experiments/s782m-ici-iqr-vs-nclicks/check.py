#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s782m-ici-iqr-vs-nclicks."""
from __future__ import annotations
import argparse, csv, json, math
from collections import defaultdict
from pathlib import Path

MED_DUPS = set(range(135, 149)) | {278, 279, 1029, 1030} | set(range(1032, 1039)) | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}

def pfloat(s):
    if s is None: return None
    s = s.strip()
    if not s or s.upper() in ("NA", "NAN"): return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError: return None

def avg_ranks_py(vals):
    n = len(vals); order = sorted(range(n), key=lambda i: vals[i]); ranks = [0.0] * n; i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]: j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1): ranks[order[k]] = r
        i = j + 1
    return ranks

def spearman_py(x, y):
    if len(x) < 6: return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den > 1e-12 else None

def coda_stat(icis):
    if len(icis) < 3:
        return None
    s = sorted(icis)
    n = len(s)
    def pct(p):
        k = (n - 1) * p
        f = int(k)
        c = min(f + 1, n - 1)
        return s[f] + (k - f) * (s[c] - s[f])
    med = pct(0.5)
    if med <= 0:
        return None
    return (float(n + 1), (pct(0.75) - pct(0.25)) / med)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True); ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = []
    with (args.data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam") or "").strip().lower() != "clean": continue
            cn = pfloat(r.get("codanum"))
            if cn is not None and int(round(cn)) in MED_DUPS: continue
            dt, loc, yr = (r.get("date") or "").strip(), (r.get("loc") or "").strip(), (r.get("year") or "").strip()
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 26) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if dt and len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "loc": loc, "year": yr, "icis": icis})
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        min_n = 15 if spec == "G1" else 6
        by_d, date_yr = defaultdict(list), {}
        for r in rows:
            if spec == "G3" and r["loc"] != "BAL": continue
            if spec == "G4" and r["loc"] != "HEL": continue
            v = coda_stat(r["icis"])
            if v is not None:
                by_d[r["date"]].append(v); date_yr[r["date"]] = r["year"]
        dvals, n_items = {}, 0
        for dt in sorted(by_d):
            arr = by_d[dt]
            if len(arr) < min_n: continue
            stat = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            if stat is not None:
                dvals[dt] = stat; n_items += len(arr)
        if spec == "G2":
            by_y = defaultdict(list)
            for dt, v in dvals.items():
                if date_yr.get(dt): by_y[date_yr[dt]].append(v)
            dvals = {y: sum(vs) / len(vs) for y, vs in by_y.items()}
        vals = [dvals[k] for k in sorted(dvals)]
        s = scored[spec]
        assert len(vals) == s["units"] and n_items == s["items"], f"{spec} count mismatch"
        if vals:
            diff = abs(sum(vals) / len(vals) - s["mean_stat"])
            max_diff = max(max_diff, diff); assert diff < 1e-12
    print(f"CHECK_PASS max_diff={max_diff:.3e}")

if __name__ == "__main__": main()
