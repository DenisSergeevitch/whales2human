#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S299R explicitly labeled buzz depth vs reliable RC depth."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import statistics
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
                "label": (r.get("label") or "").strip(), "ExposureType": (r.get("ExposureType") or "").strip(),
                "NS": pf(r.get("NS")) or 0.0, "depth_first": pf(r.get("depth_first")),
                "ClickN": pf(r.get("ClickN")),
            })
    return rows


def eval_spec(rows: list[dict], spec: str) -> tuple[int, int, int, int, float, float, int]:
    t_cut: dict[str, float] = {}
    if spec != "G4":
        for r in rows:
            et = r["ExposureType"]
            if (et in SONAR) or (spec == "G2" and (et == "NS" or r["NS"] > 0.0)):
                ind = r["ind"]
                if ind not in t_cut or r["sfromtot"] < t_cut[ind]:
                    t_cut[ind] = r["sfromtot"]

    bz: dict[str, list[float]] = defaultdict(list)
    rz: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        if r["ExposureType"] != "BP":
            continue
        if spec != "G4" and r["sfromtot"] >= t_cut.get(r["ind"], float("inf")):
            continue
        dep = r["depth_first"]
        if dep is None or (spec == "G1" and dep < 200.0):
            continue
        if r["label"] == "BUZZ":
            bz[r["ind"]].append(dep)
        elif r["label"] == "RC":
            cn, dur = r["ClickN"], r["duration"]
            if cn is not None and dur is not None and cn >= 5 and dur > 0.0 and (cn / dur) <= 5.0:
                rz[r["ind"]].append(dep)

    by_d: dict[str, list[float]] = defaultdict(list)
    nb, nr = 0, 0
    for ind in set(bz.keys()) & set(rz.keys()):
        if len(bz[ind]) < 5 or len(rz[ind]) < 5:
            continue
        diff = (statistics.median(bz[ind]) - statistics.median(rz[ind])) if spec == "G3" else ((sum(bz[ind]) / len(bz[ind])) - (sum(rz[ind]) / len(rz[ind])))
        did = ind[:-1] if ind and ind[-1].isalpha() else ind
        by_d[did].append(diff)
        nb += len(bz[ind])
        nr += len(rz[ind])

    vals = [sum(v) / len(v) for v in by_d.values()]
    n = len(vals)
    obs = sum(vals) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, vals)) / n) >= abs(obs) - 1e-15)
    return n, sum(len(v) for v in by_d.values()), nb, nr, obs, ge / (1 << n), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_rows(args.data_dir / "s299r_supplement.csv")
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        days, whales, nb, nr, mean_dz, p_day, pos_days = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert days == ref["days"], (spec, days, ref["days"])
        assert whales == ref["whales"], (spec, whales, ref["whales"])
        assert nb == ref["buzzes"], (spec, nb, ref["buzzes"])
        assert nr == ref["rc_trains"], (spec, nr, ref["rc_trains"])
        assert pos_days == ref["pos_days"], (spec, pos_days, ref["pos_days"])
        diff = max(abs(mean_dz - ref["mean_dz"]), abs(p_day - ref["p_day"]))
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_dz, ref["mean_dz"], p_day, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
