#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S299R reliable RC opening vs median ICI."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

SONAR = {"CAS", "HPS", "MPS"}


def pf(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s or s in ("NA", "NaN"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_rows(path: Path) -> list[dict]:
    seen = set()
    rows = []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            sft = pf(r.get("sfromtot"))
            if not ind or sft is None or (ind, sft) in seen:
                continue
            seen.add((ind, sft))
            rows.append({
                "ind": ind, "sfromtot": sft, "duration": pf(r.get("duration")),
                "label": (r.get("label") or "").strip(), "nextLabel": (r.get("nextLabel") or "").strip(),
                "ExposureType": (r.get("ExposureType") or "").strip(), "NS": pf(r.get("NS")) or 0.0,
                "depth_first": pf(r.get("depth_first")), "ClickN": pf(r.get("ClickN")),
                "ICI_first": pf(r.get("ICI_first")), "ICI_med": pf(r.get("ICI_med")),
            })
    return rows


def eval_spec(rows: list[dict], spec: str) -> tuple[int, int, int, float, float, int]:
    t_cut: dict[str, float] = {}
    for r in rows:
        et = r["ExposureType"]
        if (et in SONAR) or (spec == "G3" and (et == "NS" or r["NS"] > 0.0)):
            ind = r["ind"]
            if ind not in t_cut or r["sfromtot"] < t_cut[ind]:
                t_cut[ind] = r["sfromtot"]
    min_c = 6 if spec == "G4" else 5
    by_w: dict[str, list[tuple[float, str]]] = defaultdict(list)
    for r in rows:
        if r["ExposureType"] != "BP" or r["sfromtot"] >= t_cut.get(r["ind"], float("inf")) or r["label"] != "RC":
            continue
        cn, dur, icf, icm = r["ClickN"], r["duration"], r["ICI_first"], r["ICI_med"]
        if cn is None or dur is None or icf is None or icm is None:
            continue
        if cn < min_c or dur <= 0.0 or (cn / dur) > 5.0 or icf <= 0.0 or icm <= 0.0:
            continue
        if spec == "G2" and (r["depth_first"] is None or r["depth_first"] < 200.0):
            continue
        by_w[r["ind"]].append((math.log(icm / icf), r["nextLabel"]))

    by_d: dict[str, list[float]] = defaultdict(list)
    n_tr = 0
    for ind, items in by_w.items():
        did = ind[:-1] if ind and ind[-1].isalpha() else ind
        if spec == "G1":
            b = [d for d, nl in items if nl == "BUZZ"]
            c = [d for d, nl in items if nl == "RC"]
            if len(b) >= 3 and len(c) >= 3:
                by_d[did].append((sum(b) / len(b)) - (sum(c) / len(c)))
                n_tr += len(b) + len(c)
        elif len(items) >= 5:
            by_d[did].append(sum(d for d, _ in items) / len(items))
            n_tr += len(items)

    vals = [sum(v) / len(v) for v in by_d.values()]
    n = len(vals)
    obs = sum(vals) / n
    ge = 0
    for bits in itertools.product((-1.0, 1.0), repeat=n):
        if abs(sum(b * x for b, x in zip(bits, vals)) / n) >= abs(obs) - 1e-15:
            ge += 1
    p_day = ge / (1 << n)
    return n, sum(len(v) for v in by_d.values()), n_tr, obs, p_day, sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_rows(args.data_dir / "s299r_supplement.csv")
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        days, whales, trains, mean_d, p_day, pos_days = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert days == ref["days"], (spec, days, ref["days"])
        assert whales == ref["whales"], (spec, whales, ref["whales"])
        assert trains == ref["trains"], (spec, trains, ref["trains"])
        assert pos_days == ref["pos_days"], (spec, pos_days, ref["pos_days"])
        diff = max(abs(mean_d - ref["mean_d"]), abs(p_day - ref["p_day"]))
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_d, ref["mean_d"], p_day, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
