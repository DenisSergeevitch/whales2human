#!/usr/bin/env python3
"""One-copy sensitivity check for T-4183 (drops later views in tools/coda-pairs.csv)."""
import argparse, csv, json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score import EXPECTED_SHA, sha256_file, pfloat, norm_s01_date, unit_stats, SEED

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()
    p = args.data_dir / "DominicaCodas.csv"
    assert sha256_file(p) == EXPECTED_SHA
    cp = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    drops = set()
    with cp.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("table") or "").strip() == "DominicaCodas":
                drops.add(max(int(r["line"]), int(r["other_line"])))
    by_d = defaultdict(list)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for lineno, r in enumerate(csv.DictReader(f), start=2):
            if lineno in drops:
                continue
            if (r.get("CodaType") or "").strip() != "5R1":
                continue
            icis = [pfloat(r.get(f"ICI{k}")) for k in range(1, 5)]
            if any(v is None or v <= 0 for v in icis):
                continue
            nc = pfloat(r.get("nClicks"))
            dur = pfloat(r.get("Duration"))
            if nc is None or int(round(nc)) != 5 or dur is None or dur <= 0:
                continue
            dt = norm_s01_date(r.get("Date") or "")
            if dt:
                by_d[dt].append(math.log(icis[3] / icis[0]))
    dvals = {k: sum(v) / len(v) for k, v in sorted(by_d.items()) if len(v) >= 6}
    n_items = sum(len(v) for k, v in by_d.items() if len(v) >= 6)
    print(json.dumps(unit_stats(dvals, n_items, SEED), indent=2))

if __name__ == "__main__":
    main()
