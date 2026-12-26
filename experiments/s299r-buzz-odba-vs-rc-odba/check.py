#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S299R buzz vs preceding RC ODBA."""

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
                "depth_first": pf(r.get("depth_first")), "odba_rms": pf(r.get("odba_rms")),
                "fluken": pf(r.get("fluken")), "ClickN": pf(r.get("ClickN")),
            })
    return rows


def eval_spec(rows: list[dict], spec: str) -> tuple[int, int, int, float, float, int]:
    t_cut: dict[str, float] = {}
    if spec != "G4":
        for r in rows:
            et = r["ExposureType"]
            if (et in SONAR) or (spec == "G2" and (et == "NS" or r["NS"] > 0.0)):
                ind = r["ind"]
                if ind not in t_cut or r["sfromtot"] < t_cut[ind]:
                    t_cut[ind] = r["sfromtot"]

    by_w: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_w[r["ind"]].append(r)

    by_d: dict[str, list[float]] = defaultdict(list)
    total_pairs = 0
    for ind, seq in by_w.items():
        seq.sort(key=lambda x: x["sfromtot"])
        cut = t_cut.get(ind, float("inf"))
        diffs = []
        for i in range(len(seq) - 1):
            r0, r1 = seq[i], seq[i + 1]
            if r0["ExposureType"] != "BP" or r1["ExposureType"] != "BP":
                continue
            if spec != "G4" and (r0["sfromtot"] >= cut or r1["sfromtot"] >= cut):
                continue
            if r0["label"] != "RC" or r0["nextLabel"] != "BUZZ" or r1["label"] != "BUZZ":
                continue
            cn0, dur0, dur1 = r0["ClickN"], r0["duration"], r1["duration"]
            if cn0 is None or dur0 is None or dur1 is None or cn0 < 5 or dur0 <= 0.0 or dur1 <= 0.0 or (cn0 / dur0) > 5.0:
                continue
            if r1["sfromtot"] - (r0["sfromtot"] + dur0) > 60.0:
                continue
            if spec == "G1" and (r1["depth_first"] is None or r1["depth_first"] < 200.0):
                continue
            if spec == "G3":
                f0, f1 = r0["fluken"], r1["fluken"]
                if f0 is None or f1 is None or f0 < 0.0 or f1 < 0.0:
                    continue
                diffs.append((f1 / dur1) - (f0 / dur0))
            else:
                o0, o1 = r0["odba_rms"], r1["odba_rms"]
                if o0 is None or o1 is None or o0 <= 0.0 or o1 <= 0.0:
                    continue
                diffs.append(math.log(o1 / o0))
        if len(diffs) >= 5:
            did = ind[:-1] if ind and ind[-1].isalpha() else ind
            by_d[did].append(sum(diffs) / len(diffs))
            total_pairs += len(diffs)

    vals = [sum(v) / len(v) for v in by_d.values()]
    n = len(vals)
    obs = sum(vals) / n
    ge = sum(1 for bits in itertools.product((-1.0, 1.0), repeat=n) if abs(sum(b * x for b, x in zip(bits, vals)) / n) >= abs(obs) - 1e-15)
    return n, sum(len(v) for v in by_d.values()), total_pairs, obs, ge / (1 << n), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows = load_rows(args.data_dir / "s299r_supplement.csv")
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        days, whales, pairs, mean_d, p_day, pos_days = eval_spec(rows, spec)
        ref = scored["results"][spec]
        assert days == ref["days"], (spec, days, ref["days"])
        assert whales == ref["whales"], (spec, whales, ref["whales"])
        assert pairs == ref["pairs"], (spec, pairs, ref["pairs"])
        assert pos_days == ref["pos_days"], (spec, pos_days, ref["pos_days"])
        diff = max(abs(mean_d - ref["mean_d"]), abs(p_day - ref["p_day"]))
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_d, ref["mean_d"], p_day, ref["p_day"])
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
