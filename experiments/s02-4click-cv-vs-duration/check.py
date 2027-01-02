#!/usr/bin/env python3
"""Independent pure-stdlib verification for s02-4click-cv-vs-duration (S02, all 7 named clans)."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while c := f.read(1 << 20):
            h.update(c)
    return h.hexdigest()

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
    idx = sorted(range(n), key=lambda k: vals[k])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[idx[j + 1]] == vals[idx[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for t in range(i, j + 1):
            ranks[idx[t]] = r
        i = j + 1
    return ranks

def spearman_py(x, y):
    if len(x) < 6:
        return None
    rx, ry = avg_ranks_py(x), avg_ranks_py(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx * dy > 1e-12 else None

def coda_stat(icis):
    if len(icis) != 3:
        return None
    s = sum(icis)
    m = s / 3.0
    sd = math.sqrt(sum((v - m) ** 2 for v in icis) / 3.0)
    return (s, sd / m)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "pacific_coda_data.csv"
    assert sha256_file(p) == EXPECTED_SHA
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            clan = (r.get("clan_name") or "").strip()
            dt = (r.get("date") or "").strip()
            loc = (r.get("loc") or "").strip()
            if clan not in CLANS or not dt or len(dt) < 8:
                continue
            nc = pfloat(r.get("nclicks"))
            icis = [v for k in range(1, 31) if (v := pfloat(r.get(f"ICI{k}"))) is not None and v > 0]
            if len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append((dt, loc, clan, icis))
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        min_n = 20 if spec == "G1" else 6
        by_k = defaultdict(list)
        for dt, loc, clan, icis in rows:
            if spec == "G3" and clan != "REG":
                continue
            if spec == "G4" and clan != "SH":
                continue
            v = coda_stat(icis)
            if v is not None:
                by_k[(loc, dt) if spec == "G2" else dt].append(v)
        dvals = {}
        n_items = 0
        for k, arr in by_k.items():
            if len(arr) < min_n:
                continue
            stat = spearman_py([a[0] for a in arr], [a[1] for a in arr])
            if stat is not None:
                dvals[k] = stat
                n_items += len(arr)
        if spec == "G2":
            by_loc = defaultdict(list)
            for (loc, _dt), s in dvals.items():
                by_loc[loc].append(s)
            dvals = {loc: sum(v) / len(v) for loc, v in by_loc.items()}
        rs = ref["specs"][spec]
        assert len(dvals) == rs["units"] and n_items == rs["items"], f"Mismatch in {spec}"
        if dvals:
            mu = sum(dvals.values()) / len(dvals)
            max_diff = max(max_diff, abs(mu - rs["mean_stat"]))
    assert max_diff < 1e-12
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
