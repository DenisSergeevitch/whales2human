#!/usr/bin/env python3
"""Export the scored T-1064 window table from the primary results JSON.

Reads the `windows` list that `bmh_3d_pace.py --stream-clean/--score-cache
--out-json` writes and saves one CSV row per scored (B, t0) window, so the
LODO scores can be recomputed without the S09 audio. Standard library only.

Columns: date, file, t0, b_src, a_src, b_nch, a_nch, d_ab_m, y, db_prev,
log_ici_b, iqr_b, da, da_fut (empty when future A is unavailable).

Source: S09 WhaleSonic Bottom Hydrophones, Rychen et al., ETH Zurich,
CC BY 4.0. Values are derived; no audio or click times are written.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

COLS = ["date", "file", "t0", "b_src", "a_src", "b_nch", "a_nch", "d_ab",
        "y", "db_prev", "log_ici_b", "iqr_b", "da", "da_fut"]


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return "" if math.isnan(v) else repr(v)
    return str(v)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("results_json", type=Path)
    ap.add_argument("out_csv", type=Path)
    ap.add_argument("--expect", type=int, default=104)
    a = ap.parse_args()
    rows = json.loads(a.results_json.read_text(encoding="utf-8"))["windows"]
    if len(rows) != a.expect:
        raise SystemExit(f"expected {a.expect} windows, found {len(rows)}")
    rows = sorted(rows, key=lambda r: (r["file"], int(r["t0"]), str(r["b_src"])))
    with a.out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([c if c != "d_ab" else "d_ab_m" for c in COLS])
        for r in rows:
            w.writerow([fmt(r.get(c)) for c in COLS])
    digest = hashlib.sha256(a.out_csv.read_bytes()).hexdigest()
    dates = len({r["date"] for r in rows})
    print(f"{len(rows)} windows on {dates} dates -> {a.out_csv}")
    print(f"{digest}  {a.out_csv.name}")


if __name__ == "__main__":
    main()
