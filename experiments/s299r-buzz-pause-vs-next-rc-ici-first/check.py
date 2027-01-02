#!/usr/bin/env python3
"""Pure-Python stdlib verifier for s299r-buzz-pause-vs-next-rc-ici-first (no numpy)."""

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


def read_rows(data_dir: Path):
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out.append({
                "ind": (r.get("ind") or "").strip(),
                "sfromtot": pfloat(r.get("sfromtot")),
                "label": (r.get("label") or "").strip(),
                "next_label": (r.get("nextLabel") or "").strip(),
                "dur": pfloat(r.get("duration")),
                "pausedur": pfloat(r.get("pausedur")),
                "exp": (r.get("ExposureType") or "").strip(),
                "state": (r.get("state") or "").strip(),
                "depth_first": pfloat(r.get("depth_first")),
                "clickn": pfloat(r.get("ClickN")),
                "ici_first": pfloat(r.get("ICI_first")),
                "ici_med": pfloat(r.get("ICI_med")),
                "zpeak0": pfloat(r.get("zpeak0")),
                "rms1": pfloat(r.get("rms1_25")),
                "seastate": pfloat(r.get("SeaState")),
            })
    return out


def extract_vals(rows, spec):
    by_i = defaultdict(list)
    for r in rows:
        by_i[r["ind"]].append(r)
    out = []
    for ind, seq in sorted(by_i.items()):
        seq.sort(key=lambda x: x["sfromtot"] if x["sfromtot"] is not None else -1.0)
        for i in range(1, len(seq)):
            p, c = seq[i - 1], seq[i]
            if p["label"] != "BUZZ" or c["label"] != "RC" or p.get("next_label") != "RC":
                continue
            if p["sfromtot"] is None or c["sfromtot"] is None or p.get("dur") is None or p["pausedur"] is None:
                continue
            if abs((p["sfromtot"] + p["dur"] + p["pausedur"]) - c["sfromtot"]) > 1.0:
                continue
            if spec != "G1" and (p["exp"] != "BP" or c["exp"] != "BP"):
                continue
            if spec == "G2" and c["state"] != "3":
                continue
            if spec == "G3" and (c["depth_first"] is None or c["depth_first"] < 200.0):
                continue
            if p["pausedur"] is None or p["pausedur"] <= 0:
                continue
            if spec == "G4" and p["pausedur"] > 60.0:
                continue
            if c["ici_first"] is not None and c["ici_first"] > 0:
                out.append((ind, p["pausedur"], c["ici_first"]))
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
        pts = extract_vals(rows, spec)
        by_i = defaultdict(list)
        for ind, x, y in pts:
            by_i[ind].append((x, y))
        vals, n_items = [], 0
        for ind in sorted(by_i):
            arr = by_i[ind]
            if len(arr) < 6:
                continue
            rx, ry = avg_ranks_py([a[0] for a in arr]), avg_ranks_py([a[1] for a in arr])
            mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
            num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
            den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
            if den > 1e-12:
                vals.append(num / den)
                n_items += len(arr)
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
