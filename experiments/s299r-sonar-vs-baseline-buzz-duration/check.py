#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s299r-sonar-vs-baseline-buzz-duration (no numpy)."""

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


def median_py(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 == 1 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def read_rows(data_dir: Path):
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out.append({
                "ind": (r.get("ind") or "").strip(),
                "label": (r.get("label") or "").strip(),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "depth_first": pfloat(r.get("depth_first")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "odba": pfloat(r.get("odba_rms")),
                "dur": pfloat(r.get("duration")),
            })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = read_rows(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        by_i = defaultdict(lambda: {"E": [], "B": []})
        for r in rows:
            if r["label"] != "BUZZ":
                continue
            if spec == "G1" and r["state"] != "3":
                continue
            if spec == "G2" and (r["depth_first"] is None or r["depth_first"] < 200.0):
                continue
            if spec == "G3" and (r["clickn"] is None or r["clickn"] < 30.0):
                continue
            exp = r["exp"]
            if exp == "BP":
                grp = "B"
            elif spec == "G4":
                if exp in ("CAS", "MPS", "HPS"):
                    grp = "E"
                else:
                    continue
            elif exp:
                grp = "E"
            else:
                continue
            val = r["dur"]
            if val is not None and (val > 0):
                by_i[r["ind"]][grp].append(val)
        vals, n_items = [], 0
        for ind in sorted(by_i):
            ve, vb = by_i[ind]["E"], by_i[ind]["B"]
            if len(ve) >= 3 and len(vb) >= 3:
                vals.append(math.log(median_py(ve) / median_py(vb)))
                n_items += len(ve) + len(vb)
        s = scored[spec]
        assert len(vals) == s["units"], f"{spec} units: {len(vals)} vs {s['units']}"
        assert n_items == s["items"], f"{spec} items: {n_items} vs {s['items']}"
        m = sum(vals) / len(vals) if vals else None
        if m is not None and s["mean_stat"] is not None:
            max_diff = max(max_diff, abs(m - s["mean_stat"]))
    assert max_diff < 1e-12, f"max_diff too large: {max_diff}"
    print(f"CHECK_PASS max_diff={max_diff:.3e}")


if __name__ == "__main__":
    main()
