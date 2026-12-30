#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s02-6click-edge-vs-interior-ratio."""
from __future__ import annotations
import argparse, csv, json, math
from collections import defaultdict
from pathlib import Path

CLANS = {"REG", "SH", "FP", "P1", "P2", "SL", "SP"}
SEVEN_CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}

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
    if len(icis) != 5:
        return None
    return math.log(((icis[0] + icis[4]) / 2.0) / ((icis[1] + icis[2] + icis[3]) / 3.0))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True); ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    all_rows = []
    with (args.data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            clan, dt, loc = (r.get("clan_name") or "").strip(), (r.get("date") or "").strip(), (r.get("loc") or "").strip()
            if not dt or len(dt) < 8: continue
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 31) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                all_rows.append({"date": dt, "loc": loc, "clan": clan, "icis": icis})
    payload = json.loads(args.score_json.read_text(encoding="utf-8"))
    assert "results" in payload and "seven_clan_recount" in payload, "Missing results or seven_clan_recount in score JSON"
    max_diff = 0.0
    for label, clan_set, scored in [("frozen", CLANS, payload["results"]), ("seven_clan_recount", SEVEN_CLANS, payload["seven_clan_recount"])]:
        rows = [r for r in all_rows if r["clan"] in clan_set]
        for spec in ("P1", "G1", "G2", "G3", "G4"):
            min_n = 20 if spec == "G1" else 6
            by_k = defaultdict(list)
            for r in rows:
                if spec == "G3" and r["clan"] != "REG": continue
                if spec == "G4" and r["clan"] != "SH": continue
                if spec == "G2" and not r["loc"]: continue
                v = coda_stat(r["icis"])
                if v is not None:
                    key = (r["loc"], r["date"]) if spec == "G2" else r["date"]
                    by_k[key].append(v)
            dvals, n_items = {}, 0
            by_l = defaultdict(list)
            for k in sorted(by_k):
                arr = by_k[k]
                if len(arr) < min_n: continue
                stat = sum(arr) / len(arr)
                if stat is not None:
                    n_items += len(arr)
                    if spec == "G2": by_l[k[0]].append(stat)
                    else: dvals[k] = stat
            if spec == "G2":
                dvals = {loc: sum(vs) / len(vs) for loc, vs in by_l.items()}
            vals = [dvals[k] for k in sorted(dvals)]
            s = scored[spec]
            assert len(vals) == s["units"] and n_items == s["items"], f"{spec} count mismatch"
            if vals:
                diff = abs(sum(vals) / len(vals) - s["mean_stat"])
                max_diff = max(max_diff, diff); assert diff < 1e-12
    print(f"CHECK_PASS max_diff={max_diff:.3e}")

if __name__ == "__main__": main()
