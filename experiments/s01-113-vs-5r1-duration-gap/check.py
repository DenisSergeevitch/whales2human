#!/usr/bin/env python3
"""Independent pure-stdlib verification for s01-113-vs-5r1-duration-gap (S01 one-copy)."""

from __future__ import annotations
import argparse, csv, hashlib, json, math, re, sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"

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

def norm_date(s: str):
    s = (s or "").strip().replace("-", "/")
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if not m:
        return None, None
    return f"{int(m.group(1)):02d}/{int(m.group(2)):02d}/{int(m.group(3)):04d}", int(m.group(3))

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

def coda_stat(r):
    if r['ctype'] in ('1+1+3', '5R1') and len(r['icis']) == 4:
        return (r['ctype'], sum(r['icis']))
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--json-in", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "DominicaCodas.csv"
    assert sha256_file(p) == EXPECTED_SHA
    cp = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    drops = set()
    with cp.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("table") or "").strip() == "DominicaCodas":
                drops.add(max(int(r["line"]), int(r["other_line"])))
    rows = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for lineno, r in enumerate(csv.DictReader(f), start=2):
            if lineno in drops:
                continue
            dt, yr = norm_date(r.get("Date") or "")
            if dt is None:
                continue
            nc = pfloat(r.get("nClicks"))
            icis = []
            for k in range(1, 10):
                v = pfloat(r.get(f"ICI{k}"))
                if v is None or v <= 0:
                    break
                icis.append(v)
            if len(icis) >= 2 and nc is not None and int(round(nc)) == len(icis) + 1:
                rows.append({"date": dt, "year": yr, "unit": (r.get("Unit") or "").strip(), "ctype": (r.get("CodaType") or "").strip(), "icis": icis})
    ref = json.loads(args.json_in.read_text(encoding="utf-8"))
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        min_n = 20 if spec == "G1" else 6
        by_k = defaultdict(list)
        for r in rows:
            if spec == "G3" and r["year"] > 2014:
                continue
            if spec == "G4" and r["year"] < 2015:
                continue
            if spec == "G2" and not r["unit"]:
                continue
            v = coda_stat(r)
            if v is not None:
                by_k[(r["unit"], r["date"]) if spec == "G2" else r["date"]].append(v)
        dvals = {}
        n_items = 0
        for k, arr in by_k.items():
            g_a = [v for t, v in arr if t == '1+1+3']
            g_b = [v for t, v in arr if t == '5R1']
            min_t = 10 if spec == 'G1' else 6
            if len(g_a) < min_t or len(g_b) < min_t: continue
            stat = (sum(g_a) / len(g_a)) - (sum(g_b) / len(g_b))
            used = len(g_a) + len(g_b)
            if stat is not None:
                dvals[k] = stat
                n_items += used
        if spec == "G2":
            by_u = defaultdict(list)
            for (u, _dt), s in dvals.items():
                by_u[u].append(s)
            dvals = {u: sum(v) / len(v) for u, v in by_u.items()}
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
