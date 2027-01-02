#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s19a-overlap-vs-nonoverlap-nclicks (no numpy)."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path


_HEB_MONTH = {"\u05de\u05e8\u05e5": "03", "\u05de\u05d0\u05d9": "05"}


def norm_s19a_date(s: str) -> str:
    s = (s or "").strip().replace("/", "-")
    if not s:
        return ""
    parts = s.split("-")
    if len(parts) == 3:
        d, m, y = parts[0].zfill(2), _HEB_MONTH.get(parts[1], parts[1]).zfill(2), parts[2]
        out = f"{d}-{m}-{y}"
        assert "\u05de\u05e8\u05e5" not in out and "\u05de\u05d0\u05d9" not in out
        return out
    return s


def pfloat(s):
    if s is None:
        return None
    s = s.strip()
    if not s or s.upper() == "NA":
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


def load_rows(data_dir: Path):
    raw, dtc = [], defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt, tag = norm_s19a_date(r.get("Date") or ""), (r.get("Tag") or "").strip()
            if not dt or not tag:
                continue
            dtc[dt][tag] += 1
            nc, foc = pfloat(r.get("nClicks")), pfloat(r.get("Focal"))
            raw.append({
                "date": dt, "tag": tag, "rec": (r.get("REC") or "").strip(),
                "pcat": (r.get("pair_category") or "").strip(),
                "dur": pfloat(r.get("Duration")),
                "nclicks": int(round(nc)) if nc is not None else 0,
                "focal": int(round(foc)) if foc is not None else -1,
            })
    best_tag = {dt: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for dt, c in dtc.items()}
    return [r for r in raw if r["tag"] == best_tag[r["date"]]]


def extract_grp(rows, spec):
    out = []
    for r in rows:
        pc = r["pcat"]
        if spec == "G4":
            if pc == "overlap_pair":
                grp = "A"
            elif pc == "non_overlap_pair":
                grp = "B"
            else:
                continue
        else:
            if pc in ("overlap_pair", "reverse_overlap_pair"):
                grp = "A"
            elif pc in ("non_overlap_pair", "reverse_non_overlap_pair"):
                grp = "B"
            else:
                continue
        if r["nclicks"] < 3:
            continue
        if spec == "G1" and r["nclicks"] < 4:
            continue
        if spec == "G2" and r["rec"] == "sw061b00":
            continue
        if spec == "G3" and r["focal"] != 1:
            continue
        out.append((r["date"], grp, float(r["nclicks"])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    rows = load_rows(args.data_dir)
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))["results"]
    max_diff = 0.0
    for spec in ("P1", "G1", "G2", "G3", "G4"):
        pts = extract_grp(rows, spec)
        by_d = defaultdict(lambda: {"A": [], "B": []})
        for dt, grp, val in pts:
            by_d[dt][grp].append(val)
        vals, n_items = [], 0
        for dt in sorted(by_d):
            va, vb = by_d[dt]["A"], by_d[dt]["B"]
            if len(va) >= 3 and len(vb) >= 3:
                vals.append((sum(va) / len(va) - sum(vb) / len(vb)))
                n_items += len(va) + len(vb)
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
