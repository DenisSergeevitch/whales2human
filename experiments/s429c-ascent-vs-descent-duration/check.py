#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S429C post-peak vs pre-peak acoustic dive duration."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def load_data(data_dir: Path) -> tuple[set[str], dict[str, list[tuple[float, float]]]]:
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
            try:
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    return listed, clicks


def eval_spec(listed: set[str], clicks: dict[str, list[tuple[float, float]]], spec: str) -> tuple[int, int, float, int]:
    min_max_z = 400.0 if spec == "G1" else 200.0
    drop_last = spec == "G3"
    use_all = spec == "G4"

    tag_means: dict[str, float] = {}
    total_dives = 0
    for tag, series in clicks.items():
        if not use_all and tag not in listed:
            continue
        if not series:
            continue
        dives = []
        s0 = 0
        for i in range(1, len(series)):
            if series[i][0] - series[i - 1][0] > 120.0:
                dives.append(series[s0:i])
                s0 = i
        dives.append(series[s0:])
        if drop_last and dives:
            dives = dives[:-1]
        ratios = []
        for dv in dives:
            if len(dv) < 30 or (dv[-1][0] - dv[0][0]) < 300.0:
                continue
            max_z = max(p[1] for p in dv)
            if max_z < min_max_z:
                continue
            i_peak = next(i for i, p in enumerate(dv) if p[1] == max_z)
            if not (0 < i_peak < len(dv) - 1):
                continue
            t_pre = dv[i_peak][0] - dv[0][0]
            t_post = dv[-1][0] - dv[i_peak][0]
            if t_pre > 0.0 and t_post > 0.0:
                ratios.append(math.log(t_post / t_pre))
        if len(ratios) >= 3:
            tag_means[tag] = sum(ratios) / len(ratios)
            total_dives += len(ratios)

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
    listed, clicks = load_data(args.data_dir)
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        units, dives, mean_dt, pos_units = eval_spec(listed, clicks, spec)
        ref = scored["results"][spec]
        assert units == ref["units"], (spec, units, ref["units"])
        assert dives == ref["dives"], (spec, dives, ref["dives"])
        assert pos_units == ref["pos_units"], (spec, pos_units, ref["pos_units"])
        diff = abs(mean_dt - ref["mean_dt"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_dt, ref["mean_dt"], diff)
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
