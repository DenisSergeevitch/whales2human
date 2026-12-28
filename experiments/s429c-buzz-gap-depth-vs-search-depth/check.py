#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S429C mid-dive 5-20s silent gap depth vs dive mean click depth."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def load_data(data_dir: Path) -> dict[str, list[tuple[float, float]]]:
    listed = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                listed.add(parts[1])
    clicks: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in listed:
                continue
            try:
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    return clicks


def eval_spec(clicks: dict[str, list[tuple[float, float]]], spec: str) -> tuple[int, int, float, int]:
    min_max_z = 400.0 if spec == "G1" else 200.0
    gap_lo = 7.0 if spec == "G3" else 5.0
    gap_hi = 15.0 if spec == "G3" else 20.0
    inc_lo = spec == "G3"
    rel = spec == "G4"

    tag_means: dict[str, float] = {}
    total_dives = 0
    for tag, series in clicks.items():
        if not series:
            continue
        dives = []
        s0 = 0
        for i in range(1, len(series)):
            if series[i][0] - series[i - 1][0] > 120.0:
                dives.append(series[s0:i])
                s0 = i
        dives.append(series[s0:])
        offs = []
        for dv in dives:
            if len(dv) < 30 or (dv[-1][0] - dv[0][0]) < 300.0:
                continue
            mz = max(p[1] for p in dv)
            if mz < min_max_z:
                continue
            mall = sum(p[1] for p in dv) / len(dv)
            zg = []
            for i in range(len(dv) - 1):
                dt = dv[i + 1][0] - dv[i][0]
                if ((dt >= gap_lo) if inc_lo else (dt > gap_lo)) and dt <= gap_hi:
                    zg.append(0.5 * (dv[i][1] + dv[i + 1][1]))
            if len(zg) >= 2:
                d = (sum(zg) / len(zg)) - mall
                offs.append((d / mz) if rel else d)
        if len(offs) >= 3:
            tag_means[tag] = sum(offs) / len(offs)
            total_dives += len(offs)

    if spec == "G2":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, m in tag_means.items():
            did = tag[:-1] if tag and tag[-1].isalpha() else tag
            by_day[did].append(m)
        vals = [sum(v) / len(v) for v in by_day.values()]
    else:
        vals = list(tag_means.values())
    return len(vals), total_dives, sum(vals) / len(vals), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    clicks = load_data(args.data_dir)
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        units, dives, mean_dz, pos_units = eval_spec(clicks, spec)
        ref = scored["results"][spec]
        assert units == ref["units"], (spec, units, ref["units"])
        assert dives == ref["dives"], (spec, dives, ref["dives"])
        assert pos_units == ref["pos_units"], (spec, pos_units, ref["pos_units"])
        diff = abs(mean_dz - ref["mean_dz"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_dz, ref["mean_dz"], diff)
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
